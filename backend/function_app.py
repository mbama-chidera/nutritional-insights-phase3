"""Authenticated HTTP API and dataset-change processing for Phase 3."""
import json
import logging
import os
import secrets
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import azure.functions as func
from auth_store import create_user, login, issue_session, session_user, revoke_session, public_user
from repository import process_current, current_snapshot, table, entity
from security import token_digest
from cache_engine import query_snapshot
from azure.core.exceptions import ResourceExistsError

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)


def response(body, status=200):
    return func.HttpResponse(json.dumps(body,allow_nan=False),status_code=status,mimetype='application/json',
        headers={'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'})


def bearer(req):
    auth = req.headers.get('Authorization','')
    return auth[7:] if auth.startswith('Bearer ') else ''


@app.route(route='health',methods=['GET'])
def health(req):
    return response({'status':'ok','service':'diet-insights-phase3'})


@app.route(route='auth/{action}',methods=['GET','POST'])
def authentication(req):
    action = req.route_params['action']
    try:
        if action=='me' and req.method=='GET':
            user=session_user(bearer(req))
            return response(public_user(user)) if user else response({'error':'Please sign in'},401)
        if req.method!='POST':
            return response({'error':'Method not allowed'},405)
        if len(req.get_body())>4096:
            return response({'error':'Request too large'},413)
        data=req.get_json()
        if action=='register':
            user=create_user(str(data.get('email','')),data.get('password',''),str(data.get('name','')))
        elif action=='login':
            user=login(str(data.get('email','')),data.get('password',''))
        elif action=='logout':
            revoke_session(bearer(req));return response({'signed_out':True})
        else:
            return response({'error':'Not found'},404)
        return response({'token':issue_session(user),'user':public_user(user)})
    except (ValueError,TypeError,KeyError):
        return response({'error':'Unable to sign in or register. Check your details. Passwords require 12–128 characters. Too many failed attempts may temporarily block login.'},400)
    except Exception:
        logging.exception('Authentication failed')
        return response({'error':'Sign-in service is temporarily unavailable'},503)


@app.route(route='insights',methods=['GET'])
def insights(req):
    started=time.perf_counter()
    try:
        if not session_user(bearer(req)):
            return response({'error':'Please sign in'},401)
        result=query_snapshot(current_snapshot(),req.params.get('diet','all').strip().lower(),
            req.params.get('search','').strip(),int(req.params.get('page','1')),int(req.params.get('page_size','10')))
        result['metadata']['execution_ms']=round((time.perf_counter()-started)*1000,2)
        return response(result)
    except ValueError as exc:
        return response({'error':str(exc)},400)
    except Exception:
        logging.exception('Cache query failed')
        return response({'error':'Dataset cache is not ready. Please try again shortly.'},503)


@app.blob_trigger(arg_name='dataset',path='datasets/All_Diets.csv',
                  connection='APP_STORAGE_CONNECTION',source='EventGrid')
def dataset_changed(dataset:func.InputStream):
    result=process_current()
    logging.info('Dataset event: %s',json.dumps(result))


@app.route(route='cache/process',methods=['POST'],auth_level=func.AuthLevel.FUNCTION)
def process_dataset(req):
    # Operator-only initialization/recovery; excluded from browser configuration.
    return response(process_current())


@app.route(route='oauth/github/start',methods=['GET'])
def github_start(req):
    if not os.getenv('GITHUB_CLIENT_ID'):
        return response({'error':'GitHub sign-in is not configured'},503)
    state=secrets.token_urlsafe(32)
    table('authstate').create_entity({'PartitionKey':'oauth','RowKey':token_digest(state),'expires':int(time.time())+600})
    url='https://github.com/login/oauth/authorize?'+urlencode({'client_id':os.environ['GITHUB_CLIENT_ID'],
        'redirect_uri':os.environ['PUBLIC_API_URL']+'/api/oauth/github/callback','state':state,'scope':'read:user'})
    return func.HttpResponse(status_code=302,headers={'Location':url,'Cache-Control':'no-store'})


@app.route(route='oauth/github/callback',methods=['GET'])
def github_callback(req):
    try:
        state=req.params.get('state','')
        record=entity('authstate','oauth',token_digest(state))
        if not record or record['expires']<time.time():
            raise ValueError('Expired OAuth state')
        # Delete with ETag so concurrent callback replays cannot both succeed.
        from azure.core import MatchConditions
        table('authstate').delete_entity('oauth',record['RowKey'],etag=record.metadata['etag'],match_condition=MatchConditions.IfNotModified)
        payload=json.dumps({'client_id':os.environ['GITHUB_CLIENT_ID'],
            'client_secret':os.environ['GITHUB_CLIENT_SECRET'],'code':req.params.get('code',''),
            'redirect_uri':os.environ['PUBLIC_API_URL']+'/api/oauth/github/callback'}).encode()
        with urlopen(Request('https://github.com/login/oauth/access_token',data=payload,
            headers={'Accept':'application/json','Content-Type':'application/json'}),timeout=20) as res:
            access=json.load(res)['access_token']
        with urlopen(Request('https://api.github.com/user',headers={'Authorization':'Bearer '+access,
            'User-Agent':'Nutritional-Insights','Accept':'application/vnd.github+json'}),timeout=20) as res:
            profile=json.load(res)
        key=str(profile['id'])
        user={'PartitionKey':'github','RowKey':key,'name':(profile.get('name') or profile['login'])[:80],
              'provider':'github','github_login':profile['login']}
        table('profiles').upsert_entity(user)
        # Token in fragment is not sent in HTTP requests or Referer headers.
        url=os.environ['DASHBOARD_URL']+'/#token='+issue_session(user)
        return func.HttpResponse(status_code=302,headers={'Location':url,'Cache-Control':'no-store','Referrer-Policy':'no-referrer'})
    except Exception:
        logging.warning('GitHub callback failed; credentials and authorization codes omitted')
        return func.HttpResponse(status_code=302,headers={'Location':os.environ['DASHBOARD_URL']+'/#login_error=1','Cache-Control':'no-store'})

"""Demonstrate two real blob updates and repeated authenticated cache reads."""
import csv
import hashlib
import io
import json
import secrets
import time
import urllib.error
import urllib.request
from provision import ROOT,az
from azure.storage.blob import BlobServiceClient

state=json.loads((ROOT/'docs/deployment.json').read_text())
settings=az('functionapp','config','appsettings','list','--name',state['function_app'],'--resource-group',state['resource_group'])
settings={s['name']:s['value'] for s in settings}
client=BlobServiceClient.from_connection_string(settings['APP_STORAGE_CONNECTION'])
source=client.get_blob_client('datasets','All_Diets.csv')
original=(ROOT/'All_Diets.csv').read_bytes()
reader=csv.DictReader(io.StringIO(original.decode('utf-8-sig')))
rows=list(reader); rows[0]['Recipe_name']+=' (Phase 3 version 2 demonstration)'
rows[0]['Protein(g)']=str(float(rows[0]['Protein(g)'])+5)
output=io.StringIO();writer=csv.DictWriter(output,fieldnames=reader.fieldnames);writer.writeheader();writer.writerows(rows)
versions=[original,output.getvalue().encode()]
(ROOT/'docs/dataset-v2.csv').write_bytes(versions[1])
base=state['function_url']+'/api/'
def request(path,data=None,token=None):
    headers={'Content-Type':'application/json'}
    if token:headers['Authorization']='Bearer '+token
    req=urllib.request.Request(base+path,data=None if data is None else json.dumps(data).encode(),headers=headers)
    with urllib.request.urlopen(req,timeout=60) as res:return json.load(res)

identity='cache-demo-'+secrets.token_hex(5)+'@example.com'
user=request('auth/register',{'email':identity,'password':secrets.token_urlsafe(24),'name':'Cache Demonstration'})
token=user['token']; evidence=[]
try:
    for number,raw in enumerate(versions,1):
        digest=hashlib.sha256(raw).hexdigest()
        source.upload_blob(raw,overwrite=True)
        print(f'Uploaded dataset version {number}; waiting for blob event',flush=True)
        snapshot=None
        for attempt in range(90):
            try:
                pointer=json.loads(client.get_blob_client('cache','current.json').download_blob().readall())
                if pointer['version']==digest:
                    snapshot=json.loads(client.get_blob_client('cache',pointer['snapshot']).download_blob().readall());break
            except Exception:pass
            time.sleep(2)
        if snapshot is None:raise RuntimeError('Blob event did not publish the expected dataset version')
        cache=client.get_blob_client('cache',f'versions/{digest}.json')
        before=cache.get_blob_properties().etag
        results=[request('insights?diet=keto&search=chicken&page=1&page_size=10',token=token) for _ in range(3)]
        after=cache.get_blob_properties().etag
        assert before==after,'Requests rewrote the processed cache'
        assert all(r['metadata']['dataset_version']==digest and r['metadata']['cache_hit'] for r in results)
        evidence.append({'dataset_version_number':number,'sha256':digest,'processing_id':snapshot['processing_id'],
            'processed_at':snapshot['processed_at'],'recipes':len(snapshot['rows']),
            'cleaning_runs':snapshot['cleaning_runs'],'calculation_runs':snapshot['calculation_runs'],
            'repeated_requests':3,'cache_blob_unchanged':before==after,
            'execution_ms':[r['metadata']['execution_ms'] for r in results]})
        print(json.dumps(evidence[-1]),flush=True)
finally:
    source.upload_blob(original,overwrite=True)
    request('auth/logout',{},token)
for attempt in range(90):
    pointer=json.loads(client.get_blob_client('cache','current.json').download_blob().readall())
    if pointer['version']==hashlib.sha256(original).hexdigest():break
    time.sleep(2)
else:raise RuntimeError('Original dataset restoration has not finished')
assert pointer['processing_id']==evidence[0]['processing_id'],'Original content was unnecessarily recalculated'
(ROOT/'docs/cache-verification.json').write_text(json.dumps(evidence,indent=2))
print('Two-version demonstration passed; original dataset restored')

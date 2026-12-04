"""Persistent users, rate limits, sessions and one-use OAuth state."""
import hashlib
import re
import secrets
import time
from azure.core.exceptions import ResourceExistsError, ResourceNotFoundError
from repository import table, entity
from security import hash_password, verify_password, token_digest


def email_key(email):
    return hashlib.sha256(email.strip().casefold().encode()).hexdigest()


def create_user(email, password, name):
    email = email.strip().casefold()
    if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', email) or len(email) > 254:
        raise ValueError('Enter a valid email address')
    name = name.strip()
    if not 1 <= len(name) <= 80:
        raise ValueError('Name must be between 1 and 80 characters')
    user = {'PartitionKey':'email','RowKey':email_key(email),'email':email,
            'name':name,'password_hash':hash_password(password),'provider':'email'}
    try:
        table('profiles').create_entity(user)
    except ResourceExistsError:
        raise ValueError('Unable to register this email. Try signing in instead.')
    return user


def login(email, password):
    key = email_key(email)
    attempts = entity('authstate', 'attempts', key)
    now = int(time.time())
    if attempts and attempts['until'] > now and attempts['count'] >= 8:
        raise ValueError('Too many attempts. Try again in 15 minutes.')
    count = attempts['count'] if attempts and attempts['until'] > now else 0
    table('authstate').upsert_entity({'PartitionKey':'attempts','RowKey':key,'count':count+1,'until':now+900})
    user = entity('profiles','email',key)
    # A real PBKDF2 calculation also runs for unknown users.
    stored = user['password_hash'] if user else hash_password('not-a-real-account-password')
    if not verify_password(password, stored) or not user:
        raise ValueError('Email or password is incorrect')
    table('authstate').delete_entity('attempts',key)
    return user


def issue_session(user):
    token = secrets.token_urlsafe(32)
    table('authstate').create_entity({'PartitionKey':'session','RowKey':token_digest(token),
        'user_partition':user['PartitionKey'],'user_key':user['RowKey'],'expires':int(time.time())+7200})
    return token


def session_user(token):
    if not token or len(token)>200:
        return None
    record = entity('authstate','session',token_digest(token))
    if not record or record['expires'] <= time.time():
        return None
    return entity('profiles', record['user_partition'], record['user_key'])


def revoke_session(token):
    try:
        table('authstate').delete_entity('session',token_digest(token))
    except ResourceNotFoundError:
        pass


def public_user(user):
    return {'name':user['name'],'provider':user['provider']}

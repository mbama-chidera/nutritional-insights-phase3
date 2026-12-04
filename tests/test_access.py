import os
import sys
import time
import unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.deps'))
sys.path.insert(0,str(ROOT/'backend'))
import azure.functions as func
import auth_store
import function_app

class AccessTests(unittest.TestCase):
    def test_anonymous_api_rejected_before_cache_read(self):
        with patch('function_app.session_user',return_value=None),patch('function_app.current_snapshot',side_effect=AssertionError('anonymous read')):
            req=func.HttpRequest(method='GET',url='https://example/api/insights',body=b'')
            result=function_app.insights(req)
            self.assertEqual(result.status_code,401)
    def test_expired_session_rejected(self):
        with patch('auth_store.entity',return_value={'expires':time.time()-1}):
            self.assertIsNone(auth_store.session_user('a-session-token'))
    def test_missing_and_revoked_session_rejected(self):
        self.assertIsNone(auth_store.session_user(''))
        with patch('auth_store.entity',return_value=None):
            self.assertIsNone(auth_store.session_user('revoked-token'))
    def test_active_session_resolves_user(self):
        user={'name':'Test Student','provider':'email'}
        record={'expires':time.time()+100,'user_partition':'email','user_key':'abc'}
        with patch('auth_store.entity',side_effect=[record,user]):
            self.assertEqual(auth_store.session_user('active-token'),user)
    def test_public_profile_hides_password(self):
        self.assertEqual(auth_store.public_user({'name':'Test','provider':'email','password_hash':'private'}),{'name':'Test','provider':'email'})

if __name__=='__main__':unittest.main()

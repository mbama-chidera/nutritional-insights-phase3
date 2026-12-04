import sys
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from cache_engine import build_snapshot, query_snapshot
from security import hash_password, verify_password, token_digest

RAW=b'Diet_type,Recipe_name,Cuisine_type,Protein(g),Carbs(g),Fat(g)\nketo,Chicken,american,10,2,5\nvegan,Beans,italian,20,30,4\nketo,Fish,nordic,,4,6\n'

class CoreTests(unittest.TestCase):
    def test_cache_requests_never_clean_or_calculate(self):
        snapshot=build_snapshot(RAW)
        with patch('cache_engine.clean_dataset',side_effect=AssertionError('recleaned')), patch('cache_engine.summarize',side_effect=AssertionError('recalculated')):
            for _ in range(3):
                result=query_snapshot(snapshot,'keto','chicken',1,1)
                self.assertEqual(result['pagination']['total'],1)
                self.assertEqual(result['recipes'][0]['name'],'Chicken')
                self.assertTrue(result['metadata']['cache_hit'])
    def test_version_changes_and_imputation(self):
        a=build_snapshot(RAW);b=build_snapshot(RAW.replace(b'10,2,5',b'15,2,5'))
        self.assertNotEqual(a['version'],b['version'])
        self.assertEqual(a['imputed']['protein'],1)
        self.assertEqual(a['rows'][2]['protein'],15)
    def test_pagination_and_empty_results(self):
        s=build_snapshot(RAW)
        self.assertEqual(query_snapshot(s,page=2,page_size=2)['recipes'][0]['name'],'Fish')
        empty=query_snapshot(s,search='does-not-exist')
        self.assertEqual(empty['recipes'],[])
        self.assertEqual(empty['pagination']['pages'],1)
        with self.assertRaises(ValueError):query_snapshot(s,page_size=100)
    def test_salted_password_and_wrong_password(self):
        password='correct horse battery staple'
        a=hash_password(password);b=hash_password(password)
        self.assertNotEqual(a,b)
        self.assertNotIn(password,a)
        self.assertTrue(verify_password(password,a))
        self.assertFalse(verify_password('a wrong password',a))
        with self.assertRaises(ValueError):hash_password('short')
    def test_session_token_is_one_way(self):
        self.assertEqual(len(token_digest('example-token')),64)
        self.assertNotEqual(token_digest('example-token'),token_digest('another-token'))

if __name__=='__main__':unittest.main()

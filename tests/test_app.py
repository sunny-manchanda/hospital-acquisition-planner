"""In-memory request-handler checks. No real provider or browser is simulated as tested."""
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import app

class HandlerTests(unittest.TestCase):
    def request(self,path,body=None,origin='http://127.0.0.1:8765',token=None,host='127.0.0.1:8765'):
        h=app.Handler.__new__(app.Handler);h.path=path;h.server=type('Server',(),{'server_port':8765})()
        raw=json.dumps(body or {}).encode();h.rfile=io.BytesIO(raw)
        h.headers={'Host':host,'Origin':origin,'X-Session-Token':token if token is not None else app.TOKEN,'Content-Length':str(len(raw))}
        result=[];h.send=lambda status,payload,kind='application/json':result.append((status,payload,kind))
        (h.do_GET if body is None else h.do_POST)();return result[0]
    def test_foreign_origin_rejected(self):self.assertEqual(self.request('/api/key',{'key':'sk-test'},origin='https://example.com')[0],403)
    def test_foreign_host_rejected(self):self.assertEqual(self.request('/api/state',host='example.com')[0],403)
    def test_missing_session_token_rejected(self):self.assertEqual(self.request('/api/key',{'key':'sk-test'},token='wrong')[0],403)
    def test_state_never_returns_key(self):
        with patch.object(app,'KEY','sk-test-only-do-not-use'):
            status,body,_=self.request('/api/state');self.assertEqual(status,200);self.assertTrue(body['connected']);self.assertNotIn('sk-test-only-do-not-use',json.dumps(body))
    def test_evidence_search_no_paid_call(self):
        with patch.object(app,'live_answer') as call:
            status,body,_=self.request('/api/search',{'question':'payroll headcount discrepancy','mode':'evidence'});self.assertEqual(status,200);self.assertTrue(body['sources']);call.assert_not_called()
    def test_live_without_key_rejected(self):
        with patch.object(app,'KEY',''):
            self.assertEqual(self.request('/api/search',{'question':'payroll headcount','mode':'live'})[0],400)
    def test_review_requires_rationale(self):self.assertEqual(self.request('/api/review',{'id':'I01','status':'Accepted','note':''})[0],400)
    def test_review_persists_without_resolution(self):
        with tempfile.TemporaryDirectory() as d,patch.object(app,'REVIEWS',Path(d)/'reviews.json'):
            self.assertEqual(self.request('/api/review',{'id':'I01','status':'Accepted','note':'Checked source comparison; evidence gap remains.'})[0],200)
            row=next(x for x in app.issues() if x['id']=='I01');self.assertEqual(row['resolution'],'Open');self.assertEqual(row['review_status'],'Accepted')
    def test_html_in_rationale_remains_data(self):
        with tempfile.TemporaryDirectory() as d,patch.object(app,'REVIEWS',Path(d)/'reviews.json'):
            self.request('/api/review',{'id':'I01','status':'Accepted','note':'<script>alert(1)</script>'})
            _,body,kind=self.request('/api/state');self.assertEqual(kind,'application/json');self.assertIn('<script>',json.dumps(body))
            # Client uses esc()/textContent. This handler test does not claim browser XSS evaluation.

if __name__=='__main__':unittest.main()

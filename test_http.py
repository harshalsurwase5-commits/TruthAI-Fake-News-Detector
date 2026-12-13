import json, threading, unittest, urllib.request, urllib.error
from http.server import ThreadingHTTPServer
from backend.server import Handler
class HTTPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s=ThreadingHTTPServer(('127.0.0.1',0),Handler);cls.url='http://127.0.0.1:'+str(cls.s.server_address[1]);cls.thread=threading.Thread(target=cls.s.serve_forever,daemon=True);cls.thread.start()
    @classmethod
    def tearDownClass(cls):cls.s.shutdown();cls.s.server_close();cls.thread.join()
    def request(self,path,body=None,ctype='application/json'):
        req=urllib.request.Request(self.url+path,data=body,headers={'Content-Type':ctype} if body is not None else {})
        try:
            with urllib.request.urlopen(req,timeout=5) as r:return r.status,r.read(),r.headers
        except urllib.error.HTTPError as e:return e.code,e.read(),e.headers
    def post(self,p):return self.request('/api/analyze',json.dumps(p).encode())
    def test_home(self):
        s,b,h=self.request('/');self.assertEqual(s,200);self.assertIn(b'TruthAI',b);self.assertIn('text/html',h['Content-Type'])
    def test_css(self):self.assertEqual(self.request('/style.css')[0],200)
    def test_js(self):self.assertEqual(self.request('/app.js')[0],200)
    def test_logo(self):self.assertEqual(self.request('/favicon.svg')[0],200)
    def test_health(self):self.assertEqual(json.loads(self.request('/api/health')[1])['status'],'ok')
    def test_model(self):self.assertEqual(json.loads(self.request('/api/model')[1])['features'],384)
    def test_analyze(self):
        s,b,h=self.post({'text':'The solar system has eight planets.'});self.assertEqual(s,200);self.assertEqual(json.loads(b)['status'],'Reference support')
    def test_article(self):
        s,b,h=self.post({'text':'The solar system has nine planets. Earth has one moon.'});self.assertEqual(s,200);self.assertEqual(json.loads(b)['evidence_counts']['contradicted'],1)
    def test_empty(self):self.assertEqual(self.post({'text':''})[0],400)
    def test_bad_json(self):self.assertEqual(self.request('/api/analyze',b'{')[0],400)
    def test_content_type(self):self.assertEqual(self.request('/api/analyze',b'hello','text/plain')[0],415)
    def test_max_request(self):self.assertEqual(self.request('/api/analyze',b' '*90001)[0],413)
    def test_no_file_access(self):self.assertEqual(self.request('/data/model.json')[0],404)
    def test_no_path_traversal(self):self.assertEqual(self.request('/../backend/model.py')[0],404)
    def test_unknown_post(self):self.assertEqual(self.request('/api/nope',b'{}')[0],404)
    def test_security_headers(self):
        _,_,h=self.request('/');self.assertEqual(h['X-Content-Type-Options'],'nosniff');self.assertIn("script-src 'self'",h['Content-Security-Policy']);self.assertEqual(h['Cache-Control'],'no-store')

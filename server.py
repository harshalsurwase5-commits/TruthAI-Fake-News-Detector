"""Zero-install HTTP server for the offline local demo."""
import argparse, json, mimetypes, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from .analysis import analyze, metadata
from .model import ROOT
FRONT=ROOT/'frontend'
class Handler(BaseHTTPRequestHandler):
    def send(self,status,body,kind):
        self.send_response(status);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(body)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer');self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'");self.end_headers();self.wfile.write(body)
    def j(self,status,obj):self.send(status,json.dumps(obj,ensure_ascii=False).encode(),'application/json; charset=utf-8')
    def do_GET(self):
        p=urlsplit(self.path).path
        if p=='/api/health':return self.j(200,{'status':'ok','engine':'TF-IDF + logistic regression'})
        if p=='/api/model':return self.j(200,metadata())
        paths={'/':'index.html','/index.html':'index.html','/app.js':'app.js','/style.css':'style.css','/favicon.svg':'favicon.svg'}
        if p not in paths:return self.j(404,{'error':'Not found'})
        f=FRONT/paths[p];return self.send(200,f.read_bytes(),(mimetypes.guess_type(str(f))[0] or 'application/octet-stream')+'; charset=utf-8')
    def do_POST(self):
        if urlsplit(self.path).path!='/api/analyze':return self.j(404,{'error':'Not found'})
        try:
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.j(415,{'error':'Use application/json'})
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=90000:return self.j(413,{'error':'Invalid request size'})
            payload=json.loads(self.rfile.read(n));self.j(200,analyze(payload))
        except (ValueError,UnicodeError):self.j(400,{'error':'Invalid JSON or input. Enter a valid English headline/article.'} if 'payload' not in locals() else {'error':str(__import__('sys').exc_info()[1])})
        except Exception:self.j(500,{'error':'Analysis unavailable. Try again.'})
    def log_message(self,fmt,*args): print('[TruthAI]',fmt%args,flush=True)
def main():
    p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=int(os.getenv('PORT','8000')));p.add_argument('--host',default='127.0.0.1');a=p.parse_args()
    print(f'TruthAI running at http://{a.host}:{a.port}',flush=True)
    ThreadingHTTPServer((a.host,a.port),Handler).serve_forever()
if __name__=='__main__':main()

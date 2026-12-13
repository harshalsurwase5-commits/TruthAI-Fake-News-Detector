"""Start the offline application on an available local port; open the browser."""
import argparse, threading, webbrowser
from http.server import ThreadingHTTPServer
from backend.server import Handler

def main():
    p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8000);p.add_argument('--no-browser',action='store_true');a=p.parse_args()
    try: server=ThreadingHTTPServer(('127.0.0.1',a.port),Handler)
    except OSError: server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    url=f'http://127.0.0.1:{server.server_address[1]}'
    print('\nTruthAI — Fake News Detector\n'+url+'\nKeep this window open. Press Ctrl+C to stop.\n',flush=True)
    if not a.no_browser:threading.Timer(.4,lambda:webbrowser.open(url)).start()
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
if __name__=='__main__':main()

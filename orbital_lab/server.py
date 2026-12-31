"""Loopback-only development simulator. No file browsing or user-supplied paths."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
import argparse,json,threading,traceback,webbrowser
import torch
from orbital_lab.scenario import scenario,encode,reconstruction,learned_extension
from orbital_lab.conjunction import sensitivity
from orbital_lab.live import live_window,orbit
from orbital_lab.exposure import analysis

WEB=Path(__file__).parent/'web'
STATIC={'/overview.js':('overview.js','text/javascript'),'/timeline.js':('timeline.js','text/javascript'),'/assessment.js':('assessment.js','text/javascript'),'/':('index.html','text/html; charset=utf-8'),'/app.js':('app.js','text/javascript'),
        '/live.js':('live.js','text/javascript'),
        '/exposure.js':('exposure.js','text/javascript'),
        '/coast.js':('coast.js','text/javascript'),
        '/style.css':('style.css','text/css'),'/earth.jpg':('earth.jpg','image/jpeg'),
        '/globe.js':('globe.js','text/javascript')}
compute=threading.Lock()
for preset in ('entry','flyby','panel','cone','orbit','shift','arrival','descent','tank'):
    STATIC[f'/demos/{preset}.json']=(f'demos/{preset}.json','application/json')

ENDPOINTS=('/run','/reconstruct','/sensitivity','/forecast','/live','/orbit','/exposure')

def calculate(path,settings):
    if path not in ENDPOINTS or not isinstance(settings,dict):
        raise ValueError('Expected an Odyssey request')
    with compute:
        if path=='/live':result=live_window(settings)
        elif path=='/exposure':result=analysis(settings)
        elif path=='/orbit':result=encode(orbit(settings))
        elif path=='/forecast':result=encode(learned_extension(settings))
        elif path=='/sensitivity':result=encode(sensitivity(settings))
        else:result=encode(scenario(settings) if path=='/run' else reconstruction(settings['noise']))
    return result

class Handler(BaseHTTPRequestHandler):
    def respond(self,status,content,kind='application/json'):
        self.send_response(status)
        self.send_header('Content-Type',kind)
        self.send_header('Content-Length',str(len(content)))
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Security-Policy',"default-src 'self'; object-src 'none'; frame-ancestors 'none'; style-src 'self' 'unsafe-inline'")
        self.end_headers()
        self.wfile.write(content)

    def allowed(self):
        expected='127.0.0.1:'+str(self.server.server_port)
        return self.headers.get('Host')==expected and self.headers.get('Origin','http://'+expected)=='http://'+expected

    def do_GET(self):
        path=urlparse(self.path).path
        if not self.allowed() or path not in STATIC:return self.respond(404,b'{}')
        name,mime=STATIC[path]
        self.respond(200,(WEB/name).read_bytes(),mime)

    def do_POST(self):
        if not self.allowed() or self.path not in ENDPOINTS:return self.respond(403,b'{}')
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=65536 or self.headers.get_content_type()!='application/json':raise ValueError('Expected a small JSON object')
            settings=json.loads(self.rfile.read(size))
            result=calculate(self.path,settings)
        except (ValueError,TypeError,KeyError,ArithmeticError) as e:
            return self.respond(400,encode(dict(error=str(e))))
        except Exception:
            traceback.print_exc()
            return self.respond(500,encode(dict(error='Computation failed. Check the local log.')))
        self.respond(200,result,'application/octet-stream' if self.path=='/live' else 'application/json')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--port',type=int,default=8765)
    p.add_argument('--no-browser',action='store_true')
    args=p.parse_args()
    torch.set_num_threads(1)
    with ThreadingHTTPServer(('127.0.0.1',args.port),Handler) as server:
        url='http://127.0.0.1:'+str(server.server_port)+'/'
        print(url,flush=True)
        if not args.no_browser:webbrowser.open(url)
        try:server.serve_forever()
        except KeyboardInterrupt:pass

if __name__=='__main__':main()

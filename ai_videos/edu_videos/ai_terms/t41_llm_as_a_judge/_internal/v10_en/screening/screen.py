from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import re
here=Path(__file__).resolve().parent
class Preview(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_content(True)
    def do_HEAD(self):
        self.send_content(False)
    def send_content(self,body):
        route=self.path.split('?')[0]
        if self.headers.get('Host') not in ('localhost:8851','127.0.0.1:8851') or route not in ('/','/atlas.html','/lecture.m4a','/Judge.zip','/map.html','/lab.json'):
            return self.send_error(404)
        path=here/('atlas.html' if route=='/' else route[1:])
        if not path.is_file():return self.send_error(404)
        length=path.stat().st_size
        start,end=0,length-1
        rg=re.fullmatch(r'bytes=(\d+)-(\d*)',self.headers.get('Range',''))
        if rg:
            start=int(rg[1]);end=min(end,int(rg[2] or end))
            if start>end:return self.send_error(416)
        self.send_response(206 if rg else 200)
        self.send_header('Content-Type',{'.json':'application/json','.html':'text/html; charset=utf-8','.m4a':'audio/mp4','.zip':'application/zip'}[path.suffix])
        self.send_header('Content-Length',str(end-start+1))
        self.send_header('Accept-Ranges','bytes')
        self.send_header('Cache-Control','no-cache')
        if rg:self.send_header('Content-Range',f'bytes {start}-{end}/{length}')
        self.end_headers()
        if body:
            with path.open('rb') as src:
                src.seek(start)
                try:
                    while start<=end:
                        buf=src.read(min(65536,end-start+1))
                        if not buf:break
                        self.wfile.write(buf)
                        start+=len(buf)
                except (ConnectionResetError,BrokenPipeError,ConnectionAbortedError):pass
if __name__=='__main__':ThreadingHTTPServer(('127.0.0.1',8851),Preview).serve_forever()

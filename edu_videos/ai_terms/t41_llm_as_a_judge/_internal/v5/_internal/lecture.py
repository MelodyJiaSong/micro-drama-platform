from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import json, sys, re
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parents[4]))
from tools.edu_video import Topic

def build():
    shots=[]
    time=0
    for s in Topic(root).segments():
        for l in s.lines:
            start=time
            parts=re.findall(r'[^，。？！、；]+[，。？！、；]*[”]?',l.text)
            chunks=[]
            for part in parts:
                if chunks and len(chunks[-1])+len(part)<=21 and not chunks[-1].endswith(('。','？','。”')):
                    chunks[-1]+=part
                else:
                    chunks.append(part)
            cues=[]
            for chunk in chunks:
                cues.append([round(time,2),chunk])
                time+=max(1.25,len(chunk)/5.35+0.18)
            time+=l.pause+0.45
            shots.append(dict(scene=s.id,title=s.title,id=l.id,start=round(start,2),end=round(time,2),cues=cues))
    html=(root/'_internal/board.html').read_text('utf8').replace('/*DATA*/',json.dumps(shots,ensure_ascii=False))
    (root/'lecture.html').write_text(html,encoding='utf8')
    print(len(shots),time,flush=True)

class Player(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.split('?')[0] not in ('/','/lecture.html') or self.headers.get('Host') not in ('127.0.0.1:8842','localhost:8842'):
            return self.send_error(404)
        content=(root/'lecture.html').read_bytes()
        self.send_response(200)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Content-Length',str(len(content)))
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        self.wfile.write(content)
if __name__=='__main__':
    build()
    if 'serve' in sys.argv:
        ThreadingHTTPServer(('127.0.0.1',8842),Player).serve_forever()

from inventory import *
import urllib.request as request
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
meta=p/'ep03_lotus_take139'
z=read(meta/'preview.json');bd=read(meta/'audio_preview.json')
base='http://127.0.0.1:8766/api/media?path='
files={z['video']:z['sha256'],bd['audio']:bd['sha256']}
for g in z['seedance']['groups']:
 for t in g['inputs']+g['space'].get('localReferences',[]):files[t['path']]=t['sha256']
for a in [z,bd]:
 for t in a['items']:files[t['image']]=sha(t['image'])
for f in (u/'vfx/composite.json',):
 assert f.is_file()
for path,detail in z['seedance']['visualUsage'].items():files[path]=detail['sha256']
def check(path):
 try:
  req=request.Request(base+quote(path,safe='/'))
  with request.urlopen(req,timeout=45)as res:
   h=hashlib.sha256()
   while True:
    chunk=res.read(524288)
    if not chunk:break
    h.update(chunk)
   return dict(path=path,sha256=h.hexdigest(),status=res.status,matched=h.hexdigest()==files[path]==sha(path))
 except Exception as ex:return dict(path=path,matched=False,error=str(ex))
with ThreadPoolExecutor(max_workers=5)as pool:checked=list(pool.map(check,files))
bad=[r for r in checked if not r['matched']]
write(u/'http.json',dict(preview=sha(meta/'preview.json'),audio=sha(meta/'audio_preview.json'),count=len(checked),errors=bad,files=checked))
print('all',len(files),'fail',len(bad),bad[:1],flush=True)
assert not bad

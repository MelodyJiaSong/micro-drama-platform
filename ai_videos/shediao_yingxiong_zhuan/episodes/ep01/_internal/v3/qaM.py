"""从播放器的媒体路由校验所有原附件和预览载体。"""
from reelsN import *
from urllib.request import Request,urlopen
from urllib.parse import quote
import concurrent.futures as cf
groups=get(V/'inputsM.json')
def endpoint(relfile):
 return 'http://127.0.0.1:8766/api/media?path='+quote(relfile,safe='')
def read(x):
 p=x['path'];u=endpoint(p)
 with urlopen(u,timeout=100)as req:
  b=req.read();assert hashlib.sha256(b).hexdigest()==x['sha256'],p
 return dict(path=p,sha256=x['sha256'],bytes=len(b))
def decode(p):
 assert p.is_file()
 paths=[];size=p.stat().st_size
 for at in [0,int(size*.27),int(size*.52),int(size*.78),size-1024]:
  req=Request(endpoint(rel(p)),headers={'Range':f'bytes={at}-{at+1023}'})
  with p.open('rb')as f:f.seek(at);data=f.read(1024)
  with urlopen(req,timeout=45)as resp:assert resp.status==206 and resp.read()==data
  paths.append(at)
 trace=check(p,total,p.name!='white_full.mp4',3840 if p.name=='pair_full.mp4'else 1920,full=True)
 print(p.name,trace['picture'],trace['sha256'][:16],flush=True)
 return trace|dict(rangeVerified=paths)
proofs=V/'qc/attachments-N.json'
if 'inputs'in sys.argv:
 attachments=[x for g in groups for x in g['inputs']]+[dict(path=x['source'],sha256=x['sha256'])for x in get(V/'selection.json')]
 with cf.ThreadPoolExecutor(4)as pool:
  info=list(pool.map(read,attachments))
 dump(proofs,dict(index=sha(V/'inputsM.json'),selection=sha(V/'selection.json'),files=info))
 print('复核',len(info),sum(a['bytes']for a in info),flush=True)
for k in sys.argv[1:]:
 if k=='inputs':continue
 data=get(title(k)/'preview.json')
 files=[fp(k),gray(k),pair(k)]
 with cf.ThreadPoolExecutor(2)as pool:
  checked=list(pool.map(decode,files))
 assert checked[0]['sha256']==data['sha256'] and checked[2]['sha256']==data['pairedPreview']['sha256']
 assert data['seedance']['groups']==groups and data['seedance']['cutSha256']==checked[0]['sha256']
 dump(V/'qc'/(k+'-N-playback.json'),dict(page=sha(title(k)/'preview.json'),streams=checked,groups=len(groups)))

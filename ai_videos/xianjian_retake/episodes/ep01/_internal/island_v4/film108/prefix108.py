from take108 import *
from urllib.request import Request
import re
from concurrent.futures import ThreadPoolExecutor
def fetch(k):
 d=W/k; assert k in keys
 if (d/'video.json').exists():return
 rec=read(d/'receipt.json');sid=rec['submit_id']
 state=shot_take.query(E,sid,None)
 assert state.get('gen_status')=='success'
 url=video_url(state);assert url
 cache=d/'partial';cache.mkdir(exist_ok=True)
 size=1024*1024*2
 def get(n):
  p=cache/('%05d.part'%n)
  if p.exists()and (cache/'range.json').exists():return
  if (d/'video.json').exists():return
  start=n*size
  req=Request(url,headers={'Range':'bytes=%d-%d'%(start,start+size-1)})
  for t in range(3):
   try:
    data,h,code=log.http('dreamina',req,timeout=50)
    h={a.lower():v for a,v in h.items()}
    if code==200 and len(data)>size and n==0:
     save(cache/'range.json',dict(length=len(data),size=len(data),sid=sid));p.write_bytes(data);return
    assert code==206,(code,len(data))
    z=re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)',h['content-range'])
    a,b,l=map(int,z.groups());assert a==start and b-a+1==len(data)and b==min(start+size,l)-1
    etag=h.get('etag')
    if n==0:save(cache/'range.json',dict(length=l,size=size,sid=sid,etag=etag))
    else:
     q=read(cache/'range.json');assert q['sid']==sid and q['length']==l and q['etag']==etag
    p.write_bytes(data);print(now(),k,n,len(data),l,flush=True);return
   except Exception as e:
    print(now(),k,n,type(e).__name__,str(e)[:84],flush=True)
    if isinstance(e,AssertionError) or t==2:raise
    time.sleep(2+t*3)
 get(0)
 if (d/'video.json').exists():return
 obj=read(cache/'range.json');L=obj['length'];count=(L+obj['size']-1)//obj['size']
 incomplete=d/'download.mp4'
 if incomplete.exists()and incomplete.stat().st_size>size:
  b=incomplete.read_bytes()
  assert b[:size]==(cache/'00000.part').read_bytes()
  for n in range(1,len(b)//size):
   (cache/('%05d.part'%n)).write_bytes(b[size*n:size*(n+1)])
 with ThreadPoolExecutor(2)as pool:list(pool.map(get,range(1,count)))
 if (d/'video.json').exists():return
 temp=d/'ranged.mp4';v=d/'original.mp4';temp.write_bytes(b''.join((cache/('%05d.part'%n)).read_bytes()for n in range(count)))
 if re.fullmatch('[a-f0-9]{32}',(obj.get('etag')or'').strip('"')):
  print('entity comparison',hashlib.md5(temp.read_bytes()).hexdigest()==obj['etag'].strip('"'),flush=True)
 assert temp.stat().st_size==L and not shot_take.media_problem(temp,read(d/'manifest.json')['seconds'])
 if (d/'video.json').exists():return
 if not v.exists():temp.rename(v)
 else:assert sha(v)==sha(temp)
 save(d/'video.json',dict(at=now(),sid=sid,sha=sha(v),file=rel(v),credits=rec.get('credit_count'),probe=probe(v),resumed=True))
 print(k,'ready',flush=True)
for k in sys.argv[1:]:fetch(k)


from sluice_assets import *
from tools.media_client import HttpClient
def pull(f):
 if f.exists():return
 path='/v1/provider-output/'+str(uuid.uuid5(uuid.NAMESPACE_URL,str(f.resolve())))+'/'+f.name
 def getfile():
  svc=MediaClient()
  with HttpClient(timeout=30,trust_env=False) as client:
   response=client.get(svc.url+path,headers=svc.headers)
   if response.status_code==404:return dict(available=False)
   response.raise_for_status()
   b=response.content
   assert b[:4]==b'\x89PNG' and b[-8:-4]==b'IEND'
   with f.open('xb')as q:q.write(b)
   return dict(available=True,sha=sha(f))
 print(f.stem,RequestLog(f).invoke('media-generation','read_original_output',dict(path=path),getfile))
for f in (pin,woman,ravine):pull(f)


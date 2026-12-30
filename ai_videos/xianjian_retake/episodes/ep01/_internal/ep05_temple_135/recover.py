from common import *
from tools.media_client import MediaClient,HttpClient
from tools.service_request import RequestLog
from tools.asset_registry import photo_events
from PIL import Image
from io import BytesIO
import uuid
class Keys(MediaClient):
 def __init__(self):pass
 def upload(self,path,**kwargs):return {'id':'not-uploaded'}
 def request(self,method,path,**kwargs):
  assert method=='POST' and path=='/v1/provider/codex_image/cli'
  self.key=kwargs['json']['request_id'];self.output=kwargs['json']['args'][1]['$output']
  return {'value':None}
client=MediaClient()
for arg in sys.argv[1:]:
 n=int(arg.rstrip('abcdefghijklmnopqrstuvwxyz'))
 ver=arg[-1] if arg[-1].isalpha() else 'a'
 folder=Z/'boards'/KEYS[n-1]/ver
 f=(folder/'board.png').resolve()
 stamp=folder/'recovery.json'
 if f.exists() or stamp.exists():continue
 assert (folder/'response.log').stat().st_size>0
 log=RequestLog(f)
 events=photo_events(log.path)
 uid,entry=next((k,v) for k,v in events.items() if v.get('request',{}).get('target')==str(f))
 event=entry['request'];args=event['request']['argv']
 assert Path(args[3]).read_text('utf8')==event['request']['prompt']
 assert [sha(v) for v in args[5::2]]==[r['sha256'] for r in event['request']['references']]
 local=Keys();local.provider_cli('codex_image',args)
 assert local.output==str(uuid.uuid5(uuid.NAMESPACE_URL,str(f)))
 meta=dict(local=uid,request=local.key,output=local.output,originalArgs=args)
 url='/v1/provider-recovery/'+local.key
 payload=dict(files=[f.name])
 try:
  result=log.invoke('media_generation_service','POST /v1/provider-recovery',dict(origin=meta,path=url,body=payload),lambda:client.request('POST',url,json=payload,timeout=50))
  meta['recovery']=result
 except Exception as e:meta['error']=str(e)[:310]
 url='/v1/provider-output/'+local.output+'/'+f.name
 def observe():
  with HttpClient(timeout=90,trust_env=False) as http:
   response=http.get(client.url+url,headers=client.headers)
   response.raise_for_status()
   with Image.open(BytesIO(response.content)) as im:
    wh=im.size
    im.verify()
   dest=folder/'recovered.png'
   with dest.open('xb') as fp:fp.write(response.content)
   return dict(size=wh,sha256=sha(dest),bytes=len(response.content))
 try:
  meta['artifact']=log.invoke('media_generation_service','GET /v1/provider-output',dict(origin=meta,path=url,purpose='核对同一请求号的原件'),observe)
 except Exception as e:meta['outputError']=str(e)[:265]
 put(stamp,meta)
 print(n,uid,meta['request'],meta.get('error'),meta.get('artifact'),meta.get('outputError'),flush=True)

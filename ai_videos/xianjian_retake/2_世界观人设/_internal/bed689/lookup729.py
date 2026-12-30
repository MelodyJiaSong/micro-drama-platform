"""只读原任务状态。任何服务请求都归属到原图日志。"""
from pathlib import Path
import sys,json
from uuid import UUID
sys.path.insert(0,str(Path.cwd()))
from tools.media_client import MediaClient
from tools.service_request import RequestLog
R=Path(__file__).resolve().parent
key,op=sys.argv[1:3]
target=R/'photos'/key
assert target.resolve().is_relative_to(R/'photos')
api=MediaClient()
def read(url):
 return RequestLog(target).invoke('media_generation_service','query',dict(method='GET',path=url,output=target),lambda:api.request('GET',url))
if op=='output':
 from tools.media_client import HttpClient
 from PIL import Image
 from io import BytesIO
 import hashlib
 ident=str(UUID(sys.argv[3]))
 url='/v1/provider-output/'+ident+'/'+target.name
 def fetch():
  with HttpClient(timeout=180,trust_env=False) as client:
   response=client.get(api.url+url,headers=api.headers)
   if response.status_code==404:return {'status':404,'available':False}
   response.raise_for_status()
   b=response.content
   with Image.open(BytesIO(b))as im:
    im.verify()
    assert im.format=='PNG' and im.width>=1280 and im.height>=720
   original=R/'729'/(ident+'_'+target.name)
   if original.exists():assert original.read_bytes()==b
   else:original.write_bytes(b)
   return {'status':response.status_code,'available':True,'artifact':RequestLog.file(original),'sha256':hashlib.sha256(b).hexdigest()}
 print(RequestLog(target).invoke('media_generation_service','download',dict(method='GET',path=url,output=target),fetch))
elif op=='schema':
 doc=read('/openapi.json')
 print(doc['paths']['/v1/provider-recovery/{identifier}'])
 print({name:data for name,data in doc['components']['schemas'].items() if 'recover'in name.lower()})
elif op=='provider':
 ident=str(UUID(sys.argv[3]))
 url='/v1/provider-recovery/'+ident
 data={'files':[str(UUID(sys.argv[4]))+'/'+target.name if len(sys.argv)>4 else target.name]}
 obj=RequestLog(target).invoke('media_generation_service','query',dict(method='POST',path=url,params=data,output=target),lambda:api.request('POST',url,json=data))
 print({k:str(v)[:230] for k,v in obj.items()if k in ('status','id','state','files','request_id','error','outputs','artifacts','message','available','detail')},list(obj))
elif op=='job':
 key=str(UUID(sys.argv[3]))
 obj=read('/v1/jobs/'+key)
 print({k:str(v)[:160] for k,v in obj.items()if k in ('status','id','request_id','error','outputs')})

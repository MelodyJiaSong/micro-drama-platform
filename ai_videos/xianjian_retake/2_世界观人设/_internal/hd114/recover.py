from pathlib import Path
import json,sys,uuid
sys.path.insert(0,str(Path.cwd()))
from tools.service_request import RequestLog
from tools.media_client import MediaClient
from tools.asset_registry import photo_events
w=Path(__file__).resolve().parent
owner=w.parents[2]
def get(uid):
 event=photo_events(owner/'_internal/request_log.md')[uid];q=event['request'];p=q['request'];args=list(p['argv']);args[1]={'__cli_output__':q['target']}
 for idx,x in enumerate(args):
  if x=='--ref':
   r=p['references'][0];args[idx+1]=dict(path=r['path'],sha256=r['sha256'])
 source=json.dumps(['codex_image','cli',args,{}],sort_keys=True,default=str)
 return str(uuid.uuid5(uuid.NAMESPACE_URL,source)),q['target']
key,path=get('ac02f7959a914e05bf9533906776917c')
print(key,get('4920f661db494754a669e74f9370f1a1')[0])
log=RequestLog(Path(path));client=MediaClient()
def spec():
 doc=client.request('GET','/openapi.json')
 op=doc['paths']['/v1/provider-recovery/{identifier}']['post']['requestBody']['content']['application/json']['schema']
 return doc['components']['schemas'][op['$ref'].split('/')[-1]] if '$ref' in op else op
print(log.invoke('media_generation_service','GET recovery schema',{'path':'/openapi.json','for':key},spec))

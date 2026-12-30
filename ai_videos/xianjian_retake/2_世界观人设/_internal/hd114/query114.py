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
for x in sys.argv[1:]:
 file=(w/(x+'.png')).resolve()
 uid,= [uid for uid,d in photo_events(owner/'_internal/request_log.md').items() if Path(d.get('request',{}).get('target',''))==file]
 key,path=get(uid)
 print(x,key,uid)
 log=RequestLog(Path(path));client=MediaClient()
 route='/v1/provider-recovery/'+key
 body={'files':[file.name]}
 try: print(log.invoke('media_generation_service','recover previous output',{'path':route,'body':body,'target':path},lambda:client.request('POST',route,json=body)))
 except RuntimeError as e:print(e)

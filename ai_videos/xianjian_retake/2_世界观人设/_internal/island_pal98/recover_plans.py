"""在有原产物时申请恢复。仅查两个已发出、CLI 超时的同 ID 请求。"""
from stock import *
from tools.media_client import MediaClient
import uuid
from datetime import datetime
for label in ('risen_mazepost','risen_lotusmaze'):
 p=file(label,'plan',1);f=p.with_suffix('.log')
 output_id=str(uuid.UUID(re.search(r'sdk_outputs\\+([0-9a-f-]{36})\\+plan\.png',f.read_text('utf8')).group(1)))
 log=RequestLog(p)
 assert str(uuid.uuid5(uuid.NAMESPACE_URL,str(p.resolve())))==output_id
 requests=ar.photo_events(log.path)
 rid,raw=next((k,r['request']['request'])for k,r in requests.items()if r.get('request',{}).get('target') and r['request'].get('operation')=='image_gen'and Path(r['request']['target']).resolve()==p.resolve())
 argv=raw['argv'];seq=[];refnum=0
 for j,v in enumerate(argv):
  if j>0 and argv[j-1]=='--out':seq.append({'__cli_output__':str(p.resolve())})
  elif j>0 and argv[j-1]=='--ref':
   actual=Path(v).resolve();img=raw['references'][refnum];refnum+=1
   assert actual==Path(img['path']).resolve()and sha(actual)==img['sha256']
   seq.append({'path':str(actual),'sha256':img['sha256']})
  else:seq.append(v)
 assert seq[seq.index('--prompt')+1]==raw['prompt'] and refnum==len(raw['references'])
 src=json.dumps(['codex_image','cli',seq,{}],sort_keys=True,default=str)
 job=str(uuid.uuid5(uuid.NAMESPACE_URL,src))
 print(label,rid,'SDK',output_id,'服务',job,flush=True)
 endpoint='/v1/provider-recovery/'+job
 report=dict(id=job,source=sha(f),time=datetime.now().astimezone().isoformat())
 params={'files':['plan.png']}
 try:
  result=log.invoke('media_generation_service','POST '+endpoint,dict(params,request_id=job,reason='查询原始俯视图有无带哈希的可恢复产物，禁止新生成'),lambda:MediaClient().request('POST',endpoint,json=params,timeout=90))
  report['result']=result
 except Exception as e:report['failure']=str(e)[:320]
 print(str(report)[:620],flush=True)
 dump(root/'reconciliation'/('recovery_'+job+'_'+datetime.now().strftime('%m%d%H%M%S')+'.json'),report)

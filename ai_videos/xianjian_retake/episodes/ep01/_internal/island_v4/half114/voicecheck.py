from common114 import *
from tools.media_client import MediaClient
from tools.service_request import RequestLog
c=MediaClient();l=RequestLog(E)
for n,base in [('leaf',Q/'leafvoice'),('last',W/'lastvoice')]:
 rid=read(base/'request.json')['request_id']
 job=l.invoke('media_generation_service','GET /v1/jobs',dict(job_id=rid,purpose='核对精简版试叶及最后一尊声音是否已有返回和可恢复的原件'),lambda:c.request('GET','/v1/jobs/'+rid,timeout=40))
 print(n,sorted(job.keys()),{k:str(v)[:90]for k,v in job.items() if k in ('state','artifacts','started_at','progress','updated_at','error','message','provider_job_id')})

 z=job.get('result') or {}
 if isinstance(z,dict):print([(k, str(v)[:78] if k in ('items','state','complete','submit_id','status','gen_status','fail_reason','code','error','message') else (list(v.keys()) if isinstance(v,dict) else type(v).__name__)) for k,v in z.items()][:17])

"""只查询两张升柱俯视的原始服务 ID，不提交生成。"""
from stock import *
from tools.media_client import MediaClient
from datetime import datetime
import re,uuid
for label in ('risen_mazepost','risen_lotusmaze'):
 p=file(label,'plan',1);f=p.with_suffix('.log')
 job=str(uuid.UUID(re.search(r'sdk_outputs\\+([0-9a-f-]{36})\\+plan\.png',f.read_text('utf8')).group(1)))
 log=RequestLog(p)
 report=dict(id=job,source=sha(f),time=datetime.now().astimezone().isoformat())
 def state():
  info=MediaClient().request('GET','/v1/jobs/'+job,timeout=30)
  return {k:info[k]for k in ['id','job_id','request_id','status','state','error']if k in info}
 try:report['result']=log.invoke('media_generation_service','GET /v1/jobs/'+job,dict(job_id=job,operation='query',purpose='原请求服务超时，仅读回同一编号'),state)
 except Exception as e:report['failure']=str(e)[:210]
 print(report,flush=True)
 dump(root/'reconciliation'/('query_'+job+'_'+datetime.now().strftime('%m%d%H%M%S')+'.json'),report)

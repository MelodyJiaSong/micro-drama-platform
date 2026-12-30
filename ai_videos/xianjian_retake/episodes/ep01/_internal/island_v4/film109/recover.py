from common109 import *
from tools.service_request import RequestLog
from tools.media_client import MediaClient
l=RequestLog(E);c=MediaClient()
for k in ['leaf','prayer','steps','spring']:
 dest=W/'after'/k;dest.mkdir(exist_ok=True,parents=True)
 p=I/'ferry/adr'/k
 rid=read(p/'request.json')['request_id']
 try:
  if not (dest/'src.json').exists():
   job=l.invoke('media_generation_service','GET /v1/jobs',dict(job_id=rid,purpose='林战之后的预览，回收已录独白'),lambda:c.request('GET','/v1/jobs/'+rid,timeout=50))
   print(k,job['state'],len(job.get('artifacts',[])),flush=True)
   save(dest/'state.json',dict(state=job['state'],rid=rid))
   if job['state']!='completed':continue
   files=l.invoke('media_generation_service','GET artifacts',dict(job_id=rid,output=rel(dest)),lambda:c.download(rid,dest))
   v=next(Path(x)for x in files if Path(x).suffix.lower() in ('.wav','.mp3','.m4a'))
   save(dest/'src.json',dict(src=rel(v),sha=sha(v),ids=read(p/'idx.json')))
 except Exception as err: print(k,str(err)[:120])

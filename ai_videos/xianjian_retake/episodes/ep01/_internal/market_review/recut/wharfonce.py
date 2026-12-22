from common_s import *
rd=Path(__file__).resolve().parent;cl=MediaClient()
p=rd/'bridges/wharf'
if not (p/'clip.json').exists():
 req=read(p/'request.json');rid=req['request_id']
 job=invoke('GET /v1/jobs/'+rid,dict(job_id=rid),lambda:cl.request('GET','/v1/jobs/'+rid));assert job['id']==rid
 save(p/'current9.json',job)
 state=job.get('state')or job.get('status');print(p.name,state,flush=True)
 if state=='completed' and not(p/'clip.json').exists():
  files=invoke('GET artifacts',dict(job_id=rid,output=rel(p)),lambda:cl.download(rid,p))
  f=next(Path(i)for i in files if Path(i).suffix in ['.wav','.m4a','.mp3'])
  save(p/'clip.json',dict(job=rid,path=rel(f),sha=sha(f),line=req['prompt'].split('「')[-1].rstrip('」')))


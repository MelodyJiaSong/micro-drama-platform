from common_s import *
d=Path(__file__).resolve().parent/'passage'/'speech';d.mkdir(parents=True,exist_ok=True);c=MediaClient()
m=invoke('GET /v1/models',dict(purpose='第三至五集临时对白缺段复核'),lambda:c.request('GET','/v1/models'))
save(d/'models.json',m)
for tag in ('s19_02','s19_03','s19_04','s20_05'):
 f=ep/'audio/preview/yu_hang_voice'/tag.split('_')[0]/'_internal'/(tag+'-request.json')
 old=read(f);k=old['request']['request_id'];o=d/tag;o.mkdir(exist_ok=True)
 try:
  r=invoke('GET /v1/jobs/'+k,dict(job_id=k),lambda:c.request('GET','/v1/jobs/'+k))
  state=r.get('state')or r.get('status');save(o/'status.json',r)
  print(tag,state,str(r.get('error',''))[:160],flush=True)
  if state=='completed' and not (o/'clip.json').exists():
   files=invoke('GET artifacts',dict(job_id=k,output=rel(o)),lambda:c.download(k,o))
   p=next(Path(x)for x in files if Path(x).suffix in ('.wav','.mp3','.m4a'))
   save(o/'clip.json',dict(job=k,path=rel(p),sha=sha(p)))
 except Exception as ex:print(tag,str(ex)[:210],flush=True)

from common_s import *
c=MediaClient();spot=Path(__file__).resolve().parent/'passage/speech'
for tag in ['s19_02','s19_03','s19_04','s20_05','li_at_door']:
 p=spot/tag;old=read(p/'status.json');rid=old['id']
 state=invoke('GET /v1/jobs/'+rid,dict(job_id=rid),lambda:c.request('GET','/v1/jobs/'+rid))
 assert rid==state['id'];save(p/'followup.json',state);print(tag,state['state'],flush=True)
 if state['state']=='completed'and not(p/'clip.json').exists():
  files=invoke('GET artifacts',dict(job_id=rid,output=rel(p)),lambda:c.download(rid,p))
  audio=next(Path(x)for x in files if Path(x).suffix in ['.mp3','.wav','.m4a'])
  save(p/'clip.json',dict(job=rid,path=rel(audio),sha=sha(audio)))

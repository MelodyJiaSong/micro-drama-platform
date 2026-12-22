from common_s import *
from tools.media_audio import audio_request_id
rd=Path(__file__).resolve().parent
cl=MediaClient();m=invoke('GET /v1/models',dict(purpose='第二集分集调整，码头与旧宅转场补对白'),lambda:cl.request('GET','/v1/models'));save(rd/'models_audio.json',m)
model=m['default_voice_model'];assert next(x for x in m['models']if x['id']==model)['available']
who=read(ep/'audio/preview/yu_hang_voice/s19/_internal/X28-asset.json')
assert sha(root/who['source'])==who['sha256']
opts=dict(reference_asset_ids=[who['id']])
garden=rd.parent/'passage/speech'
def fetch(p,rid,line):
 job=invoke('GET /v1/jobs/'+rid,dict(job_id=rid),lambda:cl.request('GET','/v1/jobs/'+rid))
 state=job.get('state')or job.get('status')
 save(p/'current9.json',job);print(p.name,state,flush=True)
 if state=='completed' and not(p/'clip.json').exists():
  files=invoke('GET artifacts',dict(job_id=rid,output=rel(p)),lambda:cl.download(rid,p))
  f=next(Path(i)for i in files if Path(i).suffix in ['.wav','.m4a','.mp3'])
  save(p/'clip.json',dict(job=rid,path=rel(f),sha=sha(f),line=line))
 return state
tasks={}
for name,line,task in [('wharf','张四哥，今天有鲜虾吗？','刚走到码头，扬声招呼刚靠岸的熟人，顺口问价，利落亲切，约两秒。'),('house','咦，这不是铁臂神鹰吗？','路过一间敞着门的旧宅，认出了自己崇拜的前辈，意外又惊喜，忍不住脱口而出，约两秒。')]:
 p=rd/'bridges'/name;p.mkdir(parents=True,exist_ok=True);f=p/'request.json'
 prompt='只录这位年轻男演员的一句对白，和声样同一人，清亮自然的普通话。'+task+'单人纯净干声，无环境音、音乐、旁白或解说。只念一遍引号内台词。「'+line+'」'
 rid=audio_request_id(model,prompt,1,opts)
 req=dict(model=model,request_id=rid,options=opts,prompt=prompt,authorization='用户要求按审片发现修复并按新分集剪辑，第二集预览码头问虾、过门认人两处新过场对白。')
 if not f.exists():
  with f.open('x',encoding='utf8')as fp:json.dump(req,fp,ensure_ascii=False)
  job=invoke('POST /v1/jobs',req,lambda:cl.generate(**req));assert job['id']==rid
 else:assert read(f)==req
 tasks[p]=(rid,line)
for name in ['s19_02','s19_03','s19_04','s20_05','li_at_door']:
 p=garden/name;old=read(p/'status.json')
 fetch(p,old['id'],old['request']['prompt'].split('「')[-1].rstrip('」'))
for j in range(10):
 for p,(rid,line) in list(tasks.items()):
  if fetch(p,rid,line) in ('completed','unknown','failed','error','cancelled'):del tasks[p]
 if not tasks:break
 time.sleep(25)

from common_s import *
from tools.media_audio import audio_request_id
spot=Path(__file__).resolve().parent/'passage/speech'
m=read(spot/'models.json');model=m['default_voice_model'];assert next(j for j in m['models']if j['id']==model)['available']
who=read(ep/'audio/preview/yu_hang_voice/s19/_internal/X28-asset.json')
assert sha(root/who['source'])==who['sha256']
opts=dict(reference_asset_ids=[who['id']])
client=MediaClient()
def gen(tag,say,line):
 p=spot/tag;p.mkdir(exist_ok=True)
 text='只录这位年轻男演员的一句对白，和声样同一说话人，清亮自然普通话。'+say+'单人纯净干声，不含环境音、音乐、旁白或解说。仅念一遍下列引号内的台词。「'+line+'」'
 rid=audio_request_id(model,text,1,opts)
 req=dict(model=model,request_id=rid,options=opts,prompt=text,authorization='用户要求制作第三集预览。新增李逍遥的追问和内心独白，临时对白。原铁臂神鹰与渔翁的旧任务不重发。')
 ticket=p/'request.json'
 if not ticket.exists():
  with ticket.open('x',encoding='utf8')as fp:json.dump(req,fp,ensure_ascii=False)
  job=invoke('POST /v1/jobs',req,lambda:client.generate(**req))
 else:
  assert read(ticket)==req;job={'id':rid}
 assert job['id']==rid
 for j in range(29):
  state=job.get('state')or job.get('status')
  if state in ['completed','unknown','failed','error','cancelled']:break
  time.sleep(27)
  job=invoke('GET /v1/jobs/'+rid,dict(job_id=rid),lambda:client.request('GET','/v1/jobs/'+rid))
 save(p/'status.json',job);print(tag,state,flush=True)
 if state!='completed':return False
 files=invoke('GET artifacts',dict(job_id=rid,output=rel(p)),lambda:client.download(rid,p))
 f=next(Path(i)for i in files if Path(i).suffix in ['.wav','.m4a','.mp3'])
 save(p/'clip.json',dict(job=rid,path=rel(f),sha=sha(f),line=line))
 return True
if gen('li_at_door','青年在河边听见赫赫有名的老捕快报上名号，停下脚步有点兴奋，语带难以置信，最后向屋里的人求证。','您就是铁臂神鹰？我听说，十二年前，四大恶人里有三个都是您抓的！连皇上都给您赐过名号，真的？'):
 gen('li_pond','堤岸上，少年听到观音的传说后若有所思，轻声自问，语速稍慢，最后带出想去看看的好奇。','观音菩萨在岛上修行？难怪他们都说，那岛上有仙女。')

from common112 import *
from tools.media_client import MediaClient
from tools.service_request import RequestLog
from tools.media_audio import audio_request_id
from tools.hotspot_review_gate import HotspotReviewGate
dest=W/'leafvoice';dest.mkdir(exist_ok=True,parents=True)
c=MediaClient();l=RequestLog(E)
texts={'feet':'咦？没沉？','walk':'嘿，还真能走！','slip':'哎哟！','still':'我没动啊……','leaf':'这荷叶自己会动！','return':'怎么又绕回来了？'}
prompt='请用参考音频中同一位青年的声线，普通话，自然电影对白，六句依次单独说，每句之间静默一秒。起初担心落水，踩实后带笑，第三句突然失去平衡，第四句压低声音疑惑自语，第五句发现脚下的荷叶在移动，惊喜地脱口而出，末句认出自己迷路了，愣了一下，急中带点懊恼。只说引号内台词。不加旁白、配乐和环境声。'+''.join('「'+v+'」'for v in texts.values())
ref=read(I/'breeze45/performance/ref.json')
assert ref['sha']==read(V/'G10/manifest.json')['inputs'][-1]['sha256']
if not (dest/'models.json').exists():
 save(dest/'models.json',l.invoke('media_generation_service','models',dict(route='/v1/models',purpose='S34 改写荷叶移动、身体失衡、绕回原点的台词'),lambda:c.request('GET','/v1/models',timeout=32)))
model=read(dest/'models.json')['default_voice_model']
options={'reference_asset_ids':[ref['id']]}
rid=audio_request_id(model,prompt,1,options)
req=dict(request_id=rid,model=model,options=options,prompt=prompt,authorization='用户要求用媒体服务准备战斗之后的完整有声预览。按用户改稿重录整段，脚下荷叶自行移动、绕回原地。旧稿已废弃，新版三至六句台词与表演均已更改。')
HotspotReviewGate().check(dest,'pre_audio')
assert (dest/'request.json').is_file()
for i in range(1):
 if (dest/'src.json').exists():break
 if not(dest/'request.json').exists():
  save(dest/'request.json',req);save(dest/'lines.json',texts)
  job=l.invoke('media_generation_service','POST /v1/jobs',req,lambda:c.generate(**req))
 else:
  assert read(dest/'request.json')==req
  job=l.invoke('media_generation_service','GET /v1/jobs',dict(job_id=rid,purpose='S34 初试荷叶六句反应'),lambda:c.request('GET','/v1/jobs/'+rid,timeout=50))
 print(now(),job['state'],flush=True);save(dest/'status.json',dict(rid=rid,at=now(),state=job['state'],reason=str(job.get('error',''))[:130]))
 if job['state']=='completed':
  files=l.invoke('media_generation_service','GET artifacts',dict(job_id=rid,output=rel(dest)),lambda:c.download(rid,dest))
  v=next(Path(x)for x in files if Path(x).suffix.lower() in ('.wav','.mp3','.m4a'))
  save(dest/'src.json',dict(src=rel(v),sha=sha(v)))
  break
 if job['state']not in ['pending','queued','running']:break



from common109 import *
from tools.media_client import MediaClient
from tools.service_request import RequestLog
from tools.media_audio import audio_request_id
from tools.hotspot_review_gate import HotspotReviewGate
dest=W/'after/inner';dest.mkdir(exist_ok=True,parents=True)
c=MediaClient();l=RequestLog(E)
# Fresh, shorter adaptation. Never resubmit the four long archive recordings.
texts={'48':'这颗雪莲子，留给婶婶。','49':'咦？这莲蓬，刚才我摘过。','53':'天都快黑了，才找到三尊。','55':'苦海无涯……回头是岸？','56':'可我回去了，谁来救她？','64':'六尊都碎了。路在哪儿呢？','67':'回头……莫非是叫我往回走？','68':'水底下有台阶！','74':'坏了，得赶紧回避。','75':'可我上哪儿问路去？'}
prompt='配音。年轻男子，普通话。严格使用参考音频音色。轻声的内心独白，有自然气息。没有任何音乐、回声、音效。只说以下引号内的十句，句间留一秒安静。先惦记病中的长辈，迷路焦急，读到题字时低声疑惑，然后恍然大悟，最后有点窘迫。'+''.join('「'+s+'」'for s in texts.values())
ref=read(I/'breeze45/performance/ref.json')
assert ref['sha']==read(W/'G10/manifest.json')['inputs'][-1]['sha256']
model=read(W/'models.json')['default_voice_model']
options={'reference_asset_ids':[ref['id']]}
rid=audio_request_id(model,prompt,1,options)
req=dict(request_id=rid,model=model,options=options,prompt=prompt,authorization='用户要求用媒体服务准备战斗之后的完整有声预览。仅本次新编十句心声，不重交旧任务。')
HotspotReviewGate().check(dest,'pre_audio')
for i in range(26):
 if (dest/'src.json').exists():break
 if not(dest/'request.json').exists():
  save(dest/'request.json',req);save(dest/'lines.json',texts)
  job=l.invoke('media_generation_service','POST /v1/jobs',req,lambda:c.generate(**req))
 else:
  assert read(dest/'request.json')==req
  job=l.invoke('media_generation_service','GET /v1/jobs',dict(job_id=rid,purpose='战后迷宫新编独白'),lambda:c.request('GET','/v1/jobs/'+rid,timeout=50))
 print(now(),job['state'],flush=True);save(dest/'status.json',dict(rid=rid,at=now(),state=job['state'],reason=str(job.get('error',''))[:130]))
 if job['state']=='completed':
  files=l.invoke('media_generation_service','GET artifacts',dict(job_id=rid,output=rel(dest)),lambda:c.download(rid,dest))
  v=next(Path(x)for x in files if Path(x).suffix.lower() in ('.wav','.mp3','.m4a'))
  save(dest/'src.json',dict(src=rel(v),sha=sha(v)))
  break
 if job['state']not in ['pending','queued','running']:break
 time.sleep(27)


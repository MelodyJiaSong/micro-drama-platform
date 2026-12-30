from common114 import *
from tools.media_client import MediaClient
from tools.service_request import RequestLog
from tools.media_audio import audio_request_id
from tools.hotspot_review_gate import HotspotReviewGate
dest=W/'lastvoice';dest.mkdir(exist_ok=True,parents=True)
c=MediaClient();l=RequestLog(E)
texts={'last':'只剩最后一尊了。'}
prompt='用参考音频里这名青年的声音，普通话。青年奔波了很久，终于看见了最后一尊石像，喘息未定，低声对自己说「只剩最后一尊了。」重音落在最后，疲累里透出一丝盼头，收住气，别大喊。只说这一句，一次，约两秒。前后留白，不要旁白、音乐、环境声或其他人声。'
ref=read(I/'breeze45/performance/ref.json')
assert ref['sha']==read(V/'G10/manifest.json')['inputs'][-1]['sha256']
if not (dest/'models.json').exists():
 save(dest/'models.json',l.invoke('media_generation_service','models',dict(route='/v1/models',purpose='水阵精简版，出发前低声确认只剩最后一尊'),lambda:c.request('GET','/v1/models',timeout=32)))
model=read(dest/'models.json')['default_voice_model']
options={'reference_asset_ids':[ref['id']]}
rid=audio_request_id(model,prompt,1,options)
req=dict(request_id=rid,model=model,options=options,prompt=prompt,authorization='用户要求用媒体服务准备战斗之后的完整有声预览。按用户本轮建议为精简版新增只剩最后一尊了，不重发原六句。')
HotspotReviewGate().check(dest,'pre_audio')
for i in range(1):
 if (dest/'src.json').exists():break
 if not(dest/'request.json').exists():
  save(dest/'request.json',req);save(dest/'lines.json',texts)
  job=l.invoke('media_generation_service','POST /v1/jobs',req,lambda:c.generate(**req))
 else:
  assert read(dest/'request.json')==req
  job=l.invoke('media_generation_service','GET /v1/jobs',dict(job_id=rid,purpose='S36 只剩最后一尊了'),lambda:c.request('GET','/v1/jobs/'+rid,timeout=50))
 print(now(),job['state'],flush=True);save(dest/'status.json',dict(rid=rid,at=now(),state=job['state'],reason=str(job.get('error',''))[:130]))
 if job['state']=='completed':
  files=l.invoke('media_generation_service','GET artifacts',dict(job_id=rid,output=rel(dest)),lambda:c.download(rid,dest))
  v=next(Path(x)for x in files if Path(x).suffix.lower() in ('.wav','.mp3','.m4a'))
  save(dest/'src.json',dict(src=rel(v),sha=sha(v)))
  break
 if job['state']not in ['pending','queued','running']:break



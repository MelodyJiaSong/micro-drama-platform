from voice import *
from tools.media_audio import audio_request_id
from tools.hotspot_review_gate import HotspotReviewGate
import time
model=read(H/'models.json')['default_voice_model']
ref=read(I/'breeze45/performance/ref.json')
assert ref['sha']==hashlib.sha256((E/'previews/ep03_lotus_full118/_internal/M034/upload/07_audio1.mp3').read_bytes()).hexdigest()
prompt='严格使用参考音频中同一个年轻男子的声音，清晰自然的普通话。电影对白，轻声自言自语，不要朗诵。分开录三小句，每句之间停顿一秒，前后留白。第一句看着手里罕见的种子，压低声音，惊讶里带一点欣喜。第二句想到家里病中的长辈，语气轻柔，像是拿定了主意。第三句伸手一摸却发现什么也没有，突然疑惑，短促收声。仅按顺序读一次下列引号里的话，不念说明。纯人声干声，无音乐、混响、背景音或音效。「这么大的雪莲子？」「留着，给婶婶。」「咦？空的？」'
opts={'reference_asset_ids':[ref['id']]}
rid=audio_request_id(model,prompt,1,opts)
req=dict(request_id=rid,model=model,options=opts,prompt=prompt,authorization='用户要求补上雪莲子来历和空莲蓬反应，水阵119预演本次新写三句。只做对白，保留既有音色。')
HotspotReviewGate().check(H,'pre_audio')
if not (H/'request.json').exists():
 save('request',req)
 job=log('POST /v1/jobs',req,lambda:c.generate(**req))
 print(job['state'],rid,flush=True)
else:assert req==read(H/'request.json')
for _ in range(24):
 if fetch('pickup',rid):break
 if read(H/'pickupstate.json')['state'] not in ['pending','queued','running']:break
 time.sleep(13)
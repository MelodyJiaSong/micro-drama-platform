from voice import *
from tools.media_audio import audio_request_id
from tools.hotspot_review_gate import HotspotReviewGate
import time
model=read(H/'models.json')['default_voice_model']
ref=read(I/'breeze45/performance/ref.json')
assert ref['sha']==hashlib.sha256((E/'previews/ep03_lotus_full118/_internal/M034/upload/07_audio1.mp3').read_bytes()).hexdigest()
prompt='严格使用参考音频中同一位年轻男子的声音。古装电影口语，清楚自然的普通话，带一点少年气。分开录两小句，句间安静两秒，前后留白。第一句见到观音，慌忙收住锤子，带着一点后怕，小声又诚恳地赔个不是，约两秒。第二句已经过了一阵，走投无路时忽然想到出路，醒悟地轻喊出来，着重在石台，语气上扬，约两秒。只读以下两句，按原词各说一次。纯人声干声，绝无环境音、音乐、混响或其他念白。「菩萨恕罪，差点砸错了。」「对了，进来时那座石台！」'
opts={'reference_asset_ids':[ref['id']]}
rid=audio_request_id(model,prompt,1,opts)
req=dict(request_id=rid,model=model,options=opts,prompt=prompt,authorization='用户要求去掉观音台取莲和病榻回忆，补停锤、回到原点线索。水阵121仅录两句对白，沿用既有角色声线。')
HotspotReviewGate().check(H,'pre_audio')
if not (H/'request.json').exists():
 save('request',req)
 job=log('POST /v1/jobs',req,lambda:c.generate(**req))
 print(job['state'],rid,flush=True)
else:assert req==read(H/'request.json')
fetch('shrine',rid)

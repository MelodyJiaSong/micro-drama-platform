from voice import *
import uuid
p=H/'performance.json'
if not p.exists():
 q=dict(model='seed_audio_1.5',request_id=str(uuid.uuid5(uuid.NAMESPACE_URL,'xianjian/ep03/lotus124/new-lines/m30-reveal-m31-promise-m44-warning-20261225')),options={'reference_asset_ids':[read(I/'breeze45/performance/ref.json')['id']]},
 prompt='只用参考音频里同一个年轻男子的音色。为三个不同长度的古装电影镜头录纯净干声。标准普通话，口语自然，短促，有呼吸。三句之间安静两秒。第一句是认出药材时惊喜的轻呼，一秒内；第二句压低声音，思念亲人又怕来不及，约两秒；第三句骤然停住，惊了一下，后半句压着嗓子提醒自己，约两秒。不得读说明或编号，不要其他声音、背景音乐和混响。只说三句，每句一次。「雪莲子！」「婶婶，等我回来。」「是菩萨！可不能砸。」',
 authorization='用户要求有声预览及验证修复。124新版辨认、牵挂和停锤三句新戏，原短镜仅1.33秒，台词与表演按新剪辑重写。仅配音，不提交视频。')
 with p.open('x',encoding='utf8') as out:json.dump(q,out,ensure_ascii=False,indent=1)
 j=log('POST /v1/jobs',q,lambda:c.generate(**q))
 print(j['id'],j['state'],flush=True)
else:q=read(p)
if not (H/'performance-take').exists():
 fetch('performance-take',q['request_id'])

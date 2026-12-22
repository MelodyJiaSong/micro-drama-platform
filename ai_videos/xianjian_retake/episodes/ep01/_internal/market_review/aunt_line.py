from common_s import *
from tools.media_audio import audio_request_id
b=Path(__file__).resolve().parent;spot=b/'pickup';spot.mkdir(exist_ok=True)
m=read(b/'models.json');model=m['default_voice_model'];assert next(j for j in m['models']if j['id']==model)['available']
who=read(ep/'audio/preview/yu_hang_voice/s8/_internal/c15-asset.json')
assert sha(root/who['source'])==who['sha256']
line=read(ep/'audio/preview/yu_hang_voice/s8/_internal/s8_02.json')['text']
opts=dict(reference_asset_ids=[who['id']])
say='沿用参考录音女演员本人的年龄、嗓音和普通话口音。她是五十多岁的邻居，在井边看见熟人家的小伙子，亲切地抬声招呼，顺口问起他的婶婶。语速明快自然，两个问题连在一起，最后“洗衣服”三字清楚说完整，收住后略停。纯净人声，无音乐和背景声，不朗读说明，只读以下台词一次。「'+line+'」'
a='用户要求第二集全部场景更新并验收有声故事板。仅补第八场来福婶问候，沿用剧中已存声样做临时配音。'
rid=audio_request_id(model,say,1,opts)
p=spot/'request.json';client=MediaClient()
req=dict(model=model,request_id=rid,options=opts,prompt=say,authorization=a)
if not p.exists():
 with p.open('x',encoding='utf8')as fp:json.dump(req,fp,ensure_ascii=False)
 job=invoke('POST /v1/jobs',req,lambda:client.generate(**req))
else:
 assert read(p)==req;job={'id':rid}
key=job['id'];assert key==rid
for _ in range(56):
 state=job.get('state')or job.get('status')
 print(key,state,flush=True)
 if state in ['completed','unknown','failed','error','cancelled']:break
 time.sleep(5)
 job=invoke('GET /v1/jobs/'+key,dict(job_id=key),lambda:client.request('GET','/v1/jobs/'+key))
assert state=='completed'
files=invoke('GET artifacts',dict(job_id=key,output=rel(spot)),lambda:client.download(key,spot))
f=next(Path(i) for i in files if Path(i).suffix in ['.wav','.m4a','.mp3'])
save(spot/'result.json',dict(job=key,path=rel(f),sha=sha(f),words=line))
print(f.name)


from watchwind import *
import leafstatus as status
V=I/'reed2'
d=V/'soliloquy';d.mkdir(exist_ok=True)
if not (d/'catalog.json').exists():
 save(d/'catalog.json',invoke('GET /v1/models',dict(purpose='新版白模短促格挡受击、两段心声分句录音试听'),lambda:mc.request('GET','/v1/models',timeout=40)))
cat=rd(d/'catalog.json')
model=cat['default_voice_model']
row=next(x for x in cat['models'] if x['id']==model)

lines=['奇怪……怎么老觉得有东西盯着我？','那几片叶子……怎么逆着风飞？','这是什么妖怪？','我连剑法都没学过……','不管了，拼了！']
def record():
 HotspotReviewGate().check(d,'pre_audio')
 voice=next(x for x in row['voices'] if x['name']=='飒爽少侠')
 opts={'voice_id':voice['id']}
 prompt='\n'.join(lines)
 rid=audio_request_id(model,prompt,1,opts)
 req=dict(model=model,request_id=rid,options=opts,prompt=prompt,authorization='用户要求新版白模更快出招、两处独白出声。本版五个呼吸点，少年临时试音，不提交视频。')
 if not (d/'request.json').exists():
  save(d/'script.json',dict(lines=lines,voice=voice));save(d/'request.json',req)
  q=invoke('POST /v1/jobs',req,lambda:mc.generate(**req))
 else:
  assert rd(d/'request.json')==req
  q=invoke('GET /v1/jobs',dict(job_id=rid,purpose='新版白模试音原单'),lambda:mc.request('GET',f'/v1/jobs/{rid}',timeout=45))
 save(d/'last.json',q);print(rid,q['state'],len(q.get('artifacts',[])),flush=True)
 if q['state']=='completed':
  if not (d/'take.json').exists():
   paths=invoke('GET artifacts',dict(job_id=rid,output=rel(d)),lambda:mc.download(rid,d))
   p=next(Path(x)for x in paths if Path(x).suffix.lower()in ['.mp3','.wav','.m4a','.aac'])
   assert p.resolve().is_relative_to(d.resolve())
   save(d/'take.json',dict(src=rel(p),sha=sha(p)))
  status.dest=d;print(''.join(w['text']for w in status.words()))
if __name__=='__main__':record()

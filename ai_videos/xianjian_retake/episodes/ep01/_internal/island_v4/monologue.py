from send import *
from tools.media_audio import audio_request_id
from tools.hotspot_review_gate import HotspotReviewGate
import time
d=I/'voice_blade';d.mkdir(exist_ok=True)
HotspotReviewGate().check(d,'pre_audio')
m=read(I/'models.json')['default_voice_model']
assert m=='seed_audio_1.5'
c=MediaClient()
k='ep1_s23_g1';man=read(pack6(k)/'manifest.json')
x=next(z for z in man['refs']if z['kind']=='audio'and z['key'].startswith('c1_'))
vo=root/x['src'];assert sha(vo)==x['sha256']
def go():
 if not (d/'ref.json').exists():
  r=invoke('POST /v1/assets',dict(path=rel(vo),sha256=sha(vo)),lambda:c.upload(vo))
  save(d/'ref.json',dict(id=r['id'],sha=sha(vo)))
 opts={'reference_asset_ids':[read(d/'ref.json')['id']]}
 prompt='角色内心独白。只说引号内五句，每句话之间停半秒，句与句分开。严格参考声音，年轻男子标准普通话，贴近耳边，语速自然略快。第一句警觉轻声，第二句吓一跳，第三句刚躲过一劫自嘲、带喘息，第四句着急后冷静想办法，最后一句低下声坚定。不要音乐、环境声音，单人干净人声。「风往那边吹，这叶子怎么倒着走？」「这是什么妖怪？」「这下完了……剑法还一招都没学呢！」「别慌。等它把藤甩出去……」「就是现在！」'
 rid=audio_request_id(m,prompt,1,opts)
 def query():return invoke('GET /v1/jobs',dict(job_id=rid),lambda:c.request('GET',f'/v1/jobs/{rid}'))
 if not (d/'request.json').exists():
  req=dict(model=m,request_id=rid,prompt=prompt,options=opts,authorization='用户要求林战白模加入内心独白，使用锁定男主声样制作临时独白。')
  save(d/'request.json',req);r=invoke('POST /v1/jobs',req,lambda:c.generate(**req))
 else:r=query()
 for j in range(78):
  if r['state'] in ('completed','unknown','failed','error','cancelled'):break
  time.sleep(18);r=query()
 save(d/'response.json',r)
 print('audio result',r['state'],flush=True)
 if r['state']!='completed':return
 files=invoke('GET artifacts',dict(job_id=rid,output=rel(d)),lambda:c.download(rid,d))
 f=next(Path(x) for x in files if Path(x).suffix.lower() in ('.wav','.mp3','.m4a'))
 dest=d/'transcript.json';args=['transcribe','--audio',str(f),'--out',str(dest),'--authorization','核对林中五句内心独白，按原声时间轴分段。']
 if not (d/'asr.json').exists():
  save(d/'asr.json',dict(sha=sha(f),voice=sha(vo),path=rel(f)))
  invoke('creation transcribe',dict(argv=args,source=RequestLog.file(f),target=rel(dest)),lambda:c.provider_cli('creation',args))
 w=read(dest)['actual_transcription']['words']
 print(''.join(z['text']for z in w),w[0]['start'],w[-1]['end'],flush=True)
go()

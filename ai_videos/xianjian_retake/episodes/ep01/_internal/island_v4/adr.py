from send import *
from tools.media_audio import audio_request_id
from tools.hotspot_review_gate import HotspotReviewGate
import time
d=I/'adr23';d.mkdir(exist_ok=True)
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
 prompt='与参考音色、年龄和咬字一致。年轻男声，标准普通话。闻知婶婶突发重病，惊讶而着急，声音发紧，像是脱口而出，语速稍快，约两秒半。只有单人干声，不加音乐和音效。只说引号内这一句，不念提示或参考词。「我出门的时候，她还好好的啊。」'
 rid=audio_request_id(m,prompt,1,opts)
 def query():return invoke('GET /v1/jobs',dict(job_id=rid),lambda:c.request('GET',f'/v1/jobs/{rid}'))
 if not (d/'request.json').exists():
  req=dict(model=m,request_id=rid,prompt=prompt,options=opts,authorization='第三集正式出片已确认。S23 男主在视频中只说出末尾感叹音。补录听审原句一次，用该镜锁定声样。')
  save(d/'request.json',req);r=invoke('POST /v1/jobs',req,lambda:c.generate(**req))
 else:r=query()
 for j in range(78):
  if r['state'] in ('completed','unknown','failed','error','cancelled'):break
  time.sleep(7);r=query()
 save(d/'response.json',r)
 print('audio result',r['state'],flush=True)
 if r['state']!='completed':return
 files=invoke('GET artifacts',dict(job_id=rid,output=rel(d)),lambda:c.download(rid,d))
 f=next(Path(x) for x in files if Path(x).suffix.lower() in ('.wav','.mp3','.m4a'))
 dest=d/'transcript.json';args=['transcribe','--audio',str(f),'--out',str(dest),'--authorization','核对第三集补录的一句对白和音频起止。']
 if not (d/'asr.json').exists():
  save(d/'asr.json',dict(sha=sha(f),voice=sha(vo),path=rel(f)))
  invoke('creation transcribe',dict(argv=args,source=RequestLog.file(f),target=rel(dest)),lambda:c.provider_cli('creation',args))
 w=read(dest)['actual_transcription']['words']
 print(''.join(z['text']for z in w),w[0]['start'],w[-1]['end'],flush=True)
go()

from scout import I
import sys;sys.path.insert(0,str(I.parent/'s1_summit'))
from common_s import *
def pack6(key):return ep/'scenes/s23/groups/g1/资料包'
from tools.media_audio import audio_request_id
from tools.hotspot_review_gate import HotspotReviewGate
import time
d=I/'breeze45/performance';d.mkdir(exist_ok=True,parents=True)
HotspotReviewGate().check(d,'pre_audio')
m=read(I/'island_release/models.json')['default_voice_model']
assert m=='seed_audio_1.5'
c=MediaClient()
k='ep1_s23_g1';man=read(pack6(k)/'manifest.json')
x=next(z for z in man['refs']if z['kind']=='audio'and z['key'].startswith('c1_'))
vo=root/x['src'];assert sha(vo)==x['sha256']
def go():
 if not(d/'ref.json').exists() and sha(vo)==read(I/'voice_blade/ref.json')['sha']:save(d/'ref.json',read(I/'voice_blade/ref.json'))
 if not (d/'ref.json').exists():
  r=invoke('POST /v1/assets',dict(path=rel(vo),sha256=sha(vo)),lambda:c.upload(vo))
  save(d/'ref.json',dict(id=r['id'],sha=sha(vo)))
 opts={'reference_asset_ids':[read(d/'ref.json')['id']]}
 prompt='新的仙岛林中战斗六个内心反应，成年年轻男声，普通话，按参考声音。只说下面六组引号里的话，不念标点和指令。每组之间留一秒安静，独白在心里响，人物不张口，干净近讲，无其他声音，语速舒缓。第一句察觉不对，第二句倒吸气，第三句喘息中自嘲，第四句看到风暴正向自己冲来，惊惧，最后两句想明白后压着声音，最后一句短促果断。「怪了，叶子怎么逆着风走？」「这、这是什么妖怪？」「糟了！我连一招剑法都没学过。」「这风，是它招来的！」「硬挡不住。得等藤条绷直……」「砍这里！」'
 rid=audio_request_id(m,prompt,1,opts)
 def query():return invoke('GET /v1/jobs',dict(job_id=rid),lambda:c.request('GET',f'/v1/jobs/{rid}'))
 if not (d/'request.json').exists():
  req=dict(model=m,request_id=rid,prompt=prompt,options=opts,authorization='用户要求为打斗内心独白留足时间并扩写风咒。新版38.75秒六句心声预览，含新增的风咒判断。')
  save(d/'request.json',req);r=invoke('POST /v1/jobs',req,lambda:c.generate(**req))
 else:r=query()
 for j in range(24):
  save(d/'latest.json',r)
  if r['state'] in ('completed','unknown','failed','error','cancelled'):break
  time.sleep(18);r=query()
 save(d/'response.json',r)
 print('audio result',r['state'],flush=True)
 if r['state']!='completed':return
 files=invoke('GET artifacts',dict(job_id=rid,output=rel(d)),lambda:c.download(rid,d))
 f=next(Path(x) for x in files if Path(x).suffix.lower() in ('.wav','.mp3','.m4a'))
 dest=d/'transcript.json';args=['transcribe','--audio',str(f),'--out',str(dest),'--authorization','核对林中新版六句内心独白，按原声时间轴分段。']
 if not (d/'asr.json').exists():
  save(d/'asr.json',dict(sha=sha(f),voice=sha(vo),path=rel(f)))
  invoke('creation transcribe',dict(argv=args,source=RequestLog.file(f),target=rel(dest)),lambda:c.provider_cli('creation',args))
 w=read(dest)['actual_transcription']['words']
 print(''.join(z['text']for z in w),w[0]['start'],w[-1]['end'],flush=True)
go()

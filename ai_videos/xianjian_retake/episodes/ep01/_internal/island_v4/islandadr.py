from innsound import *
from common_s import invoke,MediaClient,RequestLog
from tools.media_audio import audio_request_id
from tools.hotspot_review_gate import HotspotReviewGate
import time
adr=Y/'adr'
adr.mkdir(exist_ok=True)
mc=MediaClient()
cues=rd(F/'cues.json')
mind={j:(u-K/24,v-K/24,t[4:]) for j,(u,v,t) in enumerate(cues) if t.startswith('（心声）')}
chunks={'leaf':(46,52,'发现谜阵的规律，试探，有点不安。念到给婶婶带回去时温柔一点。'),'prayer':(53,61,'找不到路，着急，自言自语。面对观音像犹豫，想到婶婶病重，又重新打起精神。'),'steps':(63,70,'从走错路的懊恼，慢慢想通，发现石阶，最后压低嗓子带点欣喜。'),'spring':(72,85,'先是着急找药，后来意外撞见陌生人，窘迫、紧张、局促，最后吃惊。')}
assert len(mind)==37
def prep(k):
 lo,hi,how=chunks[k]
 ix=[i for i in mind if lo<=i<=hi]
 phrase=''.join('「'+mind[i][-1]+'」'for i in ix)
 prompt=f'青年男子近讲的内心独白。严格参考音频中的人声，标准普通话。单人干声，安静无音乐，无音效，无混响。只说引号内的台词，每对引号之间停顿约一秒。不要念标点和指令。用真实自然的轻声，语速每秒约四到五个字，短句干脆，不拖腔。{how}'+phrase
 ref=rd(W/'performance/ref.json')
 assert sha(A/'characters/c1_李逍遥/views/c1_李逍遥_audio.mp3')==ref['sha']
 opts={'reference_asset_ids':[ref['id']]}
 model=rd(Y/'catalog.json')['default_voice_model']
 assert any(o['id']==model and o['available']for o in rd(Y/'catalog.json')['models'])
 rid=audio_request_id(model,prompt,1,opts)
 req=dict(model=model,prompt=prompt,request_id=rid,options=opts,authorization='用户指出第三集缺失心声。补齐已定稿仙灵岛荷叶阵、泉畔心声，按李逍遥现用参考声录制，林战另查原单。')
 return req,ix
def ask(k,submit=False):
 d=adr/k;d.mkdir(exist_ok=True)
 HotspotReviewGate().check(d,'pre_audio')
 if k=='fight':
  req=rd(W/'performance/request.json');ix=list(range(39,45))
 else:req,ix=prep(k)
 rid=req['request_id']
 if (d/'request.json').exists():assert rd(d/'request.json')==req
 if submit and k!='fight' and not (d/'request.json').exists():
  save(d/'request.json',req);save(d/'idx.json',ix)
  q=invoke('POST /v1/jobs',req,lambda:mc.generate(**req))
 else:
  if not (d/'request.json').exists() and k!='fight':return
  q=invoke('GET /v1/jobs',dict(job_id=rid,purpose='仙灵岛独白收音'),lambda:mc.request('GET',f'/v1/jobs/{rid}',timeout=60))
 save(d/'last.json',q)
 print(k,rid,q['state'],len(q.get('artifacts',[])),flush=True)
 if q['state']!='completed':return
 if not (d/'src.json').exists():
  files=invoke('GET artifacts',dict(job_id=rid,output=rel(d)),lambda:mc.download(rid,d))
  v=next(Path(x)for x in files if Path(x).suffix.lower() in ('.wav','.mp3','.m4a'))
  assert v.resolve().is_relative_to(d.resolve())
  save(d/'src.json',dict(src=rel(v),sha=sha(v),indices=ix))
 v=R/rd(d/'src.json')['src'];assert sha(v)==rd(d/'src.json')['sha']
 dest=d/'words.json'
 if not dest.exists() and not (d/'asr.json').exists():
  args=['transcribe','--audio',str(v),'--out',str(dest),'--authorization','核对第三集内心独白，并按字幕排入正片。']
  save(d/'asr.json',dict(argv=args,sha=sha(v)))
  invoke('creation transcribe',dict(argv=args,source=RequestLog.file(v),target=rel(dest)),lambda:mc.provider_cli('creation',args))
 if dest.exists():
  print(k,''.join(x['text']for x in rd(dest)['actual_transcription']['words']),flush=True)
if __name__=='__main__':
 for k in (list(chunks)+['fight']):
  try:ask(k,'send'in sys.argv)
  except Exception as err: print(k,type(err).__name__,str(err)[:330],flush=True)


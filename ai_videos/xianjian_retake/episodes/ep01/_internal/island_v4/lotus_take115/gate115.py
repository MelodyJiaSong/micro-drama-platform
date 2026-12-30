from base115 import *
from tools.production_checklist import ProductionChecklist
from tools.service_request import RequestLog
from tools import shot_take,shot_pack
from tools.gen_turntable_videos import video_url
from concurrent.futures import ThreadPoolExecutor
C=ProductionChecklist();log=RequestLog(E)
plan=W/'plan.json';P=read(plan)
keys=[g['id'] for g in P['groups']]
def verify():
 h=read(I/'listen.json');sheet=Path(h['source']);au=Path(read(sheet)['audio'])
 assert h['approved'] and sha(sheet)==h['sheet'] and sha(au)==h['audio']
 scope=W/'scope.json'
 decision=dict(authorization='好的，开始拍摄吧',hash=sha(plan),episodeListen=sha(I/'listen.json'),audioDecision='这七句免试听，直接用定稿声线让 Seedance 同期说',item='call_973e2fb873b74209a885228b15ad6cc2',groups=keys,newSpeech=P['newSpeech'],lines=read(H/'release.json')['voice'],range='从林战后收刀开始，桃林石径闻声停步结束。35组、95镜，720p横屏。',maxSubmissionsPerGroup=1)
 if not scope.is_file():save(scope,decision)
 assert decision==read(scope)
 if (W/'ready.json').exists():
  assert sha(F)==sha(W/'ready.json')
  C.gate(E);return keys
 assert sha(F)==sha(W/'production_checklist.json') or C.load(D)['inputs'].get(rel(plan))==sha(plan)
 assert len(keys)==35 and len(P['newSpeech'])==4 and len(decision['lines'])==7
 audio=out/'audio_preview.json';v=out/'preview.json'
 assert sha(v)==P['reviewHash'] and sha(audio)==P['audioPreviewHash']
 game=E/'previews/ep03_lotus_game110/_internal/evidence.json'
 files=[plan,scope,game,Q/'geometry.json',H/'lotus.blend',I/'listen.json',sheet,au,v,audio,Path(read(audio)['audio']),Path(read(v)['video']),D/'README.md',W/'models.json',H/'web.json',H/'played.json',H/'cue.json',H/'sound.json',H/'release.json',H/'draft.json',H/'spatial.json',I/'breeze45/performance/ref.json']
 evs=[]
 for name,origin in [('second','draft'),('staging','spatial')]:
  x=H/(name+'.json');a=read(x);ev=R/a['evidence']
  assert a['conclusion'].startswith('通过')and sha(ev)==a['source'] and read(ev)['plan']==sha(H/(origin+'.json'))
  evs.extend([x,ev]);files.extend([x,ev,*map(Path,read(ev)['refs'])])
 for g in P['groups']:
  m=W/g['id']/'manifest.json';assert read(m)==g and sha(g['promptPath'])==g['promptSha256']
  files.extend([m,Path(g['promptPath'])])
  for s in g['inputs']:
   assert sha(s['path'])==sha(s['source'])==s['sha256']
   files.append(Path(s['path']))
 assert all(f.is_file()for f in files)
 C.bind(D,list(dict.fromkeys(map(rel,files))))
 def mark(k,note,z,by='Codex'):
  C.complete(D,k,list(map(rel,z)),by,note)
 mark('vision','保留为婶婶求药的急迫、试叶的意外与绕路后的决心，止于桃林水声。',[plan,D/'README.md'])
 mark('story','六尊石武士，第二三尊跳接，四五尊隔水换叶，第五尊后一句说明进度。观音保留，回踩升桥。',[plan,*evs])
 mark('dialogue','七句新增对白分四组现场说，仙灵洞天一句沿用定稿声线，三句回忆后期入轨。',[plan,scope,*evs])
 mark('audience',read(H/'second.json')['conclusion']+read(H/'staging.json')['conclusion'],evs,'独立 Codex '+read(H/'second.json')['thread']+'、空间复审 '+read(H/'staging.json')['thread'])
 mark('truth','核对实机路线、青叶与铜褐叶、观音刻字、六台和回踩。裂柄和空莲蓬用于串联段落。',[game,Q/'geometry.json',plan])
 mark('filming','95镜逐镜对应白模机位与落脚面，入口、辨认、断柄、回踩与止步连续。',[H/'lotus.blend',H/'spatial.json',H/'cue.json',*evs])
 mark('assets','35组292份与网页展示及原件指纹匹配。真人故事板、俯视图和混音不上传。',[plan,H/'web.json',I/'breeze45/performance/ref.json'])
 mark('audio','第三集原整集听审原话「'+h['reply']+'」。精简版有四句已入轨。新增七句没有听审，按本次用户原话「'+decision['audioDecision']+'」执行。',[I/'listen.json',sheet,au,audio,scope,H/'sound.json'],'用户确认原整集及明确豁免七句')
 mark('release','用户原话「'+decision['authorization']+'」'+decision['range'],[plan,scope,*evs],'用户确认')
 C.gate(E);shutil.copyfile(F,W/'ready.json')
 print('gate OK',now(),flush=True);return keys
if __name__=='__main__':verify()


def send(k):
 assert k in keys and k in read(W/'scope.json')['groups']
 d=W/k;lock=d/'sent.json'
 if lock.exists():return
 g=read(d/'manifest.json');assert g==P['groups'][keys.index(k)] and sha(F)==sha(W/'ready.json')
 args=[z for a in g['inputs']for z in [shot_pack.FLAG[a['kind']],str((R/a['path']).resolve())]]
 cmd=['dreamina','multimodal2video',*args,'--prompt='+joined(g),'--duration='+str(g['seconds']),'--ratio=16:9','--video_resolution=720p','--model_version='+P['model'],'--poll=0']
 stamp=str(uuid.uuid5(uuid.NAMESPACE_URL,rel(d)+sha(d/'manifest.json')))
 with lock.open('x',encoding='utf8')as file:json.dump(dict(local_id=stamp,time=now(),hash=sha(d/'manifest.json'),status='submitting'),file)
 print(now(),k,'dispatch',flush=True)
 try:
  r=log.cli(cmd,capture_output=True,text=True,encoding='utf8',errors='replace',timeout=850)
  (d/'receipt.txt').write_text(r.stdout or '',encoding='utf8');(d/'err.txt').write_text(r.stderr or '',encoding='utf8')
  res=json.loads(r.stdout);save(d/'receipt.json',res)
  print(now(),k,res.get('gen_status'),res.get('submit_id'),res.get('credit_count'),res.get('estimated_remaining_seconds'),str(res.get('fail_reason',''))[:190],flush=True)
  if not res.get('submit_id') or res.get('gen_status') in ('fail','failed'):raise RuntimeError('no usable receipt '+k)
 except Exception as exc:
  (d/'dispatch_error.txt').write_text(str(exc),encoding='utf8');raise
def collect(k):
 d=W/k
 if not (d/'receipt.json').exists()or (d/'video.json').exists():return
 rec=read(d/'receipt.json');sid=rec.get('submit_id')
 if not sid or rec.get('gen_status')in ['fail','failed']:return
 if (d/'status.json').exists()and read(d/'status.json').get('status')in ['fail','failed','cancelled']:return
 try:
  x=shot_take.query(E,sid,None);st=x.get('gen_status')
  save(d/'status.json',dict(at=now(),status=st,sid=sid,reason=str(x.get('fail_reason',x.get('raw','')))[:440],est=x.get('estimated_remaining_seconds')))
  if st=='success'and video_url(x):
   v=d/'original.mp4';tmp=d/'download.mp4';dur=read(d/'manifest.json')['seconds']
   if not v.exists()or shot_take.media_problem(v,dur):
    log.download('dreamina',video_url(x),tmp,timeout=300,attempt=1)
    assert not shot_take.media_problem(tmp,dur),shot_take.media_problem(tmp,dur)
    tmp.replace(v)
   save(d/'video.json',dict(at=now(),sid=sid,sha=sha(v),file=rel(v),credits=rec.get('credit_count'),probe=probe(v)))
   print(now(),k,'received',v.stat().st_size,flush=True)
  elif st not in ['querying','generating','pending']:print(k,st,read(d/'status.json')['reason'][:120],flush=True)
 except Exception as exc: print(k,str(exc)[:180],flush=True)

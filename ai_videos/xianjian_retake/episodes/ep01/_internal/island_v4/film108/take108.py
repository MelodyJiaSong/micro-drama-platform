from common108 import *
from tools.production_checklist import ProductionChecklist
from tools.service_request import RequestLog
from tools import shot_take,shot_pack
from tools.gen_turntable_videos import video_url
from concurrent.futures import ThreadPoolExecutor
C=ProductionChecklist();log=RequestLog(E)
P=read(W/'plan.json');F=D/'production_checklist.json'
def verify():
 m=read(W/'scope.json');v=read(W/'cold.json');ev=R/v['evidence'];q=read(ev)
 assert m['hash']==q['plan']==sha(W/'plan.json') and sha(ev)==v['source'] and v['thread'] and v['conclusion'].strip('*').startswith('通过'),v['conclusion'][:160]
 assert all(sha(n)==h for n,h in q['refs'].items())
 assert m['groups']==keys==[g['id']for g in P['groups']] and P['items'][-1]['chapter']=='s33' and len(P['items'])==51 and P['model']=='seedance2.5'
 assert m['episodeListen']==sha(I/'listen.json')
 h=read(I/'listen.json');sheet=Path(h['source']);au=Path(read(sheet)['audio'])
 assert h['approved'] and sha(sheet)==h['sheet'] and sha(au)==h['audio'] and sha(src)==P['reviewHash']
 files=[src,I/'listen.json',sheet,au,ev,D/'README.md',W/'models.json',W/'cold.json',W/'plan.json',W/'scope.json',W/'round1/cold.json',*map(Path,q['refs'])]
 for g in P['groups']:
  k=g['id'];manifest=W/k/'manifest.json'
  assert 4<=g['seconds']<=30 and g==read(manifest) and joined(g)==rd(g['promptPath']) and sha(g['promptPath'])==g['promptSha256'] and joined(g) in q['question']
  files.extend([manifest,Path(g['promptPath'])])
  for a in g['inputs']:
   assert a['tag'] in joined(g) and a['sha256']==sha(a['source'])==sha(a['path'])
   files.extend([Path(a['path']),Path(a['source'])])
  if k in ['G09','G10']:
   assert g['inputs'][-1]['sha256']==P['groups'][1]['inputs'][-1]['sha256'] and '同期' in joined(g)
 if (W/'ready.json').is_file():
  assert sha(F)==sha(W/'ready.json');C.gate(E);return
 old=C.load(D)
 assert any('oval6/single_wide/'in k or 'island_v4/film108/'in k for k in old['inputs'])
 for e in ['json','md']:
  f=D/('production_checklist.'+e)
  if not(W/('before.'+e)).exists():shutil.copyfile(f,W/('before.'+e))
 assert C.load(D)==old
 C.bind(D,list(dict.fromkeys(map(rel,files))))
 def mark(k,msg,z,by='Codex'):
  C.complete(D,k,list(map(rel,z)),by,msg)
 plan=W/'plan.json';evs=[W/'cold.json',ev];scope=W/'scope.json'
 mark('vision','为救病中的婶婶必须过林。第一次碰到妖怪，先怕再咬牙反击，保持人的反应。',[D/'README.md',plan])
 mark('story','船家送到岸边，林下视线和逆风树叶引出两小一大。斩倒大妖即停。',[plan,*evs])
 mark('dialogue','船家和少年的对白分别定声。青年看清大妖惊呼，躲过风柱才喊拼了，两句现场开口。',[W/'G09/prompt.txt',W/'G10/prompt.txt',scope,*evs])
 mark('audience',v['conclusion'][:460],evs,'独立 Codex '+v['thread'])
 mark('truth','两小妖同色，用树根侧和路中区分。全程微弯单刃长刀，右手握刀、左腰鞘，施法者仅大妖。',[W/'assets.jpg',W/'small.jpg',plan])
 mark('filming','审过白模的第六至十一组仅约束空间和时机，细部运动交模型。前五组采用分镜文本与独立图。',[W/'guides.jpg',plan,*evs])
 mark('assets','十一组独立上传文件核对 SHA，走位视频无音频，审看帧不进参考，船家和青年声线单列。',[plan,W/'assets.jpg',W/'guides.jpg'])
 mark('audio','用户确认第三集有声版。本轮看过预演后指示两句必须现场说出，不混入预演配音。',[I/'listen.json',sheet,au,scope],'用户听审记录及本轮原话')
 mark('release','用户本轮仅授权从船到战斗结束。各组一次，16:9、720p，不拍赶路和莲池。',[scope,plan,*evs])
 C.gate(E);shutil.copyfile(F,W/'ready.json')
 print('gate OK',now(),flush=True)
def send(k):
 assert k in keys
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
if __name__=='__main__':
 if 'send' in sys.argv:
  verify()
  for k in ['G09','G10','G01','G02','G06','G07','G08','G11','G03','G04','G05']:
   send(k)
 if 'poll' in sys.argv:
  for t in range(150):
   with ThreadPoolExecutor(3)as pool:list(pool.map(collect,keys))
   n=len(list(W.glob('G*/video.json')))
   if t%5==0:print(now(),n,'of',len(list(W.glob('G*/receipt.json'))),flush=True)
   if n>=len(keys):break
   time.sleep(36)


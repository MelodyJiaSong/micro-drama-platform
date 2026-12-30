from common110 import *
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
 assert m['groups']==keys==[g['id']for g in P['groups']] and len(P['items'])==4 and P['model']=='seedance2.5'
 a=V; assert read(a/'played.json')['film']==read(a/'final.json')['sha']==P['cut']==sha(read(src)['video'])
 assert '720p' in next(row for row in read(W/'models.json')['models'] if row['id']=='jimeng_video' and row['available'])['parameters']['resolution']['by_model'][P['model']]
 assert m['episodeListen']==sha(I/'listen.json')
 h=read(I/'listen.json');sheet=Path(h['source']);au=Path(read(sheet)['audio'])
 assert h['approved'] and sha(sheet)==h['sheet'] and sha(au)==h['audio'] and sha(src)==P['reviewHash']
 files=[src,I/'listen.json',sheet,au,ev,D/'README.md',W/'models.json',W/'cold.json',W/'plan.json',W/'scope.json',a/'final.json',a/'cut.json',a/'played.json',a/'web.json',Path(read(V/'G10/manifest.json')['promptPath']),*map(Path,q['refs'])]
 for g in P['groups']:
  k=g['id'];manifest=W/k/'manifest.json'
  assert 4<=g['seconds']<=30 and g==read(manifest) and joined(g)==rd(g['promptPath']) and sha(g['promptPath'])==g['promptSha256'] and joined(g) in q['question']
  files.extend([manifest,Path(g['promptPath'])])
  for a in g['inputs']:
   assert a['tag'] in joined(g) and a['sha256']==sha(a['source'])==sha(a['path'])
   files.extend([Path(a['path']),Path(a['source'])])
  if k=='G12':
   assert len(g['inputs'])==7 and all(x['kind']=='image' for x in g['inputs'])
   assert [x['sha256'] for x in g['inputs']]==[x['sha256'] for x in read(V/'G11/manifest.json')['inputs'][1:]]
   assert '无台词' in joined(g) and g['seconds']==5 and '横斩' in joined(g)
   assert sha(V/'G11/original.mp4')==read(V/'G11/video.json')['sha']
   files.extend([V/'G11/manifest.json',V/'G11/video.json',V/'G11/original.mp4',V/'G11.jpg',W/'refs.jpg'])
 if (W/'ready.json').is_file():
  assert sha(F)==sha(W/'ready.json');C.gate(E);return
 old=C.load(D)
 assert sha(F)==sha(V/'ready.json') or old['inputs'].get(rel(W/'plan.json'))==sha(W/'plan.json'),"another session changed checklist"
 for e in ['json','md']:
  f=D/('production_checklist.'+e)
  if not(W/('before.'+e)).exists():shutil.copyfile(f,W/('before.'+e))
 assert C.load(D)==old
 C.bind(D,list(dict.fromkeys(map(rel,files))))
 def mark(k,msg,z,by='Codex'):
  C.complete(D,k,list(map(rel,z)),by,msg)
 a=V;plan=W/'plan.json';evs=[W/'cold.json',ev];scope=W/'scope.json'
 mark('vision','救亲途中第一次遇妖。靠本能硬撑过风压，再鼓足勇气还击。',[D/'README.md',plan])
 mark('story','保留正面格挡与跳劈，删旧版一刀倒地，叶妖反抽，第二击后溃散，留近两秒。',[plan,*evs])
 mark('dialogue','沿用前组不是吧，风止开口喊拼了，起跳镜无重复喊声。',[Path(read(V/'G10/manifest.json')['promptPath']),scope,plan,*evs])
 mark('audience',v['conclusion'][:500],evs,'独立 Codex '+v['thread'])
 mark('truth','两只小妖保持倒地，右手持微弯单刃长刀，眼朝画右，刀先触再退。',[a/'final.json',a/'cut.json',plan])
 mark('filming','上一镜落地后的受力时刻衔接同侧角度。只补拍藤蔓还击、横斩和大妖瓦解一组，实拍动作细节交给模型。',[a/'played.json',a/'final.json',plan,*evs])
 mark('assets','只用上一组已检定的七份静态资产。无新增台词，无视频或音频上传。',[a/'web.json',plan])
 mark('audio','已确认本集听审。沿用原定对白、音色与游戏乐，上一版正片已交用户审看，仅修改对应的第二击动作与退场声，未改对白。',[I/'listen.json',sheet,au,scope,a/'cut.json'],'整集听审记录和用户本轮出片指令')
 mark('release','林战仍按用户的 Seedance 正片指令，只补拍 G12 一条 5 秒 720p 尾镜，战后不出片。',[plan,scope,*evs])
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
  for k in keys:send(k)
 if 'once' in sys.argv:
  for k in keys:collect(k)
 if 'poll' in sys.argv:
  for t in range(150):
   with ThreadPoolExecutor(3)as pool:list(pool.map(collect,keys))
   n=len(list(W.glob('G*/video.json')))
   if t%5==0:print(now(),n,'of',len(list(W.glob('G*/receipt.json'))),flush=True)
   if n>=len(keys):break
   if all((W/k/'video.json').exists() or ((W/k/'status.json').exists() and read(W/k/'status.json')['status'] in ['fail','failed','cancelled'])for k in keys):break
   time.sleep(35)


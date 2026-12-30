from common113 import *
from tools.production_checklist import ProductionChecklist
from tools.service_request import RequestLog
from tools import shot_take,shot_pack
from tools.preview_handoff import check
from tools.gen_turntable_videos import video_url
from concurrent.futures import ThreadPoolExecutor
C=ProductionChecklist();log=RequestLog(E)
P=read(W/'plan.json');F=D/'production_checklist.json'
dialogue=['S34-G01','S34-G03','S34-G06']
def verify(dry=False,stage=False):
 v=read(W/'cold.json');ev=R/v['evidence'];q=read(ev)
 assert q['plan']==sha(W/'reviewed.json') and sha(ev)==v['source'] and v['thread'] and v['conclusion'].strip('*').startswith('通过'),v['conclusion'][:185]
 signed=read(W/'reviewed.json')
 assert all(i in v['conclusion'] for i in ('109镜','取过符纸的支路','135镜','从远处'))
 for n,old,new in [(109,'放着符纸的支路','取过符纸的支路'),(135,'从远处','')]:
  for z in ['note','detail']:signed['items'][n-1][z]=signed['items'][n-1][z].replace(old,new)
  g=next(g for g in signed['groups'] if any(t['item']==n for t in g['shots']))
  assert joined(g) in q['question']
  row=next(t for t in g['shots'] if t['item']==n)
  row['text']=row['text'].replace(old,new)
  g['promptSha256']=hashlib.sha256(joined(g).encode()).hexdigest()
 assert signed==P
 assert all(sha(n)==h for n,h in q['refs'].items())
 assert keys==[g['id']for g in P['groups']] and len(P['items'])==145 and len(keys)==25 and P['model']=='seedance2.5'
 assert '720p' in next(row for row in read(W/'models.json')['models'] if row['id']=='jimeng_video' and row['available'])['parameters']['resolution']['by_model'][P['model']]
 h=read(I/'listen.json');sheet=Path(h['source']);au=Path(read(sheet)['audio'])
 assert h['approved'] and sha(sheet)==h['sheet'] and sha(au)==h['audio']
 orig=read(src);a=prev/'audio_preview.json'
 assert P['cut']==sha(orig['video']) and sha(W/'review112'/prev.name/'preview.json')==P['reviewHash'] and sha(W/'review112'/prev.name/'audio_preview.json')==P['audioPreviewHash'] and sha(read(a)['audio'])==read(Q/'postweb.json')['sha']
 game=E/'previews/ep03_lotus_game110/_internal/evidence.json'
 lines=Q/'leafvoice/lines.json';refs=[Q/'geometry.json',game,Q/'postweb.json',Q/'story-links.json',Q/'viewer.json',Q/'watched.json',Q/'sound.json',lines,Q/'leafvoice/request.json']
 projection=read(W/'projection.json')
 assert projection['plan']==sha(W/'plan.json') and all(sha(p)==h for p,h in projection['updated'].items())
 for g,t in zip(orig['seedance']['groups'],P['groups'],strict=True):
  assert joined(g)==joined(t) and [r['sha256']for r in g['inputs']]==[r['sha256']for r in t['inputs']]
 files=[src,a,W/"postweb.json",W/'projection.json',W/'review112'/prev.name/'preview.json',W/'review112'/prev.name/'audio_preview.json',Path(read(a)['audio']),I/'listen.json',sheet,au,ev,D/'README.md',W/'models.json',W/'cold.json',W/'plan.json',W/'changes.json',W/'reviewed.json',*refs,*map(Path,q['refs'])]
 assert all(f.is_file() for f in files)
 orig['seedance']['groups']=P['groups'];orig['items']=P['items']
 print(check(orig),flush=True)
 summary=''.join(joined(g) for g in P['groups'] if g['id']in dialogue)
 assert all(summary.count(line)==1 for line in read(lines).values())
 for g in P['groups']:
  k=g['id'];manifest=W/k/'manifest.json'
  assert 4<=g['seconds']<=30 and g==read(manifest) and joined(g)==rd(g['promptPath']) and sha(g['promptPath'])==g['promptSha256'] and joined(read(W/'reviewed.json')['groups'][keys.index(k)]) in q['question']
  assert not any(z in joined(g) for z in ['船','舟','沐浴','雷咒','赵灵儿','水月宫'])
  files.extend([manifest,Path(g['promptPath'])])
  for ref in g['inputs']:
   assert ref['tag'] in joined(g) and ref['sha256']==sha(ref['source'])==sha(ref['path'])
   files.extend([Path(ref['path']),Path(ref['source'])])
  assert any(t['kind']=='audio'for t in g['inputs'])==(k in dialogue+['S38-G01'])
 save(W/'preflight.json',dict(at=now(),plan=sha(W/'plan.json'),files=len(set(map(rel,files))),preview=sha(src),episode=sha(I/'listen.json'),review=v['thread']))
 if dry:return
 assert not read(W/'postweb.json')['errors'] and len(read(W/'postweb.json')['inputs'])==156 and read(W/'postweb.json')['sha']==read(a)['sha256']
 if stage:
  assert not (W/'ready.json').is_file() and not list(W.glob('*/sent.json'))
 else:
  scope=W/'scope.json';m=read(scope)
  assert m['hash']==sha(W/'plan.json') and m['episodeListen']==sha(I/'listen.json') and m['authorization']=='好的开始出片吧' and m['answer'] and m['audioDecision']
  subset=[k for k in keys if k not in dialogue]if m['holdDialogue']else keys
  assert subset==m['groups']
  files.append(scope)
 if (W/'ready.json').is_file():
  assert sha(F)==sha(W/'ready.json');C.gate(E);return subset
 old=C.load(D)
 assert sha(F)==sha(W/'production_checklist.json') or old['inputs'].get(rel(W/'plan.json'))==sha(W/'plan.json'),"another session changed checklist"
 C.bind(D,list(dict.fromkeys(map(rel,files))))
 def mark(k,msg,z,by='Codex'):
  C.complete(D,k,list(map(rel,z)),by,msg)
 plan=W/'plan.json';evs=[W/'cold.json',ev]
 mark('vision','带着救婶的急迫感，第一次试出厚荷叶能承重、会自己移动，在绕路中找到破阵线索。',[D/'README.md',plan])
 mark('story','从林战收刀到听见水声，六石武士、完整观音、四五台隔水、六尊后重返起点踩亮地砖，桃林独自止步。',[plan,*evs])
 mark('dialogue','六句试叶反应分配在三个同期组，另有三句回忆和一句念刻字。按本次确认范围执行。',[lines,W/"changes.json",plan,*evs])
 mark('audience',v['conclusion'][:500],evs,'独立 Codex '+v['thread'])
 mark('truth','用已有实机取证及走位图核对支路、六阵眼、观音台座与起点。莲蓬回环和断柄为叙事连接。',[game,Q/'geometry.json',plan])
 mark('filming','明确窄堤与大台，刻字入镜，补空莲蓬与灰砖回想，保留近身反应、全景定位和过水机位。',[Q/'watched.json',W/'changes.json',plan,*evs])
 mark('assets','25 组逐一核对图片与声线。故事板和路线图仅供审看，待传文件与预览原件按字节比对。',[W/'postweb.json',Q/'story-links.json',plan])
 if stage:
  data=C.load(D);pending=[k for k,x in data['items'].items()if x['status']!='complete']
  assert set(pending)=={'audio','release'}
  shutil.copyfile(F,W/'prepared.json');print('remaining',pending);return
 mark('audio',m['audioDecision'],[I/'listen.json',sheet,au,a,scope,Q/'sound.json',lines],'用户原整集听审及本轮补充说明')
 mark('release','按用户出片指令仅拍荷叶水阵至桃林听水声，限清单内 '+str(len(subset))+' 组，720p 横屏。',[plan,scope,*evs])
 C.gate(E);shutil.copyfile(F,W/'ready.json')
 print('gate OK',now(),flush=True);return subset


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

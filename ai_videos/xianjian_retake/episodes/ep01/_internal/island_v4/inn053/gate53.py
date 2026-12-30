from base53 import *
def verify():
 if (W/'ready.json').exists():
  assert sha(F)==sha(W/'ready.json')
  C.gate(E);return keys
 prep()
 assert sha(F)==sha(W/'production_checklist.json')
 evidence=ad/'final.md'
 assert sha(plan)in evidence.read_text("utf-8-sig").lower()and sha(A) in evidence.read_text('utf-8-sig').lower()and '通过'in evidence.read_text('utf-8-sig')
 conf=read(H);scope=W/'scope.json';source=E/'previews/ep01_threshold_cut/preview.json'
 assert read(source)['video']==P['source']['path']
 proof=W/'review.json';rv=read(proof)
 assert rv['sha']==sha(evidence)and rv['pass']and rv['manifest']==sha(A)
 film=[V/'_internal'/p for p in ('inn.blend','calibration.json','positions-28.png','key-cuts.png')]
 audio=[H,Path(conf['review']['path']),source,Path(P['source']['path']),A,Path(P['audio'])]
 files=[plan,scope,evidence,ad/'output.md',proof,W/'models.json',D/'README.md',E/'story.json',*film,*audio]
 for g in groups:
  files.extend([W/g['id']/'manifest.json',Path(g['promptPath']),*[Path(x['path'])for x in g['inputs']]])
 assert all(p.is_file() for p in files)
 C.bind(D,list(dict.fromkeys(map(rel,files))))
 def mark(k,note,z,by='Codex'):
  C.complete(D,k,list(map(rel,z)),by,note)
 mark('vision','保留逍遥从推拒、心软到一心想学剑的转变，修复观众在客栈中辨认支柱与门扇的困难。',[plan,D/'README.md'])
 mark('story','讨酒与交酒之间保留整段客房戏。索赔转到学剑，约定在十里坡。',[E/'story.json',A,evidence])
 mark('dialogue','22 条对白与 inn052 原声段落逐句对应。B17 依现正片含语气词「哎呀」。跨切点只在起句镜头生成。',[A,source,plan])
 mark('audience',rv['conclusion'],[evidence,proof,A,film[2]],'独立 Codex '+rv['reviewer'])
 mark('truth','同一三维场景核对 P1 与门扇相对位置、由内向外及反打关系。尺寸是近似值。',film)
 mark('filming','28 镜校准。前 24 镜坐地靠右圆柱，25 起身，26 跨槛，27 离画，28 反拍。换手、饮尽、归还、落壶与起身需对回片复验。',[A,plan,*film,evidence])
 mark('assets','每镜只用一张位置图，209 份图声原件逐份核验。三人声样匹配原确认，原素材获准内部拍摄。',[A,H,plan,W/'models.json'])
 mark('audio','原整集有声版听审回执「'+conf['reply']+'」。本次沿用已拍 EP1 的原声片段、三个声样与台词，审看后用户明确重拍。未新增剧情或对白。',[*audio,scope],'用户原整集听审及本轮授权')
 mark('release','「好的，重新出片吧」。仅 EP1 inn052 28 镜共 131 秒，Seedance 2.5，720p 横屏，每镜首条。',[plan,scope,A,evidence],'用户')
 C.gate(E);shutil.copy2(F,W/'ready.json')
 print('gate OK',now(),flush=True);return keys

def send(k):
 assert k in keys and k in read(W/'scope.json')['groups']
 d=W/k;lock=d/'sent.json'
 if lock.exists():return
 g=read(d/'manifest.json');assert g==groups[keys.index(k)] and sha(F)==sha(W/'ready.json')
 args=[z for a in g['inputs']for z in [shot_pack.FLAG[a['kind']],str((R/a['path']).resolve())]]
 cmd=['dreamina','multimodal2video',*args,'--prompt='+joined(g),'--duration='+str(g['seconds']),'--ratio=16:9','--video_resolution=720p','--model_version='+read(plan)['model'],'--poll=0']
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

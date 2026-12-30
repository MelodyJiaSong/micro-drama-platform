from timeline import *
import shutil
sys.path.insert(0,str(Path.cwd()))
from tools.visual_usage import VisualUsage
from tools import scene_review as sr
base='http://127.0.0.1:8766'
def movieurl(q,h):return '/episode-preview?path='+q.as_posix()+'&v='+h[:12]
jump='&scene=s34&shot=st26'
film={};board={};urls={};assorted={}
reg=e/'_internal/reference_use.json';before=read(reg)
audit=read(out/'findings.json')
assert audit['sourceSha256']==s['sha256']
assert [r['ordinal']for r in audit['shots'] if r['priority']=='明显']==flags
assert [r['ordinal']for r in audit['shots'] if r['priority']=='较轻']==light
for m,(b,n,name,label) in opts.items():
 root=w/m
 q=p/name
 r=read(root/'cut.json');pr=read(root/'verified.json')
 assert pr['sha256']==r['cut']==sha(root/'cut.mp4')
 assert pr['allDecodedFramesMatched']==r['totalFrames']
 path=q/f"video_{r['cut'][:12]}.mp4"
 if q.exists() and (q/'preview.json').exists():assert read(q/'preview.json')['sha256']==r['cut']
 q.mkdir(exist_ok=True)
 if not path.exists():shutil.copyfile(root/'cut.mp4',path)
 assert sha(path)==r['cut']
 au=root/'listen.m4a'
 if not au.exists():run('-i',path,'-map','0:a:0','-c:a','copy','-movie_timescale',48000,'-movflags','+faststart',au)
 ah=sha(au);listen=q/f'audio_{ah[:12]}.m4a'
 if not listen.exists():shutil.copyfile(au,listen)
 assert sha(listen)==ah
 def ahash(f):return run('-i',f,'-map','0:a','-c:a','copy','-f','hash','-hash','SHA256','-')
 assert ahash(path)==ahash(listen)
 assert int(probe(listen,'-show_entries','stream=duration_ts')['streams'][0]['duration_ts'])==pr['sampleCount']
 url=movieurl(q,r['cut']);audio='/episode-preview?path='+q.as_posix()+'&audio=1&v='+ah[:12]
 urls[m]=dict(full=base+url,join=base+url+jump,audio=base+audio,original=base+movieurl(old,s['sha256'])+jump,episodes=base+sr.Episode('xianjian_retake','ep01').url)
 z=copy.deepcopy(s)
 ids=kept(m);mapping={j:k for k,j in enumerate(ids,1)}
 z.update(title=f'第 3 集 · 荷叶水阵 · 试剪 134{m}',tagline=f'{label} · {len(ids)} 镜 · 720p · 未锁片',duration=r['totalTime'],video=path.as_posix(),sha256=r['cut'],editVersion=r['cut'][:12],referenceUse='preview-only')
 z['items']=[]
 for j in ids:
  obj=copy.deepcopy(items[j-1])
  st,en=slots[j-1];offset=0 if st<a else b-a
  obj.update(t=(st-offset)/24,end=(en-offset)/24,referenceUse='preview-only')
  z['items'].append(obj)
 for c in z['chapters']:
  c['t']=next(t['t']for t in z['items'] if t['chapter']==c['id'])
  if c['id']=='s34':c['title']='S34 · 荷叶水阵'
  if c['id']=='s35'and m=='B':c['title']='S35 · 第二尊与第三尊'
 gs=[]
 for g in z['seedance']['groups']:
  ns=[t['item']for t in g['shots']]
  if not any(j in mapping for j in ns):continue
  assert all(j in mapping for j in ns)
  for t0 in g['shots']:
   j=t0['item'];t0['item']=mapping[j]
   if j==33:
    bridge='切去中途路程，他已沿原路换乘褐叶'
    assert bridge in t0['text']
    t0['staging']['changes']['青年']=bridge
  gs.append(g)
 z['seedance'].update(groups=gs,cutSha256=r['cut'])
 assert len(gs)==(43 if m=='A'else 41)
 assert [t0['item']for gr in gs for t0 in gr['shots']]==list(range(1,len(ids)+1))
 assert all(kw not in json.dumps([z['items'],z['chapters'],gs],ensure_ascii=False) for kw in ['雪莲子','莲蓬','婶婶，等我回来'])
 assert z['items'][25]['end']==z['items'][26]['t']==57.5 and z['items'][-1]['end']==r['totalTime']
 assert all(i1['end']==i2['t']for i1,i2 in zip(z['items'],z['items'][1:]))
 price=budget(m)
 decision=('第一尊倒进水里，接逍遥在岔口找路、换叶。删去 4 镜，缩短 10.08 秒。' if m=='A' else '第一尊倒进水里，接逍遥站在褐叶上望见第二尊。再略去 S35 ST2、ST8 两镜换叶，共缩短 15.63 秒。')
 z['notes']=[dict(title='剪辑说明',items=[decision,'S34 ST30、ST33、ST34、ST35 连同两句对白一并移除。六尊石像的交代、第二尊的远景、观音像前收手和最后一锤均保留。','历史资料按当时原件展示。机位示意图仅供回看，禁止用于新出片。本页是剪辑试片，并非可提交的生成清单。',f"同类材质问题尚有 {price['flaggedShots']} 镜，按 {price['requests']} 条、{price['generatedSeconds']} 秒估算约 {price['estimatedCredits']:,} 积分。本次只剪现有素材，未发起重拍。",'开箱取五张灵符仍缺。末锤的部分碎片、白光与倒像沿用上一版的合成。'])]
 usage=VisualUsage(Path.cwd(),(q/'preview.json').resolve(),z)
 declared={k:v for k,v in usage.files.items()if v['referenceUse']=='preview-only'}
 for k,v in s['seedance']['visualUsage'].items():
  if v['referenceUse']=='generation-reference'and k in usage.files:
   assert sha(k)==v['sha256'] and v['purpose']in before['allowed'][v['sha256']]
   declared[k]=v
 for k,v in usage.files.items():
  if v['referenceUse']is None and v['sha256']in before['review']:
   declared[k]={**v,'referenceUse':'preview-only','purpose':'blocking'}
 z['seedance']['visualUsage']=declared
 film[m]=z
 bd=copy.deepcopy(z);bd.pop('video')
 bd.update(kind='storyboard',title=f'第 3 集 · 荷叶水阵 · 有声分镜 134{m}',tagline='同版原声 · 历史机位图只供定位 · 禁止作为新生成参考',audio=listen.as_posix(),sha256=ah,editVersion=ah[:12],cues=[])
 alpha=bd['seedance'];alpha['cutSha256']=ah
 alpha['visualUsage']={k:v for k,v in declared.items() if v['purpose']not in ['cut','board']}
 for group in alpha['groups']:
  for sh in group['shots']:
   obj=bd['items'][sh['item']-1];tag=sh['staging']['view']
   ref=next(t for t in group['inputs']+group.get('space',{}).get('localReferences',[])if t['tag']==tag)
   assert ref['kind']=='image'and sha(ref['path'])==ref['sha256']and ref['sha256']in before['review']
   assert alpha['visualUsage'][ref['path']]['referenceUse']=='preview-only'
   obj.update(image=ref['path'],badge='历史机位图 · 仅供回看',referenceUse='preview-only')
 board[m]=bd
summary={};links=read(i/'lotus_retake133/links.json')
for m,(b,n,name,label) in opts.items():
 q=p/name;z=film[m];bd=board[m];o='B'if m=='A'else'A'
 z['navigation']=[dict(label='从剪点前看',href=urls[m]['join'][len(base):]),dict(label='对照 134'+o+' · '+opts[o][-1],href=urls[o]['join'][len(base):]),dict(label='同版有声分镜',href=urls[m]['audio'][len(base):]),dict(label='原版 133',href=urls[m]['original'][len(base):])]
 bd['navigation']=[dict(label='回到同版试剪',href=urls[m]['full'][len(base):]),dict(label='对照另一版',href=urls[o]['audio'][len(base):])]
 extra=[w/'before.jpg',w/'earlier.jpg',w/m/'seam.jpg',w/f'v{a*0}_{a}.mp4',w/f'v{b}_4170.mp4',w/m/'cut.mp4']
 only=dict(video=z['video'],images=[dict(path=x.as_posix(),referenceUse='preview-only')for x in extra],seedance=dict(groups=[]))
 reguse=VisualUsage(Path.cwd(),(q/'preview.json').resolve(),only)
 added=reguse.register_previews()
 write(w/m/'uses.json',reguse.files)
 current=read(reg)
 assert all(t['sha256']in current['review']for f in [z,bd] for t in f['seedance']['visualUsage'].values() if t['referenceUse']=='preview-only')
 write(q/'audio_preview.json',bd);write(q/'preview.json',z)
 summary[m]=dict(links=urls[m],registered=added,seconds=z['duration'],budget=budget(m),movieSha=z['sha256'],audioSha=bd['sha256'],previewSha=sha(q/'preview.json'),boardSha=sha(q/'audio_preview.json'))
 print(m,added,urls[m]['full'],urls[m]['audio'],len(z['items']),len(z['seedance']['groups']),flush=True)
assert before['allowed']==read(reg)['allowed']
write(w/'links.json',urls);write(w/'delivery.json',summary)

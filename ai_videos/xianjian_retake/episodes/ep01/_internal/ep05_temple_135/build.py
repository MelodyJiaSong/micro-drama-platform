"""Native review views for the complete sequence and its uninterrupted demonstration."""
from candidate import *
from tools import reference_use as ru
import time,zipfile,io
REVIEW_TOKEN='preview-only'
UNITYZIP='s58-unity.zip'
PACKZIP='seedance-inputs.zip'
CUTS={V:FILM,FOCUS:PREVIZ}
PAIRS={V:PAIR,FOCUS:FOCUSPAIR}
TITLE={V:'十里坡与山神庙 · 有声故事板 v2',FOCUS:'御剑术 · 30 秒一镜到底'}
HOST='http://127.0.0.1:8766'
BASE='/episode-preview?path='
def file_facts(g,idx,prefer):
 s=g['shots'][0];d=CUT[idx]
 full='\n'.join([g['prefix'],s['text'],g['suffix']])
 assert s['item']==prefer and s['part']=='ep05' and s['staging']['key']==KEYS[idx][5:]
 assert g['id']==KEYS[idx]and g['seconds']==d['generate']and g['seconds']*24>=d['frames']
 assert Path(g['promptPath']).read_bytes()==full.encode() and hashlib.sha256(full.encode()).hexdigest()==g['promptSha256']
 assert set(re.findall(r'@(?:图片|音频|视频)\d+',full))=={f['tag']for f in g['inputs']}
 assert len({f['sha256']for f in g['inputs']})==len(g['inputs'])
 for v in g['inputs']:
  p=Path(v['path'])
  assert v['name']==p.name and p.stat().st_size==v['bytes'] and v['sha256']==digest(p)
  if v['character']:
   entry=PACKAGES[s['characterPackages'][v['character']]][v['slot']]
   assert entry['sha256']==v['sha256'] and entry['id']==v['asset'] and entry['version']==v['assetVersion']
  if v['slot']in ['plate','overhead','blocking']:
   assert s['inputViews'][dict(plate='plate',overhead='camera',blocking='figures')[v['slot']]]==v['sha256']
 return len(full)
def build_validation(data,path,indices):
 gs=data['seedance']['groups'];fn=path/'preview.json'
 assert len(data['items'])==len(indices)==len(gs)
 assert data['video']==CUTS[path].as_posix() and data['sha256']==data['seedance']['cutSha256']==digest(Path(data['video']))
 assert data['pairedPreview']['cutSha256']==data['sha256'] and data['pairedPreview']['sha256']==digest(PAIRS[path])
 ph.check_spatial(gs,lambda p:root/p)
 ph.check_scene_masters(gs,lambda p:root/p)
 ph.check_camera_groups(gs,lambda p:root/p,data['items'])
 assert len({g['inputs'][0]['sha256'] for g in gs})==len(indices)
 ss.require_compiled(data['seedance'])
 formal=''
 try:check_pointers(root,root/D,gs,episode=root/E)
 except ERRORS as err:formal=str(err).splitlines()[0]
 report=[];cursor=0
 for g,i,it in zip(gs,indices,data['items'],strict=True):
  n=len(report)+1
  assert it['key']==g['shots'][0]['staging']['key'] and it['key']==it['chapter']+'_'+it['shot']
  assert abs(it['t']-cursor/24)<1.e-5
  cursor+=CUT[i]['frames']
  assert abs(it['end']-cursor/24)<1.e-5
  count=file_facts(g,i,n)
  r=ss.validation_report({**data['seedance'],'groups':[g]})
  errors=['',*[q.get('reason','')for q in r],'','']
  fresh=[]
  for ref in g['inputs']:
   a=ASSETS.get(ref['asset'])
   if not a or a['status']!='current'or a['sha256']!=ref['sha256']:fresh.append(ref['tag'])
  if fresh:errors[3]='镜头候选尚未登记为正式选包，涉及'+'、'.join(fresh)+'。'
  elif formal:errors[3]=formal
  if i==IDX and '角色包' in formal and 's6_st5' in formal:
   errors[3]+=' 主版仅选醉道士，本镜同时需要李逍遥在场。'
  report.append(dict(id=g['id'],checks=checks(errors),length=count,count=len(g['inputs']),sha256=g['promptSha256']))
 assert cursor==round(24*data['duration'])
 series=VisualUsage(root,fn.resolve(),data)
 aliases={}
 for g,v in series.uploads:
  aliases[v['path']]=v['purpose']
  if v['kind']!='audio':
   actual=series.files[v['path']]
   assert actual['sha256']==v['sha256'] and not actual['referenceUse']
   VisualUsage._binding(g,v,v['purpose'],v['path'])
 h_review={s['sha256']for s in series.files.values() if s['referenceUse']==REVIEW_TOKEN}
 assert not h_review.intersection(v['sha256']for g,v in series.uploads)
 files=deepcopy(series.files)
 for name,d in files.items():
  if not d['referenceUse']:d.update(referenceUse='generation-reference',purpose=aliases[name])
 data['seedance']['visualUsage']=files
 ss.require_compiled(data['seedance'])
 policy=ru.ReferencePolicy.load(series.registry)
 restrictions=[]
 for name,d in files.items():
  if d['referenceUse']!='generation-reference':continue
  try:policy.require(d['sha256'],d['purpose'],name)
  except ValueError as err:restrictions.append(dict(path=name,reason=str(err).splitlines()[0]))
 details=dict(formalError=formal,shots=report,localCount=len(h_review),inputCount=len(series.uploads),unique=len(aliases),pendingPurposes=restrictions)
 put(path/'_internal/checks.json',details)
 return details
def assemble(path):
 solo=path==FOCUS
 indices=[IDX]if solo else list(range(len(CUT)))
 clip=CUTS[path];pair=PAIRS[path];start=MASTER if solo else 0
 series=plan(indices,path,clip)
 linked=BASE+V.as_posix()
 other=linked+'&scene=s6&shot=st5' if solo else BASE+FOCUS.as_posix()
 src=inspect_points()
 frames=[dict(label=f"F{m['capture']}　{m['cue']}",image=m['image'],sourceMs=m['ms'],previewTime=round(MASTER-start+(m['inspectFrame']-1+.25)/24,6))for m in src]
 chapters_out=[];items=[]
 for i in indices:
  g=series['groups'][len(items)];prior=PREV['items'][i];d=CUT[i];direction=DIRECTION[i]
  scene=prior['chapter'];idx=int(scene[1:])-1
  if not chapters_out or chapters_out[-1]['id']!=scene:
   chapters_out.append(dict(id=scene,t=round(d['t']-start,6),title=scene.upper()+' · '+chapters[idx]))
  title=direction['title']
  note=direction['summary']
  frame=(FOCUS/'_internal/board.jpg').as_posix()if i==IDX else prior['image']
  roles=' · '.join(dict.fromkeys(c['actor']for c in d['dialogue']))
  line='　'.join(c['words'] for c in d['dialogue'])
  row=dict(t=round(d['t']-start,6),end=round(d['end']-start,6),key=prior['key'],chapter=scene,shot=prior['shot'],title=title,
    note=note,detail=direction['end'],image=frame,subtitle=line if i!=IDX else '',referenceUse=REVIEW_TOKEN,
    badge='连续 720 帧' if i==IDX else f'S{idx+53} · '+('含白模' if i in MOVES else '故事板'))
  if i==IDX:row.update(actionFrames=frames,detail='点击实机帧，播放器会停到联演中的对应动作。F 为存档里的画面变化编号。原段前后有淡黑切景，联演用起势和收势连接，逍遥始终在同一块前坪。')
  items.append(row)
 framesLength=720 if solo else 3030
 assert_media(clip,framesLength,True,1920 if solo else 1280,1080 if solo else 720)
 assert_media(pair,framesLength,True,2560,720)
 nav=[dict(label='回到有声故事板'if solo else '单看御剑术 · 30 秒',href=other),
      dict(label='传剑的 Seedance 输入',href=BASE+path.as_posix()+'&view=seedance&scene=s6&shot=st5'),
      dict(label='逐镜输入清单',href=BASE+path.as_posix()+'&view=inputs')]
 marks=[dict(t=round(MASTER-start+k,5),label=t)for k,t in (
  [(4.842,'凌空旋降'),(8.750,'葫芦离手'),(10.125,'第一剑'),(14.47,'接剑'),(16.67,'十六剑'),(19.71,'右起落阵'),(21.595,'二十落点'),(23.35,'身下一剑'),(25.02,'前翻'),(26.79,'末剑下返'),(28.595,'收势')]if solo else [(0,'传剑开始'),(16.67,'十六剑'),(21.595,'二十落点'),(26.79,'末剑下返')])]
 obj=dict(version=path.name,lang='zh',part='ep05',editVersion='s58_v2' if solo else 's53_s60_v2',
  title='御剑术 · 只教一遍'if solo else '十里坡与山神庙',
  tagline=('EP05　S58 · 第 5 镜　/　30.00 秒一镜到底　/　彩色与白模 · 粗剪 v2 · 动作待审' if solo else
           'EP05　御剑乘风来　/　S53–S60　·　20 镜有声故事板 · 粗剪 v2　/　传剑从 00:52.67 开始，连续 30 秒。'),
  video=clip.as_posix(),duration=framesLength/24,sha256=digest(clip),fps=24,referenceUse=REVIEW_TOKEN,
  pairedPreview=dict(path=pair.as_posix(),sha256=digest(pair),cutSha256=digest(clip)),chapters=chapters_out,items=items,marks=marks,navigation=nav,
  links=[dict(label='实机与联演并排看',path=COMPARISON.as_posix())],
  downloads=[dict(file=PACKZIP,label='下载本镜输入' if solo else '下载 20 镜输入'),dict(file=UNITYZIP,label='下载 Unity 工程')],seedance=series)
 proof=build_validation(obj,path,indices)
 print('Preview',path.name,proof['inputCount'],'attachments,',proof['unique'],'unique. Pending visual purposes',len(proof['pendingPurposes']),proof['formalError'][:126],flush=True)
 sums=collections.Counter(v['kind']for g in series['groups']for v in g['inputs'])
 proof_note='、'.join(str(sums[x])+name for x,name in [('image',' 张图'),('video',' 条无声动作视频'),('audio',' 条声样')])
 failed=sum(r['checks'][3]['status']!='passed'for r in proof['shots'])
 check_messages=[
  f"生成参数　通过。Seedance 2.5，16∶9，720p。{'本组 30 秒' if solo else '共 20 组，留足剪辑余量，生成总长 139 秒'}。",
  f"Prompt Schema　通过。镜内动作均覆盖生成时长，{'一句口令' if solo else '十五句对白'}逐条标出开口与收声时间。",
  '上传参考 Schema　通过。按出现次数统计，共 '+proof_note+'。图片、视频和声音各自编号。',
  f'角色包与资产指针　{failed} 组待核准。候选走位与背景尚未转入正式选包。' if failed else '角色包与资产指针　已与当前登记逐项核对。',
  f"镜序与原件一致性　通过。{len(indices)} 镜对应 {len(indices)} 组，已核对 {proof['unique']} 份不同原件、完整提示词和剪辑摘要。"]
 review=['切换电影预演和几何走位，可在同一帧比较衣袖、兵刃和落点。点击 34 个实机动作点可暂停对照。F527 与 F549 各选在后一帧，便于看清葫芦离手和剑身出现。',
  '实机对照取自存档的 11.190–41.190 秒。旋降至收势沿用原顺序。晨光转月色、逍遥的退步和镜头运动是本版调度。',
  '剑阵先向上展开十六剑，收尽留空，再从右往左落二十剑。翻身后再空十一帧，最后一剑尖朝下，收在发髻上方。']
 if not solo:review=['从三更上山到白苗使者问路。19 幅真人故事板沿用前版，本版把原传剑静帧换成同场连续演示。','几何走位含五条动态白模，其余镜头显示机位与实景投影核对图。金圆为逍遥，蓝菱形为道士，红三角为使者。','播放到第 14 镜，或点上方的「单看御剑术」，可对照 34 个实机动作点。']
 limits=['本镜在 m11 庙前坪测过机位。主版传剑只选醉道士，长镜头增加了李逍遥的反应，需复核双人选包。'if solo else '已在 m11 山路和庙前坪测过机位。主版传剑只选醉道士，长镜头还需李逍遥入镜。双人选包和白苗使者整包待复核。',
   '候选空景沿用前版摄影参考。m11 的环境验收、实景对应和逐镜正式指针仍待同步。',
   '拟用输入含场地图、站位、角色与道具原件，按镜添加无声动作视频和声样。实机、字幕、有声剪辑和带说明的核对图留在审看页。',
   '对白与音乐沿用项目已有录音。未做新转写。待导演审动作与试听，未交独立成片审查、未锁片、未提交生成。']
 if not solo:limits.insert(1,'旧画稿里庙前反打背景、酒壶左右手和离场朝向仍有差异。排演以本版机位、左手持壶、右手接剑为准。')
 if proof['pendingPurposes']:limits.append(f"本页尚有 {len(proof['pendingPurposes'])} 份图片或视频待核准生成用途。")
 obj['notes']=[dict(title='看这一段',items=review),dict(title='Seedance · 五项核验',items=check_messages),dict(title='待审事项',items=limits)]
 obj['validation']=proof['shots']
 put(path/'preview.json',obj)
 return obj
if __name__=='__main__':
 for directory in [FOCUS,V]:assemble(directory)

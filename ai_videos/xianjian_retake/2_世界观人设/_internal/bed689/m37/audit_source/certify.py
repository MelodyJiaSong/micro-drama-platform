"""Package immutable evidence. No assignment of verdicts. Current approval is read from the reviewer's own file."""
from pathlib import Path
import sys,json,re,hashlib,yaml
from catalog698 import *
from evidence698 import minimum
from tools import asset_registry as ar, environment_review as er
R=art/'_internal/bed689';m=R/sys.argv[1]
regsum=sha(regpath);treesha=sha(d/ar.SPACES)
tree_data=read(d/ar.SPACES)
if '--staged'in sys.argv:
 assert '--apply' not in sys.argv
 import runpy
 staged=runpy.run_path(str(R/'publishInn698.py'))
 reg=staged['reg'];tree_data=staged['tree']
parsed=ar.Registry.model_validate(reg);tree=ar.SpatialCatalog.model_validate(tree_data);tree.validate_assets(parsed)
def ref(f):
 f=Path(f)
 return dict(path=f.as_posix(),sha256=sha(f))
def immutable(p,data):
 if not p.exists(): save(p,data)
 assert data==read(p),p
 return ref(p)
def prepare(card,subject,study,name):
 label=sys.argv[sys.argv.index('--prepare')+1]
 assert '--apply' not in sys.argv and len(scope)==1 and re.fullmatch(re.escape(name)+'[0-9]{2}',label)
 # Input material is resolved from this asset only. No episode or take is read.
 table={x.id:x for x in parsed.assets}
 files=[('写实定装 · '+key,table[v.id].path,v.sha256) for key,v in subject.views.items()]
 files.extend(('整楼工程 · '+key,v['path'],v['sha256']) for group in ('comparisons','details') for key,v in study[group].items())
 from evidence698 import extra
 files.extend((v['label'],v['path'],v['sha256']) for v in extra(m,card))
 assert not study['footage'] and len({v for _,_,v in files})==len(files) and len({t for t,_,_ in files})==len(files)
 from PIL import Image
 for title,fn,sig in files:
  file=Path(fn)
  assert file.is_relative_to(art) and file.is_file() and sha(file)==sig and file.suffix.lower() in ('.png','.jpg','.webp') and file.stat().st_size<5200000,fn
  with Image.open(file)as im:
   assert min(im.size)>=680,(fn,im.size)
   im.verify()
 info='当前独立送审对象为余杭客栈'+('变景' if variant else '常态')+' · '+subject.title+'，工程 SHA-256 '+study['project']+'。标记为写实定装的五张图片确定材质与光感，整栋 Blender 视图核对结构、摆放、实际遮挡与空间联系。原始游戏的格点与模型的米数不是等比例换算。请指出游戏、定装与模型间影响用途的实际差异，并注明证据。'
 if card in ('lower','annex'):info+='此房为补景，实机只可验证相邻区域。对补景本身请仔细比较定装与工程和进入补景的路线。'
 if variant:info+='这是大堂中席发生冲突后的一版，请核对受影响区域、周围桌椅、上下层同时看向该处的变化。'
 degree=int(label[-2:])
 info+=('着重核对门户、朝向、尺度、缺失和重复的道具，逐个寻找影响使用的问题。' if degree%2 else '从最容易露馅的反向、平面和跨区衔接入手，核实人行净空、光源、接触与相对距离。')
 if '--focus' in sys.argv:info+='重点核查'+sys.argv[sys.argv.index('--focus')+1]+'，独立形成结论。'
 if card in ('bed','store'):
  from evidence698 import aperture,holding,transfer,furniture
  meta=['yuhang',study['project'],study['layout']]
  sig=aperture(m,*meta)
  holding(m,*meta);transfer(m,*meta);furniture(m,*meta)
  info+='另有同工程的暗口测试 '+sig+'。盖板开闭往返在 0° 至 88° 之间按 0.5° 取样。从出口内向南斜出，340 个位置中有 105 个碰楼板。转身后沿洞竖直抬升，靴底高过楼面 12.8 厘米再平移到南沿并落地，436 个位置未碰。该段从双脚已离开高垛开始，只测等身体积，不证明扶握、受力或连续攀爬。请独立核查结论是否过度或不符合画面。'
  info+='图中的等身体积只用于检查净空。踏面至最高一级有独立离散姿态复核。扶杆和顶板共 291 姿态，手掌按约 2 毫米接触余量，扶杆段与换手间未测插值。相邻区间另测 158 个入垛和 339 个离洞姿态。请核对图上手脚是否真的可见及各物件相对位置。'
  if card=='bed':info+='西墙三屉均为同工程可动柜件，整柜开合往返 201 个位置，限位 0 至 25 厘米。四扇向外开的窗各测 157 个角度。'
 if card=='inn':info+='院地剖视固定上北下南。编号 1 是门石，2 是井，3 到 6 是井边两桶两盆，7、8 是东侧盆桶，9 是对门。请独立复查游戏门轴、井和小屋的关系。五张定装给出了本片院落布局，井、门屋、晾晒与街巷存在美术改动。请分别指出与实机的不同、图中被遮蔽或省略的道具、工程内跨角度是否自洽，判断差异对使用有何具体影响。'
 dest=R/label;dest.mkdir(exist_ok=True)
 assert not (dest/'audit.json').exists() and not list((root/'.audit/adhoc_agents').glob('*/room689/spawns/'+label))
 immutable(dest/'bundle.json',[[t,q]for t,q,_ in files])
 f=dest/'evidence.txt'
 if not f.exists():f.write_text(info,'utf8')
 assert f.read_text('utf8')==info
 print('READY',label,len(files),study['project'][:10])
def turn_summary(home,rev,rt):
 audit=read(R/rev/'audit.json');work=Path(audit['review'])
 assert work.resolve().is_relative_to((root/'.audit/adhoc_agents').resolve())
 report=(R/rev/'independent.md')
 assert sha(work/'output.md')==sha(report)==audit['report']
 sources=sorted([q for q in work.iterdir() if q.is_dir()and (q/'output.md').is_file() and (q/'request.json').is_file()],key=lambda q:read(q/'request.json')['created'])
 initial=read(sources[0]/'request.json')
 assert initial['thread']is None and sources[0].name=='0'
 answers=[];frames=[];meta=[];material=[];baseline=None
 for q in sources:
  req=read(q/'request.json');assert req['runtime']=='codex' and (req['thread']==audit['thread']or q==sources[0])
  out=(q/'output.md').read_text('utf8').strip()
  if req.get('transport')=='codex-stdio':
   import innReviewer698
   sid,msgs=innReviewer698.verify(q,root)
   assert sid==audit['thread'] and out==msgs[-1],q
  else:
   ev=[json.loads(s)for s in (q/'events.jsonl').read_text('utf8').splitlines()if s.startswith('{')]
   assert any(i['type']=='thread.started'and i['thread_id']==audit['thread']for i in ev)
   assert any(i['type']=='turn.completed'for i in ev)
   msgs=[e['item']['text'].strip() for e in ev if e['type']=='item.completed' and e.get('item',{}).get('type')=='agent_message']
  assert out in msgs,(q,len(out),[len(r)for r in msgs])
  command=re.search(r'^KEYS ([0123x ]+)$',out,re.M)
  if command:answers.append((q.name,command.group(1).split()))
  if q.name=='3':baseline=sha(q/'output.md')
  hashes=[]
  for i in req['images']:
   assert sha(Path(i['path']))==i['sha256'],i['path']
   hashes.append(i['sha256'])
  if q.name.isdigit()and int(q.name)>3: material+=req['images']
  frames.append((q.name,hashes))
  meta.append(dict(turn=q.name,created=req['created'],request=sha(q/'request.json'),result=sha(q/'output.md')))
 assert material==audit['inputs'] and baseline and sha(sources[-1]/'output.md')==audit['report']
 used=[];allturns=[s['turn']for s in meta]
 for f in rt:
  rows=read(f)
  keys=[s['seq'][1:-4]for s in rows[1:]];returned=[s['sha256']for s in rows]
  start=next(t for t,z in answers if z==keys)
  end=next(t for t,z in frames if z==returned)
  assert allturns.index(start)<allturns.index(end)<=allturns.index('3')
  used.append(dict(issuedAt=start,reviewedAt=end,keys=keys,returned=returned))
 summary=dict(thread=audit['thread'],game=audit['game'],independent=True,baseline=baseline,routes=used,report=audit['report'],turns=meta)
 if audit.get('retest'):
  check=R/rev/'check_request.json';receipt=R/rev/'blender.json'
  assert sha(receipt)==audit['retest'] and read(receipt)['request']==sha(check)
  issued=sources[-2];conclusion=sources[-1]
  assert issued.name==read(check)['issuedAt'] and read(check)['response']==sha(issued/'output.md')
  assert read(check)['command']==(issued/'output.md').read_text('utf8').strip()
  assert sha(receipt) in (conclusion/'prompt.md').read_text('utf8')
  summary.update(retest=sha(receipt),reviewedAt=conclusion.name)
 return immutable(R/rev/'interaction.json',summary)
def round_record(card,name,response):
 parent=R/name
 report=parent/'independent.md';audit=read(parent/'audit.json')
 walks=[p for p in sorted((R/'game').glob('blind_'+name+'_[1234]*/walk.json'))if sha(p) in audit['walks']]
 assert [sha(i) for i in walks]==audit['walks']
 assert audit['identity']=='yuhang.'+card
 record=dict(audit=ref(parent/'audit.json'),report=ref(report),interaction=turn_summary(parent,name,walks),routes=[ref(p) for p in walks],response=response)
 return record
instance='yuhang_after' if '--after' in sys.argv else 'yuhang'
variant=instance=='yuhang_after'
def state_of(container,card):
 home=container.environments[card]
 return home.variants[instance] if variant else home
def model(card):
 if card not in ('bed','store'):
  from guest_receipts691 import assemble
  return assemble(card,parsed,R,m,d,read,ref,er,tree,instance)
 k='yuhang';home=parsed.environments[card];key=k+'.'+home.area
 store=card=='store'
 folder=m/'inspection'/('yuhang_store'if store else 'yuhang')
 views=dict(zip(['正向','反向','侧向','广角空间总览','俯视布局'],['front','reverse','side','wide','plan']))
 details={'门外望入':'walk','台阶与矮方物':'foot','卷边与经纬':'textile','落脚空间':'steps','柴垛前沿':'ground','柴垛和单杆':'pole','仰视关闭':'dark','仰视开启':'dark_open'} if store else {'床边窗光':'film','书案细节':'desk','西墙陈设':'west','从门外望入':'door','两架通道':'aisle','架间斜视':'route','床尾合窗':'window','床尾开窗':'window_ajar','格扇与外廊':'threshold','暗板关闭':'hinge','暗板开启':'hinge_open','从下层仰看':'under_open','床脚木舌':'latch'}
 imgs={k:ref(folder/(v+'.jpg'))for k,v in details.items()}
 imgs.update({'楼上出口':ref(m/'inspection/yuhang/hinge_open.jpg')}if store else {'下层竖杆':ref(m/'inspection/yuhang_store/dark_open.jpg')})
 bridge={'从门外回望茶桌':'hall_from_store','从梯脚望两间':'hall_from_stair'} if store else {'沿廊向东看卧房门扇':'loft_toward_bed','廊上向西':'loft_front','廊上向东':'loft_reverse','西廊看梯口':'loft_side'}
 from guest_receipts691 import crossViews
 bridge.update({crossViews[key]:key for key in er.SECTION_ROOMS[card]})
 bridge.update({'一楼望北':'hall_front','西端梯口':'loft_landing'})
 imgs.update({key:ref(m/'inspection/house_yuhang'/(v+'.jpg')) for key,v in bridge.items()})
 for name,label in zip(['slot_shut','slot_half','slot_raised','slot_rising','slot_turn','slot_clear','entry_rising','entry_clear'],['同机位 · 暗板关闭','同机位 · 半开 44°','同机位 · 开启 88°','同机位 · 探身','同机位 · 转身','同机位 · 离口','屋内看探身','屋内看离口']):
  imgs[label]=ref(m/'inspection/slot_yuhang'/(name+'.jpg'))
 game=d/'0_research/game_capture/_internal'
 ckpt=game/('_internal/s020_s119/ch23/before361.rpg'if store else 'G001/r01/raw/1.rpg')
 measurements=dict(sections=ref(m/'yuhang_sections.json'),survey=ref(R/'game'/('grid_lower.json'if store else 'grid.json')),section='store' if store else None,evaluation=ref(m/'yuhang_measure.json'),clearance=ref(m/'yuhang_clearance.json'),fixtures=ref(m/'yuhang_details.json'),slot=ref(m/'yuhang_slot.json'),traversal=ref(m/'yuhang_through.json'),visibility=ref(m/'yuhang_visibility.json'),envelope=ref(m/'yuhang_light_envelope.json'),rehearsal=ref(m/f'yuhang_actor_{card}.json'))
 if not store:measurements["leaves"]=ref(m/'yuhang_leaves.json')
 labels=['比例与方位','陈设与用途','相邻空间','动作与机位','材质与光色','画面连续性']
 gap=read(m/'yuhang_extent.json')['windowGap']
 notes=[
 '从大堂北席的黑陶壶旁，穿过南面格扇进入柴房，向西北攀登。原游戏登垛有事件传送。布景按入口和上层暗口对齐，外廓约 5.42 × 7 米，两个方向换算比例不同。',
 '西墙两列坛群与靠门小组分开，西北和东墙各一堆柴。实测柴堆前有阻挡的灰褐格纹物，交互未显示名称。八加三只酒坛为模型计数。方物按灰褐编织和薄卷边处理，外观参考近景定装。',
 '踏入地图 2 的 (65,20) 后转到高垛 (59,18)，交互后抵达 (60,−24)。顶端单杆与楼上卧房的暗板共用一个开口。通过南门能回到一楼大堂，西侧依次是李大娘卧房和木梯。',
 '查验两侧绕行、从下向上的视线、脚下踏面、收肘转身和跨出。圆柴上的平木为布景设计。接触检测支持空间预演。',
 '原作灰砖地、两组格窗和朱色格扇保留。定装利用窗光交代柴垛的高低和陶坛边缘，模型材质只用于取景。',
 '高垛顶端独立单杆、方形底座、六层平木踏面。灰褐格纹物单独落在柴垛前的石砖上。踏步宽深和酒坛精确落点按模型坐标复核。'
 ]if store else [
 '从南门入，矮榻在西北、书案在东北。保留中间空地。两排书架的北端齐平，架间净宽 1.076 米。外廓 7.50 × 6.50 米，按一步约 0.50 米估算。',
 '西墙由南向北为角柜、低格盘、矮凳和三屉柜。两幅立轴、陶盆与靠柜长物对应实机对照。未辨明格盘用途，没有放棋子。游戏立轴图案不全可辨，定装采用双竹画。',
 '从一楼向西上梯，在二层回廊沿三扇门向东走，最东端进入逍遥卧房。门框东侧挂白巾。拍摄走廊时双扇外开至 172° 靠墙，选「开门 · 西扇／东扇」调 Z 轴。床脚暗板下接柴房。上下端沿同一竖轴，开口 0.90 × 1.00 米。',
 '从门口、床前、桌边与两架之间检查取景和遮挡。暗板旋起 88°，核对木舌、下销及板边经过床脚的位置。',
 '深褐木板、暖草席、圆枕和麻衾均以质地和旧化程度区分。日光从北窗进入，床边与书架间保留暗部层次。侧向织物略偏暖。',
 f'对照实机、定装、反打和模型。床后是完整木板墙，第一组窗左缘越过床尾约 {gap*100:.1f} 厘米，第二组窗在书案前。西窗东扇可向外推开，可看到外侧屋瓦。两套客栈实例复测结果相同。']
 result=dict(schemaVersion=er.RULE,space=key,instance=k,project=home.blender.sha256,layout=home.layout.sha256,spatial=er.spatial_fingerprint(tree,key),viewFiles={n:v.sha256 for n,v in home.views.items()},comparisons={k:ref(folder/(v+'.jpg'))for k,v in views.items()},details=imgs,footage=[],measurements=measurements,checkpoint=ref(ckpt),observations=dict(zip(labels,notes)),limits='本项核对游戏、定装与静态取景。姿态采样不证明连续表演或承重。')
 if not store:
  directory=m/'inspection/insert_yuhang'
  result['measurements']['insert']=ref(directory/'rays.json')
  result['details'].update({title:ref(directory/(code+'.jpg'))for title,code in er.INN_HATCH_VIEWS.items()})
  result['observations']['动作与机位']+=' 实机触发前与退开后地板连续，开启时为暗洞。原作未显示机关构造。本布景采用上翻板、内藏木舌和单杆。床脚及东南两组机位分别查看闭合与开启。'
 return result
responses={
 'bedfinal01':'保留北墙扩窗的影片改编，回到定装正向、广角和布局，实测模型中床面与窗左缘的相对位置。',
 'bedfinal02':'把西窗向床头移动 65.6 厘米，窗框、窗洞、透光层同步调整。重新构建两套整楼工程并复测。旧图留作退回依据。',
 'storefinal01':'补回柴堆前的灰褐格纹物，从不同方向试走和交互。增加攀杆过程的分段净空与落脚点检测。',
 'storefinal02':'核对单杆、平木和低矮方物。保留用途未知的标注。入口、柴垛和楼上开口的动作方向以实机和模型为准。'
}
extra=R/'inn_decisions.json'
if extra.exists():responses.update(read(extra))
scope=list(read(m/'variants.json')[instance])if variant else [k for k in read(m/'selection.json')if 'yuhang.'+k in er.INN_MAPS]
if '--only'in sys.argv:
 subset=sys.argv[sys.argv.index('--only')+1].split(',')
 assert set(subset)<=set(scope)
 scope=subset
for card in scope:
 home=state_of(parsed,card);key='yuhang.'+card;study=model(card)
 study['measurements']['anchorGeometry']=ref(m/(instance+'_anchors.json'))
 name=card+('finalafter' if variant else 'final')
 rounds=[]
 # Keep earlier revisions in the immutable audit folders. The published review shows
 # all attempts on this engineering revision, including unsuccessful attempts.
 attempts=sorted(f for f in R.glob(name+'[0-9][0-9]') if f.is_dir() and (f/'bundle.json').is_file()
                 and any(Path(path).is_relative_to(m) for label,path in read(f/'bundle.json')))
 for attempt in attempts:
  i=int(attempt.name[-2:])
  worker=name+format(i,'02')
  if not (R/worker/'audit.json').exists()or worker not in responses:
   assert '--apply'not in sys.argv,('缺少复核或处置记录',worker)
   break
  rounds.append(round_record(card,worker,responses[worker]))
 study['rounds']=rounds
 if '--apply'not in sys.argv and len(rounds)<2:
  class Diagnostics(er.Study):
   rounds:list[er.Round]
  a=Diagnostics.model_validate(study)
  print(card,'尚未取得两轮报告，仅检查已提交证据，不构成验收')
 else:a=er.Study.model_validate(study)
 for rr in a.rounds:
  print(card,er.check_round(d,a,rr,False)[1]['verdict'],len(rr.routes))
 print(card,'metrics',er.check_measurements(d,a))
 if '--prepare' in sys.argv:prepare(card,home,study,name)
 if '--verify' in sys.argv:
  required=minimum(card)
  assert len(rounds)>=required,(card,'独立报告数量',len(rounds),required)
  assert len({er.check_round(d,a,q,True)[0]for q in a.rounds[-required:]})==required
 for f in a.footage:er.check_footage(d,f,a)
 if not '--apply' in sys.argv:continue
 required=minimum(card)
 assert len(rounds)>=required
 assert len({er.check_round(d,a,q,True)[0]for q in a.rounds[-required:]})==required
 reviewer=er.check_round(d,a,a.rounds[-1],True)[0]
 ev=immutable(m/(instance+'_'+card+'_review.json'),study)
 item=reg['environments'][card]
 if variant:item=item['variants'][instance]
 assert not item.get('inspection')
 proof=dict(id=card+('after' if variant else '')+'689_visual_acceptance',version=item['master']['version'],sha256=ev['sha256'])
 review=dict(reviewer=reviewer,evidence=proof,fingerprint=ar.fingerprint(home))
 item['inspection']=review
 assert proof['id']not in assets
 reg['assets'].append(dict(proof,title=item['title']+' · 实机复走与独立复核',subject=card,kind='plan',category='背景',status='candidate',slot='plan',path=ev['path'],sources=[item['blender'],item['layout'],*item['views'].values()]))
if '--apply' in sys.argv:
 r=ar.Registry.model_validate(reg);r._spatial=tree;r._space_ids=tree.validate_assets(r)
 er.inspect_catalog(d,r,ar.fingerprint)
 for card in scope:
  state=state_of(r,card)
  assert state._field_review['passed']and not state.gaps(),(card,state._field_review['reason'],state.gaps())
 assert sha(regpath)==regsum and sha(d/ar.SPACES)==treesha
 save(R/('before_'+m.name)/('before_review_'+instance+'_'+'_'.join(scope)+'.json'),read(regpath))
 guard_registry(read(regpath),reg)
 assert sha(regpath)==regsum
 from patchInn698 import reg_edit
 reg_edit(reg,regsum,R/('before_'+m.name)/('review_patch_'+instance+'_'+'_'.join(scope)+'.json'))
 print('saved independent material acceptance',sha(regpath)[:12])

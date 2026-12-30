"""Package immutable evidence. No assignment of verdicts. Current approval is read from the reviewer's own file."""
from pathlib import Path
import sys,json,re,hashlib,yaml
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'episodes/ep01/_internal/input_completion'))
from base import *
from tools import asset_registry as ar, environment_review as er
R=art/'_internal/bed689';m=R/sys.argv[1]
regsum=sha(regpath);treesha=sha(d/ar.SPACES)
tree_data=read(d/ar.SPACES)
if '--staged'in sys.argv:
 assert '--apply' not in sys.argv
 import runpy
 staged=runpy.run_path(str(R/'promote.py'))
 reg=staged['reg'];tree_data=staged['tree']
parsed=ar.Registry.model_validate(reg);tree=ar.SpatialCatalog.model_validate(tree_data);tree.validate_assets(parsed)
def ref(f):
 f=Path(f)
 return dict(path=f.as_posix(),sha256=sha(f))
def immutable(p,data):
 if not p.exists(): save(p,data)
 assert data==read(p),p
 return ref(p)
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
  ev=[json.loads(s)for s in (q/'events.jsonl').read_text('utf8').splitlines()if s.startswith('{')]
  assert any(i['type']=='thread.started'and i['thread_id']==audit['thread']for i in ev)
  assert any(i['type']=='turn.completed'for i in ev)
  # Verify the immutable public output only.
  out=(q/'output.md').read_text('utf8').strip()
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
 bridge.update({'一楼望北':'hall_front','西端梯口':'loft_landing'})
 imgs.update({key:ref(m/'inspection/house_yuhang'/(v+'.jpg')) for key,v in bridge.items()})
 for name,label in zip(['slot_shut','slot_half','slot_raised','slot_rising','slot_turn','slot_clear','entry_rising','entry_clear'],['同机位 · 暗板关闭','同机位 · 半开 44°','同机位 · 开启 88°','同机位 · 探身','同机位 · 转身','同机位 · 离口','屋内看探身','屋内看离口']):
  imgs[label]=ref(m/'inspection/slot_yuhang'/(name+'.jpg'))
 game=d/'0_research/game_capture/_internal'
 ckpt=game/('_internal/s020_s119/ch23/before361.rpg'if store else 'G001/r01/raw/1.rpg')
 measurements=dict(survey=ref(R/'game'/('grid_lower.json'if store else 'grid.json')),section='store' if store else None,evaluation=ref(m/'yuhang_measure.json'),clearance=ref(m/'yuhang_clearance.json'),fixtures=ref(m/'yuhang_details.json'),slot=ref(m/'yuhang_slot.json'),traversal=ref(m/'yuhang_through.json'),visibility=ref(m/'yuhang_visibility.json'),envelope=ref(m/'yuhang_light_envelope.json'),rehearsal=ref(m/f'yuhang_actor_{card}.json'))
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
 '西墙由南向北为角柜、低格盘、矮凳和三屉柜。两幅立轴、陶盆与靠柜长物对应实机和影片。未辨明格盘用途，没有放棋子。游戏立轴图案不全可辨，定装采用双竹画。',
 '从一楼向西上梯，在二层回廊沿三扇门向东走，最东端进入逍遥卧房。门框东侧挂白巾。拍摄走廊时双扇外开至 172° 靠墙，选「开门 · 西扇／东扇」调 Z 轴。床脚暗板下接柴房。上下端沿同一竖轴，开口 0.90 × 1.00 米。',
 '从门口、床前、桌边与两架之间检查取景和遮挡。暗板旋起 88°，核对木舌、下销及板边经过床脚的位置。',
 '按已有试剪的深褐木板、暖草席、圆枕、麻衾和窗光定装。正面图的墙板和地板取样更接近试剪。正向床面织物的明度比试剪高约 1.9，广角低约 4.1。侧向织物仍偏暖，人物遮光与布褶会改变取样结果。接拍按试剪保留木墙暗部。',
 f'对照影片、定装、反打和模型。床后是完整木板墙，第一组窗左缘越过床尾约 {gap*100:.1f} 厘米，第二组窗在书案前。西窗东扇可向外推开，衔接试剪中能看见屋瓦的机位。两套客栈实例复测结果相同。']
 result=dict(schemaVersion=er.RULE,space=key,instance=k,project=home.blender.sha256,layout=home.layout.sha256,spatial=er.spatial_fingerprint(tree,key),viewFiles={n:v.sha256 for n,v in home.views.items()},comparisons={k:ref(folder/(v+'.jpg'))for k,v in views.items()},details=imgs,footage=[]if store else [dict(**ref(w/'film689.jpg'),title='EP01 试剪 098',alignment=ref(m/'film_reference.json'),palette=ref(m/'palette.json'))],measurements=measurements,checkpoint=ref(ckpt),observations=dict(zip(labels,notes)),limits='本项核对游戏、定装与静态取景。姿态采样不证明连续表演或承重。送拍还须逐镜核对写实背景和动作参考。')
 if not store:
  record=read(m/'yuhang_insert.json')
  result['details'].update(record['details'])
  result['measurements']['insert']=ref(m/'yuhang_insert.json')
  result['footage'].append(dict(**ref(R/'film/hatch.jpg'),title='EP01 第42–46镜 · 暗口开合',alignment=ref(R/'film/hatch.json')))
  result['observations']['动作与机位']+=' 实机触发前与退开后地板连续，开启时为暗洞。原作不显示完整机关结构。本片延续试剪里向上翻板与单杆的动作。接戏近景只露板边，洞内收光。全亮勘景位用于查看杆件、楼板和床脚。'
  result['limits']+=' 接戏空镜是写实照片参考，近景用临时控光，专供空镜。楼板面木纹方向和高光以已拍镜头为准。'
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
 name=card+('finalafter' if variant else 'final')
 rounds=[]
 for i in range(1,1+max((int(f.name[-2:]) for f in R.glob(name+'[0-9][0-9]') if f.is_dir()),default=0)):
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
 for f in a.footage:er.check_footage(d,f,a)
 if not '--apply' in sys.argv:continue
 assert len(rounds)>=2
 er.check_round(d,a,a.rounds[-2],True)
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
 save(regpath,reg)
 print('saved independent material acceptance',sha(regpath)[:12])

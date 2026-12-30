"""汇集当前签名的原图、工程对照及实机。审查者独立取证，原图与对照分列。"""
from stock import *
from ledger import versions,url
from candidate import ref,address
from tools import environment_review as er
from typing import get_args
get=lambda p:json.loads(p.read_bytes())
scopes={
 'stonegate':('stonegate',22,269,[],['course_portal','course_gate_copper','forecourt_high','shrine_whole','+stonegate_front','+stonegate_reverse']),
 'hallway':('stonegate',22,277,[],['shrine_open','course_cloth','+hallway_front']),
 'palace':('sanctuary_stable',22,278,[],['course_hall','shrine_open','+palace_side']),
 'pill':('sanctuary_stable',22,285,[],['course_pill','shrine_open','+pill_front']),
 'clearwell':('sanctuary_stable',22,283,[],['course_pool','course_pool_step','+clearwell_wide']),
 'vow':('sanctuary_stable',22,283,[],['course_vow','vow_through','+vow_side','-vow_side']),
 'courtyard':('span',22,268,[],['+courtyard_front','forecourt_high']),
 'lotuslake':('other_bank',22,265,[],['+lotuslake_side']),
 'landing':('coast',22,192,[],['+landing_side']),
 'path':('cliff',22,195,[],['+path_side']),
 'forest':('grove17',22,250,[],['+forest_front']),
 'willow':('grove17',22,256,[],['+willow_front']),
 'mazestart':('moat',22,197,[],['arrays_all','arrays_cut']),
 'mazeleaf':('lotus206',22,206,[],['arrays_all','+mazeleaf_front']),
 'mazepost':('moat',22,198,[],['arrays_all','+mazepost_front']),
 'guardianward':('lotus200',22,200,[],['arrays_east','+guardianward_front']),
 'mercy':('lotus226',22,226,[],['arrays_west','+mercy_front']),
 'tomb':('west275',22,275,[],['course_tomb','+tomb_front'])}
def scope(inst,area,edition=None):
 start,ch,p,frames,details=scopes[area]
 if area=='hallway':start='sanctuary_stable'
 if inst=='shuiyue_after':
  p={'stonegate':380,'palace':385,'hallway':381}[area];ch=23
  if area!='stonegate':start='sanctuary_after'
  details={'stonegate':['course_portal','+after_stonegate_front'],'hallway':['shrine_open','+after_hallway_front'],'palace':['~fallen_top','~fallen_north','course_hall','+after_palace_side']}[area]
 if inst=='shuiyue_cut':details=['cut_medicine','cut_outward','cut_enter','+cut_clearwell_side']
 if inst=='shuiyue_wedding':details=['wedding_linen','wedding_candle','+wedding_vow_side','-wedding_vow_side']
 if inst=='tomb_after':start='west389';p=389;ch=23;details=['mounds_plan','+funeral_tomb_front']
 if inst=='island_robe':start='grove17_day';details=['+robe_willow_front']
 if inst=='maze_six':start='lotus247';p=247;details=['arrays_all','arrays_cross']
 if inst=='maze_open':start='canal';p=248;details=['arrays_all','arrays_up','arrays_inscription']
 # 增补近景只进对应版本的新材料，旧签收清单原字节保留。
 version=edition or versions().get(inst,'')
 # 在早期未冻结的研究中曾用邻近地图或剧情前存档代替本地网格。
 # 更新版按实际开档、实走章号及地图重绑定，旧资料不动。
 if version not in ('north01','north02','dress02','dress04','banks01','banks03','marsh01',''):
  if inst in ('shuiyue','shuiyue_cut','shuiyue_wedding'):
   start={'stonegate':'door269','hallway':'entry277','palace':'altar278','clearwell':'baths283','vow':'baths283','pill':'pill285'}[area]
  if inst=='shuiyue_after':start={'stonegate':'door380','hallway':'entry381','palace':'sanctuary_after'}[area]
  if inst=='mercy':
   start='lotus225';p=225
   details=details+['course_grace','course_arrival','course_letters']
  if inst=='lotus':
   start='court268' if area=='courtyard' else 'span'
   details=details+(['course_pair'] if area=='courtyard'else['course_pier','course_step'])
  if inst in ('island','island_robe') and area=='willow':
   start='pool256'
   details=details+['course_root','course_bark']
  if inst=='island' and area=='forest':
   start='grove17_day';details=details+['course_fork','+course_fork','+spark_side']
  if inst=='maze_open':start='open248'
  if inst=='maze' and area in ('mazestart','mazepost'):start='moat';p=199
  if inst=='maze' and area=='guardianward':
   details=details+['arrays_face','arrays_feet']+['arrays_hero'+str(i)for i in range(1,7)]
  if area=='mazepost':
   prefix=dict(maze='',maze_six='six_',maze_open='risen_')[inst]
   details=details+['arrays_trigger','+'+prefix+'mazepost_side']
  if area=='mazeleaf':details=details+['arrays_ferry','+leafboard_front','+leafturn_front']
  if area=='mazeleaf'and version.startswith('shoal')and int(version[5:])>=6:
   details=details+['arrays_start206','arrays_upper206']
  if area=='mazestart':details=details+['+mazestart_front']
  if inst=='maze_six' and area=='guardianward':details=details+['+six_guardianward_front']
 if inst=='tomb_after'and version not in ('marsh01',''):details=details+['course_tomb']
 if inst in ('shuiyue','shuiyue_after')and version not in ('north01','north02'):
  if area=='stonegate':details=details+['course_gate_west']+(['course_gate_copper']if inst.endswith('after')else[])
  if area=='palace':details=details+['course_relic','course_relic_side','course_bronze','course_claw','course_shrine','course_hand']
 if inst=='island'and area=='landing'and (root/'traversal/coast22/survey.json').is_file():start='coast22'
 return start,ch,p,frames,details
def source(version,inst,stem):
 folder='restage'if stem.startswith('~')else 'practice' if stem.startswith('+')else 'recline' if stem.startswith('-')else'renders'
 basename=stem.lstrip('+-~')
 p=root/version/(folder+'_'+inst+'_1152')/(basename+'.jpg')
 obj=get(p.with_suffix('.json'))
 assert obj['image']==sha(p)and obj['camera']==basename and obj['project']==get(root/version/(inst+'_scout.json'))['project']
 return ref(p)
def make(inst,area):
 lib=get(drama/ar.CATALOG)
 b=lib['buildings'][inst];assets={i['id']:i for i in lib['assets']}
 files=[k for k in b['cameras']if lib['environments'][k]['area']==area]
 assert files,(inst,area)
 top=official(inst);space=next(z for z,n in get(drama/ar.SPACES)['nodes'].items()if n.get('site')==top and n.get('area')==area)
 ver=versions()[inst];parent=root/ver
 g,ch,checkpoint,frames,detail=scope(inst,area,ver)
 anchor=ref(drama/'0_research/game_capture/_internal/_internal/s020_s119'/f'ch{ch}/before{checkpoint}.rpg')
 if ver not in ('north01','north02','dress02','dress04','banks01','banks03','marsh01',''):
  grid=get(root/'traversal'/g/'survey.json')
  assert grid['sha']==anchor['sha256'] and grid['checkpoint'].endswith(f'ch{ch}/before{checkpoint}.rpg'),(inst,g,ch,checkpoint)
 project=ref(parent/(inst+'.blend'))
 layout=ref(parent/(inst+'_map.json'))
 assert project['sha256']==b['blender']['sha256'] and layout['sha256']==b['layout']['sha256']
 tech=parent/(inst+'_technical.json');a=get(tech)
 assert not a['issues']and 'cast'in a and a['project']==project['sha256']
 measure=dict(survey=ref(root/'traversal'/g/'survey.json'),evaluation=ref(parent/(inst+'_evaluation.json')),section=('entrance'if area=='stonegate'else'interior')if top=='shuiyue'else area)
 allcards={}
 for card in files:
  e=lib['environments'][card];st=e if e['instance']==inst else e['variants'][inst]
  refs={}
  for v,proof in st['views'].items():
   record=assets[proof['id']];path=Path(record['path'])
   assert sha(path)==proof['sha256']and record.get('photo')
   refs[v]=ref(path)
  allcards[card]=dict(url=url(e['deck'],dict(id=card,instance=inst)),views=refs,comparisons={labels[v]:source(ver,inst,b['cameras'][card].removesuffix('_front')+'_'+v)for v in directions})
 state=dict(space=space,instance=inst,checkpoint=anchor,chapter=ch,before=checkpoint,project=project,layout=layout,technical=ref(tech),measurements=measure,details={t:source(ver,inst,t)for t in detail},cameras=allcards,levels=ref(parent/'lod'/inst/'inspection.json'))
 outfile=root/'kits'/'v2';outfile.mkdir(exist_ok=True,parents=True)
 path=outfile/(inst+'_'+area+'.json')
 if path.exists() and get(path)!=state:
  path=outfile/(inst+'_'+area+'_'+ver+'.json')
 if path.exists():
  if get(path)!=state:raise FileExistsError('禁止覆盖已冻结的该版清单 '+str(path))
 else:dump(path,state)
 print(address(path),len(allcards),flush=True);return state
if __name__=='__main__':
 inst,*areas=sys.argv[1:]
 for area in areas or sorted({reg['environments'][t]['area']for t in members(inst)}):make(inst,area)

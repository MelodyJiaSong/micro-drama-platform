"""将当前六处实景工程、视图和实走记录投影到仓库的正式目录。"""
from candidate import *
import where
from bundles import scope
from tools import environment_review as er
from ledger import versions
from collections import defaultdict
areas={
 'lotus':([2,-24,3.5],[43,54,23]),
 'lotus.courtyard':([2,-10,2.8],[30,19,14]),
 'lotus.lotuslake':([3.54,-28.8,2.8],[33,36.4,16]),
 'tomb':([0,20,3.5],[37,57,18]),
 'island':([-15,-105,5],[160,273,58]),
 'island.landing':([-33.7,-199,2],[41,48,20]),
 'island.path':([-33.7,-149,3],[45,74,31]),
 'island.forest':([-16,-49,3],[94,66,31]),
 'island.willow':([4,-66,2.5],[23,20,22]),
 'maze':([-37,-91,2.5],[92,70,19]),
 'maze.mazestart':([-33.67,-113,1.8],[14,16,10]),
 'maze.mazepost':([-36,-89,1.8],[85,64,15]),
 'maze.mazeleaf':([-36,-88,1.8],[85,64,15]),
 'maze.guardianward':([-36,-89,1.8],[85,64,15]),
 'mercy':([-65.085,-75.16,2],[14.8,15.6,14])}
notes={
 'lotus':('从桃林北端沿石桥通往水月宫。桥两端均有石立像。','两岸用实物定位，按人物步幅和桥栏推断高度。','莲池水面、桥身、栏杆、桥头和双向立像在同一工程。','场景 17 与 20，两岸分别复走，图间以桥身对接。'),
 'lotus.courtyard':('桥北端两侧立像，路向西北偏折，前方宫门。','留双人错肩的行走区，东西环宫道路互通。','台脚、石栏、青砾、灌丛与石门同一原点。','场景 20。宫前开地没有另加牌坊或一层门楼。'),
 'lotus.lotuslake':('石栏连续，桥边是水与莲叶，桥沟直通南岸。','保留近水与桥头高低视线，栏杆高度为真人尺度推定。','连续踏面下有桥墩和错缝基石，莲心和根茎细分。','场景 17、20。桥下支承和水深为物理推断。'),
 'tomb':('灵月旧墓在北面林间。安葬后其西侧另见七处覆土。','保留东西两道入口，低碑朝向墓道，丧后无新建筑。','旧墓、旁侧草地及两条绕行路线均连续。新冢分组只在安葬后显示。','实走场景 20 的首访及安葬后状态。土坡、草高、碑材和石面刻深为推断。'),
 'island':('南岸登陆经山口到浮叶水阵，出北桥是桃林。','按原作换图点接入同一可浏览空间，远山与不可见海路为推断。','地形、海湾、山径、阵台、花林、池岸、长桥、水月宫与后园均在岛屿总装。','地图 15 至 21。图间的真实地理距离无唯一解，统一米制比对入口。'),
 'island.landing':('海岸石岸临船，林道向北。','保留双人落脚和携物空间。','海面、系船与岸坡接到同一入口。','图 15。船体水线以真人上岸比例推断。'),
 'island.path':('从岸上进入山口，通往南堤。','优先沿原版可走格，保留山石遮挡。','山路实面和岭脚坡岸接在同一标高。','图 16。坡度和山高为美术推断。'),
 'island.forest':('桃林穿行经过数处池岸，既可转入林间小径，也可继续到北岸。','复核桃树、桩和绕行路径，树冠高和坡度为推断。','林间路径、桃树、转角和临水地形可从两侧观察。','图 17。以实走地图和原版地表单元核对可达点。'),
 'island.willow':('池岸有树桩，衣物与取衣后分开。','留出藏身、走近和观察池畔的距离。','岸上植被、池水、旧树桩与可见衣物分层。','图 17。衣物布纹、高低和遮挡为实景推断。'),
 'maze':('荷叶、桥段与石柱连通各阵台，六处守像外另有水中观音。','每格以实走落点换算，接驳叶跳转不标成步行。','石梁、浮叶、独立阵台、北堤与按状态抬升的柱列。','场景 18 与 19。水深、柱腿构造及传动方式属推断。'),
 'maze.mazestart':('阵前有石堤，入阵后向北。','以入口与山道落点为准，低栏和石缝依实尺处理。','逐段桥板下有连续承重石梁。','实走入阵。水下基础为推断。'),
 'maze.mazepost':('四格阵眼北方的石柱在触发后升起成路。','校验六像消失及升柱两状态的先后关系。','柱顶、分段石轴、踏板与正北桥口成组。','场景 18、19 实走，柱距按地表格位换算。'),
 'maze.mazeleaf':('褐色浮叶可将人送到另一处，普通叶承接步行。','实机跨水转换以起止格记录。','按实走分绿叶、单向抵达的橄榄褐叶、可出渡的赭叶，莲花沿叶间布置。','实机实走和渡叶表，未将过水动画当连续地面。'),
 'maze.guardianward':('六尊分立各方，破除后踏台仍在。','保留绕像接近和转身余量。','按守像落点及对应台座排列，破阵状态去除六像。','场景 18。像背纹饰及石梁厚度为推断。'),
 'mercy':('阵中另有莲座立像，不随六尊一起消失。','保留立像轮廓、环湖观察位与最近落脚点。','八角台、莲座、立像和湖面在同一空间。','场景 18 与 19。背面衣纹、被水遮挡部分为推断。')}
mats={
 'courtyard':['花岗石栏','刻石莲座','风化石像','湿砾和林缘低草','宫门青石墙'],
 'lotuslake':['莲叶蜡面','灰白桥面石','湿石桥墩','浅绿莲池','白莲与浅金蕊'],
 'tomb':['浅灰刻石','深褐覆土','细碎青砾','墓前枯草和坡根','树皮与湿苔'],
 'landing':['湿木板','礁岸砂砾','近岸海水','蕨叶与林根'],
 'path':['风化山石','林缘苔斑','土坡与青石小路','湿枝皮'],
 'forest':['粉白桃花','桃木树皮','根边散石','草岸和溪水'],
 'willow':['树桩旧皮','灰褐截面','池水与水草','道路青砾'],
 'mazestart':['烟青铺板','近水暗石','浸水压边','叶背与莲花'],
 'mazepost':['石柱白顶','湿石柱身','阵台苔斑','踏板边线','浅绿倒影'],
 'mazeleaf':['薄叶蜡层','金褐接驳叶','根茎与叶脉','湿石桥面'],
 'guardianward':['青灰武士石雕','踏方与错缝石台','积水苔斑','石缘暗线'],
 'mercy':['潮湿石雕','莲台包石','八角石座','湖面碎光']}
def select_anchor(items,part,stem):
 for ob,info in items.items():
  if info['part']==part and ob.startswith(stem):return ob
 raise KeyError((part,stem))
def choose_landmarks(k,z,a):
 out={}
 def choose(key,part,stem,center=False):
  n=select_anchor(a['items'],part,stem)
  point=a['items'][n]['center'if center else'position']
  out[key]=[n,*[round(v,6)for v in point]]
 if z=='tomb':
  for label,name in [('旧墓覆土','覆土'),('旧碑','矮碑'),('阴刻碑文','墓碑阴文')]:choose(label,'tomb.grave0',name)
  choose('东回转口','tomb.soil','东回转草径');choose('西回转口','tomb.soil','西回转草径')
  for i in range(1,8 if k=='tomb_after'else 1):
   choose('新冢'+str(i),'tomb.grave'+str(i),'覆土');choose('新碑'+str(i),'tomb.grave'+str(i),'矮碑')
 elif z=='courtyard':
  choose('桥北立像甲','stonegate.avenue0','莲座底');choose('桥北立像乙','stonegate.avenue1','莲座底')
  choose('栏头','stonegate.bridge','石栏望柱');choose('桥面','stonegate.bridge','桥面整石');choose('宫门石过梁','stonegate.doors','正门槛 · 石过梁')
 elif z=='lotuslake':
  for label,name in [('望柱','石栏望柱'),('桥身','桥身续石'),('石墩顶','桥墩压顶')]:choose(label,'lotus.span',name)
  choose('南埠','lotus.landing','石埠面');choose('桥南莲台','lotus.landing','莲座底');choose('池中莲心','lotus.nymphaea','莲心')
 else:
  from riverinfo import landmarks
  return landmarks(k,z,a)
 return out
def mapfile(dest,k,a,m):
 doc={};assert a['scene']==k
 for card,prefix in where.positions(k).items():
  zone=reg['environments'][card]['area']
  material=mats[zone][:]
  if k=='island_robe':material+=['月白纱衣与靛青披帛']
  if k=='maze_six'and zone=='guardianward':material=['踏方与错缝石台','积水苔斑','湿石梁']
  pos=choose_landmarks(k,zone,a)
  view={v:a['cameras'][prefix+'_'+v]for v in directions}
  view['default']=view['front']
  assert len(pos)>=3
  doc[card]=dict(anchors=pos,room=zone,materials=material,views=view)
 writeonce(dest,doc)
 return doc
def evidence(base,k,m,t,path):
 allzones={reg['environments'][c]['area']for c in members(k)}
 out=dict(site=k,project=m['project'],layout=sha(path),mesh=sha(base/(k+'_technical.json')),issues=t['issues'])
 for area in allzones:
  gridname,ch,cp,_,details=scope(k,area,base.name)
  route=root/'traversal'/gridname/'survey.json'
  pts,blocked=er.check_grid(get(route))
  number=sum((i+1,j)in pts for i,j in pts)+sum((i,j+1)in pts for i,j in pts)
  names={'courtyard':['长桥','长桥至殿'],'lotuslake':['长桥','荷花池北岸'],'tomb':['墓地后园','东墓道','西墓道'],'landing':['登陆'],'path':['山口'],'forest':['地图17'],'willow':['地图17'],'mercy':['步梁与浮叶','上下渡叶']}.get(area,['步梁与浮叶','上下渡叶'])
  if k=='maze_open':names=names+['升柱']
  if '十九图落点' in m:
   assert k=='maze_open' and t['开路复测']['lids']==45 and not t['开路复测']['intersections']
   assert {tuple(v)for v in m['十九图落点']['cell']}==set(pts)
   names=['开路全域','开路逐格','升柱']
  tests=[p for p in t['survey']if p['name']in names]
  assert {p['name']for p in tests}==set(names) and not any(p['events']for p in tests),str(names)
  out[area]=dict(grid=sha(route),chapter=ch,before=cp,standing=len(pts),neighbours=number,blocked=len(blocked),tested=[p['name']for p in tests],sampled=sum(p['samples']for p in tests),projection=sha(base/(k+'_scout.json')))
  assert out[area]['sampled']>0
  if base.name not in ('banks01','banks03','marsh01','marsh06','marsh07'):
   survey=get(route)
   savefile=drama/survey['checkpoint']
   assert survey['sha']==sha(savefile) and survey['checkpoint'].endswith(f'ch{ch}/before{cp}.rpg'),(k,area,cp)
   out[area]['checkpoint']=ref(savefile)
   out[area]['map']=survey['map']
   if area=='lotuslake':out[area]['southBank']=ref(root/'traversal/other_bank/survey.json')
   if area=='mercy':
    out[area]['east']=m['莲台叶路']
    out[area]['inscription']=m['东来题字']
    out[area]['test']=t['刻字与步位']
   if area=='landing':out[area]['泊位']=m['泊位']
   if '湖岸复原' in m:out[area]['临岸与接驳']=t['临岸与接驳']
   if '十九图落点' in m:out[area]['开路复测']=t['开路复测']
   if area=='forest':out[area]['修整']=m['花枝实测']
   if area=='willow':out[area]['布料与桩']=m['搭衣量测']
  if '桥梁接点'in m and area=='lotuslake':
   out[area].update(石梁承接=t['石梁复测'],花叶投影=t['莲心投影'],睡莲定位=m['花心机位'])
  if '双护像基座旁'in m and area=='courtyard':
   out[area].update(花叶=m['宫门山茶'],移栽=m['双护像基座旁'],四像=m['造像细节'])
  if '北院承台'in m and area=='tomb':
   assert sum(a['stations'] for a in t['北院承台'].values())==244
   out[area]['北院承台']=t['北院承台']
  if '后园阻挡' in m and area=='tomb':
   assert len(t['实机阻挡'])==9 and t['西墓道直线反例']['events']
   assert {n['name']for n in t['survey']if n['name'].startswith('西墓道')and not n['events']}=={'西墓道','西墓道北绕'}
   out[area].update(停步=t['实机阻挡'],绕路=t['西行折线'],直线被树阻=t['西墓道直线反例'],草坡=m['覆土地被'])
  if '林岸雨后'in m and area=='forest':out[area]['引桥与林间']=m['林岸雨后']
  if '水阵接驳表'in m:
   ford=m['水阵接驳表']
   assert not t['叶心水位']['miss'] and t['叶心水位']['samples']==len(ford['cells'])
   assert t['渡点核对']['pads']==ford['count']
   out[area].update(叶心水位=t['叶心水位'],渡点核对=t['渡点核对'])
   if area in ('mazeleaf','mercy'):
    out[area]['水阵接驳表']=ford
    out[area]['莲台叶路']=m['莲台叶路']
    out[area]['东来题字']=m['东来题字']
   if area=='mazeleaf':
    assert set(details)>={'arrays_start206','arrays_upper206'}
    assert all(m['cameras'][a]['span'] for a in ('arrays_start206','arrays_upper206'))
    out[area]['等角核验']=m['206核对点']
  if area=='tomb':
   assert len(m['mounds'])==(8 if k=='tomb_after'else 1)
   out[area]['graveOrigins']=m['mounds']
 writeonce(base/(k+'_evaluation.json'),out)
 return out
descriptions={'lotus':'首访 · 莲池长桥','tomb':'首访 · 仅灵月旧墓','tomb_after':'安葬后 · 七座新冢','island':'全岛 · 通路与常态','island_robe':'初至池畔 · 衣物在岸','maze':'初入 · 六像尚在','maze_six':'已破六像 · 水桩未升','maze_open':'机关触发 · 水桩升起','mercy':'水中莲台 · 观音独立'}
def collect(version,instances,commit=False,targets=None):
 targets=targets or {}
 ed=Editing(version+'_'+'_'.join(instances),instances)
 bases=list(dict.fromkeys(official(i)for i in instances))
 coords={'isles':north.origin['isles'],**{k:v for k,v in areas.items()if ed.nodes[k].get('site')in bases}}
 ed.locate(coords,notes)
 for home in bases:
  siblings=[k for k in instances if official(k)==home]
  assert home in siblings and set(ed.nodes[home]['states']).issubset(siblings)
  for k in siblings:
   base=root/targets.get(k,version)
   a=get(base/(k+'_anchors.json'));m=get(base/(k+'_scout.json'));t=get(base/(k+'_technical.json'))
   assert a['project']==m['project']==t['project'] and not t['issues'],(k,t['issues'])
   result=base/(k+'_map.json')
   doc=mapfile(result,k,a,m)
   check=evidence(base,k,m,t,result)
   cams={c:o+'_front'for c,o in where.positions(k).items()}
   limits=notes[home][3]+'静态替身仅测通行、视线和站位，复杂动作留待下游。'
   if home=='maze':limits+='渡叶以实机转移的两端表示，不能沿水面直走。'
   ed.package(k,base,cams,doc,result,descriptions[k],limits,ed.projects.get(home)if k!=home else None)
   for n in coords:
    node=ed.nodes[n]
    if node.get('site')!=home or not node.get('area'):continue
    zone=node['area'];prefix={'tomb':'11 ·','lotuslake':'10 ·','courtyard':'03 ·','landing':'13','path':'13','forest':'12 ·','willow':'12 ·','mazepost':'13C','mazeleaf':'13C','mazestart':'13C','guardianward':'13C','mercy':'13'}.get(zone)
    match=[name for name in a['collections']if name.startswith(prefix)]
    if home in ('island','maze','mercy'):
     from riverinfo import collection
     match=[collection(zone,a)]
    assert len(match)==1 and match[0]in a['collections'],(zone,match)
    node.setdefault('collections',{})[k]=match[0]
  if home=='lotus':
   # Width and height are the measured passing envelope, not the edge-to-edge stonework.
   proof=root/'measurements'/(version+'_northspan.json')
   records=get(root/version/'lotus_technical.json')
   r=next(p for p in records['survey']if p['name']=='长桥至殿')
   assert not r['events']and r['radius']==.323
   writeonce(proof,dict(project=records['project'],technical=ref(root/version/'lotus_technical.json'),survey=r,point=[3.54,-13.321,0],note='量取通过的人体肩宽与检测高度，不是物理栏间宽度。东西各侧余量另测。'))
   loc=ed.add(proof,'bridge','lotus','长桥北端 · 到宫门的连续通行实测',[ed.projects['lotus']])
   ed.passage('lotus.courtyard','lotus.lotuslake','路',[3.54,-13.321,0],.646,1.745,loc)
 return ed.finish(commit)
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser()
 p.add_argument('folder');p.add_argument('instances',nargs='+');p.add_argument('--apply',action='store_true')
 p.add_argument('--source',action='append',default=[])
 opt=p.parse_args()
 targets=dict(t.split('=',1)for t in opt.source)
 assert all(k in opt.instances and Path(v).name==v and (root/v).is_dir()for k,v in targets.items())
 collect(opt.folder,opt.instances,opt.apply,targets)
 if opt.apply:
  v=versions()
  v.update({k:targets.get(k,opt.folder) for k in opt.instances})
  dump(root/'deliveries.json',v)

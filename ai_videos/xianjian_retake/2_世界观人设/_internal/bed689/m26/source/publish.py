"""在发布时重读剧库，原实拍条、旧裁切图和审批证据保持不可变。"""
import sys, json, copy
from pathlib import Path
folder=Path(__file__).resolve().parent
sys.path.insert(0,str(folder.parents[2]/'episodes/ep01/_internal/input_completion'))
from base import *
from tools import asset_registry as ar,scene_assets as sa
from tools.service_request import RequestLog
from PIL import Image
R=Path(__file__).resolve().parent.relative_to(root);rev=sys.argv[1];m=R/rev
assert rev in ('m9','m10','m11','m12')
treepath=d/ar.SPACES;surveyfile=d/'_internal/environment_surveys.json';bookfile=art/'_internal/continuity.json'
tree=read(treepath);n=tree['nodes'];survey=read(surveyfile);book=read(bookfile)
cards=next(g['cards'] for g in book['groups']if g['id']=='sets')
files={regpath:reg,treepath:tree,sel:doc,surveyfile:survey,bookfile:book}
initial={f:sha(f) for f in files}
assert all(read(f)==data for f,data in files.items())
def link(a):return {k:a[k]for k in ('id','version','sha256')}
def put(id,path,subject,title,kind,sources,status='candidate',**more):
 assert id not in assets,id
 row=dict(id=id,version='117',sha256=sha(path),title=title,subject=subject,kind=kind,category='背景',status=status,slot=kind if kind!='image' else 'alternate',path=path.as_posix(),sources=sources,**more)
 assets[id]=row;reg['assets'].append(row)
 return link(row)
events=ar.photo_events(RequestLog((R/'photos/v3/front.png').resolve()).path)
requests={Path(v['request']['target']):i for i,v in events.items()if v.get('request',{}).get('target') and v.get('result',{}).get('response',{}).get('returncode')==0}
labels=['正向','反向','侧向','广角空间总览','俯视布局']
photos={"bed":["photos/v3/front.png","photos/v5/reverse.png","photos/v7/side.png","photos/v4/wide.png","photos/v4/plan.png"],"store":["photos/store2/front.png","photos/store3/reverse.png","photos/store3/side.png","photos/store2/wide.png","photos/store4/plan.png"]}
observations={'bed':('逍遥卧房','客栈二层东间','从南侧红格扇入室，西北是矮榻，东北是书案。西墙沿线有角柜、低格盘、矮凳、三屉柜和两幅立轴。长短书架分列东南，床脚暗口下接柴房。','保留中央空地、两排书架间通道和暗口。低格盘无棋子，实机未确认其用途。按开场镜头加草席、圆枕、褶皱麻衾、木剑和手巾，扩大北墙两组格窗。','以实机一步约 0.50 米换算，布景外廓 7.50 × 6.50 米。扩窗、木舌和拉销为拍摄设计。','G001 · 起床与出房，G065 至 G067 · 竖杆和暗口。','杉木楼板 暗褐木梁 朱色窗棂 亚麻 草席 旧铜 青釉 白瓷'),
'store':('一楼柴房','客栈一层东侧','由南侧格扇入内，西墙分两组酒坛，西北柴垛可攀，东墙靠柴，灰砖地上留有中央通道。踩上高垛后，竖杆直达逍遥卧房。','重建两侧柴垛、分别八只与三只酒坛、两只箍桶和北墙两组窗。灰褐方物只据轮廓和阻挡定位，交互没有显示名称。','布景外廓约 5.42 × 7.00 米。游戏使用换图和自动登垛，两轴按剧情路线适配，台阶和搁脚木为拍摄设计。','G065 · 由柴堆抓杆进入卧房。','灰砖 杉木 劈柴 朱色窗格 褐釉陶坛 铁箍')}
routes={'bed':[('床、案与窗','fresh/00'),('立轴和柜','fresh/12'),('书架之间','aisles/06'),('门口与格扇','fresh/32'),('从下层登上来','storeMain/06')],'store':[('柴房入口','storeMain/00'),('西侧酒坛','storeWest/03'),('东侧柴垛','storeMain/04'),('拣视矮方物','storeitem1/04'),('登垛与竖杆','storeMain/05'),('上层出口','storeMain/06')]}
base=reg['buildings']['yuhang'];after=reg['buildings']['yuhang_after'];envs=reg['environments']
assert 'store' not in envs and base['blender']['id']=='inn688_yuhang'
bed=envs['bed'];oldmaster=bed['master']
for old in bed['views'].values(): assets[old['id']]['status']='retired'
assets['bed_detail688']['status']='retired'
base['cameras']['store']='store'
envs['store']={'instance':'yuhang','area':'store','deck':'sets','card':'store','status':'pending'}
layout=read(m/'yuhang_layout.json')
for floor in ('f1','f2'):
 f=n[floor]['placement'];f['origin'][0]=1.25;f['size'][0]=22.5
 for v in n.values():
  if v.get('parent')==floor and v.get('placement'):v['placement']['origin'][0]-=1.25
def frame(x,y,w,h,yaw=0):return dict(origin=[round(x-1.25,4),y,0],yaw=yaw,size=[w,h,3.6])
n['yuhang.bed']['placement']=frame(8.75,2.75,7.50,6.50)
n['yuhang.store']=dict(parent='f1',site='yuhang',kind='房间',area='store',placement=frame(9.79,2.50,5.42,7.00),states={},collections={k:'柴房 · 楼下 / G065' for k in ('yuhang','yuhang_after')})
n['yuhang.lower']['placement']=frame(-7.5,-4,5,4,180)
mods=[];traces={}
for card,imgs in photos.items():
 name,role,seen,built,design,source,materials=observations[card]
 views={}
 for label,src in zip(labels,imgs):
  path=R/src
  with Image.open(path)as im:width,height=im.size
  request=requests[path.resolve()]
  info=dict(provider='codex_imagegen',operation='image_gen',requestId=request,instance='yuhang',view=label,width=width,height=height)
  key='ref689_'+card+'_'+path.stem
  views[label]=put(key,path,card,name+' · '+label,'image',[views['正向']]if views else [],'source',photo=info)
 env=envs[card];env.update(title=name,areaTitle=name,views=views,master=views['正向'],status='pending',simulation='已校准',limitations=design+' 仅供取景和空间预演，动作未作动力仿真。',anchors=list(layout[card]['anchors']),materials=materials.split())
 space='yuhang.'+card
 mod=put(card+'_module689',m/(card+'_module689.blend'),space,name+' · 联动构件','geometry',[])
 mods.append(mod)
 n[space].update(title=name,observed=seen,built=built,design=design,modules=[mod])
 row=next((a for a in cards if a['id']==card),None)
 if row is None:row={'id':card};cards.insert(next(i for i,a in enumerate(cards)if a['id']=='bed')+1,row)
 game=[dict(label=a,path=(R/'game'/(b+'.png')).as_posix()) for a,b in routes[card]]
 traces[card]=[dict(**a,sha256=sha(Path(a['path']))) for a in game]
 row.update(name=name,role=role,summary=seen+' '+built,evidence=source+' '+design,images=[{'label':name+' · '+label,'path':assets[v['id']]['path']}for label,v in views.items()],sources=game)
projects=[];proofs=[]
for k in ('yuhang','yuhang_after'):
 b=reg['buildings'][k];previous=b['blender'];old=assets[previous['id']]
 oldplan=b['layout'];planasset=assets[oldplan['id']]
 title=b['title']+' · '+b['state']
 states={card:(envs[card]if envs[card]['instance']==k else envs[card]['variants'][k])for card in b['cameras']}
 masters=[]
 for target in states.values():
  if target['master'] not in masters: masters.append(target['master'])
 blend=put('inn689_'+k,m/(k+'_689.blend'),k,title,'geometry',[previous,*masters,*mods])
 projects.append(blend)
 plan=put('plan689_'+k,m/(k+'_layout.json'),k,title+' · 布局','plan',[blend,oldplan])
 old['status']=planasset['status']='retired'
 b.update(blender=blend,layout=plan)
 spatial=n['yuhang']['states'][k]
 levels={'LOD0':blend}
 ld=read(m/'lod'/(k+'.json'));assert ld['source']==blend['sha256']
 for entry in ld['levels']:
  i='LOD'+str(entry['level'])
  lvl=put('lod689_'+k+'_'+i,m/'lod'/(k+'_'+i+'.glb'),k,title+' · '+i,'geometry',[blend])
  assert lvl['sha256']==entry['sha256']and entry['maxError']<.001
  levels[i]=lvl
 proof=put('lod689_'+k,m/'lod'/(k+'.json'),k,title+' · 轻量模型回读','plan',list(levels.values()))
 spatial.update(project=blend,lod=levels,evidence=proof)
 checks=read(m/(k+'_measure.json'));sweep=read(m/(k+'_clearance.json'))
 assert blend['sha256']==checks['project']==sweep['project']and checks['layout']==plan['sha256']
 assert not (checks['issues'] or sweep['contactErrors'] or sweep['examples'])
 assert sorted(x[2] for x in checks['library']if x[1])==sorted(x['sha256']for x in mods)
 for suffix,text in [('measure','走位与开合'),('clearance','攀爬净空')]:
  proofs.append(put(suffix+'689_'+k,m/(k+'_'+suffix+'.json'),k,title+' · '+text,'plan',[blend,plan,*mods]))
 for c,env in states.items():
  env.update(blender=blend,layout=plan)
  key=k+'/'+c
  if c in observations:
   a=observations[c]
   survey[key]=dict(hash=blend['sha256'],note=a[2]+' '+a[4],files=traces[c])
  elif key in survey:
   survey[key]['hash']=blend['sha256']
   if c=='sickbed':survey[key]['note']='G023、G051 与 G082 至 G084 均可见灰砖地和帐床。现有楼层定位和陈设待复走，禁止用旧图代替。'
   elif c=='lower':survey[key]['note']='随柴房接入迁至西南侧，房间的实机身份和定装照尚待核对。'
# 共同祖先为客栈主楼，在室内局部坐标校准，街道和镇区坐标不猜填。
pt=dict(start='yuhang.bed',end='yuhang.store',kind='通道',frame='main',startPoint=[-1.0,2.45,-1.8],endPoint=[-2.04,2.70,1.8],width=.90,height=1.)
passage=m/'hatch_alignment.json'
payload=dict(**pt,axis='Z',origin=[7.75,5.20,3.60],projects=projects,checks=proofs)
if not passage.exists():save(passage,payload)
assert read(passage)==payload
pt['evidence']=put('through689',passage,'yuhang','逍遥卧房至柴房 · 竖向开口','plan',[*projects,*proofs])
tree['passages'].append(pt)
audit=[]
def bind(key,ids,home,reason):
 sc=scenes[key];f=ep/'_internal/scene_shots'/sc['sheet']
 if f not in files:
  initial[f]=sha(f);assert sc['sha256']==initial[f]
 z=files.get(f) or read(f)
 binding=sc['stage']
 for a in sc['shots']:
  sid=a['id']
  if sid in sc['cuts']:binding=sc['cuts'][sid]
  if int(sid[2:]) not in ids:continue
  current=envs[home];state=current if current['instance']==binding['instance']else current['variants'][binding['instance']]
  use=a['environment'];old=use['home'];assert not use.get('production')
  audit.append(dict(key=key+'_'+sid,initial=old,now=home,basis=reason,originalPlate=use['plate'],originalSource=use['source']))
  use.update(home=home,master=state['master'])
  # 仅更换空间指针，不篡改已出片素材、旧图源、创作记录及历史审批。
  for variant in z.get('variants',[]):
   row=next((q for q in variant['shots'] if q['id']==sid),None)
   if not row:continue
   for ref in row.get('references',[]):
    if ref.get('role')=='空间参考':
     ref.update(name=current['title'],path=assets[state['master']['id']]['path'])
     files[f]=z
scenes['ep07_s6']['cuts']['st2']={'instance':'yuhang','blender':base['blender']}
for sc in scenes.values():
 for use in [sc['stage'],*sc.get('cuts',{}).values()]:
  use['blender']=reg['buildings'][use['instance']]['blender']
bind('ep01_s1',range(19,48),'bed','G001 · 卧房实景与逐镜复看，视线俯入暗板的镜头仍在卧房取景')
bind('ep01_s2',[2,7],'loft','出房沿二层回廊，背靠栏杆、楼梯和红门')
bind('ep01_s4',[1,18],'west','客房窗边与撤酒，房内桌边动作连贯')
bind('ep02_s19',[2],'loft','本剧分镜与已拍条在木栏楼廊偷听，延续到 st3')
bind('ep05_s12',[2],'bed','本剧从床上方看暗道，G065 上端开口')
bind('ep05_s13',range(1,6),'bed','G065 · 柴房通道出口与麻袋在开场卧房，靠西墙')
bind('ep05_s14',range(1,5),'bed','G066 与 G067 · 同一书架、矮床、门和暗口')
bind('ep06_s1',range(1,4),'bed','G067 · 麻袋与暗道，接上场')
bind('ep07_s6',[1],'hall','G079 · 打斗后大堂')
bind('ep07_s6',[2],'west','G079 · 楼上独立客房。走廊西门 u123，逍遥卧房东门 u143，使用西客房布景')
bind('ep07_s7',range(1,5),'loft','G080、G081 · 摄影机在二层门外，望向客房门槛')
for part,count in ((9,3),(10,2),(11,3)):
 bind('ep07_s'+str(part),range(1,count+1),'sickbed','G082 至 G084 与 G023 · 同一灰砖地卧房、三屉柜与帐床')
bind('ep07_s11',[4],'inn','出门沿石街远去，门口取景，接下场')
bind('ep07_s11',[5],'hall','大娘扶住柜台')
bind('ep07_s12',range(1,7),'inn','G085 与分镜 · 门外读信，st7 改回从门内拍')
def encode(x):return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode('utf8')
for key,sc in scenes.items():
 f=ep/'_internal/scene_shots'/sc['sheet']
 if f in files:sc['sha256']=hashlib.sha256(encode(files[f])).hexdigest()
r=ar.Registry.model_validate(reg);q=sa.EpisodeAssets.model_validate(doc)
r._spatial=ar.SpatialCatalog.model_validate(tree);r._space_ids=r._spatial.validate_assets(r)
for a in r.assets:
 if a.version=='117':ar.verify_file(root,a)
coverage=[sa.shot_space(r,sc,shot)for sc in q.scenes.values()for shot in sc.shots]
assert len(coverage)==885 and all(coverage)and coverage.count('yuhang.bed')==42
assert all(initial[f]==sha(f)for f in files)
print('scenes, shots, new owners, checked references:',len(scenes),len(coverage),sum(x['initial']!=x['now']for x in audit),len(audit))
print(collections.Counter(k for k in coverage if k.startswith('yuhang.')))
save(m/'shot_changes.json',audit)
if '--apply' in sys.argv:
 backup=R/('before_'+rev)
 backup.mkdir(exist_ok=False);(backup/'.gitignore').write_text('*\n','utf8')
 for f in files:(backup/f.name).write_bytes(f.read_bytes())
 swapped=[]
 def atomic(f,v):
  t=f.with_name(f.name+'.swap689')
  with t.open('xb')as out:out.write(v)
  t.replace(f)
 try:
  for f,data in files.items():
   assert sha(f)==initial[f],f
   atomic(f,encode(data));swapped.append(f)
  loaded=ar.registry(d);fresh=sa.load(ep)
  for key,sc in fresh.scenes.items():
   sa.check_sheet(ep,key,sc)
   for shot in sc.shots:sa.shot_space(loaded,sc,shot)
  save(backup/'files.json',{f.as_posix():[initial[f],sha(f)] for f in files})
  print('COMMITTED TO DISK',len(files))
 except BaseException:
  for f in reversed(swapped):
   if f.read_bytes()==encode(files[f]):atomic(f,(backup/f.name).read_bytes())
  raise

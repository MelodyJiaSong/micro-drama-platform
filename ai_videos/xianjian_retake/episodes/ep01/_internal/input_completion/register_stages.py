from base import *
from tools.asset_registry import Registry,fingerprint
from tools.scene_assets import EpisodeAssets,action_type
S=art/'_internal/stages'
from collections import Counter
start=(sha(regpath),sha(sel))
def link(a):return {k:a[k] for k in ('id','version','sha256')}
reg['assets']=[a for a in reg['assets'] if not a['id'].startswith(('space03_','building_','look02_')) or a['id'] in ('look02_yuhang_blend','look02_shuiyue_blend')]
reg['buildings']={}
def add(file,tag,kind,sources,subject,title):
 a=dict(id='space03_'+tag,version='03',sha256=sha(file),category='背景',subject=subject,title=title,kind=kind,
   slot=kind if kind in ('geometry','plan') else 'alternate',status='candidate',path=file.as_posix(),sources=sources)
 reg['assets'].append(a)
 return link(a)
# Base files under look/ are the two existing detailed sets.
names=dict(shuiyue='水月宫',yuhang='余杭客栈',port='余杭河港与沿街摊位',lin='林家堡',ding='丁家田宅',sustreet='苏州街市与擂台',lotus='水月宫外长桥',maze='荷叶迷宫',island='仙灵岛林岸',general='将军冢',cavern='隐龙窟',han='韩医仙家',baihe='白河村',shore='河口民居')
angles={'正向':'front','反向':'reverse','侧向':'side','广角空间总览':'wide','俯视布局':'plan'}
seen=set()
for path in sorted(S.glob('*/map.json')):
 f=path.parent;k=f.name
 data=read(path)
 instance=k
 title=names.get(k,reg['environments'][next(iter(data))]['title'])
 src=[reg['environments'][card]['master'] for card in data]
 if k in ('shuiyue','yuhang'):
  blend=link(assets['look02_'+k+'_blend'])
 else:
  blend=add(f/(k+'.blend'),k+'_blend','geometry',src,k,title+' · 空间推定')
 layout=add(path,k+'_layout','plan',[blend],k,title+' · 米制锚点与相机')
 cameras={}
 for card,room in data.items():
  assert card not in seen
  seen.add(card)
  env=reg['environments'][card]
  cameras[card]=card if k in ('shuiyue','yuhang') else room['views']['front']['camera']
  views={n:add(f/(card+'_'+name+'.png'),card+'_'+name,'image',[env['master'],blend,layout],card,env['title']+' · 空间校核 · '+n) for n,name in angles.items()}
  labels=dict(stone='青石',edge='边石',slate='板岩',bronze='青铜',darkwood='深木',plank='木板',paving='铺石',gold='鎏金',red='红毯',brocade='织锦',timber='木材',white='白石',water='水面',fire='烛光',beam='木梁',sand='砂石',wood='木材',oak='橡木')
  env.update(blender=blend,instance=instance,layout=layout,views=views,simulation='粗模',status='pending',
      materials=list(dict.fromkeys(env['materials']+[labels.get(m,m) for m in room['materials'] if m]))[:9],
      anchors=list(dict.fromkeys(list(room['anchors'])+env['anchors']))[:16],
      limitations='照片与多机位建模，遮挡面及尺寸仍待校准。' if k in ('shuiyue','yuhang') else '根据参考构图推定尺度和遮挡区域，仅供空间预演，待实景与美术复核。')
  env.pop('inspection',None)
 reg['buildings'][instance]=dict(site=k,title=title,state='基准',layout=layout,blender=blend,cameras=cameras)
assert seen==set(reg['environments'])
stats=Counter();splits={}
for key,sc in doc['scenes'].items():
 sheet=read(ep/'_internal/scene_shots'/sc['sheet'])
 frames=sheet.get('variants',[sheet])[0]['shots']
 sites=[]
 for row,frame in zip(sc['shots'],frames,strict=True):
  site=reg['environments'][row['environment']['home']]['instance']
  sites.append(site)
  row.update(productionKey=key+'_'+row['id'],actionType=action_type(row['title']+' '+str(frame.get('detail',''))))
  stats[row['actionType']]+=1
 site=sites[0]
 sc['stage']=dict(instance=site,blender=reg['buildings'][site]['blender'])
 if len(set(sites))>1:splits[key]=[(row['id'],name) for row,name in zip(sc['shots'],sites) if name!=site]
print(len(seen),len(reg['buildings']),stats,len(splits),list(splits))
r=Registry.model_validate(reg);q=EpisodeAssets.model_validate(doc)
p=d/'_internal/asset_acceptance.json';report=read(p)
report['environments']=[dict(id=k,title=v.title,instance=v.instance,complete=False,fingerprint=fingerprint(v),gaps=v.gaps()) for k,v in r.environments.items()]
assert (sha(regpath),sha(sel))==start
save(regpath,reg);save(sel,doc);save(p,report);save(S/'scene_conflicts.json',splits)


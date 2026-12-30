from base import *
from tools import asset_registry as ar,scene_assets as sa
import copy
p=d/ar.SPACES;tree=read(p);n=tree['nodes']
sv=d/'_internal/environment_surveys.json';survey=read(sv)
files=[regpath,p,sel,sv];before=list(map(sha,files))
assert reg==read(regpath) and doc==read(sel)
def item(id,path,subject,title,kind,sources):
 assert id not in assets
 row=dict(id=id,version='116',sha256=sha(path),title=title,subject=subject,kind=kind,category='背景',status='candidate',slot=kind,path=path.as_posix(),sources=sources)
 reg['assets'].append(row)
 return {k:row[k] for k in ('id','version','sha256')}
folder=art/'_internal/instances'
module=item('bed_detail688',folder/'yuhang/bed_detail688.blend','yuhang.bed','窗边棋局与盆景','geometry',[])
n['yuhang.bed'].update(modules=[module],observed='床沿一侧贴木墙。三屉柜上摆一盆绿植，墙上悬竖画，矮凳旁摆棋盘，另一侧有书架。',built='两套实例共用同一份打包的卧房陈设模块，包含三屉柜、铜拉手、青釉盆、兰叶、棋盘与残局、旧账册和竹画。',design='棋盘放在桌角，留出人物起身的落脚处。窗光沿棋子和铜拉手掠过，床尾留暗。')
for k in ['yuhang','yuhang_after']:
 b=reg['buildings'][k];previous=b['blender'];old=assets[previous['id']]
 assert old['version']=='115'
 blend=item('inn688_'+k,folder/k/(k+'_688.blend'),k,b['title']+' · '+b['state'],'geometry',[s for s in old['sources'] if assets[s['id']]['kind']!='geometry']+[previous,module])
 old['status']='retired'
 prev=b['layout'];layout=assets[prev['id']];l=read(Path(layout['path']))
 if k=='yuhang':
  for a,num in [('bed',4),('sickbed',5)]:
   anchor=l[a]['anchors']['帐顶'];anchor[0]='帐顶.00'+str(num);anchor[-1]=6.19
  details={'抽屉柜':['抽屉柜',5.92,5.53,4.08],'小棋盘':['小棋盘',7.035,4,4.482],'兰盆':['兰盆',5.92,5.5,4.64],'挂轴':['挂轴',7.1,2.13,5.28]}
  l['bed']['anchors'].update(details)
  reg['environments']['bed']['anchors'].extend(details)
 lp=folder/k/'layout688.json';save(lp,l)
 plan=item('plan688_'+k,lp,k,b['title']+' · '+b['state']+' · 布局','plan',[blend,prev])
 layout['status']='retired'
 b.update(blender=blend,layout=plan)
 n['yuhang']['states'][k]['project']=blend
 for c in b['cameras']:
  env=reg['environments'][c];state=env if env['instance']==k else env['variants'][k]
  state.update(blender=blend,layout=plan)
  row=survey.get(k+'/'+c)
  if row:
   row['hash']=blend['sha256']
   if c=='bed':row['note']='本轮复走可见屉柜、盆栽、棋盘、竖画。新增的棋局、兰叶、竹画与旧账册为美术设计。'
   if c in ('annex','kitchen','inn','hall','west','middle','lower','loft'):
    row['note']='原取材包含邻室或路线画面，尚未核实同一房间。禁止直接用作对应机位。'
for sc in scenes.values():
 for use in [sc['stage'],*sc.get('cuts',{}).values()]:
  use['blender']=reg['buildings'][use['instance']]['blender']
for k in ['port/town','fruit/fruit','crossing/crossing','shuiyue/clearwell','shuiyue/stonegate','garden/env-14d6faa40c41','shore/shore','temple/temple','tomb/tomb','mount/env-505f776ee6df','mercY/mercy','ding/farm','wildinn/env-27d8a0c029de','lane/lane']:
 if k in survey:survey[k]['note']='原取材为相邻空间或途中画面，无法确认本处细节。请勿作为同机位实证。'
r=ar.Registry.model_validate(reg);q=sa.EpisodeAssets.model_validate(doc)
r._spatial=ar.SpatialCatalog.model_validate(tree);r._space_ids=r._spatial.validate_assets(r)
print(sum(bool(sa.shot_space(r,sc,shot)) for sc in q.scenes.values() for shot in sc.shots))
assert before==list(map(sha,files))
for f in files:save(w/('pre688_'+f.name),read(f))
for f,content in zip(files,[reg,tree,doc,survey]):save(f,content)


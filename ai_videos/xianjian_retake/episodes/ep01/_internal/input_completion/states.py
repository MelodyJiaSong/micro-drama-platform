from base import *
from tools.asset_registry import Registry,fingerprint
from tools.scene_assets import EpisodeAssets,action_type
import copy
S=art/'_internal/stages'
start=sha(regpath),sha(sel)
reg['assets']=[a for a in reg['assets'] if not a['id'].startswith('variant03_')]
for tag,state in [('shuiyue','遇袭后 · 灯倒垫移'),('yuhang','打斗后 · 凳移茶翻')]:
 k=tag+'_after';f=S/k
 def add(name,path,kind,subject,sources):
  a=dict(id='variant03_'+k+'_'+name,version='01',sha256=sha(path),category='背景',subject=subject,title=state+' · '+name,kind=kind,
   slot=kind if kind in ('geometry','plan') else 'alternate',status='candidate',path=path.as_posix(),sources=sources)
  reg['assets'].append(a);return {k:a[k] for k in ['id','version','sha256']}
 parent=reg['buildings'][tag];data=read(f/'map.json')
 blend=add('blend',f/(k+'.blend'),'geometry',k,[parent['blender']]+[reg['environments'][c]['master'] for c in data])
 layout=add('layout',f/'map.json','plan',k,[blend])
 reg['buildings'][k]=dict(site=tag,title=parent['title'],state=state,blender=blend,layout=layout,cameras={c:c for c in data})
 for c in data:
  env=reg['environments'][c];v=copy.deepcopy(env);v.pop('variants',None)
  v.update(instance=k,blender=blend,layout=layout,limitations='按剧本试摆的变化状态，受损范围与道具位置待审。')
  v['views']={angle:add(c+'_'+n,f/(c+'_'+n+'.png'),'image',c,[v['master'],blend,layout]) for angle,n in zip(['正向','反向','侧向','广角空间总览','俯视布局'],['front','reverse','side','wide','plan'])}
  env.setdefault('variants',{})[k]=v
fight={'ep03_s2':range(2,15),'ep03_s3':range(2,15),'ep05_s2':[1,2],'ep05_s6':[4,5],'ep05_s14':[1,2,3],'ep07_s4':range(2,6),'ep07_s5':[2,3],'ep08_s5':[2,3],'ep08_s8':[3,4,5],'ep08_s9':[1],'ep09_s13':[2],'ep10_s5':[5,6,7],'extra_s1':[3],'extra_s2':[4,5,6],'extra_s6':[1,2,5],'extra_s8':[2],'extra_s10':[3,4],'extra_s13':[3,4,5],'extra_s15':[2,3,4,5]}
complexes={'ep01_s1':range(1,20),'ep02_s23':range(1,6),'ep02_s25':[1,2],'ep03_s4':[2,3,6,13,14,15,16,17,21,22,23,30],'ep03_s5':[2,4,6,7,8],'ep03_s6':[6,9,10,11,12,14],'ep03_s7':[2,3,4,8,9,10,11,12,13,15,16],'ep03_s10':range(1,9),'ep08_s6':[1],'extra_s6':[3],'extra_s9':[2,3,7],'extra_s16':[1,6]}
units={};stats=collections.Counter()
for key,sc in scenes.items():
 sheet=read(ep/'_internal/scene_shots'/sc['sheet'])
 frames=sheet.get('variants',[sheet])[0]['shots']
 sc['cuts']={};last=None;units[key]=[]
 for i,(shot,frame) in enumerate(zip(sc['shots'],frames,strict=True),1):
  t=action_type(shot['title']+' '+frame.get('detail',''))
  if i in complexes.get(key,[]):t='复杂动作'
  if i in fight.get(key,[]):t='武打'
  shot['actionType']=t;stats[t]+=1
  card=shot['environment']['home']
  inst=reg['environments'][card]['instance']
  if key in ('ep06_s5','ep06_s6','ep06_s7') and card=='palace':inst='shuiyue_after'
  if key=='ep07_s6' and card in ('loft','hall'):inst='yuhang_after'
  if inst!=last:
   binding=dict(instance=inst,blender=reg['buildings'][inst]['blender'])
   if not last:sc['stage']=binding
   else:sc['cuts'][shot['id']]=binding
   last=inst
   units[key].append(dict(start=shot['id'],instance=inst))
  units[key][-1]['end']=shot['id']
r=Registry.model_validate(reg);q=EpisodeAssets.model_validate(doc)
print(len(r.buildings),sum(map(len,units.values())),stats)
assert start==(sha(regpath),sha(sel))
save(regpath,reg);save(sel,doc);save(S/'scene_conflicts.json',dict(resolution='按连续实例拆分拍摄单元，旧镜号保留',units={k:v for k,v in units.items() if len(v)>1}))


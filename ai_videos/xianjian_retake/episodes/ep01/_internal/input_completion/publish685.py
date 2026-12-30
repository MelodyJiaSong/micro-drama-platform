from base import *
import copy
from tools.asset_registry import Registry,fingerprint
from tools.scene_assets import EpisodeAssets
S=art/'_internal/stages';P=S/'edition04';p=d/'_internal/asset_acceptance.json'
before=[sha(i) for i in (regpath,sel,p)]
assert not any(a.startswith('cine685_') for a in assets)
pins={};proof={};unique=set()
roles=dict(zip(['正向','反向','侧向','广角空间总览','俯视布局'],['front','reverse','side','wide','plan']))
def pin(link,file,id):
 a=copy.deepcopy(assets[link['id']])
 assert a['status']=='candidate' and sha(Path(a['path']))==link['sha256']
 a.update(id='cine685_'+id,version='04' if not id.startswith('island_') else '113',path=file.as_posix(),sha256=sha(file))
 assert a['sha256'] not in unique,file
 unique.add(a['sha256'])
 pins[link['id']]={k:a[k] for k in ('id','version','sha256')}
 return a
def rebind(v):
 if isinstance(v,dict):
  if 'sha256' in v and v.get('id') in pins:v.update(pins[v['id']])
  else:
   for o in v.values():rebind(o)
 if isinstance(v,list):
  for o in v:rebind(o)
for tag,b in reg['buildings'].items():
 folder=P/tag
 engine=pin(b['blender'],folder/(tag+'.blend'),tag+'_blend')
 engine['sources'].append(copy.deepcopy(b['blender']))
 layout=pin(b['layout'],folder/'map.json',tag+'_layout')
 rebind(layout['sources'])
 reg['assets']+= [engine,layout]
 for name in b['cameras']:
  e=reg['environments'][name]
  h=e if e['instance']==tag else e['variants'][tag]
  assert h['status']=='pending'
  proof[tag+'/'+name]=dict(previous=assets[h['views']['广角空间总览']['id']]['path'],hash=engine['sha256'])
  for k,v in h['views'].items():
   nextview=pin(v,folder/(name+'_'+roles[k]+'.png'),tag+'_'+name+'_'+roles[k])
   rebind(nextview['sources']);reg['assets'].append(nextview)
assert len(pins)==591
rebind(reg['environments']);rebind(reg['buildings']);rebind(doc)
r=Registry.model_validate(reg);q=EpisodeAssets.model_validate(doc)
for k,sc in q.scenes.items():
 for shot in sc.shots:
  _,unit=sc.unit(shot.id)
  assert r.environments[shot.environment.home].select(unit.instance).blender==unit.blender
report=read(p)
report['environments']=[dict(id=k,title=v.title,instance=v.instance,complete=False,fingerprint=fingerprint(v),gaps=v.gaps(),
 variants=[dict(instance=b.instance,complete=False,fingerprint=fingerprint(b),gaps=b.gaps()) for b in v.variants.values()]) for k,v in r.environments.items()]
save(S/'candidate.json',reg);save(S/'baseproof.json',proof)
if 'apply' in sys.argv:
 assert before==[sha(i) for i in (regpath,sel,p)]
 for file in regpath,sel,p:save(S/('before685_'+file.name),read(file))
 save(regpath,reg);save(sel,doc);save(p,report)
print(len(pins),len(r.assets))

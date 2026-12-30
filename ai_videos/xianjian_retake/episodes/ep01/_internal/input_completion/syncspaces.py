from base import *
from tools.asset_registry import Registry,fingerprint
from tools.scene_assets import EpisodeAssets
start=sha(regpath),sha(sel)
pins={}
for a in reg['assets']:
 if a['id'].startswith(('space03_','variant03_')):
  assert a['status']=='candidate'
  h=sha(Path(a['path']))
  if a['sha256']!=h:pins[a['id']]=h
def sync(t):
 if isinstance(t,dict):
  if t.get('id') in pins and 'sha256' in t:t['sha256']=pins[t['id']]
  for v in t.values():sync(v)
 if isinstance(t,list):
  for v in t:sync(v)
sync(reg);sync(doc)
for home in reg['environments'].values():
 for v in [home,*home.get('variants',{}).values()]:
  assert v['status']=='pending'
  names={'wax':'蜡烛','patina':'青铜锈色','lacquer':'漆木','fire':'烛火','relief':'石雕','jadeR':'白石','jadeL':'白石','white':'白石','roofing':'瓦面','rock':'石面','sign':'木匾','paper':'窗纸','panel':'木格扇','blue':'蓝布','tile':'陶瓦','gilt':'古铜','taotie':'铜器','tablet':'门匾','shadow':'灰岩','cream':'棉麻','window':'格窗','red':'红毯'}
  v['materials']=list(dict.fromkeys(names.get(m,m) for m in v['materials']))
r=Registry.model_validate(reg);q=EpisodeAssets.model_validate(doc)
p=d/'_internal/asset_acceptance.json';report=read(p)
report['environments']=[dict(id=k,title=v.title,instance=v.instance,complete=False,fingerprint=fingerprint(v),gaps=v.gaps(),
 variants=[dict(instance=b.instance,complete=False,fingerprint=fingerprint(b),gaps=b.gaps()) for b in v.variants.values()]) for k,v in r.environments.items()]
assert start==(sha(regpath),sha(sel))
save(regpath,reg);save(sel,doc);save(p,report)
print('synced',len(pins),len(r.assets))


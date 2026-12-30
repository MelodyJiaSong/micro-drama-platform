from base import *
from tools.asset_registry import Registry,fingerprint
from tools.scene_assets import EpisodeAssets
import copy
S=art/'_internal/stages';P=S/'edition05/tower'
p=d/'_internal/asset_acceptance.json';v=d/'_internal/environment_surveys.json'
start=[sha(f) for f in (regpath,sel,p,v)]
report=read(p);proof=read(v)
tag='tower';b=reg['buildings'][tag];key=next(iter(b['cameras']));e=reg['environments'][key];assert b['blender']['id']=='cine685_tower_blend'
refs={}
def sync(v):
 if isinstance(v,dict):
  if 'sha256' in v and v.get('id') in refs:v.update(refs[v['id']])
  else:
   for x in v.values():sync(x)
 if isinstance(v,list):
  for x in v:sync(x)
for l in [b['blender'],b['layout'],*e['views'].values()]:
 a=copy.deepcopy(assets[l['id']]);f=P/Path(a['path']).name
 a.update(id=a['id'].replace('cine685','snow685'),version='05',path=f.as_posix(),sha256=sha(f))
 sync(a['sources'])
 if a['kind']=='geometry':a['sources'].append(copy.deepcopy(l))
 refs[l['id']]={k:a[k] for k in ('id','version','sha256')};reg['assets'].append(a)
sync(e);sync(b);sync(doc)
e['anchors']=['太极中心','石门','塔心','上台阶','塔刹'];e['materials']=['浅色石壁','青绿琉璃瓦','石台','金属窗饰','霜雪']
r=Registry.model_validate(reg);q=EpisodeAssets.model_validate(doc)
for item in report['environments']:
 if item['id']==key:item.update(fingerprint=fingerprint(r.environments[key]))
proof[tag+'/'+key].update(hash=b['blender']['sha256'],note='实机入口可见八角转折、青瓦、石壁、太极铺地、栏下冰挂和残雪。新版据此调整塔台，远山、塔身层数和高度属设计推定。')
for name,j in [('pill',95),('pillclose',98)]:
 f=S/f'field685/routes/altar/1/{j}.png'
 proof['shuiyue/'+name]['files'][1].update(path=f.as_posix(),sha256=sha(f),label=f'复走 2 · 内殿路线 {j}')
f=d/'0_research/game_capture/_internal/G001/r01/dream2.png'
proof['dream/drealm']['files'][1].update(path=f.as_posix(),sha256=sha(f),label='原采集 G001 · 梦境')
if 'apply' in sys.argv:
 assert start==[sha(f) for f in (regpath,sel,p,v)]
 save(regpath,reg);save(sel,doc);save(p,report);save(v,proof)
print(len(reg['assets']))

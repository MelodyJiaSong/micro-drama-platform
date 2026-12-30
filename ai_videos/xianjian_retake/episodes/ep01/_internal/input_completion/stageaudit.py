from base import *
from tools import scene_assets,seedance_audit
from tools.asset_registry import registry,verify_file,fingerprint
from PIL import Image,ImageStat
r=registry(d);q=scene_assets.load(ep)
all_hash=set();dim=[]
for a in r.assets:verify_file(root,a)
for card,e in r.environments.items():
 for env in [e,*e.variants.values()]:
  assert len(env.views)==5
  for name,link in env.views.items():
   f=Path(assets[link.id]['path'])
   assert link.sha256 not in all_hash, f
   all_hash.add(link.sha256)
   with Image.open(f) as im:
    im.load()
    assert im.size==(960,540)
    dev=ImageStat.Stat(im.convert('L')).stddev[0]
    dim.append((round(dev,2),f.name))
print('Views',len(all_hash),sorted(dim)[:16],flush=True)
checked=set();cast=collections.Counter();problems=collections.Counter()
for k,sc in q.scenes.items():
 scene_assets.check_sheet(ep,k,sc)
 reports=scene_assets.environment_report(root,ep,r,sc,checked)
 for shot in sc.shots:
  first,inst=sc.unit(shot.id)
  assert r.environments[shot.environment.home].select(inst.instance).blender==inst.blender
  x=reports[shot.id];cast[shot.actionType]+=1
  for y in x['reason'].split('；'):problems[y]+=1
print(cast,problems.most_common(14),flush=True)
summary=seedance_audit.audit_episode(ep.resolve());save(art/'_internal/stages/preflight.json',summary);print(summary['totals'])


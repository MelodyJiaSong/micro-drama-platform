from base import *
from tools.seedance_schema import require_compiled
from tools.scene_assets import check_selection
from collections import Counter
from datetime import datetime
report={};count=Counter();seen={};uploaded=Counter();fail=[];spatial={};roles={}
for k,sc in scenes.items():
 binding=read(ep/'_internal/scene_reviews'/k/'shot_inputs.json')
 source=Path(binding['source'])
 assert sha(source)==binding['sha256']
 plan=read(source)['seedance']
 require_compiled(plan);check_selection(ep,plan['groups'])
 tag=sc['part'];info=report.setdefault(tag,dict(scenes=0,shots=0,uploads=0,files={}))
 info['scenes']+=1;info['files'][k]=binding['sha256']
 for group in plan['groups']:
  info['shots']+=len(group['shots']);info['uploads']+=len(group['inputs'])
  for f in group['inputs']:
   key=f['asset'];entry=(f['sha256'],f['assetVersion'],f['path'],f['slot'])
   if seen.setdefault(key,entry)!=entry:fail.append((k,key,'不一致'))
   if f['slot'] in ('overhead','blocking'):
    if f['sha256'] in spatial:fail.append((k,key,'跨镜重复'))
    spatial[f['sha256']]=k
   count[f['slot']]+=1
  for shot in group['shots']:
   for actor,pid in shot['characterPackages'].items():
    if roles.setdefault(pid,actor)!=actor:fail.append((k,pid,'角色冲突'))
print([(k,i['scenes'],i['shots']) for k,i in report.items()]);print(count,len(seen),len(roles),len(fail),fail[:3])
save(w/'crosscheck.json',dict(snapshot=datetime.now().isoformat(),parts=report,registry=sha(regpath),selections=sha(sel),uniqueFiles=len(seen),uses=count,packages=roles,failures=fail))
assert not fail


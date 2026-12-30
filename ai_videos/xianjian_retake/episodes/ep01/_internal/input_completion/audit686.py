from base import *
from tools import asset_registry as ar,scene_assets,seedance_audit
r=ar.registry(d);q=scene_assets.load(ep)
errors={}
for a in r.assets:
 try:ar.verify_file(root,a)
 except Exception as ex: errors[a.id]=str(ex)
print('FILES',len(r.assets),'errors',len(errors),list(errors.items())[:5],flush=True)
save(w/'problems686.json',errors)
checked=set();count=0;issues=collections.Counter()
for key,sc in q.scenes.items():
 scene_assets.check_sheet(ep,key,sc)
 reports=scene_assets.environment_report(root,ep,r,sc,checked)
 for shot in sc.shots:
  _,b=sc.unit(shot.id)
  assert r.environments[shot.environment.home].select(b.instance).blender==b.blender
  count+=1
  for reason in reports[shot.id]['reason'].split('；'):issues[reason]+=1
print('shots',count,issues.most_common(10),flush=True)
report=seedance_audit.audit_episode(ep.resolve());save(w/'preflight686.json',report);print(report['totals'])


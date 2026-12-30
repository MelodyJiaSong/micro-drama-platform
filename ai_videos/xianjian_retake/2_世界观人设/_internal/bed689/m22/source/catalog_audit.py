"""Projection over current pointers and all main-version shots. No approval is inferred."""
from pathlib import Path
from collections import Counter, defaultdict
import sys, json, re
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'episodes/ep01/_internal/input_completion'))
from base import *
from tools import asset_registry as ar, scene_assets as sa
R=Path(__file__).resolve().parent;m=R/'m16'
target=d/'_internal/asset_acceptance.json';photo=art/'_internal/continuity.json'
guard={f:sha(f)for f in (regpath, d/ar.SPACES,sel,photo,target)}
assert read(regpath)==reg and read(sel)==doc
r=ar.registry(d);table={a.id:a for a in r.assets};q=sa.load(ep)
sa.check_coverage(ep,q)
old=read(target)
data=dict(environments=[],characters=[],researchOnly=old['researchOnly'],registrySha256=guard[regpath])
errors=[];missing=[];nodes=[];passed=[];used=Counter();rule=Counter();parts=Counter();partshots=Counter();details={};visits=0
print('Checking registered files',len(table),flush=True)
for key,item in table.items():
 try:ar.verify_file(root,item)
 except Exception as exc:errors.append([item.status,key,str(exc)])
print('Checked files',len(table),'issues',len(errors),errors[:5],flush=True)
for pack in r.packages:
 gaps=pack.gaps()if hasattr(pack,'gaps')else ['缺少人物整包']
 data['characters'].append(dict(id=pack.id,name=pack.character,complete=not gaps and pack.status=='current',fingerprint=ar.fingerprint(pack),gaps=gaps))
book=read(photo)
homes={(g['id'],c['id']):c for g in book['groups']for c in g.get('cards',[])if g.get('kind')=='background'}
for key,home in r.environments.items():
 row=dict(id=key,title=home.title,variants=[])
 for state in [home,*home.variants.values()]:
  loc=state.instance
  area=r._space_ids[(r.buildings[loc].site,home.area)]
  node=r._spatial.nodes[area]
  gaps=state.release_gaps(table)+r._spatial.gaps(area,loc)
  summary=dict(instance=loc,complete=not gaps and state.status=='current',fingerprint=ar.fingerprint(state),gaps=gaps)
  if state==home:row.update(summary)
  else:row['variants'].append(summary)
  good=bool(state._field_review and state._field_review['passed'])
  if good:passed.append((loc,key))
  nodes.append(dict(instance=loc,card=key,space=area,visual=good,complete=summary['complete'],gaps=gaps))
  if state is home:
   ui=homes.get((state.deck,state.card))
   if not ui or not ui.get('images')or ui['images'][0]['path']!=table[state.master.id].path:missing.append([key,'主页封面与母图不同'])
  for ref in state.views.values():
   if ref:visits+=1
 data['environments'].append(row)
checked=set();invalid=[];assignments={}
for key,scene in q.scenes.items():
 parts[scene.part]+=1;partshots[scene.part]+=len(scene.shots)
 if key!=f'{scene.part}_s{parts[scene.part]}':invalid.append([key,'场号'])
 sa.check_sheet(ep,key,scene)
 reports=sa.environment_report(root,ep,r,scene,checked)
 for i,shot in enumerate(scene.shots,1):
  if shot.id!=f'st{i}':invalid.append([key,shot.id,'镜号'])
  pos=sa.shot_space(r,scene,shot)
  _,binding=scene.unit(shot.id)
  use=shot.environment
  home=r.environments[use.home];state=home.select(binding.instance)
  assert (state.master,state.blender)==(use.master,binding.blender)
  assert state.master.id in table and state.blender==r.buildings[binding.instance].blender
  assert pos in r._spatial.nodes and use.home in r.buildings[binding.instance].cameras
  label=key+'_'+shot.id
  if label in assignments:invalid.append([label,'重复'])
  assignments[label]=dict(space=pos,instance=state.instance,card=use.home,master=state.master.id)
  if (home.deck,home.card)not in homes:missing.append([label,'缺环境主页'])
  used[(binding.instance,use.home)]+=1
  report=reports[shot.id]
  if '主页母图与选包版本不符' in report['reason']:invalid.append([label,'主页'])
  rule.update(report['checks'].keys())
  if (sa.FIELD_CHECK not in report['checks'])!=bool(state._field_review['passed']):invalid.append([label,'独立复核栏不同步'])
  if report['checks']:details[label]=report['checks']
print('areas',len(nodes),visits,'reviewed',passed,'main',len(parts),sum(parts.values()),sum(partshots.values()),'bed',used[('yuhang','bed')],flush=True)
print('home',len(missing),missing[:3],'invalid',invalid[:4],'blocked',rule,flush=True)
summary=dict(registry=guard[regpath],plans=guard[d/ar.SPACES],shotBindings=guard[sel],assets=len(r.assets),fileIssues=errors,packages=len(r.packages),spaces=len(r._spatial.nodes),projects=len(r.buildings),cards=len(r.environments),selectionCount=len(nodes),views=visits,fieldReviewed=passed,roomStates=nodes,parts=dict(parts),shotCounts=dict(partshots),scenes=sum(parts.values()),shots=len(assignments),homeIssues=missing,selectionIssues=invalid,selection=assignments,blocked=rule,byShot=details)
save(m/'all_current.json',summary)
assert not invalid and not missing and not [x for x in errors if x[0]!='retired']
if '--apply' in sys.argv:
 assert {('yuhang','bed'),('yuhang','store')}<=set(passed)
 assert all(sha(f)==oldsha for f,oldsha in guard.items()),'catalog moved; run on the new pointers'
 backup=R/'before_m16'/'prior_acceptance.json'
 if not backup.exists():save(backup,old)
 save(target,data)
 print('Updated acceptance report',guard[regpath][:9])

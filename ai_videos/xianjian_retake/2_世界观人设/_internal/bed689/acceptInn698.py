"""两套客栈同时验收。只认本版的独立报告、原图回执和实测，书面说明不能代替复验。"""
from catalog698 import *

from tools import asset_registry as ar,environment_review as er
import evidence698
m=R/sys.argv[1];original=copy.deepcopy(reg)
sha0=sha(regpath);tree0=sha(d/ar.SPACES)
assert m.name.startswith('m')and m.name[1:].isnumeric()
assert read(regpath)==original and (R/('before_'+m.name)/'files.json').is_file()
tree=ar.SpatialCatalog.model_validate_json((d/ar.SPACES).read_bytes())
def verify(reg):
 r=ar.Registry.model_validate(reg);r._spatial=tree;r._space_ids=tree.validate_assets(r)
 er.inspect_catalog(d,r,ar.fingerprint)
 return r
report=verify(reg)
field_catalog=read(d/'_internal/environment_surveys.json')
lab=evidence698.verify(m,mode='active')
all_sessions=set();close=set();evidence=[];photos=set();dependencies=set()
registered={item.id:item for item in report.assets}
projectAudit={}
def check(link,production=False):
 code=link.id
 a=registered[code]
 assert a.category=='背景' and a.sha256==link.sha256 and a.version==link.version
 # Only the archived 688 input files are historical build parents. Verify each
 # actual binary/plan, never mark these four originals as active dependencies.
 if code in {kind+'688_'+k for k in STATES for kind in ('inn','plan')}:
  assert not production and a.status=='retired' and a.kind in ('geometry','plan') and code.endswith(a.subject)
  ar.verify_file(root,a);dependencies.add(code);return
 assert a.status!='retired'
 assert a.subject in CARDS|STATES|{'yuhang.'+c for c in CARDS},(a.id,a.subject)
 if production:close.add(code)
 if code in dependencies:return
 ar.verify_file(root,a);dependencies.add(code)
 for x in a.sources:
  # Immutable old design input is retained as a source. It is never promoted.
  check(x)
for key in sorted(STATES):
 project=report.buildings[key]
 main=tree.nodes['yuhang'].states[key]
 assert registered[project.blender.id].path == (m/(key+'_689.blend')).as_posix() and main.project==main.lod.LOD0==project.blender
 assert project.layout.sha256==sha(m/(key+'_layout.json'))
 assert set(project.cameras)==(CARDS if key=='yuhang' else {'hall','loft'})
 for ref in [project.blender,project.layout,main.evidence,*(x for _,x in main.lod)]:check(ref,True)
 levels=read(Path(registered[main.evidence.id].path))
 assert levels['source']==project.blender.sha256 and len(levels['levels'])==3
 for row in levels['levels']:
  assert row['sha256']==getattr(main.lod,'LOD'+str(row['level'])).sha256
  assert row['maxError']<.001 and len(row['roofSamples'])==80 and all(6.95<x<10.5 for x in row['roofSamples'])
 survey=read(m/(key+'_fabric.json'));walk=read(m/(key+'_through.json'))
 assert survey['main']!=survey['yard'] and survey['blender']==project.blender.sha256==walk['project']
 assert not walk['contacts'] and not walk['incomplete'] and len(walk['measurements'])==21
 projectAudit[key]=dict(project=project.blender.sha256,layout=project.layout.sha256,main=survey['main'],lot=survey['yard'],levels=main.evidence.sha256,routeSamples=sum(z['stations']for z in walk['measurements'].values()))
 for card in project.cameras:
  item=report.environments[card].select(key);review=item._field_review
  assert item.status=='pending' and not item.gaps() and review['passed'],(card,review.get('reason'),item.gaps())
  assert not tree.gaps('yuhang.'+card,key)
  assert len(item.views)==5 and item.master==item.views['正向']
  assert item.inspection.fingerprint==ar.fingerprint(item)
  for v,pointer in item.views.items():
   asset=registered[pointer.id]
   assert (asset.subject,asset.photo.instance,asset.photo.view)==(card,key,v)
   assert asset.photo.width>=1280 and asset.photo.height>=720 and asset.sha256 not in photos
   photos.add(asset.sha256);check(pointer,True)
  check(item.inspection.evidence,True)
  ev=Path(registered[item.inspection.evidence.id].path)
  assert ev==m/(key+'_'+card+'_review.json')
  study=er.Study.model_validate_json(ev.read_bytes())
  assert not study.footage and study.project==project.blender.sha256 and study.layout==project.layout.sha256
  assert all(Path(x.path).is_relative_to(m/'inspection') for x in [*study.comparisons.values(),*study.details.values()])
  rounds=[]
  expected=evidence698.minimum(card)
  field=field_catalog[key+'/'+card]
  assert field['hash']==project.blender.sha256
  markers=field.get('files',[])
  assert len(set(r['label'] for r in markers))==len(set(r['sha256'] for r in markers))==len(markers)
  assert all(Path(r['path']).is_relative_to(art) and sha(Path(r['path']))==r['sha256'] for r in markers)
  adjunct=evidence698.extra(m,card)if key=='yuhang' else []
  assert [r for r in markers if r['label'].startswith(('暗口实测 · ','院落实测 · ','柜体实测 · '))]==adjunct
  if key=='yuhang':
   assert len(adjunct)=={'bed':7,'store':6,'inn':3}.get(card,0)
   if card in ('inn','bed','store'):
    assert all('上一版' not in r['label']for r in markers)
  for r in study.rounds[-expected:]:
   who,verdict=er.check_round(d,study,r,True)
   assert who not in all_sessions and verdict['verdict']=='PASS' and verdict['routes']>=4 and verdict['retest']
   assert not verdict['blockers']
   inbox=read(Path(r.report.path).parent/'audit.json')['inputs']
   shown={(Path(x['path']).as_posix(),x['sha256'])for x in inbox}
   assert all((x['path'],x['sha256'])in shown for x in adjunct)
   all_sessions.add(who)
   rounds.append(dict(report=r.report.sha256,routes=len(r.routes),retest=verdict['retest']))
  assert len(rounds)==expected
  evidence.append(dict(instance=key,area=card,photos=study.viewFiles,review=item.inspection.evidence.sha256,additionalViews=adjunct,signedBy=rounds,metrics=review['stats']))
  row=reg['environments'][card]
  if key!='yuhang':row=row['variants'][key]
  row['status']='current'
for card in CARDS:
 for x in tree.nodes['yuhang.'+card].modules:check(x,True)
joints=[x for x in tree.passages if x.start.startswith('yuhang.') and x.end.startswith('yuhang.')]
assert len(joints)==11 and len({frozenset((e.start,e.end)) for e in joints})==11
for edge in joints:check(edge.evidence,True)
assert len(photos)==65 and len(evidence)==13 and len(all_sessions)==sum(evidence698.minimum(x['area'])for x in evidence)
for code in sorted(close):
 item=assets[code]
 assert item['status']in ('source','candidate','current')
 item['status']='current'
guard_registry(original,reg)
signed=verify(reg)
def check_final(record):
 rows={x.id:x for x in record.assets}
 for entry in evidence:
  item=record.environments[entry['area']].select(entry['instance'])
  missing=item.release_gaps(rows)+record._spatial.gaps('yuhang.'+entry['area'],entry['instance'])
  assert item.status=='current'and not missing and item._field_review['passed'],(entry['area'],missing)
check_final(signed)
audit=dict(studio=lab,instances=projectAudit,spaces=evidence,passages=len(joints),verifiedFiles=len(dependencies),promoted=len(close),photos=len(photos),independentSessions=len(all_sessions))
print('ACCEPTED IN MEMORY',len(photos),'photos',len(evidence),'sets',len(all_sessions),'fresh sessions',len(dependencies),'files')
if '--apply' in sys.argv:
 old=R/('before_'+m.name)/'before_acceptance.json'
 assert not old.exists() and sha(d/ar.SPACES)==tree0 and sha(regpath)==sha0
 save(old,original)
 assert read(old)==original and sha(regpath)==sha0 and sha(d/ar.SPACES)==tree0
 from patchInn698 import reg_edit,replace_exact
 ledger=old.parent/'acceptance_patch.json'
 reg_edit(reg,sha0,ledger)
 try:
  check_final(ar.registry(d))
  guard_registry(original,read(regpath));assert sha(d/ar.SPACES)==tree0
  save(m/'asset_acceptance.json',audit)
 except BaseException:
  if read(regpath)==reg:replace_exact(regpath,read(ledger)['new'],old.read_bytes())
  raise
 print('ACTIVE',len(close),sha(regpath))


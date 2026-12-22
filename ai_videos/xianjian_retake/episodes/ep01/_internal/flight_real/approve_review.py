from present import *
from tools import reference_use
import json
pkg=release/'_internal'
receipt=read(pkg/'delivery.json');c=ProductionChecklist()
d=sha(release/movie.name)
assert d==sha(movie)==receipt['sha256']==read(pkg/'qc.json')['sha']==read(pkg/'webcheck.json')['video_sha256']==read(pkg/'speechcheck.json')['movie']
assert receipt['reported_credits']==3360 and receipt['successful']==7 and not receipt['failed']
assert len(read(pkg/'webcheck.json')['points'])==46
assert read(z/'ui_verified.json')['errors']==[]
assert read(z/'offline/results.json')['zip']==sha(tape/'s1-twin-preview.zip')
for r in [z/'ready.json',t/'ready.json']:
 v=read(r);assert all(it['status']=='complete'for it in v['items'].values())
p=read(pp)['content']['scenes'][0]
for j in p['shots']+p['groups']:
 f=pack(j['id'])
 assert shot_pack.state(f,j)=='ok' and not reference_use.inspect_pack(root,ep,f,read(f/'manifest.json')),j['id']
for shot in read(bp)['scenes'][0]['shots']:
 for b in shot['generationPacks']:
  expected=current(b['key'],b['kind']);assert b['images']==expected['images']
policy=read(reg);count=0;pics=set()
for i in read(tape/'audio_preview.json')['items']:
 for f in i['frames']:
  assert f['referenceUse']=='review-only'and sha(root/f['image']) in policy['review']
  pics.add(f['image'])
 for p0 in i['referencePacks']:
  for pic in p0['images']:
   h=sha(root/pic['path']);assert h.startswith(Path(pic['path']).stem)and h not in policy['review']
   count+=1
assert len(pics)==len(read(main)['items'])
for n in ['g1','g3']:
 mani=read(pack('ep1_s1_'+n)/'manifest.json');v=read(t/'ledger'/('ep1_s1_'+n+'.json'))
 assert v['prompt']==mani['prompt_sha256']and v['path']in read(pkg/'edl.json')['sources']
assert all(sha(root/x['file'])==x['sha256']for x in read(pkg/'edl.json')['sources'].values())
audit=read(t/'ready.json')
changed={k for k,h in audit['inputs'].items()if not(root/k).exists() or sha(root/k)!=h}
report=dict(at=stamp(),video=d,scope='提交前清单按两轮原始版本留存。当前资料含成片审看截图，未来提交需重新核对。',inputsChanged=sorted(changed),reviewStills=len(pics),referenceImageChecks=count,scenePacks=len(p['shots']+p['groups']),deferred='导演审看、锁片',checks=dict(visual_review=receipt['additional_review'],web=rel(pkg/'webcheck.json'),projection=rel(z/'ui_verified.json'),reported_credits=receipt['reported_credits']))
save(pkg/'verified.json',report);print(report)


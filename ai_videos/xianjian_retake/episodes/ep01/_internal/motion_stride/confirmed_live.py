from publish_live import *
doc=read(package/'delivery.json')
page=read(release/'preview.json')
web=read(package/'webcheck.json')
assert digest==sha(root/page['video'])==page['sha256']==doc['sha256']==web['video_sha256']==read(package/'speechcheck.json')['movie']
assert not web['errors'] and web['played_to_end'] and len(web['points'])==len(page['items'])
assert not doc['failed'] and doc['successful']==2
assert read(t/'offline/results.json')['zip']==sha(entry/'s1-twin-preview.zip')
for k,r in zip(selected,primary):
 p=pack(k);m=read(p/'manifest.json');files=read(t/'scope.json')['packs'][k]
 assert r['prompt']==files['prompt']==m['prompt_sha256']
 assert [sha(p/a['upload'])for a in m['refs']]==files['uploads']
 assert sha(root/r['path'])==r['sha']==ed['sources'][r['path']]['sha256']
 assert not reference_use.inspect_pack(root,ep,p,m)
for j in s1list['shots']+s1list['groups']:
 k=j['id'];p=pack(k);m=read(p/'manifest.json')
 assert shot_pack.state(p,j)=='ok' and not reference_use.inspect_pack(root,ep,p,m)
for x in [cc,nav]:
 assert next(i for i in read(x)['sceneCuts']if i['id']=='s1')['path']==rel(release)
refs=read(reg)
for p in folders:
 docx=read(p/'audio_preview.json')
 assert docx['motionStudy']['approved'] and len(docx['motionStudy']['clips'])==5
 for item in docx['items']:
  if item['chapter']!='s1':continue
  for j in item['frames']:
   assert j['referenceUse']=='review-only' and sha(root/j['image']) in refs['review']
  for group in item['referencePacks']:
   assert not any(sha(root/i['path']) in refs['review']for i in group['images'])
for i in [1,23,24,25]:
 j=next(x for x in read(bp)['scenes'][0]['shots']if x['id']=='st'+str(i))
 assert j['reviewOnly']and j['image']['path'].startswith(rel(release))
p=read(t/'ready.json')
assert all(i['status']=='complete'for i in p['items'].values())
delta=[k for k,h in p['inputs'].items()if sha(root/k)!=h]
print('preflight snapshot replaced by outputs',delta)
assert set(delta)<={rel(f)for f in [bp,reg,s/'review.json',*(d/'audio_preview.json' for d in folders)]}
for f in delta:
 assert sha(t/'handoff'/(root/f).relative_to(drama))==p['inputs'][f] or f==rel(s/'review.json')
started=read(t/'approval.json')
assert all(sha(root/u['path'])==u['sha256']for u in started['references'])
assert len(ed['edits'][2:])==26
assert all(sha(stage/slug(ed['sources'][j['key']],j))==sha(oldedit/slug(source['sources'][i['key']],i)) for i,j in zip(source['edits'][2:],ed['edits'][2:]))
report=dict(at=stamp(),movie=digest,actual_tasks=[r['sid']for r in primary],credits=doc['reported_credits'],seconds=duration,marks=len(web['points']),room_shots_unchanged=26,web=rel(package/'webcheck.json'),audience=rel(view),voice=rel(package/'speechcheck.json'),technical=rel(package/'qc.json'),scope='S1 梦境两条，卧房沿用。导演审看，未锁片。',previous_preflight=rel(t/'ready.json'),changed_after_render=delta)
save(package/'verified.json',report)
print('S1 ready',report['credits'],report['seconds'],report['marks'])


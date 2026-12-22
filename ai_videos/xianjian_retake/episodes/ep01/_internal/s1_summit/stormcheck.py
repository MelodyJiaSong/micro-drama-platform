from stormscript import *
s=read(pp)['content']['scenes'][0]
data=read(filming)
assert s['source']==shot_pack.scene_revision(data['content']['scenes'][0],data['source_revision'])
assert read(pp)['source_revision']==shot_pack.fingerprint({'content':data['content'],'source_revision':data['source_revision']})
assert data['content']['scenes'][1:]==source(filming)['content']['scenes'][1:]
assert read(pp)['content']['scenes'][1:]==source(pp)['content']['scenes'][1:]
assert read(bp)['scenes'][1:]==source(bp)['scenes'][1:]
current=read(reg)
for file in take.values():assert sha(file) in current['review'] and sha(file)not in current['allowed']
jobs=s['groups']+s['shots']
rows={}
for j in jobs:
 k=j['id'];d=pack(k);m=read(d/'manifest.json')
 assert shot_pack.state(d,j)=='ok'
 assert not guard.inspect_pack(root,ep,d,m),k
 assert (sha(ghost) in [q['sha256']for q in m['refs']])==(k in ('ep1_s1_st24','ep1_s1_g2'))
 if k!='ep1_s1_st24':assert sha(eye/'X48B.png') in [q['sha256']for q in m['refs']],k
 if k in ('ep1_s1_g3','ep1_s1_st25'):
  ordered=['绕过挡住视线的岩柱','才看见碎石','避开落石','贴着弯道外壁','滑入斜缝','两脚才脱离']
  ix=[j['text'].index(x)for x in ordered]
  assert ix==sorted(ix)
 rows[k]=dict(prompt=sha(d/'prompt.txt'),references=len(m['refs']))
for old,new in mapping.items():
 p=ep/'previews'/new
 doc=read(p/'audio_preview.json');oldPage=read(ep/'previews'/old/'audio_preview.json')
 assert oldPage['items'][25:]==doc['items'][25:]
 assert len(doc['items'])==len(oldPage['items'])
 assert all(any(v['path']==rel(p)for v in read(j)['scenePreviews'])for j in (nav,cc))
 for x in doc['items'][:25]:
  assert all((root/i['original']).is_file()and(root/i['image']).is_file()for i in x['frames'])
 assert all(rel(f) in str(doc['items'][:25]) for f in take.values())
 assert abs(float(probe(root/doc['audio'])['streams'][0]['duration'])-doc['duration'])<.06
assert sha(film/'s1_summit_cut.mp4')==read(film/'preview.json')['sha256']
assert read(nav)['sceneCuts']==source(nav)['sceneCuts']
save(folder/'validated.json',dict(tested=stamp(),packs=rows,reviewOnly={n:rel(v) for n,v in take.items()},identity=rel(ghost),previews=list(mapping.values()),unchanged_cut=sha(film/'s1_summit_cut.mp4'),episode_packs_checked=118,kind='storyboard_audio',asr=False))
print('OK',len(jobs),'S1 packs and scene review',len(mapping),'pages, last cut preserved')


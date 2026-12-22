from hand_guide import *
from tools import reference_use
clips=material()
preview=read(entry/'audio_preview.json')['motionStudy']
assert not preview['approved'] and len(preview['clips'])==5
assert all(read(d/'audio_preview.json')['motionStudy']==preview for d in folders)
assert all((root/j['video']).is_file() for j in preview['clips'])
assert all((root/j['image']).is_file() for j in preview['clips'][0]['items'])
assert read(active)['history'][-1]==prior(active)['reviews'][0] and read(active)['reviews'][1:]==prior(active)['reviews'][1:]
assert read(active)['reviews'][0]['approved']==False
assert all(next(x for x in read(v)['scenePreviews']if x['id']=='s1-s1')['path']==rel(dest) for v in [cc,nav])
assert len([k for k in read(bp)['scenes'][0]['shots'] if k['id'] in ('st1','st23','st24','st25') and k['reviewOnly']])==4
def flatten(x):return {i['id']:i for c in x['content']['scenes']for j in ['groups','shots']for i in c.get(j,[])}
new=flatten(read(pp));old=flatten(prior(pp))
changed=[i for i in new if new[i]!=old[i]]
assert set(changed)=={'ep1_s1_'+t for t in ['g1','g3','st1','st23','st24','st25']}
hashes=[];records={}
for key in changed:
 p=pack(key);x=new[key];v=read(p/'manifest.json')
 problems=reference_use.inspect_pack(root,ep,p,v)
 state=shot_pack.state(p,x)
 print(key,state,problems)
 assert state=='ok' and not problems and not shot_pack.model_problems(x,'seedance2.5')
 for r0 in v['refs']:
  if r0['kind']!='video':continue
  fp=root/r0['src']
  assert sha(p/r0['upload'])==sha(fp)==r0['sha256'] and fp in clips
  hashes.append(sha(fp))
  assert '球' in x['text']
 records[key]=dict(status=state,issues=problems,images=sum(j['kind']=='image'for j in v['refs']),videos=[j['src']for j in v['refs']if j['kind']=='video'])
assert hashes==[sha(f)for f in clips]
assert not set(hashes).intersection(sha(dest/(n+'.mp4'))for n in ['stride','brace','joined'])
save(s/'verified.json',dict(references=records,hashes=hashes,archive=sha(archive) if 'archive'in globals() else sha(entry/'opening-motion-v4.zip'),pages=[rel(d)for d in folders]))
print('OK',len(new),len(changed),len(hashes))


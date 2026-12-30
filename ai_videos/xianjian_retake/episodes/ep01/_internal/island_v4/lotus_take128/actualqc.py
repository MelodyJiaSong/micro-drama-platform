from assemble import *
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote
import requests
r=W/'cutB';cut=read(r/'cut.json');meta=read(r/'review.json');u=read(Path(meta['path'])/'preview.json')
assert cut['sha']==meta['sha']==u['sha256']==u['seedance']['cutSha256']==sha(u['video'])==sha(r/'cut.mp4')
assert read(r/'independent.json')['source']==cut['sha']and read(r/'hear.asr.json')['source_sha256']==sha(r/'hear.wav')
t=0;files={};new=0;old=0;seen=[]
def add(path,digest):
 p=Path(path)
 assert p.exists() and p.stat().st_size and sha(p)==digest
 files[p.as_posix()]=digest
raw={x['id']:x for x in legacy['seedance']['groups']+doc['seedance']['groups']}
for g in u['seedance']['groups']:
 src=raw[g['id']]
 assert g['inputs']==src['inputs'] and g['space']==src['space'] and g['promptSha256']==src['promptSha256']
 add(g['promptPath'],g['promptSha256'])
 for entry in g['inputs']:add(entry['path'],entry['sha256'])
 for sh in g['shots']:
  assert sh['item']==len(seen)+1
  item=u['items'][len(seen)];z=cut['slots'][len(seen)]
  seen.append(g['id'])
  assert z['frame']==t==round(item['t']*24) and z['next']==round(item['end']*24)
  assert z['next']-z['frame']==z['end']-z['src']>0
  assert z['srcKey']==g['id']
  if z['old']:
   old+=1
   og=legacy['items'][z['old']-1]
   assert og['chapter']==item['chapter'] and og['shot']==item['shot'] and og['badge'].split()[0]==g['id']
   sg=next(v for v in read(L/'cut.json')['slots']if v['key']==g['id']);assert z['job']==sg['sid'] and sg['t0']<=z['src']<z['end']<=sg['t1']
  else:
   new+=1
   key=src['shots'][0]['staging']['key']
   assert (key==item['key'])or (z['k']=='M065'and z['vfx']=='collapse'and g['id']=='M027' and 'M027'in item['detail'])
   assert receipts()[g['id']]['receipt']['submit_id']==z['job'] and z['digest']==sha(z['path'])
   assert sha(g['promptPath'])==read(W/g['id']/'video.json')['prompt']
  t=z['next']
assert len(seen)==len(u['items'])==len(cut['slots']) and abs(t/24-u['duration'])<.001
assert all(x['digest']==sha(L/'picture.mp4') for x in cut['slots'][:1])
assert sum(x['path']==meta['path']for x in read(D/'2_世界观人设/_internal/review_navigation.json')['sceneCuts'])==1
screen=read(r/'screen.json')
assert screen['version']==cut['sha'] and screen['errors']==[] and abs(screen['played'][0]-t/24)<.01
assert screen['groups']==[g['id']for g in u['seedance']['groups']]
# Prompt downloads are text blobs assembled in SeedanceReview, media URLs are only for inputs.
texts={g['promptPath']:g for g in u['seedance']['groups']}
def verify(item):
 path,expected=item
 if path in texts:
  g=texts[path]
  visible='\n'.join([g['prefix']]+[z['text']for z in g['shots']]+[g['suffix']])
  assert hashlib.sha256(visible.encode('utf8')).hexdigest()==expected
  return None
 res=requests.get('http://127.0.0.1:8766/api/media?path='+quote(path,safe='/'),timeout=90)
 if res.status_code!=200 or hashlib.sha256(res.content).hexdigest()!=expected:return [path,res.status_code]
with ThreadPoolExecutor(max_workers=4)as pool:faults=[a for a in pool.map(verify,files.items()) if a]
summary=dict(sha=cut['sha'],at=utc(),shots=len(seen),groups=len(set(seen)),new=new,old=old,verifiedFiles=len(files),browserText=len(texts),mediaFetched=len(files)-len(texts),problems=faults,mediaSource='original group prompt and reference bytes',locked=False)
write(r/'exact.json',summary);print(str(summary)[:485],flush=True)

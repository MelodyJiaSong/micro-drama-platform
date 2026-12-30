from pathlib import Path
import json,hashlib
from PIL import Image
o=Path(__file__).resolve().parent;b=o.parent;m=b/'m42'
def read(x):return json.loads(x.read_bytes())
def sha(q):
 with q.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digestset(files):return {str(x.relative_to(o)):sha(x) for x in files}
assert all(sha(Path(path))==h for path,h in read(o/'pal.json').items())
assert all(all(q.values())for q in read(o/'continuity.json')['inherit'].values())
source=read(o/'reference.json');assert len(source['files'])==12 and sum(len(k)for k in source['files'].values())==60
for fs in source['files'].values():
 for v in fs:assert sha(b/v['path'])==v['sha']
frames=0
for f in (o/'game').glob('*/walk.json'):
 for q in read(f):
  assert q['sha256']==sha(f.parent/q['frame']);frames+=1
print('frames',frames)
out={}
for path in (o/'game').glob('walkable*.json'):
 data=read(path);t=path.stem;out[t]=dict(positions=len(data['seen']),blocked=len(data['blocked']),exits=data['exits'],sha=sha(path));print(t,out[t]['positions'],out[t]['blocked'])
current=read(o/'verified.json')
for site,info in current['current'].items():
 assert sha(m/(site+'_689.blend'))==info['project'] and sha(m/(site+'_layout.json'))==info['layout']
 for suffix in ('through','sweep729'):assert sha(m/(site+'_'+suffix+'.json'))==info[suffix]
for key,act in current['actor'].items():
 k,room=key.split('/')
 assert act['hash']==sha(m/(k+'_actor_'+room+'.json'))
checks={}
for path in (m/'checks729').glob('*.json'):
 if not path.name.startswith(('motion729_','through_','paths729_','body691_')):continue
 r=read(path);assert r['digest']==sha(path.parent/r['log'])
 for key,v in r['source'].items():assert sha((m if key.endswith(('.blend','.json'))else b)/key)==v
 checks[path.name]=sha(path)
proof={}
for room in ('lower','loft','annex'):
 f=m/'inspection/house_yuhang'/(room+'_front.jpg')
 proof[f.name]=sha(f)
 print(f.name,str(read(f.with_suffix('.receipt.json')))[:200])
evidence=[p for p in o.rglob('*')if p.is_file()and p.suffix in ('.json','.jpg','.py')and p.name not in ('manifest.json',) and not p.name.startswith('study')]
manifest=dict(rooms=out,frames=frames,checks=checks,rendered=proof,files=digestset(evidence))
(o/'manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False),'utf8')
print('count',len(evidence))

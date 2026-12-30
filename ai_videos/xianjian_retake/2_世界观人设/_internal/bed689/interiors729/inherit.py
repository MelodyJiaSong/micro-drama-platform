from pathlib import Path
import json,re,collections,hashlib,math
o=Path(__file__).resolve().parent;b=o.parent;m=b/'m42'
def read(path):return json.loads(path.read_bytes())
def obj(v):return read(o/(v+'_observed.json'))
p=obj('m38_yuhang'); d=obj('m42_yuhang'); z=obj('m42_yuhang_after')
def center(r):return tuple(round((a+b)/2,3) for a,b in zip(*r[:2]))
def nm(k):return re.sub(r'\.\d+$','',k)
def size(r):return tuple(round(b-a,3)for a,b in zip(*r[:2]))
def group(obs=d,match='.',box=(-15,15,-14,7,-.3,7.5)):
 for n,r in obs.items():
  x,y,h=center(r);lo,hi,bot,top,fl,roof=box
  if lo<=x<=hi and bot<=y<=top and fl<=h<=roof and re.search(match,n):yield n,r
def sha(q):
 with q.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
A=read(b/'m38/v2/acceptance.json'); V=read(o/'verified.json')
review={}
for k,v in V['inherit'].items():
 if not v['locked']:continue
 t=A['tables'][k];a=t['inheritance']; prev=read(Path(a['sourcePoses']['path']))
 now=read(m/Path(a['sourcePoses']['path']).name)
 eq=dict(sourceLayout=sha(Path(a['sourceLayout']['path']))==a['sourceLayout']['sha256'],sourcePose=sha(Path(a['sourcePoses']['path']))==a['sourcePoses']['sha256'],trace=prev['trace']==now['trace'],stature=(prev['standing'],prev['shoulder'])==(now['standing'],now['shoulder']),layout=read(Path(a['sourceLayout']['path']))[t['card']]['anchors']==read(m/'yuhang_layout.json')[t['card']]['anchors'])
 review[k]=eq;print(k,eq)
def qcup(obs):
 r=obs['翻茶杯'];x,y,z=r[2];a,_,b=r[3];tx=math.sin(a)*math.sin(b);ty=-math.sin(a)*math.cos(b);tz=math.cos(a)
 plane=obs['桌面.008'][1][2]
 return dict(origin=[x,y,z],axis=[tx,ty,tz],rim=[x+.066*tx,y+.066*ty,z+.066*tz],bottom=z-.025*math.sin(a),outer=z+.066*tz-.060*math.sin(a),table=plane,puddle=center(obs['泼茶']),bench=obs['座面.016'])
cup=qcup(z);print(cup)
(o/'continuity.json').write_text(json.dumps(dict(inherit=review,cup=cup,profileSource=sha(b/'lodge.py')),indent=2,ensure_ascii=False),'utf8')
print([f.name for f in (m/'checks729').glob('*.json')]);print('latest',list(f.name for f in b.glob('m4[2-9]')))
for f in ('catalog.log','followup.log'):
 x=o/f
 if x.exists():print(x.read_text('utf-16',errors='replace')[:430])
for f in (m/'inspection'/'house_yuhang').glob('*.jpg'):print(f.name)


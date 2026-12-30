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
def overlap(a,b):return all(x>v and y<u for y,x,v,u in zip(*a,*b))
def hits(v,skip=()):
 return [n for n,r in d.items()if not r[4]and r[5]>0 and overlap(v,r[:2])and n not in skip]
record={}
for room,k in [('annex',6),('lower',8)]:
 q=record[room]={}
 for j in [k,k+1]:
  seat='座面.'+str(j).zfill(3); chair=d[seat]
  x,y,h=center(chair);z0=chair[1][2]
  def ext(left,right,back,front,base,cap):
   if j%2==0:return [[x+back,y-left,z0+base],[x+front,y+right,z0+cap]]
   return [[x-left,y+back,z0+base],[x+right,y+front,z0+cap]]
  boxes=[ext(.195,.195,-.06,.35,.005,.13),ext(.24,.24,-.048,.14,.13,.86),ext(.145,.145,.29,.40,-.40,.08),ext(.145,.145,.242,.354,-.40,.065),ext(.145,.145,.24,.51,-.434,-.33)]
  out=[(box,hits(box))for box in boxes]
  q[seat]=out;print(room,seat,[e[1] for e in out])
for n,t in group(d,'^抽屉|^门柜|^小柜|^卧 · 小柜|^卧 · 格门|^卧 · 柜|^卧 · 侧立柱', (5,6,-.6,.61,3.6,4.62)):
 print(n,center(t),size(t))
for name,x,y,z0 in [('瓶边',6.39,3.50,3.61),('门内小柜',6.39,.035,3.61),('碗架',-11.25,-6.345,.01),('备菜',-11.057,-3.899,.01),('洗漱',-3.053,.49,.01),('西房壁柜',-12.68,5.18,.01),('厢房壁柜',-6.68,5.18,.01),('西房巾架',-13.192,1.46,.01)]:
 box=[[x-.255,y-.255,z0+.04],[x+.255,y+.255,z0+1.77]];h=hits(box)
 record[name]=[box,h];print(name,h[:8])
for f in ('bed_module689.blend','store_module689.blend'):
 same=sha(b/'m38'/f)==sha(m/f);record[f]=[same,sha(m/f)];print(f,same)
(o/'access2.json').write_text(json.dumps(record,indent=2,ensure_ascii=False),'utf8')
print([n for n,r in d.items()if '柜' in n and '门' in n and 5<center(r)[0]<7])
print([f.name for f in (b/'m38').glob('*')if any(t in f.name for t in ('cab','697','698','699','fit','hold','hand','drawer','hinge','test','access','sweep','reach','trial','697','motion','clearance'))])


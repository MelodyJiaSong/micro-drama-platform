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
for t in ['yuhang','yuhang_after']:
 print(t,[f.name for f in m.glob(t+'*') if any(i in f.name for i in ['travel','state','furn','hold','counter','ledger','cabinet','measure'])])
 for suffix in ('travel','state','furniture','handhold','cabinet','travel698'):
  f=m/(t+'_'+suffix+'.json')
  if f.exists():
   x=read(f);print(t,suffix,list(x)[:17],str(x)[:380])
print('versions',[(f.name,len(list(f.glob('*.blend')))) for f in b.glob("m4[2-9]")])
r=read(o/'verified.json')
for k in ['yuhang/bed','yuhang/west','yuhang/middle','yuhang/kitchen','yuhang_after/loft','yuhang_after/bed','yuhang/linkannex','yuhang/linklower']:
 print(k,r['actor'][k]['segments'])
for n,t in group(d,'架顶|屉柜|抽屉$|书架|架底|灯|面架|陶罐|^卧 · 抽屉|墙上|格柜|门内小柜|格门|门轴|格门轴|侧立柱', (5,6.8,-.5,4.5,3.55,5.45)):
 if '格柜' in n or '面心' in n:continue
 print(n,center(t),size(t))
for n,t in group(d,'^座面|^椅背|^椅侧|^靠背|^座靠|^椅靠|^桌面|^桌下|^桌牙|^腿枨|^茶盅|椅背|^背板|^椅座|^座面|^叠梁|^横枋|^桌枋|^脚踏|^支撑',(-8,-2,0,2.1,0,2)):
 print(n,center(t),size(t))
print([(f.name,len(list(f.glob('*.jpg'))))for f in (m/'inspection').glob('*')])
print('grams',[(f.name,hashlib.sha256(f.read_bytes()).hexdigest()[:12])for v in ('m38','m42')for f in (b/v).glob('*module*.blend')])
print([f.name for f in (b/'m38').glob('*')if any(t in f.name for t in ('access','furniture','cabinet','measure','cup','state'))])


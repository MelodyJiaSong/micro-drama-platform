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
for n,r in group(d,'横枨|桌牙|桌面|桌腿|座脚|椅腿|枨|座面|椅背',(-6,-3,0.09,2.1,0,1)):
 print(n,center(r),size(r))
for n,r in group(d,'^卧.*门|^卧.*柜|^卧.*轴|^卧.*扉', (5,6.2,-.5,.5,3.6,4.5)):
 if '棂' not in n and '档' not in n:print(n,center(r),size(r))
print([f.name for f in (b/'m38').glob('*') if f.name.endswith('.json') and not any(s in f.name for s in ('actor','views','daylight','layout'))][:110])
print([f.name for f in (m/'checks729').glob('*.json')]);print([f.name for f in (m/'inspection'/'house_yuhang').glob('*.jpg')])
print((b/'bedfinal16/independent.md').read_text('utf8')[:1650])
t=read(b/'m38/v2/acceptance.json')['tables']['yuhang/bed']; print(str(t['inheritance'])[:860])


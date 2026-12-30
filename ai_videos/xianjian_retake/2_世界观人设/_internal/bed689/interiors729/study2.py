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
for n,r in group(d,'陶盆|盆钵|青釉|花盆|枝干|花枝|树干|枝茎|绿植|瓶口|枝梢|花苞|榆踏步|梯柱|.*门槛',(-11,13,-13,-.1,3.58,5.65)):
 if re.search('花苞|枝梢|榆踏步',n):continue
 print(n,center(r),size(r))
for n,r in group(d,'门轴|客房铜枢|客舍 · 下裙|客房合页|走道|侧廊|廊门帽|^木桶|廊墙|夹墙|暗道|^木门槛|墙板封|侧门|梯下|门间墙|厨廊.*边|通道|巷道|^屉柜|^茶盅|^茶碗',(-15,-1.99,-10,7,-.1,3.55)):
 print(n,center(r),size(r),r[3][2])
print([f.name for f in m.glob('*.json')])
for f in (m/'checks729').glob('*.json'):
 try:
  t=read(f);s=m/'checks729'/t['log']; print(f.name,t['source'],s.name,[(v[:130])for v in s.read_text('utf8',errors='replace').splitlines()[-4:]])
 except Exception as e:print(e)
print((b/'paths729.py').read_text('utf8')[:3900])

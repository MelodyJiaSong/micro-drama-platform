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
for key in ['yuhang','yuhang_after']:
 for mask in ['actor_bed','actor_linklower','actor_linkannex','actor_hall','actor_branch','through','sweep729','actor_lower','actor_annex','actor_loft','actor_kitchen']:
  f=m/(key+'_'+mask+'.json')
  if f.exists():
   t=read(f); print(key,mask,list(t)[:13],str(t)[:410] if key=='yuhang' or mask=='actor_hall' else '')
for f in ('motion729.py','entryTurn701.py','anchor698.py','cabinet699.py'):
 text=(b/f).read_text('utf-8-sig')
 print(f, '\n'.join(v for v in text.splitlines()if any(key in v for key in ('x=','x,y','lower','annex','bed','hall','loft','yuhang','倒凳','柜','座','杯','闸')))[0:800])
print([f.name for f in (m/'inspection'/'house_yuhang').glob('*.jpg')])
for n,r in group(d,'陶盆|栏木|小托板|盆托|小盆|盆栽|盆底|盆架|花架|承盆|花托|枝条|花枝|陶缸|盆座|角托',(-11,13,-13,-.2,3.6,5.6)):
 if '枝' not in n:print(n,center(r),size(r))
for t,v in [('m38_yuhang','m42_yuhang'),('m42_yuhang','m42_yuhang_after')]:
 old=read(o/(t+'_source.json'))['anchors'];new=read(o/(v+'_source.json'))['anchors']
 for k in new:
  print(k,[x for x in new[k] if old[k].get(x)!=new[k][x] and x!='inn'])


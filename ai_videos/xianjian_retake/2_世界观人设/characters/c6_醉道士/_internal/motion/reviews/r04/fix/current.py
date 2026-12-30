from basis import *
from PIL import Image
from pathlib import Path
import numpy as np,re
sys.path.insert(0,str(m))
from scan import open_take
txt=read(page)
m0=re.search('ref/observed/(v[0-9]+)/G06_altar.png',txt)
ver=m0.group(1)
assert ver not in ('v04','v02'),ver
im=s/m0.group(0)
metadata=f/(ver+'.json')
ref=js(metadata)['G06_altar.png']
assert ref['sha']==sha(im) and ref['file']==m0.group(0)
sheet=np.asarray(Image.open(im).convert('RGB'))
rr=js(x/'raw-result.json')
base=open_take('baseline','altar');rep=open_take('r129_balance','altar')
fresh={}
for p in [page,im,metadata]:
 fresh[rel(p)]=sha(p)
q=f/(ver+'match_altar.json')
if q.is_file():fresh[rel(q)]=sha(q)
else:q=f/'v04match_altar.json'
assert ref['clock']==sha(m/'replay/baseline/altar/scan.csv')
assert '香的枝数和符纸位置' in txt and 'U520 主图' in txt
captions=[]
for idx,e in enumerate(ref['selected']):
 n=e['frame'];ms=e['ms'];x0=6+326*(idx%4);y0=6+248*(idx//4)
 data=base.frame(n)[:,:,:3].copy()
 assert int(base.ts[n])==ms and digest(data.tobytes())==e['pixels']
 assert np.array_equal(sheet[y0:y0+200,x0:x0+320],data[:,:,::-1])
 st=f"F{n} {ms//60000:02d}:{ms%60000//1000:02d}.{ms%1000:03d} "+e['caption']
 assert st in txt,st
 captions.append(st)
links=js(q)
assert links['n']==links['matched']
for case in links['samples']:
 n=case['base'];i=case['repeat'];pixels=base.frame(n)[:,:,:3].copy()
 assert digest(pixels.tobytes())==case['basePixels'] and np.array_equal(rep.frame(i)[:,:,:3],pixels)
 assert int(rep.ts[i])==case['repeatMs'] and int(base.ts[n])==case['baseMs']
 assert int(rep.ts[i])-int(base.ts[n])==case['deltaMs']
base.close();rep.close()
print('verified',ver,max(e['frame'] for e in ref['selected']),len(captions),len(links['samples']),fresh)
print(captions)
before=read(x/'first-index'/page.name)
changed='\n'.join(line for line in difflib.unified_diff(before.splitlines(),txt.splitlines(),n=0) if 'http' not in line)
print(changed[:1800])
prior=js(x/'inputs.json')
for n,h0 in prior.items():
 if n==rel(page):continue
 assert (c/n).exists() and sha(c/n)==h0,n
current=m/'checks/v008/k6002/pack.json'
if current.exists():
 obj=js(current)
 fresh[rel(current)]=sha(current)
 print('pack page matches',obj['page']==sha(page),'proof',obj['proof'].get('G06_altar.png')==sha(im),'archive',obj['archive']==sha(v8))
 for n,h0 in obj['movies'].items():assert h0==sha(u/n)
 for n,h0 in obj['film'].items():assert h0==sha(s/n)
put(x/('followup-'+ver+'.json'),dict(version=ver,locked=fresh,captions=captions,changes=changed,matched=len(links['samples']),clock=ref['clock']))
print('updated audit',sha(x/('followup-'+ver+'.json')))

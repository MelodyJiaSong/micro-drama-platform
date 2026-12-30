from basis import *
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,str(m))
from scan import open_take
meta=js(f/'v04.json')['G06_altar.png'];base=open_take('baseline','altar');rep=open_take('r129_balance','altar')
A=js(f/'v04match_altar.json')
assert len(A['samples'])==A['matched']==32
sheet=np.asarray(Image.open(a).convert('RGB'))
def px(b,n):return b.frame(n)[:,:,:3].copy()
def sig(b,n):return digest(px(b,n).tobytes())
d=[]
for i,u0 in enumerate(meta['selected']):
 n=u0['frame']
 x0=6+326*(i%4);y0=6+248*(i//4)
 clip=sheet[y0:y0+200,x0:x0+320]
 assert int(base.ts[n])==u0['ms']
 assert sig(base,n)==u0['pixels']
 assert np.array_equal(px(base,n)[:,:,::-1],clip)
 t0=u0['ms'];st=f'F{n} {t0//60000:02d}:{t0%60000//1000:02d}.{t0%1000:03d} '+u0['caption']
 assert st in read(page),st
 d.append(st)
matches=[]
for sub in A['samples']:
 n=sub['base'];z=sub['repeat']
 assert sub['match'] and sub['baseMs']==int(base.ts[n]) and sub['repeatMs']==int(rep.ts[z])
 assert sig(base,n)==sig(rep,z)==sub['basePixels'] and sub['deltaMs']==int(rep.ts[z])-int(base.ts[n])
 assert np.array_equal(px(base,n),px(rep,z))
 matches.append([n,z,sub['deltaMs']])
print('G06',len(d),'matched',len(matches),'deltas',sorted(set(t[-1] for t in matches)))
print('F277–290',[(n,int(base.ts[n]),sig(base,n)[:6],sig(rep,n)==sig(base,n)) for n in range(277,291)])
for title,ns in [('before',[248,251,254,258,270,279]),('drink',[280,281,282,285,286,287]),('sword',[283,284,286,287,288,289])]:
 out=Image.new('RGB',(1920,1902))
 pen=ImageDraw.Draw(out)
 for i,n in enumerate(ns):
  pix=Image.fromarray(px(base,n)[:,:,::-1]).resize((960,600),Image.Resampling.NEAREST)
  left=960*(i%2);top=634*(i//2)
  pen.text((left+4,top+8),f'F{n}  t{base.ts[n]}',fill='white')
  out.paste(pix,(left,top+30))
 out.save(x/(title+'.png'))
put(x/'raw-result.json',dict(plate=d,matches=matches,actual={str(i):[int(base.ts[i]),sig(base,i),int(rep.ts[i]),sig(rep,i)] for i in range(242,292)}))
base.close();rep.close()

from links import *
import csv, numpy as np
sys.path.insert(0,str(m))
from scan import open_take
a=open_take('baseline','forest');x=open_take('r04extra','forest')
pan=Image.new('RGB',(1280,840));capt=ImageDraw.Draw(pan)
res={}
for i in [1901,1921,1945,1991,1992,1998,2001,2002,5201,5360,5400,5479,5604,5618,5691,5715,5741,5776]:
 raw=a.frame(i).copy()[:,:,:3]
 best=min((int(np.abs(x.frame(k)[:,:,:3].astype('int16')-raw).sum()),k) for k in range(i-12,i+12))
 print(i,'=>',best[1],a.ts[i],x.ts[best[1]],'diff',best[0]);res[i]=[int(a.ts[i]),best[1],int(x.ts[best[1]]),best[0]]
 if i in (5691,5715):
  z=[5691,5715].index(i)
  img=Image.fromarray(x.frame(best[1])[:,:,2::-1]).resize((640,400),Image.Resampling.NEAREST)
  img2=Image.fromarray(raw[:,:,::-1]).resize((640,400),Image.Resampling.NEAREST)
  pan.paste(img,(640,z*420+20));pan.paste(img2,(0,z*420+20))
  capt.text((10,z*420),str(i));capt.text((650,z*420),str(best[1]))
a.close();x.close()
pan.save(r/'realname.png');(r/'extra-compare.json').write_text(json.dumps(res,indent=1))
for s in S:
 key=s.name[:5];t=m/'takes/v007'/key;v=m/'takes/r04_open7'/key;u=s/'ref/unity/v007'
 files=sorted(v.glob('*.png'));grid(key+'_rerun',[(p.stem,p) for p in files],3,485,275)
 print(key,'pose=color=white', len(set(sha(p) for p in [t/'color.csv',t/'white.csv',t/'pose.csv',v/'pose.csv']))==1,'tables',[sha(v/q)==sha(t/q) for q in ('contact.csv','screen.csv','swords.csv')],'cameras',[p.name for p in files if sha(p)!=sha(u/p.name)])
 print('verify', (v/'verify.ok').read_text(encoding='utf-8-sig'))

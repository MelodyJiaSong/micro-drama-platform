from common112 import *
import cv2, numpy as np
sys.path.insert(0,str(R/'Pal98/_capture'))
from frames import Frames
os.chdir(R)
steps={}
for tag in ['six','test']:
 f=Frames(L/tag)
 for r in read(L/(tag+'.json')):
  k=r['j']
  if tag=='test' and not 710<=k<=714:continue
  a=f.rows[(f.rows[:,0]>=r['start']) & (f.rows[:,0]<r['end']),3:5]
  b=np.array([r['before'],*a,r['after']],dtype=np.int32)
  if k==742:b=np.array([r['before'],r['after']],dtype=np.int32)
  if len(b)>0:
   steps[k]=cv2.approxPolyDP(b,6,False).reshape(-1,2).tolist()
 f.close()
save(W/'segments.json',steps)
for k in steps:
 if len(steps[k])>1:print(k,len(steps[k]),' '.join('%s,%s'%tuple(p) for p in steps[k][:13]))

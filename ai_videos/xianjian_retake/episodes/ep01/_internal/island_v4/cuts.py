from scout import *
import cv2,numpy as np
cv2.setNumThreads(1)
def shotchanges(p):
 d=rd(p);f=Path(d['path']);v=cv2.VideoCapture(str(f));n=0;old=None;diff=[]
 while True:
  ok,b=v.read()
  if not ok:break
  a=cv2.resize(b,(96,54),interpolation=cv2.INTER_AREA)
  if n:
   l=np.mean(cv2.absdiff(old,a))
   diff.append(float(l))
  old=a;n+=1
 v.release()
 shots=[i+1 for i,x in enumerate(diff)if x>16 and x==max(diff[max(0,i-4):i+5])and x>np.median(diff[max(0,i-5):i+6])*2.05]
 wr(p.with_name('cuts.json'),dict(frames=n,sha=d['sha'],cuts=shots,main=[round(x/24,2)for x in shots]))
 print(d['key'],n,shots,flush=True)
if __name__=='__main__':
 for p in sorted((I/'qc').glob('*/state.json')):
  if not p.with_name('cuts.json').exists():shotchanges(p)

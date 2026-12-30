from doorjoin import *
import cv2, numpy as np
cv2.setNumThreads(2)
AA=I/'angles';AA.mkdir(exist_ok=True)
qa=rd(one/'preview.json');m0=R/qa['video'];assert sha(m0)==qa['sha256'] and (qa['sha256']==rd(Z/'release.json')['sha'] or ((AA/'native/checkact.json').exists() and qa['sha256']==rd(AA/'native/checkact.json')['sha']))
def grid(path,seq,name,n=5,w=240):
 h=round(w*9/16);arr=np.zeros(((len(seq)+n-1)//n*h,n*w,3),np.uint8)
 cap=cv2.VideoCapture(str(path));before=-1
 for i,(k,st) in enumerate(seq):
  if k>before+90 or k<=before:cap.set(1,k)
  else:
   for _ in range(k-before-1):cap.grab()
  ok,mat=cap.read();assert ok,(path,k)
  before=k
  x=i%n*w;y=i//n*h;r=cv2.resize(mat,(w,h),interpolation=3)
  cv2.putText(r,st,(3,14),0,.41,(0,0,0),3,cv2.LINE_AA);cv2.putText(r,st,(3,14),0,.41,(182,236,250),1,cv2.LINE_AA)
  arr[y:y+h,x:x+w]=r
 cap.release()
 cv2.imwrite(str(AA/(name+'.jpg')),arr,[1,94])
if __name__=='__main__':
 for start,end in [(0,47),(47,69),(69,78),(78,96),(96,105),(105,115)]:
  seq=[]
  for r in qa['items'][start:end]:
   l,h=[round(r[z]*24)for z in ('t','end')]
   for k in ([l+2,(l+h)//2,h-3] if start in [47,69,96] else [(l+h)//2]):
    seq.append((k,r['shot']+' '+str(k)))
  grid(m0,seq,'group'+str(start),6 if start!=69 else 5,238 if start!=69 else 255)
 for rep in (E/'scenes/s2/groups/g2/renders').rglob('*.mp4'):
  grid(rep,[(k,str(k)) for k in [10,21,31,55,73,87,101,115,130,146,161,178,194,206,223,235,247,264,272,284]],rep.stem[-8:],4,275)

from episode import *
import cv2 as cv,numpy as np
cv.setNumThreads(2)
cache=u/'working';refs=np.memmap(cache/(cur['sha256'][:20]+'.yuv'),dtype='u1',mode='r').reshape(-1,1080,1280)
def frame0(n):return cv.cvtColor(np.array(refs[n]),cv.COLOR_YUV2BGR_I420)
f=raw(60);cap=cv.VideoCapture(str(f))
src={}
for k in range(193):
 ok,im=cap.read();assert ok
 if k>=128:src[k]=im
cap.release()
for k in (3124,3137,3145,3151):
 orig=frame0(k)
 for xs,ys in [(slice(69,372),slice(360,646)),(slice(750,1224),slice(20,308))]:
  diff={j:cv.absdiff(im[ys,xs],orig[ys,xs]).mean() for j,im in src.items()}
  print(k,sorted([(round(v.item(),2),n)for n,v in diff.items()])[:3])
def resize(a):return cv.resize(a,(484,272),interpolation=cv.INTER_AREA)
cv.imwrite(str(u/'tile139.jpg'),np.vstack([np.hstack([resize(frame0(3124)),resize(src[151])]),np.hstack([resize(frame0(3145)),resize(src[172])])]))
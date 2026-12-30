from base115 import *
import numpy as np,cv2
from scipy.ndimage import gaussian_filter1d
cv2.setNumThreads(2)
d=W/'S38-G01';input=d/'original.mp4'
def track():
 v=cv2.VideoCapture(str(input))
 gray=[]
 while True:
  ok,f=v.read()
  if not ok:break
  gray.append(cv2.cvtColor(f[500:],cv2.COLOR_BGR2GRAY))
 v.release()
 ref=gray[147]
 # register to the third and fourth engraved characters independently
 tpl=ref[60:160,839:989]
 three=ref[60:160,690:840]
 off=np.zeros((len(gray),4))
 x,y=839,60
 for direction in (-1,1):
  x,y=839,60
  for i in range(147,51 if direction<0 else len(gray),direction):
   a=gray[i];lo=max(0,x-65);hi=min(1280,x+215)
   if lo>1129:break
   q=cv2.matchTemplate(a[:,lo:hi],tpl,cv2.TM_CCOEFF_NORMED)
   _,sc,_,(u,v)=cv2.minMaxLoc(q)
   x=lo+u;y=v
   if sc<.58 or x>=1128:break
   off[i]=[x,y,sc,4]
 valid=np.where(off[:,3]==4)[0]
 first=min(valid);x,y=map(int,off[first,:2])
 for i in range(first-1,40,-1):
  a=gray[i];lo=max(0,x-150-45);hi=min(1280,x+65)
  if hi-lo<150:break
  q=cv2.matchTemplate(a[:,lo:hi],three,cv2.TM_CCOEFF_NORMED)
  _,sc,_,(u,v)=cv2.minMaxLoc(q);x=lo+u+153;y=v-5
  if sc<.43:break
  off[i]=[x,y,sc,3]
 save(d/'tracking.json',off.tolist())
 print('match starts',first,[(i,*[int(j)for j in off[i,:2]],round(off[i,2],2)) for i in list(range(50,83,2))+[100,145,185,211,248,263]])
if __name__=='__main__':track()

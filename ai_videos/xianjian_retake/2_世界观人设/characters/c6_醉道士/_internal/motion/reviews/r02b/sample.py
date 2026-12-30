import cv2, math, sys
import numpy as np
from pathlib import Path
base=Path(__file__).resolve().parent
for s in sys.argv[1:]:
 k,name,st,en,dt=s.split(',')
 cap=cv2.VideoCapture(str(base.parents[1]/'replay'/'baseline'/k/'play.mp4')); fps=cap.get(5)
 st,en,dt=round(float(st)*fps),round(float(en)*fps),round(float(dt)*fps)
 cap.set(1,st); n=st; cols=4; w=320; h=200
 sheet=np.zeros(((h+20)*math.ceil((en-st)/dt/cols),w*cols,3),dtype='uint8')
 while n<en:
  ok,fr=cap.read()
  if not ok: break
  if (n-st)%dt==0:
   idx=(n-st)//dt; v,u=divmod(idx,cols); sx=u*w; sy=v*(h+20)
   sheet[sy:sy+h,sx:sx+w]=cv2.resize(fr,(w,h),interpolation=cv2.INTER_AREA)
   cv2.putText(sheet,f'{k} {n/fps:.2f}',(sx+3,sy+h+15),0,.48,(255,255,255),1,cv2.LINE_AA)
  n+=1
 cap.release(); (base/f'{name}.jpg').write_bytes(cv2.imencode('.jpg',sheet,[1,97])[1])

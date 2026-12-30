from common108 import *
import cv2, numpy as np
from PIL import Image,ImageDraw
def samples(key,movie,speed=2,width=300,cols=4):
 cap=cv2.VideoCapture(str(movie));hz=cap.get(5);count=int(cap.get(7));dur=count/hz;h=round(width*9/16)
 frame=0;imgs=[];deltas=[];last=None
 while True:
  ok,x=cap.read()
  if not ok:break
  y=cv2.resize(x,(128,72),interpolation=cv2.INTER_AREA)
  if last is not None:
   deltas.append((frame,round(frame/hz,3),round(np.mean(cv2.absdiff(y,last)),1)))
  last=y
  if frame%max(1,round(hz/speed))==0 or frame==count-1:
   imgs.append((frame,x))
  frame+=1
 cap.release()
 out=Image.new('RGB',(cols*width,((len(imgs)+cols-1)//cols)*(h+17)),'#191b21')
 for j,(fr,img) in enumerate(imgs):
  x,y=j%cols*width,j//cols*(h+17)
  out.paste(Image.fromarray(cv2.cvtColor(cv2.resize(img,(width,h),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB)),(x,y))
  ImageDraw.Draw(out).text((x+4,y+h),key+'     %4.2f   #%d'%(fr/hz,fr))
 out.save(W/(key+'.jpg'),quality=90)
 cuts=sorted(sorted(deltas,key=lambda d:d[2],reverse=True)[:8])
 save(W/(key+'.frames.json'),dict(frames=frame,fps=hz,candidates=cuts,deltas=deltas))
 print(key,hz,frame,[(n,t,v) for n,t,v in cuts if v>17],flush=True)
if __name__=='__main__':
 for k in sys.argv[1:]or keys:
  if not (W/k/'original.mp4').exists():continue
  if (W/(k+'.jpg')).exists() and not sys.argv[1:]:continue
  samples(k,W/k/'original.mp4')


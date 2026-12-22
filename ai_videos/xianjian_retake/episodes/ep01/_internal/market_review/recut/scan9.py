from timeline9 import *
from inspect9 import cv2,np
def take(path,indices):
 cap=cv2.VideoCapture(str(path));th={}
 for pos in sorted(set(indices)):
  k=int(cap.get(1))
  if k>pos or pos-k>33:cap.set(1,pos)
  while cap.get(1)<pos:assert cap.grab()
  ok,p=cap.read();assert ok,pos
  th[pos]=p
 cap.release();return th
def sheet(name,img,pairs,cols=5,width=262):
 grid=[];h=round(width*9/16)
 for i,txt in pairs:
  x=cv2.resize(img[i],(width,h),interpolation=cv2.INTER_AREA)
  x=np.pad(x,((0,18),(0,1),(0,0)));cv2.putText(x,txt,(4,len(x)-4),0,.44,(240,232,196),1,cv2.LINE_AA);grid.append(x)
 while len(grid)%cols:grid.append(np.zeros_like(x))
 cv2.imwrite(str(rd/(name+'.jpg')),np.vstack([np.hstack(grid[i:i+cols])for i in range(0,len(grid),cols)]),[cv2.IMWRITE_JPEG_QUALITY,91])
def go():
 q=read(rd/'edit.json');pairs=[]
 for i,x in enumerate(q['clips']):
  for p in [x['at']+min(x['count']//2,4),x['at']+x['count']//2,x['at']+x['count']-2]:
   pairs.append((p,'%02d %6.2f '%(i,p/24)+x['key'][4:]))
 th=take(rd/'video.mp4',[p for p,_ in pairs])
 for i in range(0,len(pairs),42):sheet('check'+str(i//42),th,pairs[i:i+42],6,220)
if __name__=='__main__':go()

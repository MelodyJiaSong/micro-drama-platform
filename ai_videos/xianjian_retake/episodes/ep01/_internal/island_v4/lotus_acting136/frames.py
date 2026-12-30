from episode import *
import cv2 as cv
import numpy as np
cv.setNumThreads(2)
def cards(f,ranges,cols,rows,intervals,width,prefix):
 cap=cv.VideoCapture(str(f)); assert cap.isOpened()
 height=round(width*9/16)
 targets=defaultdict(list);coords={}
 for j,(k,a,b) in enumerate(ranges):
  coords[k]=[]
  for i,x in enumerate(intervals):
   nt=a+round((b-1-a)*x)
   targets[nt].append((j,k,i))
   coords[k].append(nt)
 numbers=sorted(targets)
 panel=None;idx=-1;rowh=height+24
 for fr in range(numbers[-1]+1):
  assert cap.grab(),(fr,numbers[-1])
  if fr not in targets:continue
  ret,m=cap.retrieve();assert ret
  for j,k,z in targets[fr]:
   page=j//rows;row=j%rows
   if page!=idx:
    if panel is not None:assert cv.imwrite(str(u/f'{prefix}{idx+1:02d}.jpg'),panel,[cv.IMWRITE_JPEG_QUALITY,91])
    idx=page;panel=np.full((rowh*min(rows,len(ranges)-page*rows),cols*width,3),20,dtype='uint8')
   x=z*width;y=row*rowh
   panel[y+24:y+24+height,x:x+width]=cv.resize(m,(width,height),interpolation=cv.INTER_AREA)
   cv.putText(panel,f'{k} | {fr}  {display(fr)}',(x+6,y+17),cv.FONT_HERSHEY_SIMPLEX,.46,(181,228,248),1,cv.LINE_AA)
 assert cv.imwrite(str(u/f'{prefix}{idx+1:02d}.jpg'),panel,[cv.IMWRITE_JPEG_QUALITY,91])
 cap.release()
 return coords
if __name__=='__main__':
 assert sha(film)==cur['sha256']
 index=cards(film,[(f'{j:02} {label(j)}',a,b)for j,(a,b) in enumerate(ct,1)],5,5,[0,.23,.52,.8,1],352,'reel')
 write(u/'index.json',dict(sha256=cur['sha256'],referenceUse='preview-only',purpose='comparison',pairs=index))
 print(len(index),len(list(u.glob('reel*.jpg'))))

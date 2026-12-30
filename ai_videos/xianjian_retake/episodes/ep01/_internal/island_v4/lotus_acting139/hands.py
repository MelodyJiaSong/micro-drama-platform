from episode import *
import cv2 as cv,numpy as np
cv.setNumThreads(1)
folder=u/'vfx'
m=i/'lotus_take115/S36-G04-1/original.mp4'
cap=cv.VideoCapture(str(m));fr={}
for j in range(156):
 ok,im=cap.read();assert ok
 if 60<=j<89 or 109<=j<130 or 133<=j<156:fr[j]=im
cap.release()
xx=[470,473,481,494,492,494,500,498,504,515,523,532,540,552,563,573,583,594,604,614,621,627,632]
yy=[355,354,353,349,346,347,350,355,356,358,363,369,370,372,376,380,384,385,384,383,383,382,382]
def track(x=xx,y=yy,frames=fr,vis='handraw'):
 photos=[]
 for j in range(133,156):
  cx,cy=x[j-133],y[j-133]
  t=frames[j][cy-32:cy+32,cx-43:cx+43]
  a=cv.resize(t,(172,128),interpolation=cv.INTER_LINEAR)
  for dx in (-1,1):
   cv.line(a,(86+dx*14,64),(86+dx*26,64),(190,234,49),1)
   cv.line(a,(86,64+dx*14),(86,64+dx*26),(190,234,49),1)
  cv.putText(a,str(j),(1,123),0,.46,(246,247,240),1)
  photos.append(a)
 photos.append(np.zeros_like(a));cv.imwrite(str(u/(vis+'.jpg')),np.vstack([np.hstack(photos[j:j+6])for j in range(0,24,6)]))

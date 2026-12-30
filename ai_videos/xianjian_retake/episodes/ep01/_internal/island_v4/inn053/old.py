from base53 import *
import cv2,numpy as np
v=cv2.VideoCapture(P['source']['path'])
for l,r,name in [(4548,4730,'approach'),(6810,7100,'jug'),(7100,7660,'jug2'),(7670,8319,'leave')]:
 v.set(1,l)
 fs=[]; frames=list(map(int,np.linspace(l,r-1,30)))
 for n in range(l,r):
  assert v.grab()
  if n in frames:
   f=cv2.resize(v.retrieve()[1],(288,162),interpolation=3)
   cv2.putText(f,str(n),(8,21),0,.62,(235,255,60),2,cv2.LINE_AA);fs.append(f)
 cv2.imwrite(str(W/(name+'.jpg')),np.vstack([np.hstack(fs[n:n+5])for n in range(0,30,5)]),[1,95])

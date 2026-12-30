from core import *
import cv2
for f in ['review.mp4','paired.mp4']:
 file=H/'caption'/f
 c=cv2.VideoCapture(str(file))
 assert c.isOpened() and int(c.get(cv2.CAP_PROP_FRAME_COUNT))==4943
 c.release()
 assert not read(H/'sound.json').get('lines')
 temp=H/('pending_'+f)
 if not temp.exists():os.link(file,temp)
 temp.replace(H/f)
c=cv2.VideoCapture(str(H/'review.mp4'))
import numpy as np
out=[]
for t in (61.86,63.22,69.48,72.51):
 c.set(1,int(t*24));ok,a=c.read();assert ok
 out.append(cv2.resize(a,(480,270),interpolation=cv2.INTER_AREA))
c.release();cv2.imwrite(str(H/'sample.jpg'),np.vstack([np.hstack(out[:2]),np.hstack(out[2:])]))
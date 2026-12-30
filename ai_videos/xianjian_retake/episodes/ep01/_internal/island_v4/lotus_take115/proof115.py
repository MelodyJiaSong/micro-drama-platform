from base115 import *
import cv2,numpy as np
cv2.setNumThreads(2)
p=W/'edit35';edit=read(p/'cut.json')
assert sha(p/'cut.mp4')==edit['hash']and edit['duration']==207
slots={s['key']:s['t0'] for s in edit['slots']}
at=lambda k:slots[k]
parts=[list(range(at('S34-G03-1')-34,at('S34-G03-1')+6,4)),list(range(at('S34-G03-1')+2,at('S34-G03-1')+62,6)),list(range(at('S35-G02-2')-4,at('S35-G02-2')+36,4)),list(range(at('S37-G06-1')-19,at('S37-G06-1')+91,11)),[at('S37-G06-1')+v for v in (134,155,177,206,240)]+[at('S38-G01')+v for v in (86,122,163,200,245)]]
c=cv2.VideoCapture(str(p/'cut.mp4'),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
for z,times in enumerate(parts):
 res=[]
 for t in times:
  c.set(cv2.CAP_PROP_POS_FRAMES,t);ok,pic=c.read();assert ok
  res.append(cv2.resize(pic,(284,160),interpolation=cv2.INTER_AREA))
 cv2.imwrite(str(p/('reviewfix%d.jpg'%z)),np.vstack([np.hstack(res[:5]),np.hstack(res[5:])]),[1,95])
c.release()

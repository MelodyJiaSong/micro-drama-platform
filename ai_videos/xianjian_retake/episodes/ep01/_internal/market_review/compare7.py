from pathlib import Path
import numpy as np,cv2,json
b=Path(__file__).resolve().parent;w=b.parent/'market_720/cut'
new=sorted(w.glob('ep1_s8_g3*.mp4'),key=lambda p:p.stat().st_mtime)[-1]
cap=cv2.VideoCapture(str(new));pics=[]
for f in [5,148,343,344,429,440,441,460,466,482,512,553,587,600,619]:
 cap.set(1,f);ok,p=cap.read();assert ok
 if f in [343,344,429,440,441]:p=cv2.resize(p,(304,180))
 else:p=cv2.resize(p[86:538,370:920],(304,180))
 pics.append(p)
cap.release();cv2.imwrite(str(b/'shoulders.jpg'),np.vstack([np.hstack(pics[f:f+3])for f in range(0,len(pics),3)]))
print(new.name)

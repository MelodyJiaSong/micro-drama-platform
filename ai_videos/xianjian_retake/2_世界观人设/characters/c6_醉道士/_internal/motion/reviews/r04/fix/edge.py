from basis import *
import numpy as np
from PIL import Image
sys.path.insert(0,str(m))
from scan import open_take
base=open_take('baseline','altar')
def pix(i):return base.frame(i)[:,:,2::-1].copy()
for n in [249,278,282,286,287,288]:
 im=pix(n);Image.fromarray(im).resize((1920,1200),resample=Image.Resampling.NEAREST).save(x/(str(n)+'.png'))
p,q=pix(286),pix(287)
diff=np.max(np.abs(p.astype('int16')-q.astype('int16')),axis=-1)
ys,xs=np.where(diff>0)
print(len(xs),'px changed',list(zip(xs.tolist(),ys.tolist())))
for i,j in zip(xs,ys):print(i,j,p[j,i].tolist(),q[j,i].tolist())
for n in [286,287,288]:
 m0=pix(n)
 # Pixel colors in the hand region plus the leftward blade.
 print(n,'bright',[(int(i),int(j),m0[j,i].tolist()) for j in range(95,111) for i in range(207,234) if min(m0[j,i])>=165][:24])
base.close()

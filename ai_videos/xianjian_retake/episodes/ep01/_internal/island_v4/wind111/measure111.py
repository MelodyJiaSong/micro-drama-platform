from common111 import *
import numpy as np,cv2, soundfile as sf
from mix111 import SR,samples,stock,ix
def test(mp):
 cap=cv2.VideoCapture(str(mp));cap.set(cv2.CAP_PROP_POS_FRAMES,2328)
 mask=[];light=[]
 for i in range(109):
  ok,f=cap.read();assert ok
  b,g,r=cv2.split(f[50:,610:].astype('f'))
  mask.append(float(np.mean((r-b>49)&(r>145)&(r-g>2))))
  light.append(float(np.percentile(.3*r+.6*g+.1*b,95)))
 cap.release()
 return dict(orangeMax=max(mask[37:84]),count=sum(x>.002 for x in mask),p95=max(light[37:84]))
a=test(V/'double.mp4');b=test(W/'wind-match.mp4')
y=samples(W/'wind-match.mp4').mean(1);z=stock(186)[:,0]
at=ix(read(W/'cry-edit.json')['cry'])
c=float(np.corrcoef(y[at:at+len(z)],z)[0,1])
print(a,b,c)
assert c>.36 and b['orangeMax']<.001 and b['orangeMax']<.04*a['orangeMax']
save(W/'measure.json',dict(version=sha(W/'wind-match.mp4'),was=a,now=b,stock186=c))


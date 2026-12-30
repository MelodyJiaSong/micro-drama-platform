import cv2,numpy as np,json,sys
from pathlib import Path
H=Path(__file__).parent
s=json.loads((H/'track.json').read_bytes())['shots']
def grid(rows,name,n=5,w=306):
 h=int(w*9/16)
 m=np.zeros((h*((len(rows)+n-1)//n),w*n,3),np.uint8)
 for i,r in enumerate(rows):
  f=r['mid'];a=cv2.imread(str(H/'both'/f'f{f:04}.png'))
  if a is None:continue
  b=cv2.resize(a[:,:960],(w,h),interpolation=cv2.INTER_AREA);cv2.putText(b,str(r['n']),(3,19),0,.55,(0,0,0),3);cv2.putText(b,str(r['n']),(3,19),0,.55,(255,255,255),1)
  m[i//n*h:(i//n+1)*h,i%n*w:i%n*w+w]=b
 cv2.imwrite(str(H/(name+'.jpg')),m)
if len(sys.argv)>1:grid([s[int(j)-1]for j in sys.argv[1:]],'select',3,444)
else:
 for i in range(3):grid(s[i*35:i*35+35],str(i))

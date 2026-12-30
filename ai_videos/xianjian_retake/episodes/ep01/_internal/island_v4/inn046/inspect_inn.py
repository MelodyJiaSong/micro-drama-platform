from pathlib import Path
import cv2,numpy as np,json,hashlib
W=Path(__file__).resolve().parent
I=W.parent
E=I.parents[1]
P=E/'previews/ep01_threshold_cut'
Q=json.loads((P/'preview.json').read_text('utf8'))
V=P/'screen_b12ad8334656.mp4'
C=I/'rim/finish'
def grid(name,rows,w=265,n=5):
 h=round(w*9/16);arr=[]
 for p,fs in rows:
  cap=cv2.VideoCapture(str(p),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
  prev=-1
  for k in fs:
   if k-prev>75 or k<=prev:cap.set(1,k)
   else:
    for _ in range(k-prev-1):cap.grab()
   ok,b=cap.read();assert ok,(p,k)
   img=cv2.resize(b,(w,h),interpolation=3)
   cv2.putText(img,str(k),(4,16),0,.46,(0,0,0),3)
   cv2.putText(img,str(k),(4,16),0,.46,(0,255,255),1)
   arr.append(img);prev=k
  cap.release()
 while len(arr)%n:arr.append(np.zeros_like(arr[0]))
 cv2.imwrite(str(W/(name+'.jpg')),np.vstack([np.hstack(arr[i:i+n])for i in range(0,len(arr),n)]))
if __name__=='__main__':
 grid('before',[(V,list(range(4480,5380,30))+list(range(6824,8224,32)))],230,6)
 print(E)

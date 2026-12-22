import cv2,numpy as np,json,sys,subprocess
from pathlib import Path
b=Path(__file__).resolve().parent;ep=b.parents[1];w=ep/'_internal/threshold_fixes'
for k in sys.argv[1:]:
 f=w/'ledger'/('ep1_s'+k+'.json');r=json.loads(f.read_text('utf8'))
 if not 'path'in r:print(k,r['status']);continue
 vf=r['path'];v=cv2.VideoCapture(vf);rate=v.get(5);dur=v.get(7)/rate;print(vf,dur)
 i=0;p=[]
 while v.grab():
  if i%round(rate*.5)==2:
   x=v.retrieve()[1];x=cv2.resize(x,(330,186),interpolation=cv2.INTER_AREA);cv2.putText(x,'%.2f'%(i/rate),(3,17),0,.52,(80,250,240),1,cv2.LINE_AA);p.append(x)
  i+=1
 while len(p)%4:p.append(np.zeros_like(x))
 cv2.imwrite(str(b/(k+'.jpg')),np.vstack([np.hstack(p[i:i+4])for i in range(0,len(p),4)]))
 subprocess.run(['ffmpeg','-v','error','-y','-i',vf,'-ar','16000','-ac','1',str(b/(k+'.wav'))],check=True)


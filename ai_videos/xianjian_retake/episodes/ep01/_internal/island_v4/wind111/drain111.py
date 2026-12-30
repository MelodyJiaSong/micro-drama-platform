from common111 import *
import numpy as np,cv2
cv2.setNumThreads(3)
def sat(x):
 v=np.clip(x,0,1)
 return v*v*(3-2*v)
source=V/'G12/fixed.mp4'
capture=cv2.VideoCapture(str(source));assert capture.get(7)==120
w,h=int(capture.get(3)),int(capture.get(4)); print(w,h)
p=sp.Popen(['ffmpeg','-v','error','-y','-nostdin','-f','rawvideo','-s',f'{w}x{h}','-pix_fmt','bgr24','-r','24','-i','-','-pix_fmt','yuv420p','-c:v','libx264','-crf','11','-preset','veryfast','-threads','5','-an',W/'fall.mp4'],stdin=sp.PIPE)
x,y=np.meshgrid(np.arange(w,dtype=np.float32)/w,np.arange(h,dtype=np.float32)/h)
for i in range(120):
 a,f=capture.read();assert a
 if 39<=i<112:
  b,g,r=cv2.split(f.astype(np.float32))
  roll=sat((i-38)/3)*sat((111-i)/13)
  if i==40:roll=1
  right=sat((x-(.416 if i<52 else .382))/.092)
  if i<52:right=np.maximum(right,sat((r-b-35)/42)*sat((x-.345)/.048))
  warm=np.maximum(sat((r-b-1)/29),sat((g-b-11)/34))
  gate=cv2.GaussianBlur(warm,(0,0),5.)
  amount=right*roll*np.maximum(gate*.88,warm)
  base=.26*r+.55*g+.19*b
  # Recover damp earth by balancing the less-exposed blue plane against the red spill.
  level=.55*b+.45*base
  hard=sat((r-b-6)/54)
  level=level*(1-.29*hard)-7*hard
  # keep the veins, surviving edge lighting and a trace of brown in the wilting tips
  detail=base-cv2.GaussianBlur(base,(0,0),2.3)
  level=level-.58*np.maximum(level-77,0)*sat((gate-.2)/.46)
  level=level+(detail*.50-8)*sat((gate-.18)/.53)
  level=np.maximum(level,14)
  if i>=68:
   level+=(np.minimum(12,115-level))*sat((i-68)/6)

  grey=sat((i-42)/20)
  b1=level*(.88+.02*grey)+3
  r1=level*(.76+.299*grey)+2
  g1=level*(1.105-.105*grey)+2
  for u,v in [(b,b1),(g,g1),(r,r1)]:u+=amount*(v-u)
  f=np.uint8(np.clip(cv2.merge((b,g,r))+.5,0,255))
 p.stdin.write(f.tobytes())
p.stdin.close();capture.release();assert not p.wait()
save(W/'fall.json',dict(input=sha(source),result=sha(W/'fall.mp4'),frames=120,selector='right side keyed warm spill, original plate timing and pose'))

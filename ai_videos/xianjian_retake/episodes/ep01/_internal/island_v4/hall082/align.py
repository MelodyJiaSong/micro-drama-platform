from pathlib import Path
import sys, json, hashlib, subprocess as sp, time, cv2, numpy as np
from tools import video_review, shot_take
from tools.preview_handoff import digest
E=Path('ai_videos/xianjian_retake/episodes/ep01')
P=E/'previews'
I=E/'_internal/island_v4'
F=P/'ep01_hall080'
O=P/'ep01_hall076_cut'
T=P/'ep01_hall082_cut'
L=P/'ep01_hall082_pair'
W=I/'hall082'
V=W/'HallMatch01'
B=video_review.QUEUE/'ef4e7626aab444aea38b129d931ea163'
V.mkdir(parents=True,exist_ok=True)
def read(p):return json.loads(Path(p).read_bytes())
def save(p,q):
 tmp=p.with_suffix('.tmp')
 tmp.write_bytes((json.dumps(q,ensure_ascii=False,indent=2)+'\n').encode())
 tmp.replace(p)
def sha(p):return digest(Path(p))
def ff(*a):
 sp.run(['ffmpeg','-nostdin','-v','error','-y','-threads','6',*map(str,a)],check=True)
plan=read(B/'review.json')['plan']
assert read(B/'clicked.json')['digest']==video_review.fingerprint(read(B/'review.json'))
assert plan['source_hash']==sha(F/'preview.json')=='3f0b020f65a83a36cd5e611d6290da322da2726263cd52d5d718866bc1e24ba9'
assert len(plan['rows'])==1 and plan['rows'][0]['group']==V.name and plan['rows'][0]['seconds']==9
d=read(O/'preview.json')
src=Path(d['video'])
assert sha(src)==d['sha256']
from .rotoscope import clean
from scipy.interpolate import PchipInterpolator
from functools import lru_cache
raw=V/'original.mp4'
assert sha(raw)==read(V/'video.json')['sha']=='d9d15b011f180d5b11b71eb357e154be7bbea4204464de30541a342628ba4129'
cv2.setNumThreads(5)
def cap(v):return cv2.VideoCapture(str(v),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,4])
def frame(v,k):
 c=cap(v);c.set(1,k);ok,x=c.read();c.release();assert ok;return x
c=cap(raw);frames=[]
while True:
 ok,x=c.read()
 if not ok:break
 frames.append(x)
c.release();assert len(frames)==217
target=frame(src,3488)
def fit(a,b):
 f=cv2.SIFT_create()
 k,d=f.detectAndCompute(a,None);kk,dd=f.detectAndCompute(b,None)
 matches=[i for i,j in cv2.BFMatcher().knnMatch(d,dd,k=2) if i.distance<.7*j.distance]
 u=np.float32([k[i.queryIdx].pt for i in matches]);v=np.float32([kk[i.trainIdx].pt for i in matches])
 mat,mask=cv2.estimateAffinePartial2D(u,v,ransacReprojThreshold=5)
 assert mask.sum()>700 and np.linalg.norm(mat[:,:2]-np.eye(2))<.04
 return mat,int(mask.sum())
mat,count=fit(frames[-1],target)
print('join',mat,count,flush=True)
@lru_cache(4)
def plate(k):return clean(frames,int(k))
xx,yy=np.meshgrid(np.arange(1280,dtype=np.float32),np.arange(720,dtype=np.float32))
def flow(a,b):
 p,q=[cv2.resize(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY),(640,360),interpolation=cv2.INTER_AREA) for x in (a,b)]
 dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
 return cv2.resize(dis.calc(p,q,None),(1280,720))*2
def motion(a,b,f):
 u=flow(a,b);v=flow(b,a)
 return cv2.addWeighted(cv2.remap(a,xx-u[:,:,0]*f,yy-u[:,:,1]*f,cv2.INTER_LINEAR,borderMode=1),1-f,cv2.remap(b,xx-v[:,:,0]*(1-f),yy-v[:,:,1]*(1-f),cv2.INTER_LINEAR,borderMode=1),f,0)
def interpolate(t):
 k=int(t);f=t-k
 if f<.04:return plate(k)
 if f>.96:return plate(k+1)
 return motion(plate(k),plate(k+1),f)
# The trailing frame of 080 and the next shot are both native 720p.
# Keep the take at native size. Match the individual stable areas to the next
# native plate at 1:1 by a tracking dissolve. The central performance plays
# continuously past the cut. Do not dissolve over her mouth or her gesture.
def ramp(t):
 p=min(1.,max(0.,t))
 return p*p*(3.-2*p)
def camera(j):
 p=ramp((j-122)/85)
 # Slight pan continues into the rightward motion of the retained move.
 vx=1.28*max(0.,j-207)**2/18 if j>207 else 0.
 return np.float32([[1,0,5.2*p+vx],[0,1,9.1*p]])
def translate(a,m):
 return cv2.warpAffine(a,m,(1280,720),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
base=translate(frames[216],camera(215))
plate_next=translate(target,np.float32([[1,0,-1.28],[0,1,0]]))
ref_u=flow(base,plate_next)
ref_v=flow(plate_next,base)
# Only use a stable residual registration field. Filter subpixel noise.
@lru_cache(1)
def registration():
 u=cv2.GaussianBlur(ref_u,(31,31),6.)
 v=cv2.GaussianBlur(ref_v,(31,31),6.)
 for u0 in (u,v):
  np.clip(u0[:,:,0],-10,10,out=u0[:,:,0])
  np.clip(u0[:,:,1],-7,7,out=u0[:,:,1])
 return u,v
def conform(frame,j):
 if j<=122:return frame
 p=ramp((j-122)/85.)
 m=camera(j)
 # Native grid translation. Track vertical beam edges and the stationary
 # people at the sides just before the cut to avoid brightness/sharpness pop.
 x=xx-m[0,2];y=yy-m[1,2]
 u,v=registration()
 f=ramp((j-178.)/37.)
 a=cv2.remap(frame,x-u[:,:,0]*f,y-u[:,:,1]*f,cv2.INTER_CUBIC,borderMode=1)
 amount=.27*p
 a=cv2.addWeighted(a,1.+amount,cv2.GaussianBlur(a,(5,5),1.15),-amount,0)
 a=a.astype('float32')-np.float32([.64,2.52,1.89])*p
 edge=np.clip((4.-np.minimum(x,y))/6,0.,1.)*p
 if j>=194:
  # Ease toward the camera speed at f3488; on the outer stationary set
  # use the sharp retained plate itself. The moving woman stays on her take.
  g=ramp((j-195.)/21)
  h=np.clip(np.maximum((399-xx)/34,(xx-632)/72),0.,1.)
  h=np.maximum(h,np.clip((186-yy)/42,0.,1.))
  h=h*h*(3-2*h)
  k=(g*h).astype('float32')
  alpha=np.maximum(edge,k)
  qx=xx-v[:,:,0]*(1.-f)+(camera(215)[0,2]-m[0,2])+1.28
  qy=yy-v[:,:,1]*(1.-f)+(camera(215)[1,2]-m[1,2])
  b=cv2.remap(target,qx,qy,cv2.INTER_CUBIC,borderMode=1)
 else:b=target;alpha=edge
 return np.round(a+(b-a)*alpha[:,:,None]).clip(0,255).astype(np.uint8)
# Original vocal timing measured in the 076 mix. Skip a silent hesitation
# before the turn, preserve continuous movement on the walk to the door.
anchors=[(0,5),(17,22),(20,25.5),(21,28),(22,32),(23,37),(25,42),(29,50.8),(33,59),(36,63),(42,69),(53,78),(62,86),(74,98),(83,107),(106,121),(126,133),(137,142),(148,153),(165,170),(174,179),(183,192),(190,199),(198,205.75),(203,208.2),(209,211.6),(215,216)]
convert=PchipInterpolator(*zip(*anchors))
tmap=[]
out=V/'candidateB.mp4'
tmp=V/'aligned.working.mp4'
enc=sp.Popen(['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','24','-i','-','-an','-vf','format=yuv420p,setsar=1','-c:v','libx264','-threads','7','-preset','medium','-crf','10','-g','48','-colorspace','bt709','-pix_fmt','yuv420p',str(tmp)],stdin=sp.PIPE)
try:
 for j in range(216):
  t=round(float(convert(j)),6)
  if abs(t-round(t))<.04:t=round(t)
  tmap.append(t)
  z=conform(interpolate(t),j)
  enc.stdin.write(z.tobytes())
finally:enc.stdin.close()
assert enc.wait()==0
ff('-xerror','-i',tmp,'-f','null','-')
tmp.replace(out)
save(V/'candidateB.json',dict(sha256=sha(out),raw=sha(raw),frames=216,anchors=anchors,sourceFrames=tmap,fit216_to3488=mat.tolist(),fitPairs=count,projection='1280 × 720 native, residual optical registration and 1:1 tracked plate on static margins',nextPlate=3488,backgroundPlate=128,matte=sha(W/'rotoscope.py'),script=sha(W/'align.py'),originalEpisode=sha(src),reason='只用本条空廊及相邻保留镜。按原声位置重排画面，原第 128 帧配准逐帧补穿帮，门槛暗部恢复地板纹理，尾段逐步对齐保留镜。'))
print(sha(out),flush=True)

from pathlib import Path
import json,cv2,numpy as np,hashlib,copy,subprocess as sp
E=Path('ai_videos/xianjian_retake/episodes/ep01')
P=E/'previews'
I=E/'_internal/island_v4'
U=I/'inn056'
D=Path('.audit/adhoc_agents/2026-12-26/ep1s2-motion')
D.mkdir(exist_ok=True,parents=True)
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
d=read(P/'ep01_inn071_cut/preview.json')
src=Path(d['video'])
from tools.scene_review import Scene,Episode
s=Scene('xianjian_retake','ep01','s2')
def sheet(p,ks,name,w=310,n=4):
 c=cv2.VideoCapture(str(p));arr=[]
 for k in ks:
  c.set(1,k);ok,x=c.read();assert ok,k
  y=cv2.resize(x,(w,round(w*9/16)),interpolation=cv2.INTER_AREA)
  cv2.putText(y,str(k),(6,17),0,.49,(0,245,255),1,cv2.LINE_AA);arr.append(y)
 c.release();cv2.imwrite(str(D/(name+'.jpg')),np.vstack([np.hstack(arr[i:i+n]) for i in range(0,len(arr),n)]))
p=next((E/'scenes/s2/groups/g2/renders').glob('*614cc374/generation.json'))
j=read(p)
sha=lambda f:hashlib.file_digest(Path(f).open('rb'),'sha256').hexdigest()
from tools.preview_handoff import check
from PIL import Image
import shutil
H=I/'hall074'
F=P/'ep01_hall074'
R=F/'_internal'
for dpath in [H,R,H/'frames']:dpath.mkdir(exist_ok=True,parents=True)
save=lambda f,x:f.write_bytes((json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode())
old=read(P/'ep01_inn056_inputs/audio_preview.json')['seedance']['groups'][0]
def frame(v,k):
 c=cv2.VideoCapture(str(v));c.set(1,k);ok,x=c.read();c.release();assert ok;return x
def small(im,w=620):
 return cv2.resize(im,(w,round(im.shape[0]*w/im.shape[1])),interpolation=cv2.INTER_AREA)
W=I/'hall075';W.mkdir(exist_ok=True)
B=Path('.audit/video_review')/read(H/'review.json')['batch']
plan=read(B/'review.json')['plan']
assert sha(F/'preview.json')==plan['source_hash'] and len(plan['rows'])==1 and plan['rows'][0]['group']=='HallAct01' and plan['rows'][0]['seconds']==9
assert sha(src)==d['sha256']
V=W/'HallAct01'
Y=W/'edit'
T=P/'ep01_hall076_cut'
L=P/'ep01_hall076_pair'
def ff(*args):
 sp.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-threads','5',*map(str,args)],check=True)
def snap(file,t,img):
 ff('-ss',t,'-i',file,'-frames:v','1','-q:v','2',img)
def samples(file,t=0,length=9):
 return np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-loglevel','error','-ss',str(t),'-i',str(file),'-vn','-t',str(length),'-ac','1','-ar','24000','-f','f32le','-']),np.float32)
def envelope(x):
 return (10*np.log10(1e-10+np.mean(x[:len(x)//1200*1200].reshape(-1,1200)**2,axis=1))).round().astype(int)
def waves(name,x):
 z=envelope(x)
 print(name,' '.join(f'{k//20}.'+''.join('·▁▂▃▄▅▆▇█'[min(8,max(0,(int(i)+50)//5))] for i in z[k:k+20]) for k in range(0,len(z),20)))
raw=V/'original.mp4'
assert sha(raw)==read(V/'video.json')['sha']
out=V/'aligned.mp4'
cap=cv2.VideoCapture(str(raw))
cv2.setNumThreads(5)
enc=sp.Popen(['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','24','-i','-','-an','-vf','format=yuv420p,setsar=1','-c:v','libx264','-threads','7','-preset','veryfast','-crf','10','-g','48','-colorspace','bt709','-pix_fmt','yuv420p',str(out)],stdin=sp.PIPE)
xx,yy=np.meshgrid(np.arange(1280,dtype=np.float32),np.arange(720,dtype=np.float32))
def flow(a,b):
 ga,gb=[cv2.resize(cv2.cvtColor(img,cv2.COLOR_BGR2GRAY),(640,360),interpolation=cv2.INTER_AREA) for img in (a,b)]
 dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
 return cv2.resize(dis.calc(ga,gb,None),(1280,720))*2
def motion(a,b,f):
 u=flow(a,b);v=flow(b,a)
 return cv2.addWeighted(cv2.remap(a,xx-u[:,:,0]*f,yy-u[:,:,1]*f,cv2.INTER_LINEAR,borderMode=1),1-f,cv2.remap(b,xx-v[:,:,0]*(1-f),yy-v[:,:,1]*(1-f),cv2.INTER_LINEAR,borderMode=1),f,0)
# Match the original inn's muted brown shadows, keeping detail in the black robe.
x=np.arange(256,dtype=np.float32)
lut=np.stack([np.interp(x,[0,24,64,126,192,235,255],c)for c in ([3,23,60,118,185,234,254],[2,22,59,119,188,234,255],[2,23,62,125,194,236,255])],axis=1).round().astype('uint8')[None,:,:]
def grade(a):
 return cv2.LUT(a,lut)
last=-1;anchors=[(0,0),(25,22),(47,47),(63,63),(139,133),(206,200),(215,209)]
mapping=[]
try:
 for j in range(216):
  t=round(float(np.interp(j,*zip(*anchors))),6)
  mapping.append(t)
  while last<int(np.ceil(t)):
   if last>=0:prior=now
   ok,now=cap.read();assert ok
   last+=1
  z=now if t==last else motion(prior,now,t-int(t))
  enc.stdin.write(grade(z).tobytes())
finally:enc.stdin.close();cap.release()
assert enc.wait()==0
save(V/'alignment.json',dict(sha256=sha(out),raw=sha(raw),frames=216,anchors=anchors,sourceFrames=mapping,reason='首句贴原声，招呼时背对镜头。婶婶交代的口型顺延六帧，随转身切回 R02 原片第 89 帧。'))
print(sha(out)[:12])


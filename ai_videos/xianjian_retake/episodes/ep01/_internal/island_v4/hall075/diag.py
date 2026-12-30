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
import av
q=V/'original.mp4'
assert sha(q)==read(V/'video.json')['sha']
with av.open(str(q)) as doc:
 print('raw',[(s.type,s.duration*s.time_base,s.frames) for s in doc.streams])
 st=doc.streams.video[0];print(st.width,st.height,st.average_rate)
ks=[0,11,22,32,44,56,68,80,92,104,116,128,136,145,154,164,175,184,192,201,208,211,213,215]
cap=cv2.VideoCapture(str(q));fps=cap.get(5)
arr=[];stats=[];delta=[]
prev=None;i=0
while True:
 ok,x=cap.read()
 if not ok:break
 y=small(x,352)
 g=cv2.cvtColor(y,cv2.COLOR_BGR2GRAY)
 if prev is not None:delta.append((round(float(cv2.absdiff(prev,g).mean()),2),i))
 prev=g
 stats.append((i,round(g.mean(),2),round(g.std(),2)))
 if i in [min(int(cap.get(7))-1,round(k*fps/24)) for k in ks]:
  cv2.putText(y,str(i),(9,21),0,.55,(0,245,255),1,cv2.LINE_AA);arr.append(y)
 i+=1
cap.release()
while len(arr)%4:arr.append(arr[-1])
cv2.imwrite(str(W/'take76.jpg'),np.vstack([np.hstack(arr[i:i+4]) for i in range(0,len(arr),4)]))
save(V/'rawcheck.json',dict(fps=fps,frames=i,stats=stats,delta=delta))
print('delta',sorted(delta)[-6:])
waves('new',samples(q));waves('prior',samples(src,3272/24))


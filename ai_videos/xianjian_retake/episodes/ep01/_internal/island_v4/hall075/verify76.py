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
q=read(T/'preview.json');p=Path(q['video'])
assert sha(p)==q['sha256']
assert len(d['items'])==len(q['items']) and all(a['shot']==b['shot'] and a['t']==b['t'] and a['end']==b['end'] and Path(b['image']).is_file() for a,b in zip(d['items'],q['items']))
with av.open(str(p)) as c:
 v=c.streams.video[0];a=c.streams.audio[0]
 assert v.frames==8295 and v.width==1280 and v.height==720
 assert sorted(round(z.pts*z.time_base*24) for z in c.demux(v) if z.pts is not None)==list(range(8295))
 assert abs(q['duration']-8295/24)<1/24
 print('duration',q['duration'],float(a.duration*a.time_base))
ff('-xerror','-i',p,'-f','null','-')
ff('-ss',133,'-i',p,'-t',16,'-c:v','libx264','-threads',6,'-crf',13,'-c:a','aac','-b:a','256k','-movflags','+faststart',Y/'review.mp4')
ff('-ss',136,'-i',p,'-vf',"select='eq(n,7)+eq(n,8)+eq(n,19)+eq(n,53)+eq(n,105)+eq(n,154)+eq(n,176)+eq(n,210)+eq(n,223)+eq(n,224)+eq(n,241)+eq(n,260)',scale=360:202,tile=4x3",'-frames:v',1,W/'join76.jpg')
save(Y/'verified.json',dict(sha256=sha(p),clip=sha(Y/'review.mp4'),frames=8295,timeline=len(q['items']),audio=read(Y/'verify.json')['unchanged'][-1],duration=q['duration']))
print('decode ok',sha(p)[:12],sha(Y/'review.mp4')[:12])

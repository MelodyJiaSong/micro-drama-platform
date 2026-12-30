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
H=I/'hall073'
F=P/'ep01_hall073'
R=F/'_internal'
for dpath in [H,R,H/'frames']:dpath.mkdir(exist_ok=True,parents=True)
save=lambda f,x:f.write_bytes((json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode())
old=read(P/'ep01_inn056_inputs/audio_preview.json')['seedance']['groups'][0]
def frame(v,k):
 c=cv2.VideoCapture(str(v));c.set(1,k);ok,x=c.read();c.release();assert ok;return x
def small(im,w=620):
 return cv2.resize(im,(w,round(im.shape[0]*w/im.shape[1])),interpolation=cv2.INTER_AREA)
def ff(*args):sp.run(['ffmpeg','-y','-loglevel','error','-threads','4',*map(str,args)],check=True)
def media(n,a,b):
 ff('-framerate','24','-start_number','1','-i',H/n/'%04d.png','-frames:v',a,'-vcodec','libx264','-threads','5','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',b)
media('frames',136,H/'clay.mp4')
for a in [0,48]:
 f=3272-a
 v=('' if not a else '[0:v]split=2[x][y];[x]trim=start_frame=0:end_frame=48,setpts=PTS-STARTPTS[a];[y]trim=start_frame=184:end_frame=232,setpts=PTS-STARTPTS[b];[a][1:v][b]concat=n=3:v=1:a=0[v];')+f'[0:a]atrim=end_sample={(136+a*2)*2000},asetpts=PTS-STARTPTS[aud]'
 ff('-ss',f'{f/24:.8f}','-t',f'{(136+a*2)/24+.12}','-i',src,'-i',H/'clay.mp4','-filter_complex',v,'-map','[v]' if a else '1:v','-map','[aud]','-c:v','libx264' if a else 'copy','-threads','4','-c:a','aac','-b:a','256k','-movflags','+faststart',R/('context.mp4' if a else 'preview.mp4'))
ff('-i',R/'preview.mp4','-vn','-c:a','copy',R/'screen.m4a')
media('map',144,H/'position.mp4')
for file in [R/'preview.mp4',R/'context.mp4',H/'position.mp4']:
 print(file.name,sha(file)[:12],sp.check_output(['ffprobe','-v','error','-show_entries','stream=nb_frames,duration','-of','compact',file]).decode())


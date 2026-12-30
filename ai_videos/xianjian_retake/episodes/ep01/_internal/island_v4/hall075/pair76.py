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
q=read(T/'preview.json')
pair=read(F/'preview.json')
assert sha(q['video'])==q['sha256']
dest=L/'_internal'/q['sha256'][:12]
dest.mkdir(parents=True,exist_ok=True)
movie=dest/'excerpt.mp4'
ff('-ss','136.33333333','-i',q['video'],'-t','9','-map','0:v:0','-map','0:a:0','-c:v','copy','-af','atrim=end_sample=432000,asetpts=PTS-STARTPTS','-c:a','aac','-b:a','256k','-movflags','+faststart',movie)
import av
with av.open(str(movie)) as a:
 if a.streams.video[0].frames!=216:
  ff('-ss','136.33333333','-i',q['video'],'-t','9','-map','0:v:0','-map','0:a:0','-c:v','libx264','-crf','12','-threads','6','-c:a','aac','-b:a','256k','-movflags','+faststart',movie)
pair.update(title='第一集 · 东廊迎客 · 076 回片试剪',tagline='S2 · ST3 到 ST7 转身 · 整集试剪中的 9 秒，含字幕与正片声音',video=movie.as_posix(),sha256=sha(movie))
pair['seedance']['cutSha256']=pair['sha256']
for row in pair['items']:
 item=next(x for x in q['items'] if x['shot']==row['shot'])
 row.update(image=item['image'],badge='回片试剪',title=item['title'],detail=item['detail'],note=item['note'],subtitle=item['subtitle'])
def nav(t,f,h,rest=''):
 return dict(label=t,href='/episode-preview?path='+f.as_posix()+'&v='+h[:12]+rest)
pair['navigation']=[nav('看整集',T,q['sha256'],'&scene=s2&shot=st3'),nav('对照 071',P/'ep01_inn071_cut',d['sha256'],'&scene=s2&shot=st3'),nav('对照走位预演',F,read(F/'preview.json')['sha256'])]
print(check(pair,spatial=True))
save(L/'preview.json',pair)
q['navigation'][2]=nav('新镜与拍摄资料',L,pair['sha256'],'&view=seedance')
save(T/'preview.json',q)
print(q['sha256'][:12],pair['sha256'][:12])


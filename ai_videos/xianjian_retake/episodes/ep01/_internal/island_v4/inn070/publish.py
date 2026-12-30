from pathlib import Path
import json,cv2,numpy as np,hashlib,av,soundfile as sf,subprocess as sp
W=Path('ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/inn070')
W.mkdir(exist_ok=True)
I=W.parent
P=I.parents[1]/'previews'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
d=read(P/'ep01_inn068_cut/preview.json')
src=Path(d['video'])
master=I/'inn056/mix.wav'

def frame(p,k):
 c=cv2.VideoCapture(str(p)); c.set(1,k); ok,img=c.read();c.release();assert ok;return img
def sheet(p,ks,name,w=340,n=3):
 c=cv2.VideoCapture(str(p));arr=[]
 for k in ks:
  c.set(1,k);ok,x=c.read();assert ok,k
  y=cv2.resize(x,(w,round(w*9/16)),interpolation=cv2.INTER_AREA)
  cv2.putText(y,str(k),(6,17),0,.49,(0,245,255),1,cv2.LINE_AA);arr.append(y)
 c.release();cv2.imwrite(str(W/(name+'.jpg')),np.vstack([np.hstack(arr[i:i+n]) for i in range(0,len(arr),n)]))

from tools.scene_review import Episode,Scene
E=P.parent
F=P/'ep01_inn070_bg'
F.mkdir(exist_ok=True)
R=F/'_internal'
R.mkdir(exist_ok=True)

import shutil,copy,re
def sha(f):return hashlib.file_digest(Path(f).open('rb'),'sha256').hexdigest()
def save(f,x):f.write_bytes((json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode('utf8'))
old=read(P/'ep01_inn056_inputs/audio_preview.json')['seedance']['groups']
from tools import video_review as vr
from tools.preview_handoff import check
A=F/'audio_preview.json'
U=I/'inn056';V=I/'inn067'
assert sha(A)==read(W/'link.json')['plan']
def raw(k):return (V if k.startswith('P') else U)/k/'original.mp4'

movie=W/'trial.mp4'
assert sha(src)==d['sha256']
folder=P/'ep01_inn071_cut'
h=sha(movie)
root=folder/'_internal'/h[:12];root.mkdir(parents=True,exist_ok=True)
trial=root/'trial.mp4'
if not trial.exists():shutil.copyfile(movie,trial)
assert sha(trial)==h
def href(path,hash_):
 return '/episode-preview?path='+path.as_posix()+'&v='+hash_[:12]
j=P/'ep01_inn071_pair';cliproot=j/'_internal'/h[:12];cliproot.mkdir(parents=True,exist_ok=True)
clip=cliproot/'pair.mp4'
# Use exactly the encoded picture in the master and trim the two-track audio to sample boundaries.
sp.run(['ffmpeg','-v','error','-y','-i',str(W/'part4976.mp4'),'-i',str(trial),'-map','0:v','-map','1:a:0','-af','atrim=start_sample=9952000:end_sample=10698000,asetpts=PTS-STARTPTS','-c:v','copy','-c:a','aac','-b:a','288k','-movflags','+faststart',str(clip)],check=True)
pair=read(A);pair.pop('audio');pair.pop('cues')
pair.update(title='客栈 · 071 两镜试剪 · 待审',tagline='本轮新镜 · 每镜背景和位置图来自同一套三维布景，生成资料可对照',version=j.name,video=clip.as_posix(),sha256=sha(clip),editVersion=h[:12])
pair['seedance']['cutSha256']=sha(clip)
for i,item in enumerate(pair['items']):
 item['photoAt']=(item['t']+item['end'])*.5
 item['shot']=item['key']
 item['note']=['注意右柱、方石座与门槛关系。','店巾换肩，葫芦与腿位有跳接，待复核。'][i]
 pic=cliproot/f'shot{i}.jpg'
 assert cv2.imwrite(str(pic),frame(clip,int(item['photoAt']*24)))
 item.update(image=pic.as_posix(),flag='review',badge=f'BG0{i+1} · 试剪')
pair['navigation']=[dict(label='观看 071 整集试剪',href=href(folder,h)),dict(label='EP1 复盘',href='/video-review/episodes/xianjian_retake/ep01')]
print(check(pair,spatial=True))
save(j/'preview.json',pair)
d.update(title='第 1 集 · 三更之约 · 客栈修订 071',tagline='5 分 46 秒 · 720p · 整集试剪 · 待审',video=trial.as_posix(),version=folder.name,editVersion=h[:12],sha256=h)
d['navigation']=[dict(label='看 071 两条新镜',href=href(j,sha(clip))),dict(label='本轮专属背景与位置图',href=href(j,sha(clip))+'&view=seedance'),dict(label='对照 068',href=href(P/'ep01_inn068_cut',read(P/'ep01_inn068_cut/preview.json')['sha256'])),dict(label='整集复盘',href='/video-review/episodes/xianjian_retake/ep01')]
d['notes'][0]=dict(title='071 · 酒剑仙讨酒',items=['03:12 酒剑仙坐在右柱下。再看 03:26，他仍靠柱坐着。','03:27 酒剑仙讨酒。留意他与右柱的接触和脚下的门槛。','03:37 切到第二机位，门柱间隙收窄，店巾、酒葫芦和腿位仍有跳接。'])
for idx,it in enumerate(d['items']):
 if 73<=idx<=77:
  it['photoAt']=(it['t']+it['end'])/2
  p=root/f'still{idx:03}.jpg'
  assert cv2.imwrite(str(p),frame(trial,round(it['photoAt']*24)))
  it['image']=p.as_posix()
 assert Path(it['image']).is_file() and 0<=it['t']<it['end']<=d['duration']+.01,(idx,it)
assert len(d['items'])==115
save(folder/'preview.json',d)
for item in [href(folder,h),href(j,sha(clip))]:print('http://127.0.0.1:8766'+item)


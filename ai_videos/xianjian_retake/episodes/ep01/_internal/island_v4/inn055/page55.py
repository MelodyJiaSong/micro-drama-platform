from pathlib import Path
import json,cv2,numpy as np,hashlib,av,soundfile as sf,subprocess as sp
W=Path('ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/inn055')
W.mkdir(exist_ok=True)
I=W.parent
P=I.parents[1]/'previews'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
d=read(P/'ep01_inn054_cut/preview.json')
src=Path(d['video'])
master=I/'inn054/mix.wav'

def frame(p,k):
 c=cv2.VideoCapture(str(p)); c.set(1,k); ok,img=c.read();c.release();assert ok;return img
def sheet(p,ks,name,w=340,n=3):
 c=cv2.VideoCapture(str(p));arr=[]
 for k in ks:
  c.set(1,k);ok,x=c.read();assert ok,k
  y=cv2.resize(x,(w,round(w*9/16)),interpolation=cv2.INTER_AREA)
  cv2.putText(y,str(k),(6,17),0,.49,(0,245,255),1,cv2.LINE_AA);arr.append(y)
 c.release();cv2.imwrite(str(W/(name+'.jpg')),np.vstack([np.hstack(arr[i:i+n]) for i in range(0,len(arr),n)]))
import os,shutil
from edit55 import frame
folder=P/'ep01_inn055_cut'
mp4=W/'trial.mp4'
sha=lambda x:hashlib.file_digest(x.open('rb'),'sha256').hexdigest()
assert sha(src)==d['sha256']
h=sha(mp4)
root=folder/'_internal'/h[:12]
root.mkdir(parents=True,exist_ok=True)
trial=root/mp4.name
if not trial.exists():shutil.copyfile(mp4,trial)
assert sha(trial)==h
d.update(title='第 1 集 · 三更之约 · 客栈修订 055',tagline='5 分 46 秒 · 720p · 客栈试剪，未锁片',duration=8295/24,video=trial.as_posix(),version=folder.name,editVersion=h[:12],sha256=h)
d['navigation']=[dict(label='对照上一版 054',href=f'/episode-preview?path={P.as_posix()}/ep01_inn054_cut'),d['navigation'][1]]
d['notes'][0]=dict(title='本轮看片 · 055',items=['02:26 婶婶走远，听见“小二”先看逍遥抬眼，等首领接着说才回双人景。','03:09 和 03:12 酒剑仙靠柱、回头。两处换近景，避开朝门外的靴尖。可连看 03:30 的屈膝坐姿。','本轮只改剪辑，沿用 054 的对白、配乐和时间轴。'])
details={54:'首领叫“小二”，逍遥抬眼。两人相对，首领开口包店。',67:'醉客在门槛内侧靠着圆柱，低头不语。',68:'逍遥收住笑。醉客听见脚步，靠着圆柱回头。'}
for i,it in enumerate(d['items']):
 if i in details:it['detail']=it['note']=details[i]
 if i==54:it.update(photoAt=3540/24)
 if i==68:it.update(photoAt=4665/24)
 if i in details:
  p=root/f'still{i:03}.jpg'
  assert cv2.imwrite(str(p),frame(trial,round(it['photoAt']*24)))
  it['image']=p.as_posix()
 assert Path(it['image']).is_file() and 0<=it['t']<it['end']<=d['duration']+.01,(i,it)
assert len(d['items'])==115
(folder/'preview.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
url=f'http://127.0.0.1:8766/episode-preview?path={folder.as_posix()}&v={h[:12]}'
print(url)


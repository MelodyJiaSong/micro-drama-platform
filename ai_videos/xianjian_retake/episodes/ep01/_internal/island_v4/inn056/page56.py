from pathlib import Path
import json,cv2,numpy as np,hashlib,av,soundfile as sf,subprocess as sp
W=Path('ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/inn056')
W.mkdir(exist_ok=True)
I=W.parent
P=I.parents[1]/'previews'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
d=read(P/'ep01_inn055_cut/preview.json')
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

from tools.scene_review import Episode,Scene
E=P.parent
F=P/'ep01_inn056_inputs'
F.mkdir(exist_ok=True)
R=F/'_internal'
R.mkdir(exist_ok=True)
old=read(P/'ep01_inn053/preview.json')['seedance']

import shutil
folder=P/'ep01_inn056_cut'
mp4=W/'trial.mp4'
sha=lambda x:hashlib.file_digest(x.open('rb'),'sha256').hexdigest()
assert sha(src)==d['sha256']
h=sha(mp4)
root=folder/'_internal'/h[:12]
root.mkdir(parents=True,exist_ok=True)
trial=root/mp4.name
if not trial.exists():shutil.copyfile(mp4,trial)
assert sha(trial)==h
d.update(title='第 1 集 · 三更之约 · 客栈修订 056',tagline='5 分 46 秒 · 720p · 整集试剪，未锁片',duration=8295/24,video=trial.as_posix(),version=folder.name,editVersion=h[:12],sha256=h)
d['navigation']=[dict(label='对照上一版 055',href=f'/episode-preview?path={P.as_posix()}/ep01_inn055_cut'),dict(label='本轮 6 条生成资料',href='/video-review/134fb6d57cfa4a388cc4c72415d6629a'),dict(label='整集复盘',href='/video-review/episodes/xianjian_retake/ep01')]
d['notes'][0]=dict(title='本轮看片 · 056',items=['02:17 迎客、让路，接着听婶婶交代逍遥。留意首领叫“小二”时走廊中三个人的反应。','03:09 和 03:12 酒剑仙靠柱、回头。用同一条全景分切，保留逍遥听完婶婶的话才走过去的反应。','03:27 讨酒。对照门槛、石地、靴子和圆柱，看逍遥如何从拒绝到犹豫。'])
details={50:'婶婶笑着转向客人。',51:'两名随从先后进房，婶婶转向逍遥。',52:'婶婶让逍遥招呼客人。',53:'婶婶说完去备酒菜。',54:'首领开口包店，逍遥听着。',55:'首领要请走其余客人。',67:'醉客靠着右侧的柱子歇脚，靴子落在石地上。',68:'逍遥收住笑。醉客听见脚步，靠着圆柱回头。',73:'醉客求逍遥行行好。',74:'逍遥怕婶婶责怪。',75:'嘴上催他走，逍遥却停了下来。',76:'醉客比划着只要一小口。',77:'逍遥心软，迟疑不答。'}
for i,it in enumerate(d['items']):
 if i in details:
  it['note']=it['detail']=details[i]
  it['photoAt']=(it['t']+it['end'])/2 if i!=68 else 4664/24
  p=root/f'still{i:03}.jpg'
  assert cv2.imwrite(str(p),frame(trial,round(it['photoAt']*24)))
  it['image']=p.as_posix()
 assert Path(it['image']).is_file() and 0<=it['t']<it['end']<=d['duration']+.01,(i,it)
assert len(d['items'])==115
(folder/'preview.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(f'http://127.0.0.1:8766/episode-preview?path={folder.as_posix()}&v={h[:12]}')

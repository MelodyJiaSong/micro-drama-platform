from pathlib import Path
import json,cv2,numpy as np,hashlib,av,soundfile as sf,subprocess as sp
W=Path('ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/inn054')
W.mkdir(exist_ok=True)
I=W.parent
P=I.parents[1]/'previews'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
d=read(P/'ep01_inn053_cut/preview.json')
src=Path(d['video'])
master=I/'inn046/mix.wav'

import os,shutil
from edit54 import frame
folder=P/'ep01_inn054_cut'
mp4=W/'trial.mp4'
sha=lambda x:hashlib.file_digest(x.open('rb'),'sha256').hexdigest()
assert sha(src)==d['sha256']
h=sha(mp4)
root=folder/'_internal'/h[:12]
root.mkdir(parents=True,exist_ok=True)
trial=root/mp4.name
if not trial.exists():shutil.copyfile(mp4,trial)
assert sha(trial)==h
d.update(title='第 1 集 · 三更之约 · 客栈修订 054',tagline='5 分 46 秒 · 720p · 客栈试剪，未锁片',duration=8295/24,video=trial.as_posix(),version=folder.name,editVersion=h[:12],sha256=h)
d['navigation']=[dict(label='对照上一版 053',href=f'/episode-preview?path={P.as_posix()}/ep01_inn053_cut'),dict(label='查看此前 28 条补拍样片与提示词',href=d['navigation'][0]['href'])]
d['notes'][0]=dict(title='本轮看片',items=['02:21 删去首领盯人的特写，接婶婶回身。','03:27 逍遥听到讨酒声，等醉汉收腿后回到双人景。原声里两处木响已压低。','03:37 至 03:43 柱子右侧露出上一镜的院落。','04:30 蓝巾用另一次拍摄的原声。04:34 青衣用其原声声样补录，句尾保留同期的“了”。'])
details={51:'婶婶抬手让客，两名随从往房里走。',52:'婶婶回身吩咐逍遥。',73:'逍遥听见醉汉讨酒，垂下眼。醉汉靠着圆柱央求他。',76:'醉汉靠着圆柱，抬手比出一小口。'}
for it in d['chapters']+d['items']:
 for k in ('t','end','photoAt'):
  if it.get(k,0)>=143:it[k]-=1
for i,it in enumerate(d['items']):
 if i in details:it['detail']=it['note']=details[i]
 if i==51:it.update(photoAt=140.375,badge='2.62 秒')
 if i==73:it.update(photoAt=208.7)
 if i in (51,52,53,73,76,77,94,96):
  p=root/f'still{i:03}.jpg'
  assert cv2.imwrite(str(p),frame(trial,round(it['photoAt']*24)))
  it['image']=p.as_posix()
 assert Path(it['image']).is_file() and 0<=it['t']<it['end']<=d['duration']+.01,(i,it)
assert len(d['items'])==115
(folder/'preview.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
url=f'http://127.0.0.1:8766/episode-preview?path={folder.as_posix()}&v={h[:12]}'
print(url)


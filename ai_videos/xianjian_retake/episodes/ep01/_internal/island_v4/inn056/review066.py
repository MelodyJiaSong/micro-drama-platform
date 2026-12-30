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

from copy import deepcopy
from tools import video_review
s=Scene('xianjian_retake','ep01','s3')
assert len(s.rounds)==3 and [x['id'] for x in s.pending]==['foot','post']
last=read(P/'ep01_inn056_cut/preview.json')
assert last['editVersion']=='36f8abb1e6f8'
src=Path(last['video'])
m=read(W/'porch.json')
assert len({i['fixed'] for i in m['shots']})==1
assert all(i['gap_m']==0 and i['contacts']['c6']=='P1' for i in m['shots'])
g=read(F/'audio_preview.json')['seedance']['groups']
rows=[]
for index,k in [(3,4658),(4,5221),(5,5222)]:
 a=g[index]['inputs'][0]
 p=Path(a['path'])
 assert hashlib.sha256(p.read_bytes()).hexdigest()==a['sha256']==m['shots'][index-2]['imageSha256']
 rows.append(np.hstack([cv2.imread(str(p)),cv2.resize(frame(src,k),(960,540),interpolation=cv2.INTER_AREA)]))
assert cv2.imwrite(str(W/'postcheck066.jpg'),np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,96])
first,second=deepcopy(s.pending)
anchor=deepcopy(Scene('xianjian_retake','ep01','s2').latest['seated-feet']['materials'][1])
assert anchor['label'].startswith('R04')
anchor['role']='跨场对照 · 056 已采用的靠柱全景'
prev=deepcopy(first['materials'][0]);prev['role']='上一条对照 · R05 末帧'
first['materials'].append(anchor)
second['materials'].extend([prev,anchor])
for i in [first,second]:
 i.update(origin='user',state='pending',missing='下轮未授权。以下均为 056 的原片、提示词与实际输入，用于对照。')
first.update(problem='03:27.33 进入 R05，酒剑仙靠的柱子看起来和门框连成一体。门槛横在两人前面，柱脚、人物像是一起到了院子里。',solution='保留 R04 的柱脚和石座作为基准。重新准备 R05 时，把门槛画在人物身后，露出柱子与门框之间的空隙。先审这一张全景，再定反打。')
first['analysis'].update(cause='原位置图里门槛只是一条灰线，右侧柱身与门边重合。原片把画面前沿生成了另一道木槛，改变了人物和柱脚的内外关系。',precheck='核实上传图与 Blender 输出一致。R04、R05、R06 都绑定 P1，模型中的接触间距均为零。可在出片前检查简图上的遮挡顺序，不能只查坐标。',miss='近景能看清铁环和柱后空隙，正面全景却难以分开柱身与门框。此前核验了贴柱，没有独立检查这一机位的柱脚轮廓和门槛方向。',prevention='去掉绿色脚点。只给独立审看者看实际拟上传的位置图，要求指出柱脚、门槛、谁在门内。无法唯一判断就改机位或轮廓，不生成。',decision='不新增用例。',rationale='TC-0052 检查持续倚靠是否换了支撑。肩背仍能贴在柱子上，柱和人却可能一起换到门外。优先给现有检查补充环境参照。',evidence='对照 R04 的 03:14.08 与 R05 的 03:37.54。前者石座和双脚在门槛内侧，后者前景木槛横穿两人脚前。')
second.update(problem='03:37.58 从 R05 切到 R06，右柱明显变细，柱心往左移，柱脚和门槛的位置也跟着变。',solution='建议连同 R05 一起改参考，保留原景别。先确定上一镜的柱径、柱脚和门槛，再从同一空间投影出 R06。让两图都看清石座和柱身两侧，不靠放大或裁切遮住问题。')
second['analysis'].update(cause='实际上传的是各自机位的位置图。两张都标了靠柱，未共同提供可清楚辨认的柱身、石座和门槛轮廓。R06 把粗柱画成了细柱，位置偏移也超过了机位变化。',precheck='两机位都为 40 mm。上传图的柱宽都约占画面宽度 10%，柱心由约 80% 移到 75%，这是正常投影变化。要对比各自投影，不能要求画面像素坐标相同。',miss='出片前已核实同一根柱和人物接触，未检查只看输入图能否区分右柱与背后的门边。不能由输入合格推断成片会保持柱径。',prevention='计划阶段并排看相邻两张实际输入，再用上一镜已通过的实拍构图校准。按机位检查柱宽、柱心、石座和门槛的遮挡。保持人物简化，不把颜色、手脚动作或灯光写入位置要求。',decision='不另建单剧测试。',rationale='现有 TC-0052 对照肩背与支撑的距离，无法单独识别同一支撑物变细。若扩展，应验证固定物与周围结构的尺度、相对位置变化，同时保留正常透视变化的正例。',evidence='056 第 5221、5222 帧，按 24 fps 从零数。沿画面上部清晰柱身估读，R06 位置图柱宽约 96/960，成片约 76/1280，柱心由预期画宽 75% 偏到 70%。R05 柱身与门边相接，不把暗区总宽当作精确直径。')
s.append(dict(title='056 柱位与粗细 · 切点复盘',name=s.name,before='ep01_inn056_cut',storyboard=F.name,issues=[first,second]))
ep=Episode('xianjian_retake','ep01')
assert ep.current() is None and len(ep.pending)==2 and set(ep.reasons())=={'P01','P02'}
print(s.url,[(s.codes[i['id']],i['groups'])for i in ep.pending])

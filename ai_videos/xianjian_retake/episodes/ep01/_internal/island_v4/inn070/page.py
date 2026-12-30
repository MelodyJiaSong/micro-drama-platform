from pathlib import Path
import json,cv2,numpy as np,hashlib,av,soundfile as sf,subprocess as sp
W=Path('ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/inn070')
W.mkdir(exist_ok=True)
I=W.parent
P=I.parents[1]/'previews'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
d=read(P/'ep01_inn056_cut/preview.json')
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
def raw(k):return (V if k.startswith('P') else U)/k/'original.mp4'
s=Scene('xianjian_retake','ep01','s3')
def ref(p,tag,role):
 return dict(tag=tag,path=p.as_posix(),name=p.name,role=role,kind='image',sha256=sha(p))
q=read(A)
if not s.rounds[-1]['title'].startswith('070'):
 j=copy.deepcopy(s.latest['door_projection'])
 assert j['groups']==['BG01','BG02']
 j['problem']='068 修复了坐姿，但门扇和右柱的间隙随切镜反向变化。需对照同一空间中两个视点下的门柱、门环和石座。'
 j['solution']='070 候选图已完成，视频未提交。用同一客栈工程的 25 mm 广角总览统筹，ST5 用 38 mm，ST8 用 42 mm。每镜只送同相机的空景和坐姿位置图，保留人物、道具和声音原件。按画面半高估读，右柱与门扇之间从约 9.8% 收至 2.8%。'
 j['materials']=[dict(label='同一三维布景 · 总览不上传',role='070 广角总览与同机位背景',refs=[ref(W/'wide.png','25 mm','门内向院落 · 仅供校准'),ref(W/'s3_st5.png','ST5 · 38 mm','右柱与门扇间隙宽'),ref(W/'s3_st8.png','ST8 · 42 mm','换机位后间隙收窄')])]
 for g in q['seedance']['groups']:
  j['materials'].append(dict(label=g['id']+' · '+g['title'],role='070 候选 · 位置图 @图片1，专属背景 @图片7',prompt=g['promptPath'],refs=g['inputs']))
 j['materials'].extend(copy.deepcopy(s.latest['seat']['materials'][:2]))
 j['analysis'].update(precheck='已重开打包工程，核对 3 台相机、9 个固定物、两枚门环；两名角色都在木槛内，绿色坐姿与右柱接触。检查实际拟上传资料，广角总览未混入任一组。背景上传后模型能否保持透视尚未验证。',prevention='固定近景建筑和门轴，先审广角总览。专属背景与位置图用同一相机，逐镜量门柱间距。院子远墙为实景贴图，只适合当前堂内朝院子的机位；转向、绕柱或进入院子要补齐遮挡后的空间。',evidence='068 切点反向漂移。070 将背景与白模对齐至 960 像素宽，在 y=270 处测右柱右缘到门扇左缘，ST5 约 94 像素，ST8 约 27 像素。两镜柱径均为 0.45 m。此为空景证据，尚无新回片。')
 s.append(dict(title='070 · 广角布景派生两张专属背景 · 待审',name=s.name,before='ep01_inn068_cut',storyboard=F.name,issues=[j]))
ep=Episode('xianjian_retake','ep01')
print(ep.reasons().keys(),s.url,ep.url)

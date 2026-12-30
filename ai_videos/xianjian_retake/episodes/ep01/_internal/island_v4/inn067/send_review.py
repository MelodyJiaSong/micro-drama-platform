from pathlib import Path
import json,cv2,numpy as np,hashlib,av,soundfile as sf,subprocess as sp
W=Path('ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/inn067')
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
F=P/'ep01_inn067_inputs'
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

q=read(A)
assert read(W/'ready.json')==read(E.parents[1]/'production_checklist.json')
ep=Episode('xianjian_retake','ep01')
s=next(s for s in ep.scenes if s.key[-1]=='s3')
assert [i['groups']for i in ep.pending]==[['P01'],['P02']]
if not s.rounds[-1]['title'].startswith('067'):
 issues=copy.deepcopy(s.pending)
 for i,g in zip(issues,q['seedance']['groups']):
  i.pop('missing',None)
  i['materials'].insert(0,dict(label=g['id']+' · '+g['title'],role=f"067 待拍 · {g['seconds']} 秒 · 主图 @图片7，本镜位置图 @图片1",prompt=g['promptPath'],refs=g['inputs']))
  i['solution']=('保留全景，双脚落在堂内石地，门槛移到身后。' if g['id']=='P01' else '换机位保留原柱径、柱脚和落点，逍遥听着心软。')+'共用 R04 清场主图，各自拍一条。酒剑仙只略带酒意，双颊和鼻尖隐约透红。'
  i['analysis']['precheck']='已对照同一 Blender 布景的两次投影。两条共用同一张场景主图，各有一张机位位置图。独立审稿人先看图再核提示，确认两人在门槛内、酒剑仙靠右柱。'
  i['analysis']['prevention']='核对实际上传的主图指纹与两个机位投影。用石座和门槛判定前后，删除原来的脚部色点。门环数量以实景主图为准，回片再查。'
  i['analysis']['evidence']+=' 067 发布前对照 R04 的空景，两个新投影中柱宽约占画宽 10% 和 11%。资料已核对，尚未确认成片效果。'
 s.append(dict(title='067 · 同一根右柱，两次机位 · 微醺',name=s.name,before='ep01_inn056_cut',storyboard=F.name,issues=issues))
ep=Episode('xianjian_retake','ep01')
batch=ep.prepare(A.as_posix())
assert ep.current()[0]==batch
print(batch,ep.url,sha(A),q['sha256'])
save(W/'link.json',dict(batch=batch,plan=sha(A),audio=q['sha256']))


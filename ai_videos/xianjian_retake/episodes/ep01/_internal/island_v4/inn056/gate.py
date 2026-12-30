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
from datetime import datetime,timezone
now=lambda:datetime.now(timezone.utc).isoformat()
root=Path('.audit/adhoc_agents/2026-12-25/inn056')
ad=root/'spawns/eye056';ad.mkdir(exist_ok=True,parents=True)
def log(f,**kw):
 with (root/f).open('a',encoding='utf8') as y:y.write(json.dumps(dict(ts=now(),task_id='inn056',**kw),ensure_ascii=False)+'\n')

from tools.production_checklist import ProductionChecklist,STATE,PAGE
from tools.preview_handoff import check
from pathlib import Path
import shutil
C=ProductionChecklist()
D=E.parents[1].resolve()
sha=lambda p:C.sha(p)
A=F/'audio_preview.json';q=read(A);report=ad/'output.md'
assert sha(A)=='42c269e6f60c5551aa17dad310bd5a447dc12b88cc0a131af42f3bd4b656ebee'
assert 'blockers: []' in report.read_text(encoding='utf8')
print(check(q,spatial=True),flush=True)
scope=W/'scope.json'
groups=q['seedance']['groups']
scene=[W/f'{p}.{k}' for p in ('hall','porch') for k in ('blend','json')]
rows=read(W/'porch.json')['shots']
assert all(r['view']['in']==[.21,-.61,.026] and r['contacts']=={'c6':'P1'} and abs(r['gap_m'])<.0001 and r['screen']['in'][0]<r['screen']['c6'][0]<r['screen']['P1'][0] and r['screen']['in'][1]<525 for r in rows)
scope.write_text(json.dumps(dict(scope='EP1 客栈 056。只准备 6 条原景别连续镜头。每条只做一次，等待本人在 EP1 页点击。',intent='凡剪辑遮挡问题导致质量损失的部分重出。保留婶婶和逍遥之间的自然反应，讨酒全景看清逍遥嘴硬心软。',source=q['source'],plan=sha(A),groups=[(g['id'],g['title'],g['seconds'])for g in groups],spec='Seedance 2.5 · 720p · 16:9 · 42 秒',approved=False),ensure_ascii=False,indent=2),encoding='utf8')
H=E/'_internal/ep01_720_review/release_720/confirmation.json'
conf=read(H);original=Path(conf['review']['path'])
assert sha(original)==conf['review']['sha256']
audio=[H,original,Path(q['audio']),P/'ep01_inn055_cut/preview.json',src]
sources=[A,scope,report,D/'README.md',E/'story.json',*scene,*audio]
for g in groups:sources.extend([Path(g['promptPath']),*[Path(f['path'])for f in g['inputs']]])
assert all(p.is_file() for p in sources)
assert any('inn053/plan.json' in k for k in read(D/STATE)['inputs'])
backup=W/'before';backup.mkdir(exist_ok=True)
for name in (STATE,PAGE):
 if (D/name).exists() and not (backup/name).exists():shutil.copy2(D/name,backup/name)
print('binding',flush=True)
C.bind(D,[p.as_posix() for p in sources])
def mark(k,note,paths,by='Codex'):
 C.complete(D,k,[p.as_posix()for p in paths],by,note)
 print(k,flush=True)
mark('vision','走廊里让观众看到婶婶托付逍遥。门口让观众看见逍遥嘴硬却停步的关心。',[scope,D/'README.md'])
mark('story','迎客、掌柜离开、包店在廊上连续，初见到讨酒保留原片中间对白及反应。',[E/'story.json',A])
mark('dialogue','沿用原台词和角色，婶婶催赶客人的画外声沿用 055，重拍时醉客闭口。',[A,report])
mark('audience','独立审看六张图、重拍动作与原有声音节选，送审阻断项为零。',[A,report],'独立 Codex firstlook')
mark('truth','两处布景各自统一坐标，酒剑仙四次同一靠柱和堂内脚落点，门槛在后方。',[A,*scene])
mark('filming','6 个连续机位，逐条一图。随从入房只拍一次。柱、脚、门槛必须可辨。实拍后检查遮挡、步伐、口型和声音。',[A,scope,report,*scene])
mark('assets','每镜独立位置图。42 份图声原件，角色、造型和声样承接已拍 EP1。',[H,A])
mark('audio','沿用整集听审回执及原台词。056 为 055 实际混音节选，已核听 36.42 秒，无新台词。',[A,report,*audio])
mark('release','仅核对 EP1 056 R01–R06，6 条单镜，42 秒，16:9，720p，Seedance 2.5。待用户本人在本批页面点击，无提交授权。',[scope,A,report])
C.gate(A)
shutil.copy2(D/STATE,W/'ready.json')
print('gate ok')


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

from tools.production_checklist import ProductionChecklist,STATE,PAGE
from datetime import datetime,timezone
C=ProductionChecklist()
D=E.parents[1].resolve()
ad=Path('.audit/adhoc_agents/2026-12-25/inn070/spawns/inputs')
report=ad/'output.md'
assert sha(A) in report.read_text(encoding='utf8') and 'blockers: []' in report.read_text(encoding='utf8')
with (ad.parents[1]/'events.jsonl').open('a',encoding='utf8') as log: print(json.dumps(dict(ts=vr.now(),task_id='inn070',type='exec.unit.completed',work_unit_id='inputs',work_unit_kind='review',reviewer='firstlook',report=sha(report))),file=log)
q=read(A);groups=q['seedance']['groups'];print(check(q,spatial=True),flush=True)
scene=[W/'porch.blend',W/'porch.json',W/'wide.png',W/'yard.png',V/'master.png']
rows=read(scene[1])['shots']
for row,g in zip(rows,groups,strict=True):
 assert row['contacts']=={'c6':'P1'} and abs(row['gap_m'])<1e-5
 assert all(x[1]<.5 for x in row['view'].values())
 k=row['shot'];bg=W/(k+'.png');view=W/'views'/(k+'.png')
 assert sha(bg)==g['inputs'][6]['sha256']==row['backgroundSha256']
 assert sha(view)==g['inputs'][0]['sha256']==row['imageSha256']
 scene.extend([bg,view,W/'views'/(k+'_clean.png')])
assert len({g['inputs'][6]['sha256']for g in groups})==2
scope=W/'scope.json'
save(scope,dict(scope='EP1 070 BG01、BG02，同一客栈右柱，两次独立请求。酒剑仙略有醉意，肤色只轻微透红。',source=q['source'],plan=sha(A),groups=[(g['id'],g['title'],g['seconds'])for g in groups],spec='Seedance 2.5 · 720p · 16:9 · 17 秒，约 340 积分。',approved=False))
H=E/'_internal/ep01_720_review/release_720/confirmation.json'
conf=read(H);original=Path(conf['review']['path'])
assert sha(original)==conf['review']['sha256'] and sha(src)==d['sha256']
audio=[H,original,Path(q['audio']),P/'ep01_inn056_cut/preview.json',src]
sources=[A,scope,report,D/'README.md',E/'story.json',*scene,*audio]
for g in groups:sources.extend([Path(g['promptPath']),*[Path(f['path'])for f in g['inputs']]])
assert all(p.is_file() for p in sources)
backup=W/'before';backup.mkdir(exist_ok=True)
assert read(D/STATE)==read(V/'ready.json') or A.as_posix() in read(D/STATE)['inputs']
for name in (STATE,PAGE):
 if (D/name).exists() and not (backup/name).exists():shutil.copy2(D/name,backup/name)
C.bind(D,[p.as_posix() for p in sources])
def mark(k,note,paths,by='Codex'):
 C.complete(D,k,[p.as_posix()for p in paths],by,note)
 print(k,flush=True)
mark('vision','从逍遥停步回头看出嘴硬心软，醉客微醺，讨酒带点赖皮。',[scope,D/'README.md'])
mark('story','只沿用 056 的 S3 讨酒对答和停步，不改变剧情。',[E/'story.json',A])
mark('dialogue','沿用原三句对白和声样，保留句尾。',[A,report])
mark('audience','独立审看两机位位置与背景。审稿人见过旧版；声音沿用旧版并由主会话复听，未做全新盲审。',[A,report],'独立 Codex firstlook')
mark('truth','柱下固定方石座，门槛在人物之后，各门一环。远景用院落贴图，适用本次两机位。',[A,*scene])
mark('filming','两机位同布景，独立投影。检查肩背零间距、两人同侧、柱身左右、石座和门框可分。',[A,scope,report,*scene])
mark('assets','同一广角布景的两张机位背景与两张位置图，未传广角图，14 份图与 3 份声样。',[H,A,report])
mark('audio','沿用整集听审和原台词，另核听 056 的 15.54 秒节选，未新增对白。',[A,report,*audio])
mark('release','核对 EP1 070 BG01、BG02 范围，11 秒与 6 秒。仅为送审，授权以本批回执为准。',[A,scope,report])
C.gate(A)
shutil.copy2(D/STATE,W/'ready.json')
print('gate ok')


ep=Episode('xianjian_retake','ep01')
batch=ep.prepare(A.as_posix())
assert ep.current()[0]==batch
print('prepared',batch)
save(W/'link.json',dict(batch=batch,plan=sha(A),audio=q['sha256']))

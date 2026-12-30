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
import time
from tools import shot_take,video_review
from tools.gen_turntable_videos import video_url
from tools.service_request import RequestLog
log=RequestLog(F/'preview.json')
B=video_review.QUEUE/'10db3445cdc846178cbb177086dcbd28'
def save(p,x):
 tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf8');tmp.replace(p)
def receive(i,g):
 f=B/(f'{i}.recovery.json' if (B/f'{i}.recovery.json').exists() else f'{i}.json')
 if not f.exists():return 'waiting'
 a=read(f)
 if 'stopped'in a:return 'stopped'
 k=g['group'];r=W/k;r.mkdir(exist_ok=True);rec=a['receipt'];sid=rec['submit_id']
 if (r/'video.json').exists():assert read(r/'video.json')['sid']==sid;return 'downloaded'
 save(r/'receipt.json',rec)
 if (r/'status.json').exists()and read(r/'status.json')['status'] in ['fail','failed','cancelled']:return 'failed'
 data=shot_take.query(E.resolve(),sid,None)
 st=data.get('gen_status')
 save(r/'status.json',dict(at=video_review.now(),status=st,sid=sid,reason=str(data.get('fail_reason',''))[:300],est=data.get('estimated_remaining_seconds')))
 if st=='success' and video_url(data):
  v=r/'original.mp4'
  if not v.exists():
   tmp=r/'download.mp4'
   attempts[k]=attempts.get(k,0)+1
   if attempts[k]>3:return 'transfer_error'
   log.download('dreamina',video_url(data),tmp,timeout=100,attempt=attempts[k])
   err=shot_take.media_problem(tmp,g['seconds']);assert not err,err
   tmp.rename(v)
  cap=cv2.VideoCapture(str(v))
  save(r/'video.json',dict(at=video_review.now(),sid=sid,sha=hashlib.sha256(v.read_bytes()).hexdigest(),credits=rec.get('credit_count'),video=[cap.get(i) for i in [3,4,5,7]]))
  sheet(v,np.linspace(0,int(cap.get(7))-1,12).astype(int).tolist(),k)
  return 'downloaded'
 return st
attempts={}
if not (B/'clicked.json').exists():raise SystemExit('尚无提交回执，未调用媒体服务')
for _ in range(90):
 s=[]
 for i,g in enumerate(read(B/'review.json')['plan']['rows']):
  try:s.append(receive(i,g))
  except Exception as e:print('error',i,type(e).__name__,flush=True);s.append('error')
  if s[-1] in ('stopped','waiting'):break
 print(video_review.now(),s,flush=True)
 if all(st in ('stopped','failed','downloaded','transfer_error') for st in s):break
 time.sleep(20 if s[-1]=="waiting" else 45)

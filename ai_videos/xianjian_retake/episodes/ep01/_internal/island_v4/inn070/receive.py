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
import time
from tools import shot_take,video_review
from tools.gen_turntable_videos import video_url
from tools.service_request import RequestLog
log=RequestLog(F/'audio_preview.json')
B=video_review.QUEUE/'d41304e1ac6a44568dc53090e54a2a25'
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
for _ in range(90):
 s=[]
 for i,g in enumerate(read(B/'review.json')['plan']['rows']):
  try:s.append(receive(i,g))
  except Exception as e:print('error',i,type(e).__name__,flush=True);s.append('error')
  if s[-1] in ('stopped','waiting'):break
 print(video_review.now(),s,flush=True)
 if all(st in ('stopped','failed','downloaded','transfer_error') for st in s):break
 time.sleep(20 if s[-1]=="waiting" else 45)

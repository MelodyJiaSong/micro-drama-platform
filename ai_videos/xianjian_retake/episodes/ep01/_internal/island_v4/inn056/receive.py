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

import time
from tools import shot_take,video_review
from tools.gen_turntable_videos import video_url
from tools.service_request import RequestLog
log=RequestLog(F/'audio_preview.json')
B=video_review.QUEUE/'134fb6d57cfa4a388cc4c72415d6629a'
def save(p,x):
 tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf8');tmp.replace(p)
def receive(i,g):
 f=B/('0.recovery.json' if i==0 else f'{i}.json')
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
   log.download('dreamina',video_url(data),tmp,timeout=240,attempt=1)
   err=shot_take.media_problem(tmp,g['seconds']);assert not err,err
   tmp.rename(v)
  cap=cv2.VideoCapture(str(v))
  save(r/'video.json',dict(at=video_review.now(),sid=sid,sha=hashlib.sha256(v.read_bytes()).hexdigest(),credits=rec.get('credit_count'),video=[cap.get(i) for i in [3,4,5,7]]))
  sheet(v,np.linspace(0,int(cap.get(7))-1,12).astype(int).tolist(),k)
  return 'downloaded'
 return st
for _ in range(120):
 s=[]
 for i,g in enumerate(read(B/'review.json')['plan']['rows']):
  try:s.append(receive(i,g))
  except Exception as e:print('error',i,type(e).__name__,flush=True);s.append('error')
  if s[-1] in ('stopped','waiting'):break
 print(video_review.now(),s,flush=True)
 if all(st in ('stopped','failed','downloaded') for st in s):break
 time.sleep(38)

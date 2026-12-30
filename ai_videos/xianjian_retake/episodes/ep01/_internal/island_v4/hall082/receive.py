from pathlib import Path
import sys, json, hashlib, subprocess as sp, time, cv2, numpy as np
from tools import video_review, shot_take
from tools.preview_handoff import digest
E=Path('ai_videos/xianjian_retake/episodes/ep01')
P=E/'previews'
I=E/'_internal/island_v4'
F=P/'ep01_hall080'
O=P/'ep01_hall076_cut'
T=P/'ep01_hall082_cut'
L=P/'ep01_hall082_pair'
W=I/'hall082'
V=W/'HallMatch01'
B=video_review.QUEUE/'ef4e7626aab444aea38b129d931ea163'
V.mkdir(parents=True,exist_ok=True)
def read(p):return json.loads(Path(p).read_bytes())
def save(p,q):
 tmp=p.with_suffix('.tmp')
 tmp.write_bytes((json.dumps(q,ensure_ascii=False,indent=2)+'\n').encode())
 tmp.replace(p)
def sha(p):return digest(Path(p))
def ff(*a):
 sp.run(['ffmpeg','-nostdin','-v','error','-y','-threads','6',*map(str,a)],check=True)
plan=read(B/'review.json')['plan']
assert read(B/'clicked.json')['digest']==video_review.fingerprint(read(B/'review.json'))
assert plan['source_hash']==sha(F/'preview.json')=='3f0b020f65a83a36cd5e611d6290da322da2726263cd52d5d718866bc1e24ba9'
assert len(plan['rows'])==1 and plan['rows'][0]['group']==V.name and plan['rows'][0]['seconds']==9
d=read(O/'preview.json')
src=Path(d['video'])
assert sha(src)==d['sha256']
from tools.gen_turntable_videos import video_url
from tools.service_request import RequestLog
for tick in range(42):
 p=B/'0.json'
 if p.exists():break
 time.sleep(6)
if not p.exists():raise SystemExit('pending receipt')
a=read(p)
if 'stopped' in a or 'receipt' not in a:
 print(str(a)[:320]);raise SystemExit(1)
rec=a['receipt']
sid=rec['submit_id']
print('receipt',sid,rec.get('credit_count'),flush=True)
save(V/'receipt.json',rec)
log=RequestLog(F/'preview.json')
for idx in range(100):
 data=shot_take.query(E.resolve(),sid,None)
 st=data.get('gen_status')
 result=dict(at=video_review.now(),status=st,sid=sid,reason=str(data.get('fail_reason',''))[:300],est=data.get('estimated_remaining_seconds'))
 save(V/'status.json',result)
 print(result,flush=True)
 if st in ['fail','failed','cancelled','unparsed','unknown']:break
 if st=='success' and video_url(data):
  v=V/'original.mp4'
  if not v.exists():
   tmp=V/'download.mp4'
   for attempt in range(1,4):
    log.download('dreamina',video_url(data),tmp,timeout=100,attempt=attempt)
    err=shot_take.media_problem(tmp,9)
    if not err:break
   if err:raise RuntimeError(err)
   tmp.rename(v)
  cap=cv2.VideoCapture(str(v))
  meta=dict(at=video_review.now(),sid=sid,sha=sha(v),credits=rec.get('credit_count'),video=[cap.get(i) for i in [3,4,5,7]])
  cap.release()
  save(V/'video.json',meta)
  print(meta,flush=True)
  break
 time.sleep(32)

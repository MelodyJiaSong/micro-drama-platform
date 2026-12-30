import cv2, time, hashlib, datetime, json, math
from pathlib import Path
import numpy as np
base=Path(__file__).resolve().parent
folders=base.parents[1]/'replay'/'baseline'
for k,start,dt in [('ask',0,.20),('parting',0,.20),('beg',0,.68),('canal',0,2.5),('hall',0,2.5),('forest',210,3.25),('gift',0,2.5)]:
 p=folders/k/'play.mp4'; cap=cv2.VideoCapture(str(p)); fps=cap.get(5); N=int(cap.get(7)); w=320; h=200; cols=4; rows=6
 offset=int(start*fps); interval=int(dt*fps)
 cap.set(1,offset)
 startstr=datetime.datetime.now().isoformat(); t0=time.perf_counter(); n=0; late=0; done=-1
 while True:
  ok,fr=cap.read()
  if not ok: break
  if n%interval==0:
   idx=n//interval; slot=idx%(cols*rows); v,u=divmod(slot,cols)
   if slot==0:
    sheet=np.zeros(((h+20)*rows,w*cols,3),dtype='uint8')
   sx=u*w; sy=v*(h+20)
   sheet[sy:sy+h,sx:sx+w]=cv2.resize(fr,(w,h),interpolation=cv2.INTER_AREA)
   cv2.putText(sheet,f'{k} {(offset+n)/fps:.2f}',(sx+3,sy+h+15),0,.48,(255,255,255),1,cv2.LINE_AA)
   if slot==cols*rows-1 or offset+n+interval>=N:
    done+=1; (base/f'{k}{done}.jpg').write_bytes(cv2.imencode('.jpg',sheet[:sy+h+20],[1,97])[1])
  n+=1
  delay=n/fps-(time.perf_counter()-t0)
  if delay>0: time.sleep(delay)
  if delay<-.05: late+=1
 elapsed=time.perf_counter()-t0
 rec=dict(file=k,start=startstr,clip_from=start,fps=fps,expected_frames=N-offset,rendered=n,elapsed=elapsed,late_over_50ms=late,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
 cap.release()
 with open(base/'baseline_play.jsonl','a') as f:f.write(json.dumps(rec)+'\n')
 print(k,n,elapsed,flush=True)

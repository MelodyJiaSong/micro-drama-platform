from scout import *
import cv2,numpy as np
p=E/'previews/ep03_island_full'
v=rd(p/'preview.json');movie=R/v['video']
edits=rd(p/'_internal/timeline.json')
assert len(edits['assembly']['patches'])==24
source=I/'assembly/patches/_internal/picture.mp4'
a,b=cv2.VideoCapture(str(movie)),cv2.VideoCapture(str(source))
pairs=[];results=[]
def fetch(cap,x):
 cap.set(1,x)
 ok,f=cap.read();assert ok,x
 return f
for h in edits['assembly']['patches']:
 for n in ([0,6,26,43,h['frames']-1] if h['i']==85 else [h['frames']//2]):
  at=h['at']+edits['parts'][1]['frame']+n
  actual=fetch(a,at);orig=fetch(b,h['offset']+n)
  diff=float(cv2.absdiff(actual,orig).mean())
  assert diff<6,(at,diff)
  results.append({'frame':at,'mean_abs_diff':round(diff,4)})
  dest=I/'assembly'/('comp_%05d.jpg'%at)
  cv2.imencode('.jpg',cv2.resize(actual,(400,225),interpolation=cv2.INTER_AREA))[1].tofile(str(dest))
  pairs.append((str(h['i'])+' '+str(round(at/24,2)),dest))
a.release();b.release()
grid('screenfull',pairs,4,265,149)
wr(p/'_internal/reelcheck.json',dict(video=v['sha256'],frames=results))
print('passed',len(results),'max change',max(x['mean_abs_diff']for x in results),flush=True)

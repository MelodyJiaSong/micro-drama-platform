"""将故事板实播帧逐张比回高分辨率审定图。中央取样避开上下字幕，另验首末交接和音轨。"""
from masterJ import *
import numpy as np,cv2,subprocess as sp
cv2.setNumThreads(1)
p=fp('board');root=V/'qc';cuts=get(V/'cardsJ.json')
proof=get(root/'board-J-reel.json')
assert proof['record']['sha256']==sha(p) and proof['digest_a']==streamdigest(deliver_audio(),'a')==streamdigest(p,'a')
# Full-frame scaled decoding, 24 fps, no motion estimation and no frame skipping.
def normalize(y):
 a=y[19:68,16:144].astype('f').reshape(-1);a-=a.mean();a/=np.linalg.norm(a)+1e-7
 return a
base=[]
for r in cuts:
 im=cv2.imdecode(np.frombuffer((R/r['source']).read_bytes(),'u1'),cv2.IMREAD_GRAYSCALE)
 base.append(normalize(cv2.resize(im,(160,90),interpolation=cv2.INTER_AREA)))
base=np.stack(base)
cmd=['ffmpeg','-v','error','-xerror','-threads','3','-i',str(p),'-an','-filter_threads','2','-vf','scale=160:90:flags=area,format=gray','-f','rawvideo','pipe:1']
metrics=[];rev=[];f=0
with sp.Popen(cmd,stdout=sp.PIPE)as proc:
 for idx,r in enumerate(cuts):
  assert f==r['frame']
  seg=[]
  for i in range(r['length']):
   g=proc.stdout.read(14400);assert len(g)==14400
   im=np.frombuffer(g,'u1').reshape(90,160)
   seg.append(normalize(im));f+=1
  summary=np.stack(seg)@base.T
  useful=summary[0 if idx else 2:None if idx<len(cuts)-1 else -2]
  quality=useful[:,idx]
  for j in np.where(useful.argmax(1)!=idx)[0]:rev.append((idx,r['sid'],int(j),int(useful[j].argmax()),float(quality[j])))
  metrics.append(dict(number=idx+1,sid=r['sid'],first=r['frame'],duration=r['length'],sha256=r['sha256'],source=r['source'],min=round(float(quality.min()),6),mean=round(float(quality.mean()),6),start=round(float(quality[0]),6),end=round(float(quality[-1]),6)))
 assert not proc.stdout.read(12) and not proc.wait()
assert f==total
print('实播核对',f,len(metrics),'幅',len(rev),'个邻近结果不符',rev[:6],min(m['mean']for m in metrics),min(m['min']for m in metrics))
dump(root/'board-J-pixels.json',dict(source=sha(p),manifest=sha(V/'cardsJ.json'),images=metrics,frameCount=f,skipped=[0,1,total-2,total-1],competing=rev,analysis=sha(Path(__file__))))
assert not rev and min(m['mean']for m in metrics)>.96

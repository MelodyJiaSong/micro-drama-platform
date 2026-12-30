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
import importlib
raw=V/'original.mp4'
assert sha(raw)==read(V/'video.json')['sha']
from functools import lru_cache
@lru_cache(42)
def frame(f,n):
 c=cv2.VideoCapture(str(f),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,3]);c.set(1,n);ok,img=c.read();c.release();assert ok;return img
end=frame(src,3488)
old=frame(src,3487)
def samples(f,t=0):
 return np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-ss',str(t),'-i',str(f),'-vn','-t','9','-ac','1','-ar','24000','-f','f32le','-']),np.float32)
def waves(f,t=0):
 a=samples(f,t)
 rms=10*np.log10(np.mean(a[:len(a)//1200*1200].reshape(-1,1200)**2,axis=1)+1e-10)
 print(' '.join(f'{i//20}.'+''.join('·▁▂▃▄▅▆▇█'[min(8,max(0,int((x+52)/5)))] for x in rms[i:i+20]) for i in range(0,len(rms),20)))
 return rms.round(1).tolist()
def sheet(ims,name,w=360,n=4):
 out=[]
 for label,im in ims:
  b=cv2.resize(im,(w,round(w*im.shape[0]/im.shape[1])),interpolation=3)
  cv2.putText(b,str(label),(4,16),0,.52,(0,240,255),1,cv2.LINE_AA)
  out.append(b)
 while len(out)%n:out.append(out[-1]*0)
 cv2.imwrite(str(W/(name+'.jpg')),np.vstack([np.hstack(out[i:i+n]) for i in range(0,len(out),n)]),[1,94])
def measure(f):
 c=cv2.VideoCapture(str(f),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,3])
 n=int(c.get(7));sheet([(k,frame(f,k)) for k in np.linspace(0,n-1,20).round().astype(int)],'take')
 sheet([(k,frame(f,k)) for k in [n-20,n-14,n-8,n-5,n-3,n-1]]+[('076',old),('next',end)],'join',470,2)
 c.release()
 print(n)
 return dict(raw=waves(f),original=waves(src,3272/24))
def score(a,b):
 f=cv2.SIFT_create()
 k,d=f.detectAndCompute(a,None);kk,dd=f.detectAndCompute(b,None)
 m=[i for i,j in cv2.BFMatcher().knnMatch(d,dd,k=2) if i.distance<.7*j.distance]
 src=np.float32([k[x.queryIdx].pt for x in m]);dst=np.float32([kk[x.trainIdx].pt for x in m])
 if len(m)<4:return {'pairs':len(m),'inliers':0}
 M,I=cv2.estimateAffinePartial2D(src,dst,ransacReprojThreshold=5)
 keep=I.ravel().astype(bool)
 return dict(pairs=len(m),inliers=int(keep.sum()),median_shift_px=round(float(np.median(np.linalg.norm(src[keep]-dst[keep],axis=1))),2),regions={label:int(sum((src[:,0]>=a)&(src[:,0]<b)&keep)) for label,a,b in [('courtyard',0,405),('stair',405,535),('end',535,750),('doors',750,1280)]})
from tools import video_review
cv2.setNumThreads(4)
def inspect(video,first,n,key):
 imgs=[(i,frame(video,first+i)) for i in [0,21,49,74,100,132,165,189,n-7,n-1]]
 regions={i:score(img,end) for i,img in imgs}
 for i,m in regions.items():print(i,m['inliers'],m.get('median_shift_px'),m.get('regions'))
 baseline=score(old,end)
 first_new=imgs[0][1];last_new=imgs[-1][1]
 save(W/(key+'.json'),dict(measure='SIFT 0.7 ratio / robust similarity fit, 5px residual',source=sha(video),target=sha(src),reference=3488,baseline=baseline,offsets=regions))
 sheet([('previous',frame(src,3271)),('start',first_new),('end',last_new),('keep',end)],key+'_ends',620,2)
 sheet([(first+i,frame(video,first+i)) for i in range(n-10,n,2)]+[(k,frame(src,k)) for k in range(3488,3498,2)],key+'_edge',375,2)
if 'edit' in sys.argv:inspect(W/'edit/trial.mp4',3272,216,'edited')
else:inspect(raw,0,round(cv2.VideoCapture(str(raw)).get(7)),'received')

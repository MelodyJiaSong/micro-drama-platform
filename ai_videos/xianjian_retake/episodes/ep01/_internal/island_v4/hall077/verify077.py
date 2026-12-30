import hashlib, json, cv2, subprocess as sp, numpy as np
from pathlib import Path
w=Path('ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/hall077')
P=w.parents[2]/'previews'
def read(n):
 q=json.loads((P/n/'preview.json').read_bytes())
 assert sha(q['video'])==q['sha256']
 return q
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def get(f,k):
 c=cv2.VideoCapture(str(f));c.set(1,k);ok,x=c.read();assert ok;c.release();return x
def sample(p):
 return np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(p),'-map','0:a','-ac','1','-ar','24000','-f','f32le','-']),np.float32)
def score(a,b):
 f=cv2.SIFT_create()
 k,d=f.detectAndCompute(a,None);kk,dd=f.detectAndCompute(b,None)
 m=[i for i,j in cv2.BFMatcher().knnMatch(d,dd,k=2) if i.distance<.7*j.distance]
 src=np.float32([k[x.queryIdx].pt for x in m]);dst=np.float32([kk[x.trainIdx].pt for x in m])
 if len(m)<4:return {'pairs':len(m),'inliers':0}
 M,I=cv2.estimateAffinePartial2D(src,dst,ransacReprojThreshold=5)
 keep=I.ravel().astype(bool)
 return dict(pairs=len(m),inliers=int(keep.sum()),median_shift_px=round(float(np.median(np.linalg.norm(src[keep]-dst[keep],axis=1))),2),regions={label:int(sum((src[:,0]>=a)&(src[:,0]<b)&keep)) for label,a,b in [('courtyard',0,405),('stair',405,535),('end',535,750),('doors',750,1280)]})
q=read('ep01_hall077');join=read('ep01_hall077_join');before=read('ep01_hall076_cut')
c=join['video'];v=before['video']
g=q['seedance']['groups'][0];p=g['inputs'][7]['path']
for f,n in [(q['video'],216),(c,312),(g['inputs'][8]['path'],216)]:
 cap=cv2.VideoCapture(f);assert cap.get(5)==24 and cap.get(7)==n;cap.release()
 sp.run(['ffmpeg','-xerror','-v','error','-i',f,'-f','null','-'],check=True)
a=sample(v);b=sample(c);d=sample(q['video'])
corr=[float(np.corrcoef(x[:l],y[:l])[0,1]) for x,y,l in [(a[3224000:],b,312000),(a[3272000:],d,216000)]]
assert min(corr)>.97,corr
im=cv2.imread(p)
assert cv2.PSNR(im,get(v,3488))>36
s=score(get(c,263),get(c,264));old=score(get(v,3487),get(v,3488))
print('old / new',old,s)
proof=dict(scene="ep1_s2",before=before['sha256'],cut=[3487,3488],incoming=sha(p),layout=sha(w/'hall.blend'),wide=sha(w/'wide.png'),prompt=sha(g['promptPath']),candidate=q['sha256'],context=join['sha256'],old=old,match=s,audio_corr=corr,context_check={str(k):round(cv2.PSNR(get(c,k),get(v,k+3224)),2) for k in [0,47,264,270,311]},master=score(cv2.imread(g['inputs'][0]['path']),im))
print(proof)
assert min(proof['context_check'].values())>34
assert s['inliers']>=50 and s['median_shift_px']<25 and s['regions']['end'] and s['regions']['doors'] and s['regions']['courtyard']
(w/'continuity.json').write_text(json.dumps(proof,indent=2)+'\n',encoding='utf8')
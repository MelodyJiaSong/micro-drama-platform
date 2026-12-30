from scout import *
import cv2,numpy as np
W=I/'reed5';L=W/'production';ed=L/'edit';ed.mkdir(exist_ok=True)
vs=I/'rim/film/cut'
def catalog():
 db={}
 for sid in ['s31','s32','s33','s34']:
  for f in (E/'scenes'/sid).rglob('generation.json'):
   d=rd(f)
   src=f.parent/d['video']
   if not src.is_file():continue
   v=cv2.VideoCapture(str(src),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2]);n=int(v.get(7));fps=v.get(5);v.release()
   db[d['submit_id'][:8]]=dict(file=rel(src),n=n,fps=fps,sid=sid,group=f.parts[-4],source=rel(f))
 wr(L/'db.json',db);return db
def gallery(s,keys,step=0):
 db=rd(L/'db.json');panel=[]
 for k in keys:
  r=db[k];v=cv2.VideoCapture(r['file'],cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
  n=r['n'];points=sorted(set(range(5,n,step)))if step else np.linspace(4,n-4,10,dtype=int)
  images=[];diff=[];before=None
  for j in range(n):
   ok,q=v.read();assert ok
   thumb=cv2.resize(q,(64,36),interpolation=cv2.INTER_AREA)
   if before is not None:diff.append(float(cv2.absdiff(thumb,before).mean()))
   before=thumb
   if j not in points:continue
   im=cv2.resize(q,(198,111),interpolation=cv2.INTER_AREA)
   cv2.putText(im,k[:4]+' '+str(j),(4,106),0,.4,(251,251,251))
   images.append(im)
  cuts=[j for j,dif in enumerate(diff,1) if dif>18 and dif>np.median(diff[max(0,j-6):j+5])*2.5]
  wr(ed/(k+'.json'),dict(cuts=cuts,diff=diff));v.release()
  if len(images)%5:images.extend([np.zeros_like(images[-1])]*(-len(images)%5))
  panel.extend(np.hstack(images[i:i+5])for i in range(0,len(images),5))
 cv2.imwrite(str(W/(s+'.jpg')),np.vstack(panel))
if __name__=='__main__':
 db=catalog()
 if 'first'in sys.argv:
  gallery('more',['a4825a8e','5a095574','14c1cffc','33abd96d','dfd3685d','3f059ca1','3c34dc4c','6360543e'])
  gallery('shoreorig',['b3252f88','869ec2eb','52d5af25','66666' if False else 'ecf60897','3344aa14','8e1f9045','c7403d65','093cece9'])
 else:
  for f in (L/'ledger').glob('*.json'):
   x=rd(f)
   if x['status']=='stored':gallery(f.stem,[x['sid'][:8]],10)


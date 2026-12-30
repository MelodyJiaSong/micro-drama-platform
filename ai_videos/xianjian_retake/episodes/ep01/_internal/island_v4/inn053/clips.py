from base53 import *
import cv2,numpy as np,av
from contextlib import ExitStack
cv2.setNumThreads(2)
movie=Path(P['source']['path']);prior=E/'previews/ep01_threshold_cut/preview.json'
assert read(prior)['video']==rel(movie) and sha(movie)==P['source']['sha256']
def frames(path,lo,hi):
 with av.open(str(path)) as v:
  s=v.streams.video[0];s.thread_type='AUTO';s.codec_context.thread_count=4
  if lo>250:v.seek(int(lo/24/s.time_base),stream=s)
  for f in v.decode(video=0):
   n=round(f.pts*s.time_base*24)
   if n>=hi:break
   if n>=lo:yield n,f
def look(k,lo,hi):
 f=W/k/'original.mp4'
 pos=np.linspace(lo,hi-1,8).astype(int);ls=[]
 for n,im in frames(f,lo,hi):
  if n in pos:
   a=cv2.resize(im.to_ndarray(format='bgr24'),(380,214),interpolation=3)
   cv2.putText(a,str(n),(8,24),0,.63,(255,255,255),2,cv2.LINE_AA);ls.append(a)
 return np.vstack([np.hstack(ls[:4]),np.hstack(ls[4:])])
if __name__=='__main__':
 cv2.imwrite(str(W/'choices.jpg'),np.vstack([look(*args) for args in [('B01',0,96),('B09',34,96),('B15',90,144)]]),[1,95])

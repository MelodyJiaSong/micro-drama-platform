from units import *
import cv2, numpy as np
cv2.setNumThreads(1)
def loadpic(f):
 im=cv2.imdecode(np.fromfile(f,dtype=np.uint8),cv2.IMREAD_COLOR)
 assert im is not None,f
 return im
def samples(f):
 cap=cv2.VideoCapture(str(f))
 n=int(cap.get(7))
 snap=[]
 indices=[2,round(.33*n),round(.60*n),n-4]
 maxblue=0
 for i in range(n):
  ok,im=cap.read()
  assert ok
  img=cv2.resize(im,(320,180),interpolation=cv2.INTER_AREA)
  hsv=cv2.cvtColor(img,cv2.COLOR_BGR2HSV)
  blue=cv2.inRange(hsv,(100,140,120),(123,255,255))
  _,_,stats,_=cv2.connectedComponentsWithStats(blue)
  maxblue=max(maxblue,max(stats[1:,4],default=0))
  if i in indices:snap.append(img)
 cap.release()
 return snap,float(maxblue)/57600
def row(label,lst):
 out=[]
 for x in lst:
  im=cv2.resize(x,(320,180),interpolation=cv2.INTER_AREA)
  cv2.rectangle(im,(0,0),(114,19),(18,19,23),-1)
  cv2.putText(im,label,(4,14),0,.44,(240,245,245),1,cv2.LINE_AA);out.append(im)
 return np.hstack(out)
for r in rows:
 k=r['group'];p=W/k;src=p/'original.mp4';meta=p/'video.json'
 if not meta.exists() or (p/'review-meta.json').exists():continue
 assert sha(src)==read(meta)['sha']
 old=I/'lotus_take126'/k/'original.mp4'
 lines=[]
 material=[loadpic(f['path'])for f in r['inputs'] if f['role'].startswith(('场景外观','场景主图','机位位置图'))]
 assert len(material)==3
 before=None
 if old.is_file():
  imgs,before=samples(old);lines.append(row(k+' old',imgs))
 imgs,after=samples(src)
 lines.append(row(k+' new',imgs))
 lines.append(row(k+' refs',material+[imgs[2]]))
 assert cv2.imwrite(str(p/'comparison.jpg'),np.vstack(lines),[cv2.IMWRITE_JPEG_QUALITY,95])
 info=read(p/'qc.json')
 print(k,'saturated blue region (%)',None if before is None else round(100*before,2),round(100*after,2),'black',len(info['black']),'audio',info['audio'])
 write(p/'review-meta.json',dict(sha=sha(src),previous=sha(old)if old.is_file()else None,blueAreaBefore=before,blueAreaAfter=after,notVerdict=True))

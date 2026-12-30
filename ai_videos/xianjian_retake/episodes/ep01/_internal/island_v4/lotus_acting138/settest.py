from edit import *
import numpy as np,cv2 as cv
cv.setNumThreads(2)
def test(m,series,tag,w=228,cols=5):
 h=round(w*9/16)
 yy=[]
 for n,ranges in series:
  src=Path(R[n]['source']) if isinstance(n,int) else n
  cache=u/'working'/(sha(src)[:20]+'.yuv')
  data={}
  if cache.exists():
   mem=np.memmap(cache,dtype='uint8',mode='r').reshape(-1,1080,1280)
   def get(k):return cv.cvtColor(np.asarray(mem[k]),cv.COLOR_YUV2BGR_I420)
  else:
   cap=cv.VideoCapture(str(src));sel=set(a for frames,_,_,_ in ranges for a in frames)
   for f in range(max(sel)+1):
    assert cap.grab()
    if f in sel:data[f]=cap.retrieve()[1]
   cap.release()
   def get(k):return data[k]
  for frames,x,y,width in ranges:
   for k in frames:
    frame=get(k);left=round(x(k)) if callable(x)else x;top=round(y(k)) if callable(y)else y
    full=frame[top:top+int(width*9/16),left:left+width]
    assert full.shape[:2]==(int(width*9/16),width),(n,k,left,top,width)
    pic=cv.resize(full,(w,h),interpolation=cv.INTER_AREA)
    cv.putText(pic,str(k),(4,h-6),cv.FONT_HERSHEY_SIMPLEX,.5,(198,248,255),1,cv.LINE_AA)
    yy.append(pic)
 while len(yy)%cols:yy.append(yy[-1])
 m.mkdir(exist_ok=True)
 cv.imwrite(str(m/(tag+'.jpg')),np.vstack([np.hstack(yy[j:j+cols])for j in range(0,len(yy),cols)]),[1,91])
if __name__=='__main__':
 test(u,[(1,[([5,49,88,96,147,157,182,209,229,233],0,0,1280),([1316,1334,1346,1358,1365],436,48,784),([1316,1334,1346,1358,1365],510,52,736),([1316,1334,1346,1358,1365],546,30,704),([1366,1369,1373,1377,1379],450,206,800)])],'falls',198)
 test(u,[(1,[([96,113,122,135,155],424,82,832)]),(15,[([53,63,69,75,79],430,220,832)]),(16,[([12,17,23,31,36,44,50,56,62,67],0,0,1280)])],'petal',226)
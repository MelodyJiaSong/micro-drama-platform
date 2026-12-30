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
 m=u/'audition'
 test(m,[
 (34,[([4,15,25,36,51],44,0,992)]),
 (34,[([4,15,25,36,51],98,0,768)]),
 (36,[([50,62,72,81,94],340,0,928)]),
 (37,[([4,21,55],240,180,768),([6,50],594,232,448)]),
 (44,[([136,141,145,149,156],220,140,768)]),
 (raw(58),[([0,6,12,18,24],82,246,736)]),
 (raw(57),[([102,124,135],322,80,640),([146,162],0,0,1280)]),
 (raw(57),[([150,161,172,178,191],0,0,1280)])],'pick',185)
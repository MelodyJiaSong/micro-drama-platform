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
 (5,[([310,335,345,354,363],240,200,864),([400,412,424],270,0,736),([451,485],106,180,896)]),
 (14,[([2,8,13],324,350,640),([16,25,34],0,0,1280),([38,46,49,50],324,350,640),([52,57,61,71,79],444,220,832)]),
 (raw(22),[([0,14],610,14,640),([16,25,54],0,0,1280)]),
 (35,[([6,20,28,36,49],168,74,832)]),
 (37,[([6,18,55],172,104,928),([32,52],578,202,544)]),
 (36,[([29,41,58,68,91],316,0,928)])],'open')
 test(m,[(44,[([61,67,74,82,91],52,304,736),([108,113,118,123,128],268,324,704),([133,141,147,152,157],210,92,896)]),
 (raw(57),[([105,115,123,134,142],310,60,640)]),
 (raw(58),[([0,4,12,20,26],212,64,768)]),
 (28,[([1424,1443,1455,1468,1479],134,46,992)]),
 (32,[([1635,1642,1652,1658,1666],264,100,960)])],'cross')

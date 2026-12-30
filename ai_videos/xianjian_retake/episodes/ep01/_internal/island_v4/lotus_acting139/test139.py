from episode import *
import cv2 as cv,numpy as np
cv.setNumThreads(2)
cache=u/'working';refs=np.memmap(cache/(cur['sha256'][:20]+'.yuv'),dtype='u1',mode='r').reshape(-1,1080,1280)
def frame0(n):return cv.cvtColor(np.array(refs[n]),cv.COLOR_YUV2BGR_I420)
f=raw(60);cap=cv.VideoCapture(str(f))
src={}
for k in range(193):
 ok,im=cap.read();assert ok
 if k>=128:src[k]=im
cap.release()
import hashlib
def cropsequence(file,frames,box,cols=4,width=235):
 c=cv.VideoCapture(str(file));arr=[]
 for j in range(max(frames)+1):
  ok,im=c.read();assert ok
  if j in frames:
   x,y,w,h=box
   im=cv.resize(im[y:y+h,x:x+w],(width,round(width*9/16)),interpolation=cv.INTER_AREA)
   cv.putText(im,str(j),(1,round(width*9/16)-4),cv.FONT_HERSHEY_SIMPLEX,.46,(224,241,253),1,cv.LINE_AA)
   arr.append(im)
 c.release();return np.vstack([np.hstack(arr[i:i+cols])for i in range(0,len(arr),cols)])
def prevseq(frames,box,cols=4,width=235):
 arr=[];x,y,w,h=box
 for j in frames:
  im=frame0(j);im=cv.resize(im[y:y+h,x:x+w],(width,round(width*9/16)),interpolation=cv.INTER_AREA)
  cv.putText(im,str(j),(1,round(width*9/16)-4),cv.FONT_HERSHEY_SIMPLEX,.46,(224,241,253),1,cv.LINE_AA)
  arr.append(im)
 return np.vstack([np.hstack(arr[i:i+cols])for i in range(0,len(arr),cols)])
def save(ims,name):cv.imwrite(str(u/(name+'.jpg')),np.vstack(ims))
if __name__=='__main__':
 save([prevseq([1419,1435,1448,1458,1461,1465,1471,1482],(180,116,704,396)),cropsequence(i/'lotus_take115/S36-G01-2/original.mp4',[170,175,180,189],(18,198,512,288)),prevseq([2842,2850,2862,2874],(352,244,640,360)),cropsequence(i/'lotus_take115/S36-G04-1/original.mp4',[133,140,147,155],(184,176,624,351))],'details139')
 print(ct[54],ct[53])
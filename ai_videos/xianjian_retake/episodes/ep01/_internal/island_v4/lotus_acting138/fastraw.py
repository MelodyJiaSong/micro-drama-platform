from episode import *
import cv2 as cv,numpy as np
def terse(cells,filename,width=213,cols=5,file=None):
 x=np.memmap(file or u/'working'/(cur['sha256'][:20]+'.yuv'),dtype='uint8',mode='r').reshape(-1,1080,1280)
 h=round(width*9/16);r=[]
 for n in cells:
  im=cv.resize(cv.cvtColor(np.asarray(x[n]),cv.COLOR_YUV2BGR_I420),(width,h),interpolation=cv.INTER_AREA)
  cv.putText(im,str(n),(4,h-6),cv.FONT_HERSHEY_SIMPLEX,.5,(198,248,255),1,cv.LINE_AA)
  r.append(im)
 while len(r)%cols:r.append(r[-1])
 cv.imwrite(str(u/filename),np.vstack([np.hstack(r[j:j+cols])for j in range(0,len(r),cols)]),[1,94])
if __name__=='__main__':terse([*range(3152,3245,6),3579,3594,3602,3617,1337,1349,1355,1364,1367],'ground.jpg')
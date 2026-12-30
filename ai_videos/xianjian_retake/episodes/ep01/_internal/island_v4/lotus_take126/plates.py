from units import *
import cv2,numpy as np
cv2.setNumThreads(1)
def file(k):
 if k in cache:return Path(cache[k]['path'])
 return W/k/'original.mp4'
def window(k):
 name=file(k)
 if not name.is_file():return 0,0
 vm=read(W/'trims.json')if (W/'trims.json').exists()else {}
 if k in vm:return vm[k][:2]
 if k in cache:return 0,cache[k]['frameCount']
 n=read(W/k/'video.json')['frames']
 return 0,n
def pick(i,sz=(216,121),count=6,context=True,precise=None):
 g=doc['seedance']['groups'][i-1];k=g['id'];v=doc['items'][i-1]
 path=file(k)
 if not path.exists():return
 a,b=window(k)
 cols=[]
 if context:
  img=cv2.imread(v['image']);cols.append(cv2.resize(img,sz,interpolation=cv2.INTER_AREA))
 c=cv2.VideoCapture(str(path))
 sample=np.rint(np.linspace(a+1,b-2,count)).astype(int).tolist() if precise is None else precise
 for f in sample:
  c.set(1,int(f));ok,img=c.read();assert ok,(path,f)
  img=cv2.resize(img,sz,interpolation=cv2.INTER_AREA)
  cv2.rectangle(img,(0,0),(76,15),(8,11,14),-1);cv2.putText(img,k+' '+str(f),(3,12),0,.39,(224,244,255),1,cv2.LINE_AA)
  cols.append(img)
 c.release();return np.hstack(cols)
def sheet(l,h,tag,sz=(216,121),n=6):
 a=[pick(j,sz,n) for j in range(l,h+1)]
 a=[b for b in a if b is not None]
 if a:cv2.imwrite(str(W/(tag+'.jpg')),np.vstack(a),[cv2.IMWRITE_JPEG_QUALITY,94])
if __name__=='__main__':sheet(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])


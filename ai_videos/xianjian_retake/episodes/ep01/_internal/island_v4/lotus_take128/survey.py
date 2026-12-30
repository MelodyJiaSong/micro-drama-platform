from units import *
import numpy as np, cv2
L=I/'lotus_take115/edit35'
cv2.setNumThreads(2)
def sample(file,pts,width=174):
 c=cv2.VideoCapture(str(file))
 frames={}
 c.set(1,min(pts)) if min(pts)>10 else None
 for n in range(int(c.get(1)),max(pts)+1):
  assert c.grab(),(file,n)
  if n in pts:
   ok,x=c.retrieve();assert ok
   frames[n]=cv2.resize(x,(width,round(width*9/16)),interpolation=cv2.INTER_AREA)
 c.release()
 return frames
def paint(k,x,f):
 cv2.rectangle(x,(0,0),(64,14),(10,12,16),-1);cv2.putText(x,f'{k} {f}',(2,11),0,.36,(255,255,255),1,cv2.LINE_AA);return x
def strip(num,arr):
 for i in range(0,len(arr),9):
  cv2.imwrite(str(W/f'{num}-{i}.jpg'),np.vstack(arr[i:i+9]))
if __name__=='__main__':
 old=read(E/'previews/ep03_lotus_take115/preview.json')
 arr=[]
 for k in [f'M{i:03}'for i in range(1,54)]+['B016','B017','B018','B020']:
  if k in cache: f=cache[k]['path'];a=cache[k]['frameCount']
  else:
   d=W/k if k[0]=='M'else I/'lotus_take126'/('M'+k[1:])
   f=d/'original.mp4';a=read(d/'video.json')['frames']
  pts=np.rint(np.linspace(1,a-2,7)).astype(int).tolist()
  frames=sample(f,pts)
  arr.append(np.hstack([paint(k,frames[t],t)for t in pts]))
 strip('now',arr)
 ptslist=[]
 for i in list(range(60,96)):
  x=old['items'][i-1];a=round(x['t']*24);b=round(x['end']*24)
  ptslist.append(np.rint(np.linspace(a+1,b-2,6)).astype(int).tolist())
 frames=sample(L/'picture.mp4',sum(ptslist,[]))
 strip('tail',[np.hstack([paint(i+60,frames[t],t)for t in pts])for i,pts in enumerate(ptslist)])

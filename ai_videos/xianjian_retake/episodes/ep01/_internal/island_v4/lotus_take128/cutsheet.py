from assemble import *
def board(fpath,items,name,col=5,width=218,inner=0):
 c=cv2.VideoCapture(str(fpath)) if fpath else None
 arr=[];frame=0
 for k,start,stop in items:
  if not fpath:c=cv2.VideoCapture(str(file(k)));frame=0
  samples=np.linspace(start+inner,stop-1-inner,col).round().astype(int)
  imgs=[]
  for idx in samples:
   while frame<idx:assert c.grab();frame+=1
   ok,pic=c.read();assert ok,(k,idx)
   frame+=1
   x=cv2.resize(pic,(width,int(9*width/16)),interpolation=cv2.INTER_AREA)
   cv2.rectangle(x,(0,0),(74,15),(9,9,9),-1);cv2.putText(x,k+':'+str(idx-start),(2,12),0,.39,(230,230,240),1,cv2.LINE_AA)
   imgs.append(x)
  if not fpath:c.release()
  arr.append(np.hstack(imgs))
 if fpath:c.release()
 if arr:cv2.imwrite(str(W/(name+'.jpg')),np.vstack(arr),[cv2.IMWRITE_JPEG_QUALITY,93])
def live(a,b,name):
 shots=[]
 for i in range(a,b+1):
  k=f'M{i:03}'
  if k in cache:n=cache[k]['frameCount']
  elif (W/k/'video.json').is_file():n=read(W/k/'video.json')['frames']
  else:continue
  shots.append((k,0,n))
 board(None,shots,name)
def cut(root,a,b,tag):
 info=read(root/'slots.json')
 board(root/'cut.mp4',[(x['k'],x['frame'],x['next'])for x in info[a-1:b]],tag,4,208,1)
if __name__=='__main__':
 a,b=map(int,sys.argv[1:3]);name=sys.argv[3]
 if len(sys.argv)>4:cut(W/sys.argv[4],a,b,name)
 else:live(a,b,name)

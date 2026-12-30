from guardmedia import *
def gridclip(file,name,ticks,col=4,width=248,filter=None):
 v=cv2.VideoCapture(str(file),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,4]);n=int(v.get(7));fps=v.get(5)
 seek=sorted(set(ticks if type(ticks)!=int else range(1,n,ticks)));pics=[]
 for j in range(n):
  assert v.grab()
  if j not in seek:continue
  ok,img=v.retrieve()
  if filter is not None:img=filter(img)
  b=cv2.resize(img,(width,int(width*img.shape[0]/img.shape[1])),interpolation=cv2.INTER_AREA)
  txt='%d %5.2f'%(j,j/fps);cv2.putText(b,txt,(3,b.shape[0]-4),0,.43,(10,10,10),3);cv2.putText(b,txt,(3,b.shape[0]-4),0,.43,(251,251,251))
  pics.append(b)
 v.release()
 pics.extend([np.zeros_like(pics[0])]*(-len(pics)%col))
 cv2.imwrite(str(W/(name+'.jpg')),np.vstack([np.hstack(pics[j:j+col])for j in range(0,len(pics),col)]))
if __name__=='__main__':
 gridclip(ed/'post.mp4','postdetail',28,5)
 gridclip(ed/'pre.mp4','predetail',34,5,204)


from survey import *
sys.dont_write_bytecode=True
sys.path.insert(0,str(game))
from cartography import mapimg,im,np
from collections import Counter
def project(i):
 a,pix,fr,alpha,n,n2=mapimg(i)
 pix[alpha>0]=fr[alpha>0]
 img=im(pix).convert('RGB')
 img.thumbnail((760,760));img.save(root/f'map{i}.jpg',quality=92)
 count=Counter();samples={}
 for y,x,h in np.ndindex(a.shape):
  u=x+y+h;v=y-x
  cell=int(a[y,x,h])
  tile=cell&0x1ff
  if tile:
   count[tile]+=1
   samples.setdefault(tile,[u,v])
 np.save(root/f'map{i}.npy',a)
 print(i,count.most_common(10))
if __name__=='__main__':
 for i in (3,6,7,8,9,25,119):project(i)
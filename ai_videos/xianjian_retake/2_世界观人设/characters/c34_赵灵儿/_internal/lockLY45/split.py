from boards import *
import numpy as np
out=w/'frames';out.mkdir(exist_ok=True)
def get(i):return out/f'ly45_{i}.png'
def split(j):
 file=w/f'b{j:02}.png'; proof=file.with_suffix('.jpg')
 if not file.exists() or proof.exists():return
 im=np.asarray(Image.open(file).convert('RGB'),dtype=np.float32)
 h,b=im.shape[:2]
 def edges(axis,l):
  m=np.abs(np.diff(im,axis=axis)).mean(axis=2)
  curve=m.mean(axis=1-axis)+np.percentile(m,50,axis=1-axis)
  s=l//2;d=int(l*.045);pos=s-d+curve[s-d:s+d].argmax()+1
  if curve[pos-1]<18:pos=s
  return [0,int(pos),l]
 xs,ys=edges(1,b),edges(0,h);args=[];result={}
 for ix,idx in enumerate(groups[j]):
  x=ix%2;y=ix//2;wid=xs[x+1]-xs[x];hei=ys[y+1]-ys[y];u=min((wid-8)//16,(hei-8)//9)
  box=[u*16,u*9,xs[x]+(wid-16*u)//2,ys[y]+(hei-9*u)//2]
  result[idx]=box
  args+=['-map','0:v','-vf','crop='+':'.join(map(str,box)),'-frames:v',1,'-threads','1',get(idx)]
 ff('-i',file,*args)
 save(file.with_suffix('.json'),dict(dims=[b,h],xs=xs,ys=ys,crops=result))
 ff('-i',file,'-vf','scale=706:-2','-q:v','2',proof)
 print(j,b,h,xs[1],ys[1],u*16)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3) as pool:list(pool.map(split,range(len(groups))))
 print('done',sorted(f.stem for f in w.glob('b??.jpg')),'errors',[(f.name,f.stat().st_size) for f in w.glob('b??.log')if f.stat().st_size>190])


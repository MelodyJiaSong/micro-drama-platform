from episode import *
import cv2 as cv
import numpy as np
cv.setNumThreads(1)
source_petal=i/'lotus_take115/S34-G02-2/original.mp4'
def frame72():
 cap=cv.VideoCapture(str(source_petal))
 for k in range(73):ok,bg=cap.read();assert ok
 cap.release()
 return bg[444:496,907:965]
petal=frame72().astype('f')
matte=np.clip((petal.min(axis=2)-113)/94,0,1)
# Extract the same white petal that is visible when the boot first touches this leaf.
yy,xx=np.nonzero(matte>.18)
x1,x2=xx.min()-1,xx.max()+2;y1,y2=yy.min()-1,yy.max()+2
matte=matte[y1:y2,x1:x2];petal=petal[y1:y2,x1:x2]
assert 17<=matte.shape[0]<=30 and 17<=matte.shape[1]<=30
# Keyed to where the veins meet on the moving leaf. End at the first warrior.
points={
 16:[(12,680,562,39,20),(18,680,555,39,20),(22,680,545,39,20),(27,680,530,40,20),(32,678,524,40,20)],
 18:[(862,616,343,25,22),(871,617,343,25,22),(881,618,341,25,22),(891,617,340,25,22),(899,611,341,25,22)],
 19:[(900,662,385,29,14),(906,662,382,29,14),(912,660,380,29,14),(913,660,380,29,14),(936,691,652,23,10),(940,695,653,23,10),(945,699,653,23,10),(957,714,656,23,10),(967,719,663,23,10),(974,720,670,23,10),(982,727,677,23,10),(988,737,688,23,10)],
 21:[(1062,558,517,18,9),(1076,543,527,18,9),(1086,562,519,18,9),(1095,586,515,18,9),(1107,594,516,18,9)]
}
def track(n,f):
 if n not in points or f<points[n][0][0]or f>points[n][-1][0]or(n==19 and 914<=f<=935):return None
 p=np.array(points[n],dtype=float)
 x,y,w,h=[float(np.interp(f,p[:,0],p[:,j]))for j in range(1,5)]
 return x,y,w,h
def mask(n,f):
 hit=track(n,f)
 if not hit:return None
 x,y,w,h=hit
 x+=.51*w;y+=.32*h
 left=round(x/2)*2-40;top=round(y/2)*2-28
 tx,ty=x-left,y-top
 yy,xx=np.mgrid[:56,:80].astype('f')
 a=cv.remap(matte,(xx-tx)*matte.shape[1]/w+matte.shape[1]*.5,(yy-ty)*matte.shape[0]/h+matte.shape[0]*.5,cv.INTER_LINEAR)
 c=cv.remap(petal,(xx-tx)*matte.shape[1]/w+matte.shape[1]*.5,(yy-ty)*matte.shape[0]/h+matte.shape[0]*.5,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 a=cv.GaussianBlur(a,(5,5),.73 if n in (16,18)else .62)
 base=cv.GaussianBlur(np.roll(np.roll(a,2,axis=0),2,axis=1),(9,9),1.68)
 if n==19:
  if f in (912,913):
   vis=np.clip(({912:690,913:662}[f]-xx-left)/4,0,1);a*=vis;base*=vis
  if f in (936,937,938,939):
   vis=np.clip((xx+left-{936:704,937:686,938:668,939:650}[f])/3,0,1);a*=vis;base*=vis
  if f<=912:
   a*=np.clip((yy+top-(y-6))/2,0,1)
 if n==18:a*=np.clip((yy+top-y+2)/4,0,1)
 return left,top,c,a,base
def apply_petal(buf,n,f):
 hit=mask(n,f)
 if hit is None:return buf
 x,y,c,a,base=hit
 out=np.frombuffer(buf,dtype='u1').copy()
 # BT.709 limited range, blend in the source domain so that pixels outside the matte stay bit exact.
 B,G,R=cv.split(c)
 light=(.2126*R+.7152*G+.0722*B)
 Y=(16+.858824*light)*({16:.958,18:.88,19:.92,21:.87}[n])
 U=(128+.4734*(B-light))-3;V=(128+.5577*(R-light))+1
 a*=.96
 luma=out[:921600].reshape(720,1280)[y:y+56,x:x+80]
 luma[:]=np.round(luma.astype('f')*(1-a)*(1-.26*base)+a*Y).clip(16,235).astype('u1')
 small=cv.resize(a,(40,28),interpolation=cv.INTER_AREA)
 for k,m in enumerate((U,V)):
  color=out[921600+230400*k:921600+230400*(k+1)].reshape(360,640)[y//2:y//2+28,x//2:x//2+40]
  color[:]=np.round(color*(1-small)+cv.resize(m,(40,28),interpolation=cv.INTER_AREA)*small).clip(16,240).astype('u1')
 return out.tobytes()
if __name__=='__main__':
 from measure import frame
 cuts=[12,21,31,862,881,899,900,910,912,913,936,940,953,981,988,1063,1076,1087,1097,1107]
 tests=[]
 for k in cuts:
  n=16 if k<100 else 18 if k<900 else 19 if k<1000 else 21
  x,y,_,_=track(n,k);x=int(x);y=int(y)
  bgr=frame(k);YUV=cv.cvtColor(bgr,cv.COLOR_BGR2YUV_I420)
  corrected=np.frombuffer(apply_petal(YUV.tobytes(),n,k),dtype='uint8').reshape(1080,1280)
  im=cv.cvtColor(corrected,cv.COLOR_YUV2BGR_I420)
  tests.append(cv.copyMakeBorder(im,0,80,0,0,cv.BORDER_CONSTANT)[y-48:y+48,x-92:x+92].copy())
 cv.imwrite(str(u/'petalcheck.png'),np.vstack([np.hstack(tests[z:z+5])for z in range(0,len(tests),5)]))
 write(u/'vfx/petal.json',dict(purpose='existing footage continuity',referenceUse='preview-only',original=str(source_petal),sha=sha(source_petal),frame=72,xywh=points,rangeDescription='timestamps refer to decoded source frames. Frames 914-935 are behind the pillar.'))

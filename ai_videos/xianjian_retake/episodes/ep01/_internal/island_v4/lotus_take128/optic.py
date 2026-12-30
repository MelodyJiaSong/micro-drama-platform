"""后期只处理原片运动画面。所有帧号均是 edit35 的绝对帧号。"""
import cv2 as c, numpy as np
from scipy.interpolate import PchipInterpolator
c.setNumThreads(2)
wide=np.array([
 [4180,125,62,161,67,125,79,85,72],
 [4197,196,72,234,80,194,92,154,82],
 [4213,249,98,286,108,247,120,209,109],
 [4229,299,125,334,135,298,149,261,138],
 [4245,331,149,367,159,331,171,296,160],
 [4260,355,158,390,169,355,184,319,172]])
corners=PchipInterpolator(wide[:,0],wide[:,1:],axis=0)
def ease(x):
 x=np.clip(x,0.,1.);return x*x*(3-2*x)
def glint(img,n,plate):
 # One tile across the three angles. The boat-side edge of the platform
 # becomes the upper right in the cutaway, the top in the boot close-up.
 near=n>=4289
 if n<=4260: poly=corners(n).reshape(4,2);sc=1.
 elif not near:poly=np.array([[180,236],[269,197],[313,275],[224,314]]);sc=2.25
 else:poly=np.array([[321,204],[570,328],[415,553],[155,403]]);sc=4.
 a=np.rint(poly*(1280/720)).astype('int32')
 if n in range(4272,4289):
  # Suppress the premature orange flare at the crossing before landing.
  img[284:416,369:607]=plate[284:416,369:607]
 strength=sum(np.exp(-.5*((n-k)/d)**2)for k,d in [(4195,4.3),(4223,4.6),(4252,5.2),(4280,5.5),(4304,7)])
 if near:strength=(.18+strength*.61)*(1-ease((n-4306)/13))
 if strength<.001:return img
 x,y,w,h=c.boundingRect(a);pad=int(47*sc);x0,y0=max(0,x-pad),max(0,y-pad)
 roi=img[y0:y+h+pad,x0:x+w+pad];a=a-[x0,y0]
 mask=np.zeros(roi.shape[:2],np.float32)
 c.fillConvexPoly(mask,a.astype('int32'),1.)
 mask=c.GaussianBlur(mask,(0,0),max(1.,sc*.82))
 def halo(r):
  small=c.resize(mask,None,fx=.25,fy=.25,interpolation=c.INTER_AREA)
  return c.resize(c.GaussianBlur(small,(0,0),r*.25),(roi.shape[1],roi.shape[0]))
 border=abs(mask-halo(3.5*sc))
 spark=mask*.79+halo(9.*sc)*.284+halo(21.*sc)*.32+border*.37
 if near:
  lum=c.cvtColor(roi,c.COLOR_BGR2GRAY).astype('f')
  spark*=c.GaussianBlur(ease((lum-23)/23),(0,0),3.0)
  yy,xx=np.ogrid[:roi.shape[0],:roi.shape[1]]
  toe=190+np.clip((n-4290)*1.82,0,77)
  spark*=ease((((xx+x0-610)/58)**2+((yy+y0-(toe-38)*1280/720)/75)**2-.89)*2.1)
 w=(spark*strength*.805)[:,:,None]
 layer=roi.astype('f')
 roi[:]=np.clip(layer+(255-layer)*w*np.float32([.844,.787,.761]),0,255).astype('uint8')
 return img
# Blade-less short hammer, tracked in the source. Landmark units are half pixels
# relative to x480 y256. Break off the socket, including the grip as the hand opens.
motion=np.array([
 [3570,42,47,94,51,-.08],[3572,46,50,95,54,-.12],[3574,51,57,101,58,-.14],[3576,54,63,103,63,-.11],
 [3578,59,71,106,66,-.03],[3580,62,78,108,68,.04],[3582,66,89,109,71,.25],[3584,70,97,110,73,.36],
 [3586,75,110,111,76,.55],[3588,79,122,113,78,.67],[3590,85,138,116,81,.9],[3592,90,150,118,85,1.12],
 [3594,96,166,128,86,1.32],[3595,99,171,130,88,1.38]])
move=PchipInterpolator(motion[:,0],motion[:,1:],axis=0)
rng=np.random.default_rng(712)
def pieces():
 out=[]
 for j in range(330):
  metal=j<12;wood=12<=j<40;rock=j>=40
  x,y=(553+rng.uniform(-14,15),336+rng.uniform(-39,39)) if metal else (rng.uniform(563,676),341+rng.uniform(-6,7)) if wood else (531+rng.normal(0,22),332+rng.normal(0,43))
  v=rng.uniform(2,13) if metal else rng.uniform(1,17)if wood else rng.uniform(-17,22)
  z=rng.uniform(-14,7) if metal or wood else rng.uniform(-18,12)
  l=rng.uniform(8,16) if metal else rng.uniform(6,15) if wood else rng.uniform(1,4.3)
  b=l*rng.uniform(.49,.89) if metal else l*rng.uniform(.08,.24) if wood else l*.64
  hull=np.array([[-l,-b*.25],[-l*.34,-b],[l*.61,-b*.62],[l,b*.6],[-l*.3,b]])
  tone=rng.uniform(36,77) if metal else rng.uniform(57,128)if wood else rng.uniform(54,151)
  col=np.array([1.10,1,.96] if metal else [.52,.77,1.2] if wood else [1,1,1])*tone
  out.append((x,y,v,z,hull,col,rng.uniform(0,6),rng.uniform(-.49,.49),rng.uniform(0,1.7)if metal else (x-560)/35 if wood else rng.uniform(0,6),rng.uniform(.54,.94)))
 return out
shards=pieces()
noise=[c.resize(rng.uniform(-1,1,(h,h)).astype('f'),(640,640),interpolation=c.INTER_CUBIC)for h in [8,13,34,51]]
smoke=.76+noise[0]*.23+noise[1]*.21+noise[2]*.09+noise[3]*.046
Y,X=np.mgrid[:640,:640].astype('f')
def impact(img,n):
 t=n-3569
 if t<0:return img
 roi=img[60:700,266:906]
 if n>=3571:
  x,y,u,v,p=move(n);m=np.zeros(roi.shape[:2],np.uint8)
  pos=lambda a,b:(int(214+2*a),int(196+2*b))
  c.ellipse(m,pos(x,y),(30,52),-np.degrees(p),0,360,255,-1)
  f=np.linspace(0,1,40)
  ax=x+f*(u-x);ay=y+f*(v-y)-np.sin(f*np.pi)*(5 if n<=3582 else 8)
  c.polylines(m,[np.int32([pos(a,b)for a,b in zip(ax,ay)])],False,255,35)
  if n>=3591:
   c.line(m,pos(x+6,y-25),pos(115,94),255,25)
  # Limit the matte at the hand. Preserve skin, sleeves and weapon tether.
  m[:,int(214+u*2)+1:]=0
  if n>=3591:
   m[0:371,436:]=0
   m[369:402,434:]=0
   if n>=3593:m[395:434,445:]=0
  if n<=3575:m[:,:279]=0
  # Merge the sky around the lost shaft with neighboring frame pixels.
  alpha=c.GaussianBlur(m,(0,0),1.6).astype('f')[:,:,None]/255
  fill=np.clip(np.float32([191,170,148])[None,None,:]-(Y[:,:,None]-235)*.103+noise[2][:,:,None]*2.6,0,255)
  roi[:]=roi*(1-alpha)+alpha*fill
 layer=roi.copy()
 for x,y,v,z,h,col,a,spin,start,g in shards:
  k=t-start
  if k<0:continue
  cx=x+v*k-266;cy=y+z*k+.5*g*k*k-60
  theta=a+spin*k;si,co=np.sin(theta),np.cos(theta)
  pts=(h@np.array([[co,si],[-si,co]])+[cx,cy]).astype('int32')
  c.fillConvexPoly(layer,pts,(col*(.86+.24*co)).tolist(),lineType=c.LINE_AA)
  if h[0,0]<-6:c.line(layer,pts[1],pts[2],(col+52).tolist(),2,c.LINE_AA)
 layer=c.GaussianBlur(layer,(5,5),1.13)
 opacity=np.minimum(.9,.52+t*.13)
 layer=c.addWeighted(layer,opacity,roi,1-opacity,0)
 r=28+6.8*t
 d=((X-272-t*2.4)/r)**2+((Y-281+t*1.2)/(r*1.15))**2
 mist=np.clip(np.exp(-d*.74)*np.roll(smoke,(-t*3,t*2),(0,1))*(1.29*np.exp(-t/19.)),0,.93)[:,:,None]
 roi[:]=np.clip(layer*(1-mist)+mist*np.float32([190,183,172]),0,255).astype('uint8')
 return img
if __name__=='__main__':
 from survey import *
 f=c.VideoCapture(str(L/'picture.mp4'));f.set(1,3556);lst=[];plate=None
 for n in range(3556,4345):
  assert f.grab()
  if n>=3596 and n<4180:continue
  ok,frame=f.retrieve();assert ok
  if n==4262:plate=frame.copy()
  if 3569<=n<3596:impact(frame,n)
  if n>=4180:glint(frame,n,plate)
  if n in [3568,3571,3574,3578,3581,3584,3587,3590,3593,3595,4195,4223,4252,4263,4280,4291,4304,4318,4330,4342]:
   lst.append(paint('',c.resize(frame,(384,216)),n))
 c.imwrite(str(W/'effects.jpg'),np.vstack([np.hstack(lst[j:j+4])for j in range(0,20,4)]))

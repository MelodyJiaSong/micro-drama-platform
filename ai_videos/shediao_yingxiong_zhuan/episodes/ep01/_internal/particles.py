"""以米为单位的前景粒子层，24fps，相机前方 +Z，受重力与横风影响。只在混剪版使用。"""
import cv2,numpy as np,math
class Weather:
 def __init__(self,r,frame):
  self.base=frame;self.kind=r['place'];self.n=r['n'];self.f=r['lens']*1920/36
  self.frost=self.kind in ('snow','pine');self.fire=self.kind in ('raid','road');self.mote=self.kind in ('bank','bed','inn','last','home','shed','stop')
  self.amount=335 if self.frost else 80 if self.fire else 42
  rng=np.random.default_rng(789*r['n']);u=rng.uniform
  self.z=u(.65,7,self.amount)
  self.coords=u(-1,1,(2,self.amount))*np.array([[1330],[855]])*self.z/self.f
  self.seed=u(0,9,(3,self.amount));self.rad=u(.0007,.0032,self.amount)
  self.focus=np.linalg.norm(np.subtract(r['at'],r['eye']));self.cfg={}
  for i in range(self.amount):
   b=min(10,max(.6,abs(1/self.focus-1/self.z[i])*self.f*r['lens']*.00025))
   w=min(12,max(1,self.f*self.rad[i]/self.z[i]+b))
   radius=math.ceil(2*w);A=np.arange(-radius,radius+1)
   spot=np.exp(-.5*((A[None,:]/w)**2+(A[:,None]/(w*1.18))**2))
   if self.frost:col=(85,78,71)
   elif self.fire:col=(11,98,194)
   else:col=(16,33,48)
   self.cfg[i]=(radius,np.uint8(spot[:,:,None]*np.array(col)[None,None,:]/(1+.44*b)))
 def apply(self,j):
  t=j/24.;a,b,c=self.seed
  if self.frost:
   X=self.coords[0]-(.47+.012*b)*t+.031*np.sin(a+4*t)
   Y=self.coords[1]+(.37+.041*a)*t
  elif self.fire:
   X=self.coords[0]+(.19+.023*c)*t+.051*np.sin(a+5*t)
   Y=self.coords[1]-(.41+.073*a)*t
  else:
   X=self.coords[0]+.061*t+.027*np.sin(a+2*t)
   Y=self.coords[1]-.066*t+.016*np.cos(c+1.2*t)
  U=((X*self.f/self.z+1330)%2660-370).astype(int)
  W=((Y*self.f/self.z+855)%1710-315).astype(int)
  im=self.base.copy()
  if self.fire or self.kind in ('home','shed','inn'):
   level=1+.018*math.sin(t*11)+.009*math.sin(17*t+.31)
   lut=np.minimum(255,np.arange(256)*level).astype('uint8')
   im=cv2.LUT(im,lut)
  for i in np.where((U>26)&(W>26)&(U<1893)&(W<1053))[0]:
   x=U[i];y=W[i];d,stamp=self.cfg[i];roi=im[y-d:y+d+1,x-d:x+d+1]
   cv2.add(roi,stamp,dst=roi)
  return im.tobytes()
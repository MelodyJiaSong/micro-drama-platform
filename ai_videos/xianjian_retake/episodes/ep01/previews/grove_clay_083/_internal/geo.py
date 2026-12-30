from pathlib import Path
from math import pi, sin, cos, sqrt, radians as rad, atan2, degrees, exp, floor, ceil
import numpy as np
from functools import lru_cache

ROOT=next((p for p in Path(__file__).resolve().parents if (p/'ai_videos').exists()), Path(__file__).resolve().parent)
OUT=ROOT/'.cache/grove_clay_083'
OUT.mkdir(exist_ok=True,parents=True)
HERE=Path(__file__).resolve().parent
V=lambda *args:np.array(args,dtype=float)
X,Y,Z=V(1,0,0),V(0,1,0),V(0,0,1)
O=V(0,0,0)
I=np.eye(4)
tau=pi*2
def sat(x):return max(0,min(1,x))
def smooth(a,b,x):
    v=sat((x-a)/(b-a));return v*v*(3-2*v)
def mix(a,b,u):return a+(b-a)*u
def length(v):return sqrt(v@v)
def unit(v):return v/max(length(v),1.e-10)
def units(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-10)
def cross(a,b):
    x,y,z=a;i,j,k=b
    return V(y*k-z*j,z*i-x*k,x*j-y*i)
def T(p,y=None,z=None):
    a=I.copy();a[:3,3]=p if y is None else (p,y,z);return a
def S(a,b=None,c=None):
    return np.diag((*((a,a,a) if b is None else (a,b,c)),1.))
def Rx(d):
    q=rad(d);c,s=cos(q),sin(q)
    return np.array([[1.,0,0,0],[0,c,-s,0],[0,s,c,0],[0,0,0,1]])
def Ry(d):
    q=rad(d);c,s=cos(q),sin(q)
    return np.array([[c,0,s,0],[0,1.,0,0],[-s,0,c,0],[0,0,0,1]])
def Rz(d):
    q=rad(d);c,s=cos(q),sin(q)
    return np.array([[c,-s,0,0],[s,c,0,0],[0,0,1.,0],[0,0,0,1]])
def axis(p,x,y,z):
    a=I.copy();a[:3,0]=x;a[:3,1]=y;a[:3,2]=z;a[:3,3]=p;return a
def pt(a,p=O):return a[:3,3]+a[:3,:3]@p
def rot(a,p):return a[:3,:3]@p
def along(a,b,hint=Z,stretch=0):
    a=np.asarray(a);b=np.asarray(b);y=unit(b-a);x=cross(y,hint)
    x=unit(cross(y,X) if x@x<1e-6 else x);z=cross(x,y)
    return axis(a,x,(b-a)/stretch if stretch else y,z)
def aim(a,f,up=Y):
    z=unit(f);x=unit(cross(up,z));return axis(a,x,cross(z,x),z)
def color(c):
    if isinstance(c,str):return rgb(c)
    if np.isscalar(c):return np.array([c,c,c])
    return np.asarray(c,dtype=float)
@lru_cache(2048)
def rgb(h):
    h=h.lstrip('#')
    return np.array([int(h[i:i+2],16)/255 for i in (0,2,4)])
def qrings(n):
    a=np.arange(n)*tau/n
    return np.cos(a),np.sin(a)
@lru_cache(256)
def grid(h,w,loop=0):
    g=np.arange(w*h,dtype='i4').reshape(h,w)
    a=g[:-1];b=np.roll(a,-1,axis=1)
    if not loop:a,b=a[:,:-1],b[:,:-1]
    return np.stack([a,a+w,b,b,a+w,b+w],axis=-1).reshape(-1)
def grad(a,k,loop=False):
    return np.roll(a,-1,axis=k)-np.roll(a,1,axis=k) if loop else np.gradient(a,axis=k)
def surface(p,n=None,loop=False,uv=None):
    h,w=p.shape[:2]
    if n is None:n=units(np.cross(grad(p,0),grad(p,1,loop)))
    if uv is None:uv=np.stack(np.meshgrid(np.linspace(0,1,w,endpoint=not loop),np.linspace(0,1,h)),axis=-1)
    return (np.hstack((p.reshape(-1,3),n.reshape(-1,3),uv.reshape(-1,2))),grid(h,w,loop))
@lru_cache(128)
def orb(n=20,k=14):
    a,b=qrings(n);ang=np.linspace(-pi/2+.0001,pi/2-.0001,k+1)[:,None]
    p=np.stack([a*np.cos(ang),a*0+np.sin(ang),b*np.cos(ang)],axis=-1)
    return surface(p,p,True)
def lathe(rows,n=20,flutes=0,power=1.,phase=0):
    rows=[tuple(q) if len(q)>2 else (q[0],q[1],q[1]) for q in rows]
    r=np.asarray([(*q,*([0]*(5-len(q)))) for q in rows])
    angle=np.arange(n)*tau/n+phase
    a,b=np.cos(angle),np.sin(angle)
    if power!=1:a=np.sign(a)*abs(a)**power;b=np.sign(b)*abs(b)**power
    w=1+flutes*np.cos(angle*7)
    p=np.stack([a*w*r[:,1,None]+r[:,3,None],a*0+r[:,0,None],b*w*r[:,2,None]+r[:,4,None]],axis=-1)
    return surface(p,None,True)
def strip(path,rads,n=9,hint=Z,flatten=1.,turn=0):
    p=np.array(path,dtype=float)
    r=np.broadcast_to(rads,len(p))
    f=units(grad(p,0))
    a,b=qrings(n)
    e=hint
    sides=[]
    for d in f:
        side=cross(d,e)
        if side@side<1.e-6:side=cross(d,X if abs(d[0])<.9 else Y)
        side=unit(side); e=cross(side,d)
        sides.append(side)
    x=np.array(sides);z=np.cross(x,f)
    t=np.arange(len(p))[:,None]*turn
    xx=x*np.cos(t)+z*np.sin(t);zz=z*np.cos(t)-x*np.sin(t)
    surf=p[:,None]+(xx[:,None]*a[None,:,None]+zz[:,None]*b[None,:,None]*flatten)*r[:,None,None]
    return surface(surf,None,True)
def polygon(pts,faces,normal=None):
    p=np.array(pts,float);idx=np.asarray(faces,'i4').reshape(-1,3)
    if normal is None:
        a,b,c=p[idx].transpose(1,0,2);n=units(np.cross(b-a,c-a))
        p=p[idx].reshape(-1,3);n=np.repeat(n,3,axis=0);idx=np.arange(len(p))
    else:n=np.full_like(p,normal)
    return np.hstack([p,n,np.zeros((len(p),2))]),idx.flatten()
def leafshape(bend=.25,width=.18,sweep=.03,n=8):
    t=np.linspace(.0001,.9999,n)
    s=np.array([-1.,0.,1.])
    w=width*np.sin(pi*t)**.78*(1.1-.32*t)
    x=t[:,None]**2*sweep+w[:,None]*s
    y=t[:,None]+x*0
    z=bend*np.sin(t[:,None]*pi*.76)+(.03-.10*abs(s))*np.sin(t[:,None]*pi)
    return surface(np.stack((x,y,z),-1))
def combine(*meshes):
    v=[];i=[];n=0
    for a,b in meshes:v.append(a);i.append(b+n);n+=len(a)
    return np.concatenate(v),np.concatenate(i)
def transformed(mesh,mat):
    a,i=mesh
    b=a.copy();b[:,:3]=a[:,:3]@mat[:3,:3].T+mat[:3,3];b[:,3:6]=units(a[:,3:6]@np.linalg.inv(mat[:3,:3]))
    return b,i
def bez(p0,p1,p2,p3,n=12):
    t=np.linspace(0,1,n)[:,None]; u=1-t
    return u**3*np.asarray(p0)+3*t*u*u*np.asarray(p1)+3*t*t*u*np.asarray(p2)+t**3*np.asarray(p3)
def arc(center,x,y,a,b,n):
    u=np.linspace(rad(a),rad(b),n)[:,None]
    return center+x*np.cos(u)+y*np.sin(u)

PLAIN,METAL,ROBE,SKIN,HAIR,GLOW,BARK,LEAF,GROUND,ROCK,GRASS,EMBER,MIST,MARK,GEM,SHINE,MASK,IRIS,EDGING,SPRITE,TRAIL,FX,SKY=range(23)

class Bones:
    def __init__(self):
        self.names={'world':0}
        self.mx=np.repeat(I[None],1536,axis=0)
    def id(self,name):
        if isinstance(name,(int,np.integer)):return name
        return self.names.setdefault(name,len(self.names))
    def __setitem__(self,name,mat):self.mx[self.id(name)]=mat
    def __getitem__(self,name):return self.mx[self.id(name)]
    def bytes(self):return np.ascontiguousarray(self.mx.transpose(0,2,1),'f4').tobytes()

class Batch:
    def __init__(self,bones):
        self.bones=bones
        self.group=0
        self.v=[];self.inds=[];self.count=0
    def use(self,b):self.group=self.bones.id(b);return self
    def add(self,mesh,col,mat=0,M=None,b=None,alpha=1.,extra=0.):
        a,i=mesh if M is None else transformed(mesh,M)
        ar=np.empty((len(a),15),'f4')
        ar[:,:8]=a;ar[:,8:11]=color(col);ar[:,11]=mat;ar[:,12]=self.group if b is None else self.bones.id(b)
        ar[:,13]=alpha;ar[:,14]=extra
        self.v.append(ar);self.inds.append(i+self.count);self.count+=len(ar)
    def spread(self,mesh,mats,cols,mat=0,b=None,alpha=1.,extra=0.):
        if not len(mats):return
        a,i=mesh
        m=np.asarray(mats,dtype='f4');k=len(m)
        arr=np.empty((k,len(a),15),'f4')
        arr[:,:,:3]=a[None,:,:3]@m[:,:3,:3].transpose(0,2,1)+m[:,None,:3,3]
        nm=m[:,:3,:3];nm=nm/np.maximum(1.e-9,(nm*nm).sum(axis=1,keepdims=True))
        arr[:,:,3:6]=units(a[None,:,3:6]@nm.transpose(0,2,1))
        arr[:,:,6:8]=a[:,6:8]
        arr[:,:,8:11]=color(cols).reshape(-1,1,3)
        arr[:,:,11]=mat;arr[:,:,12]=np.asarray(self.group if b is None else b).reshape(-1,1)
        arr[:,:,13]=np.asarray(alpha).reshape(-1,1);arr[:,:,14]=np.asarray(extra).reshape(-1,1)
        self.v.append(arr.reshape(-1,15));self.inds.append((i[None]+(self.count+np.arange(k)[:,None]*len(a))).ravel());self.count+=arr.shape[0]*arr.shape[1]
    def ell(self,p,r,c,m=0,n=20,k=12,M=I,**kw):
        self.add(orb(n,k),c,m,M@T(p)@S(*r),**kw)
    def tube(self,ps,rs,c,m=0,n=10,h=Z,f=1.,M=None,turn=0,**kw):
        self.add(strip(ps,rs,n,h,f,turn),c,m,M,**kw)
    def ring(self,rows,c,m=0,n=24,M=None,flute=0,power=1.,phase=0,**kw):
        self.add(lathe(rows,n,flute,power,phase),c,m,M,**kw)
    def line(self,poly,r,c,m=0,n=7,M=None,**kw):
        self.tube(poly,r,c,m,n,M=M,**kw)
    def export(self):
        return np.concatenate(self.v).astype('f4',copy=False),np.concatenate(self.inds).astype('i4',copy=False)


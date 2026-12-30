"""三剪 · 从每一帧的相机、网格及骨架取光学辅助层。仅供彩色调光和运动曝光。"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['MKL_NUM_THREADS']='1'
from reelsN import *
import numpy as np,math,cv2,time
from numba import njit
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)
W=640;H=360;grade_version=2
outdir=V/'glass'
@njit(cache=True,fastmath=True)
def draw(a,b,c,z,img,tag,obj_id):
 x0=math.ceil(max(0.,min(a[0],b[0],c[0])))
 x1=math.floor(min(z.shape[1]-1.,max(a[0],b[0],c[0])))
 if x1<x0:return
 y0=math.ceil(max(0.,min(a[1],b[1],c[1])))
 y1=math.floor(min(z.shape[0]-1.,max(a[1],b[1],c[1])))
 if y1<y0:return
 dx1=b[0]-a[0];dy1=b[1]-a[1];dx2=c[0]-a[0];dy2=c[1]-a[1]
 ref=dx1*dy2-dx2*dy1
 if abs(ref)<.000001:return
 for y in range(y0,y1+1):
  sy=y-a[1];by=sy*dx2;cy=sy*dx1
  for x in range(x0,x1+1):
   sx=x-a[0];l=(sx*dy2-by)/ref;r=(cy-sx*dy1)/ref;t=1.-l-r
   if l<-.00002 or r<-.00002 or t<-.00002:continue
   iz=t*a[2]+l*b[2]+r*c[2]
   if iz<=z[y,x]:continue
   z[y,x]=iz
   img[y,x,0]=min(65535,int(512/iz+.5))
   img[y,x,1]=obj_id
   img[y,x,3]=tag
@njit(cache=True,fastmath=True)
def plate(p,ids,index,left,here,right,fl,fg,fr,den,w,h):
 verts=np.empty((p.shape[0],3),np.float32)
 zb=np.zeros((h,w),np.float32)
 ans=np.zeros((h,w,4),np.uint16);ans[:,:,0]=65535;ans[:,:,1]=32768;ans[:,:,2]=32768
 tri=0
 for i in range(len(index)):
  st,n,k,tag=index[i,0],index[i,1],index[i,2],index[i,3]
  l=left[i];m=here[i];r=right[i];begin=tri;tri+=k
  if m[0,0]**2+m[1,0]**2+m[2,0]**2<.000001:continue
  for j in range(st,st+n):
   x=p[j,0];y=p[j,1];z=p[j,2]
   a=m[0,0]*x+m[0,1]*y+m[0,2]*z+m[0,3]
   b=m[1,0]*x+m[1,1]*y+m[1,2]*z+m[1,3]
   dz=-(m[2,0]*x+m[2,1]*y+m[2,2]*z+m[2,3])
   if dz<.031:verts[j,2]=-1;continue
   verts[j,0]=(a*fg/dz+.5)*w-.5;verts[j,1]=-b*fg*w/dz+h*.5-.5
   verts[j,2]=1./dz
  for j in range(begin,tri):
   a=verts[ids[j,0]];b=verts[ids[j,1]];c=verts[ids[j,2]]
   if a[2]<=0 or b[2]<=0 or c[2]<=0:continue
   draw(a,b,c,zb,ans,tag,i)
 # Reconstruct the pixel on its own surface. Perspective is not affine across the larger wall and floor polygons.
 for y in range(h):
  for x in range(w):
   iz=zb[y,x]
   if iz<=0:continue
   i=ans[y,x,1];l=left[i];r=right[i]
   u=(x+.5-w*.5)/(fg*w);v=(h*.5-y-.5)/(fg*w)
   zl=-(l[2,0]*u+l[2,1]*v-l[2,2]+l[2,3]*iz)
   zr=-(r[2,0]*u+r[2,1]*v-r[2,2]+r[2,3]*iz)
   vx=0.;vy=0.
   if zl>.01 and zr>.01:
    ax=(l[0,0]*u+l[0,1]*v-l[0,2]+l[0,3]*iz)*fl/zl
    bx=(r[0,0]*u+r[0,1]*v-r[0,2]+r[0,3]*iz)*fr/zr
    ay=(l[1,0]*u+l[1,1]*v-l[1,2]+l[1,3]*iz)*fl/zl
    by=(r[1,0]*u+r[1,1]*v-r[1,2]+r[1,3]*iz)*fr/zr
    vx=(bx-ax)*1920/den;vy=(ay-by)*1920/den
   ans[y,x,1]=min(65535,max(0,int(32768.5+128*vx)))
   ans[y,x,2]=min(65535,max(0,int(32768.5+128*vy)))
 return ans
def optical_path(pl,f):
 return outdir/pl/('%04d.png'%f)
def pixels(p):return cv2.imdecode(np.frombuffer(p.read_bytes(),np.uint8),-1)
def record(p,array):
 p.parent.mkdir(exist_ok=True,parents=True)
 ok,b=cv2.imencode('.png',array,[cv2.IMWRITE_PNG_COMPRESSION,1])
 assert ok
 tmp=p.with_suffix('.writing');tmp.write_bytes(b);tmp.replace(p)
class Layer:
 def __init__(self,pl):
  root=alternate(pl)/'cinema'
  out=outdir/pl;out.mkdir(exist_ok=True,parents=True)
  self.pl=pl
  self.meta=scene(pl,True)
  assert self.meta['model']==proof(pl,'cinema')[1]['scene_binding']['digest']
  mfile=root/'raster/motion.npz';sig=get(root/'raster/source.json')
  assert self.meta['model']==sig['model'] and sha(mfile)==sig['sha256']
  assert self.meta['sequence']==sig['sequence']
  self.model=sig['model'];self.digest=sig['sha256']
  self.m=m=dict(np.load(mfile))
  assert int(m['index'][:,2].sum())==len(m['triangles'])
  self.points=m['points'].copy()
 def camera(self,i):
  m=self.m;cam=m['view'][i,:3]
  x=cam[:,:3]@m['matrices'][i]
  x[:,:,3]+=cam[None,:,3]
  return x
 def picture(self,start,end,frame):
  j=frame-1;a=max(start-1,j-1);b=min(end-1,j+1)
  m=self.m;l=m['lens'];pts=self.points
  assert 0<=a<=j<=b<len(l) and a<b
  for u,v,i,k in m['heads']:
   pts[u:v]=m['points'][u:v]+(m['head'+str(i)]*m['weights'][j,i,:,None,None]).sum(0)
  now=self.camera(j)
  active=np.abs(np.linalg.det(now[:,:,:3]))>1.e-8
  inverse=np.tile(np.eye(4,dtype=np.float32),(len(active),1,1))
  inverse[active,:3,:]=now[active]
  inverse=np.linalg.inv(inverse)
  def warp(t):
   mat=self.camera(t)
   changed=(np.abs(np.linalg.det(mat[:,:,:3]))>1.e-8) != active
   mat[changed]=now[changed]
   return mat@inverse
  return plate(pts,m['triangles'],m['index'],warp(a),now,warp(b),l[a,0],l[j,0],l[b,0],b-a,W,H)
 def run(self,trial):
  root=outdir/self.pl;sig=dict(master=self.model,motion=self.digest,program=sha(Path(__file__)),w=W,h=H,channels=['distance *512 m','32768 + dx*128 px/frame','32768 + dy*128 px/frame','actor'],cut='one-sided at edits, local deformation held at current frame, near-plane crossing polygons skipped')
  if not trial:
   path=root/'binding.json'
   if path.is_file():assert get(path)==sig
   else:
    assert not any(root.glob('*.png'));dump(path,sig)
  start=time.perf_counter();count=0
  for shot in self.meta['cuts']:
   a,b=shot['start'],shot['end'];sid=shot['sid']
   if trial:
    if os.environ.get('SID')and sid not in os.environ['SID'].split():continue
    what=sorted(set([a,(a+b)//2,b]))
   else:what=range(a,b+1)
   files=[]
   for f in what:
    target=optical_path(self.pl,f)
    if trial:target=root/'test'/target.name
    if not trial and target.exists():
     p=pixels(target);assert p.shape==(H,W,4)and p.dtype==np.uint16
    else:
     p=self.picture(a,b,f)
     assert (p[:,:,0]<65535).mean()>.155,(f,sid)
     record(target,p)
     count+=1
    files.append(sha(target))
    if trial:
     near=p[:,:,0].astype('f')/512
     mov=(p[:,:,1:3].astype('f')-32768)/128.
     speed=np.linalg.norm(mov,axis=2)
     prev=np.stack((np.minimum(255,near*23),np.minimum(255,speed*12),np.where(p[:,:,3]>0,155,8)),2)
     cv2.imencode('.jpg',prev.astype('uint8'))[1].tofile(str(target.with_suffix('.jpg')))
     print(sid,f,np.round(np.percentile(near,[5,50]),2),np.round(np.percentile(speed,[50,99]),2),flush=True)
    if count>0 and count%200==0:print(self.pl,sid,f,count,round(time.perf_counter()-start,1),flush=True)
   if not trial:dump(root/(sid+'.json'),dict(sid=sid,start=a,end=b,frames=files))
  print('辅助层',self.pl,count,round(time.perf_counter()-start,2),flush=True)
if __name__=='__main__':
 for nm in sys.argv[2:]:Layer(nm).run(sys.argv[1]=='test')

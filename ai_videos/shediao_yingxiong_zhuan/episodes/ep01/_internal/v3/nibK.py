"""EP01 江南水墨实验。Python 透视三角光栅器，直接消费网格和逐帧表演数据，不消费彩色或白模渲染帧。"""
import math,os,json,sys,hashlib,time
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['MKL_NUM_THREADS']='1'
import numpy as np, cv2
from numba import njit
cv2.setNumThreads(1);cv2.ocl.setUseOpenCL(False)
base=Path(__file__).resolve().parent
def sha(f):
 h=hashlib.sha256()
 with f.open('rb')as stream:
  while buf:=stream.read(1<<21):h.update(buf)
 return h.hexdigest()
def read(p):return json.loads(p.read_text('utf8'))
@njit(cache=True,fastmath=True)
def stamp(a,b,c,colour,hue,actor,head,skins,zbuf,ink,norm,kind,side):
 H,W=zbuf.shape
 x1=a[0];y1=a[1];x2=b[0];y2=b[1];x3=c[0];y3=c[1]
 minx=max(0,int(math.ceil(min(x1,x2,x3))));miny=max(0,int(math.ceil(min(y1,y2,y3))))
 maxx=min(W-1,int(math.floor(max(x1,x2,x3))));maxy=min(H-1,int(math.floor(max(y1,y2,y3))))
 if minx>maxx or miny>maxy:return
 den=(y2-y3)*(x1-x3)+(x3-x2)*(y1-y3)
 if abs(den)<.0001:return
 # Wind triangle normals toward the viewer. Reversed ellipsoid caps used to leave dark spots on hands.
 ns=-1. if den>0. else 1.
 # Two-sided leaves and curved lacquer, soft orientation on the interior of an open mesh.
 rx=(y2-y3)/den;ry=(x3-x2)/den;tx=(y3-y1)/den;ty=(x1-x3)/den
 z1=a[2];z2=b[2];z3=c[2]
 for y in range(miny,maxy+1):
  l1=rx*(minx-x3)+ry*(y-y3)
  l2=tx*(minx-x3)+ty*(y-y3)
  for x in range(minx,maxx+1):
   v1=l1+(x-minx)*rx
   if v1<-.000001:continue
   v2=l2+(x-minx)*tx;v3=1-v1-v2
   if v2<-.000001 or v3<-.000001:continue
   w1=v1*z1;w2=v2*z2;w3=v3*z3;depth=w1+w2+w3
   if depth<=zbuf[y,x]:continue
   k=1./depth
   vlight=(w1*a[3]+w2*b[3]+w3*c[3])*k*ns
   # Use the same original face UVs as on the editable puppet, projected here in perspective.
   w=colour;warmth=hue
   if head>0:
    opacity=(w1*a[6]+w2*b[6]+w3*c[6])*k
    if opacity>.01:
     uu=max(0,min(1023,int((w1*a[4]+w2*b[4]+w3*c[4])*k*1023+.5)))
     vv=max(0,min(1023,int((1-(w1*a[5]+w2*b[5]+w3*c[5])*k)*1023+.5)))
     val=skins[head,vv,uu]/255.
     w=colour*(1.-opacity)+opacity*max(.031,min(.948,(val-.348)*1.119+.536))
     warmth=.206
   zbuf[y,x]=depth;ink[y,x,0]=w;ink[y,x,1]=warmth;norm[y,x]=vlight;kind[y,x]=actor
@njit(cache=True,fastmath=True)
def area(points,normals,uv,index,palette,ids,heads,mats,camera,focal,skins,width,height,cd,bounds):
 pix=np.empty((len(points),7),np.float32)
 zbuf=np.zeros((height,width),np.float32)
 ink=np.zeros((height,width,2),np.float32)
 norm=np.zeros((height,width),np.float32)
 kind=np.full((height,width),255,np.uint8)
 agg=np.empty((3,4),np.float32)
 # Scratch for near-plane polygon clipping
 box=np.empty((4,7),np.float32)
 tri0=0;foc=focal*width
 for o in range(len(index)):
  v0=index[o,0];nv=index[o,1];nt=index[o,2];family=index[o,3];m=mats[o];start=tri0;tri0+=nt
  ss=m[0,0]*m[0,0]+m[1,0]*m[1,0]+m[2,0]*m[2,0]
  if ss<.000001:continue
  scaleinv=1./math.sqrt(ss)
  for r in range(3):
   for d in range(4):
    agg[r,d]=camera[r,0]*m[0,d]+camera[r,1]*m[1,d]+camera[r,2]*m[2,d]+(camera[r,3] if d==3 else 0.)
  if bounds[o,3]>.0:
   cx=bounds[o,0];cy=bounds[o,1];cz=bounds[o,2]
   bx=bounds[o,3];by=bounds[o,4];bz=bounds[o,5]
   d=-(agg[2,0]*cx+agg[2,1]*cy+agg[2,2]*cz+agg[2,3])
   dz=abs(agg[2,0])*bx+abs(agg[2,1])*by+abs(agg[2,2])*bz
   if d+dz<.033333:continue
   dx=abs(agg[0,0])*bx+abs(agg[0,1])*by+abs(agg[0,2])*bz
   dy=abs(agg[1,0])*bx+abs(agg[1,1])*by+abs(agg[1,2])*bz
   xx=agg[0,0]*cx+agg[0,1]*cy+agg[0,2]*cz+agg[0,3]
   yy=agg[1,0]*cx+agg[1,1]*cy+agg[1,2]*cz+agg[1,3]
   if (abs(xx)-dx)*foc>(width*.5+1.1)*(d+dz) or (abs(yy)-dy)*foc>(height*.5+1.1)*(d+dz):continue
  l0=(cd[0]*agg[0,0]+cd[1]*agg[1,0]+cd[2]*agg[2,0])*scaleinv
  l1=(cd[0]*agg[0,1]+cd[1]*agg[1,1]+cd[2]*agg[2,1])*scaleinv
  l2=(cd[0]*agg[0,2]+cd[1]*agg[1,2]+cd[2]*agg[2,2])*scaleinv
  head=heads[o]
  for j in range(v0,v0+nv):
   x=points[j,0];y=points[j,1];z=points[j,2]
   a=agg[0,0]*x+agg[0,1]*y+agg[0,2]*z+agg[0,3];b=agg[1,0]*x+agg[1,1]*y+agg[1,2]*z+agg[1,3];d=-(agg[2,0]*x+agg[2,1]*y+agg[2,2]*z+agg[2,3])
   rz=1./d if abs(d)>.0000001 else (10000000. if d>=0 else -10000000.)
   pix[j,0]=a*foc*rz+width*.5-.5;pix[j,1]=-b*foc*rz+height*.5-.5;pix[j,2]=rz
   pix[j,3]=normals[j,0]*l0+normals[j,1]*l1+normals[j,2]*l2
   if head>0:
    pix[j,4]=uv[j,0];pix[j,5]=uv[j,1];pix[j,6]=uv[j,2]
  for i in range(start,tri0):
   a=pix[ids[i,0]];b=pix[ids[i,1]];c=pix[ids[i,2]]
   colour=palette[i,0];hue=palette[i,1];material=palette[i,2]
   actor=family if material==0 else 40+int(material)
   ca=0<a[2]<30;cb=0<b[2]<30;cc=0<c[2]<30
   if not (ca or cb or cc):continue
   if ca and cb and cc:
    if max(a[0],b[0],c[0])<0 or max(a[1],b[1],c[1])<0 or min(a[0],b[0],c[0])>=width or min(a[1],b[1],c[1])>=height:continue
    stamp(a,b,c,colour,hue,actor,head,skins,zbuf,ink,norm,kind,0)
   else:
    # Sutherland–Hodgman on z=1/30. The edge parameter is computed before perspective division.
    n=0
    for j in range(3):
     u=pix[ids[i,j]];v=pix[ids[i,(j+1)%3]]
     keep=0<u[2]<30
     if keep:
      for l in range(7):box[n,l]=u[l]
      n+=1
     if keep!=(0<v[2]<30):
      uz=1./u[2];vz=1./v[2];t=(1./30-uz)/(vz-uz)
      box[n,0]=30*((u[0]-width*.5+.5)*uz*(1-t)+(v[0]-width*.5+.5)*vz*t)+width*.5-.5
      box[n,1]=30*((u[1]-height*.5+.5)*uz*(1-t)+(v[1]-height*.5+.5)*vz*t)+height*.5-.5
      box[n,2]=30
      for l in range(3,7):box[n,l]=u[l]*(1-t)+v[l]*t
      n+=1
    for j in range(1,n-1):stamp(box[0],box[j],box[j+1],colour,hue,actor,head,skins,zbuf,ink,norm,kind,0)
 return zbuf,ink,norm,kind

@njit(cache=True,fastmath=True)
def sinking(zb,width,focal):
 h,w=zb.shape
 field=np.zeros((h//2,w//2),np.float32)
 # Screen-space directional wash + short range ambient contact. Filter opacity, never soften line edges.
 rays=np.array([(-.247,-.71),(.68,.25),(-.26,.843),(.29,-.128),(-.426,.23),(-.059,-.213),(-.993,-.112),(.49,-.785),(.87,.68),(-.03,.37),(-.67,.51),(-.356,-.278)],np.float32)
 for y in range(h//2):
  j=2*y
  for x in range(w//2):
   i=2*x;z=zb[j,i]
   if z<=0:continue
   r=min(w*.075,max(4.,z*width*focal*.149))
   q=0.;eye=1./z
   for n in range(12):
    a=max(0,min(w-1,int(i+r*rays[n,0])))
    b=max(0,min(h-1,int(j+r*rays[n,1])))
    za=zb[b,a]
    if za<=0:continue
    dz=eye-1./za
    if .004<dz<.73:q+=min(1.,(dz-.004)*17.)*(1.-1.365*dz)
   sh=0.
   if q>.33:
    for n in range(1,7):
     a=max(0,int(i-r*n*.18));b=max(0,int(j-r*n*.28));za=zb[b,a]
     if za>0:
      d=eye-1./za-.025*n
      if .005<d<.51:sh=max(sh,(1-d*1.94)*(.98-.09*n))
   field[y,x]=min(.58,.047*q+.147*sh)
 return field
@njit(cache=True,fastmath=True)
def wash(zb,basecol,shade,part,shade2,paper,haze,style,scale):
 h,w=zb.shape
 output=np.empty((h,w,3),np.uint8)
 step=max(1,int(.83*scale+.5));step2=step*3
 # paper: horizontal dry brush, fine rag, humidity of the larger wash, pigment speckle
 for y in range(h):
  py=y/h
  ya=max(0,y-step);yb=min(h-1,y+step)
  for x in range(w):
   px=x/w;v=(px-.50)**2*1.9+(py-.47)**2
   sx=max(0,x-step);dx=min(w-1,x+step)
   z=zb[y,x];k=part[y,x];tone=basecol[y,x,0];red=basecol[y,x,1]
   pulp=paper[y,x,0];stain=paper[y,x,1];scratch=paper[y,x,2];wit=paper[y,x,3]
   if z==0:
    # Blank silk in the sky
    light=.856+.115*py+.027*stain+.015*pulp
    if style==2:light=.385+.42*py+.048*stain+.023*pulp
    if style==3:light=.126+.28*py+.056*stain
    warmth=.023 if style in (0,1) else -.054
    if style==3:warmth=.064
    accent=0.
   else:
    dist=1./z
    c=min(1.,max(-1.,shade[y,x]))
    actor=(0<k<=16 or k==24)
    xa=zb[y,sx];xb=zb[y,dx];ta=zb[ya,x];tb=zb[yb,x]
    change=max(0.,(z-min(xa,xb,ta,tb))/z)
    occlude=max(0.,(max(xa,xb,ta,tb)-z)/z)
    co=(abs(shade[y,sx]-shade[y,dx])+abs(shade[ya,x]-shade[yb,x]))
    edge=min(1.,max(0.,max(change*10-.08,co*.76-.14)))
    crease=min(1.,max(.0,(abs(basecol[y,sx,0]-basecol[y,dx,0])+abs(basecol[ya,x,0]-basecol[yb,x,0]))*1.65-.09))
    edge=max(edge,crease*.71)
    if not actor:edge*=.87
    # partial occlusion in recesses, on collars, under the brows, feet and roofs.
    rad=min(27,max(4,int(z*37*scale)))
    a=zb[y,max(0,x-rad)];b=zb[y,min(w-1,x+rad)];f=zb[max(0,y-rad),x];j=zb[min(h-1,y+rad),x]
    bary=(min(.18,max(0.,a/z-1.012))+min(.18,max(0.,b/z-1.012))+min(.18,max(0.,f/z-1.012))+min(.18,max(0.,j/z-1.012)))
    occ=min(.105,.113*bary+.052*min(1.,occlude*7.))
    # Lamp-black and iron gall with a pale unpainted reserve for faces.
    body=1.10*tone-.02
    if actor:body=1.119*tone+.014
    if actor and tone>.49 and red>.15:
     # Character tones carry diffuse bounce light off unbleached paper.
     c=.81*c+.089
    L=.663+.22*c+.134*max(c,0.)
    if c<-.15:L-=.076
    if c>.34:L+=.069
    if style==1:L*=1.018 if actor else .891
    if style==3 and not actor:L*=.695
    elif style==2:L*=.91
    if k==43:
     L+=max(.0,c-.72)*.53
    light=body*L*(1.013-shade2[y,x])+.052+stain*.009-occ
    ink=max(.0,.635-light)
    # texture modulation is static in film space so there is no unrelated flicker between frames
    light+=scratch*ink*.033+stain*ink*.012+pulp*.009
    light-=edge*(.076+.587*max(.0,light))*(.923+scratch*.068+pulp*.027)
    # Silk absorbs soot unevenly beside hard ridges. Reserve the high lights against the wash.
    dark=max(0.,.585-light)
    if not actor:
     light-=(pulp*.013+stain*.023)*dark
     light+=.012*math.sin(stain*.25+19*light+.75*pulp)*dark
    elif tone<.6:light+=.020*(.53-tone)*scratch-.0042*pulp
    if edge>.07:light+=.038*edge*pulp
    if k==42:
     light=.549+.115*stain+.077*scratch+.047*c-.13*edge
     red=-.15
    fog=1.-math.exp(-max(0.,dist-(5.2 if actor else 2.6))*haze)
    if actor:fog*=.62
    if k==32:fog=max(.4,fog)
    tone_sky=.874+.037*stain+.042*py
    if style==2:tone_sky=.635+.045*stain
    if style==3:tone_sky=.277+.05*stain
    light=light+(tone_sky-light)*fog
    if not actor and k!=41:light+=.055*(py-.47)+.064*(.42-px)
    warmth=max(-.109,min(.103,red*.274))+.084*light-.066-.027*fog
    if style==1:warmth+=.045-.032*py-.039*px
    if style==3:warmth+=.058-.07*fog
    # Cinnabar marks for blood, red cloth, lamps and fire.
    accent=max(.0,(red-.21)*.84)*(1.-fog)
    if k==41:
     accent=.342;light=.712+stain*.033;warmth=.154
    if k==29 and tone>.6:
     light=.972;warmth=.009
   darkness=.992+.016*stain-.251*v
   light=min(.969,max(.024,light*darkness+.015-light*.009+wit*.011))
   rr=light+warmth+.42*accent+.013
   gg=light-.25*accent+.001
   bb=light-warmth*1.12-.38*accent-.024
   output[y,x,0]=min(255,max(5,int(bb*255+.5)))
   output[y,x,1]=min(255,max(6,int(gg*255+.5)))
   output[y,x,2]=min(255,max(8,int(rr*255+.5)))
 return output
def rag(w,h):
 rnd=np.random.default_rng(1189)
 def noise(X,Y):
  return cv2.resize(rnd.standard_normal((Y,X),dtype=np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
 return np.dstack([noise(w//5,h//4),.79*noise(19,15)+.45*noise(59,40),noise(w//21,h),noise(w,h)])
class Set:
 def __init__(self,pl,width=1920,ss=1):
  self.pl=pl
  source=base/'sets'/pl
  if pl in read(base/'tailor.json'):source=source/'tailor'
  elif pl in read(base/'nuit.json'):source=source/'nuit'
  mount=os.environ.get('MOUNT','base')
  self.width=width;self.height=width*9//16
  self.ds=ss
  self.w=int(self.width*ss+.5);self.h=int(self.height*ss+.5)
  self.meta=read(source/'spatial/scene.json')
  self.root=base/'drawing'/pl/mount
  self.root.mkdir(parents=True,exist_ok=True)
  original=source/'cinema'
  if mount=='base':
   b=read(original/'scene_binding.json')
   mesh=original/'raster';file=original/b['file']
   exporter=base/('extractO.py'if 'tailor' in source.parts else 'extractCinema.py')
   self.check=read(mesh/'source.json')
   assert self.check['parent']==read(source/'scene.json')['model']==b['binding']['model'] and self.meta['model']==b['digest']
   assert self.check['model']==b['digest']==sha(file)
   assert self.check['exporter']==sha(exporter)
  else:
   portrait=base/'portraiture'/pl/mount
   project=read(portrait/'project.json');trace=read(portrait/'verification.json')
   assert project['binding']['parent']==self.meta['model']
   mesh=self.root/'raster'
   self.check=read(mesh/'source.json')
   assert self.check['parent']==project['binding']['parent']
   assert self.check['model']==project['model']==trace['model']==sha(portrait/project['binding']['name'])
   assert self.check['exporter']==sha(base/'etching.py')
   assert self.check['origin']==sha(portrait/'project.json')
   assert self.check['camera']==sha(original/'raster/motion.npz')
  assert self.check['optimizer']==sha(base/'mergeH.py')
  assert self.check['sha256']==sha(mesh/'motion.npz')
  self.m=m=dict(np.load(mesh/'motion.npz',allow_pickle=False))
  self.pts=m['points'].copy()
  self.uv=np.zeros_like(self.pts);self.heads=np.zeros(len(m['index']),np.int32)
  self.skins=np.zeros((17,1024,1024),np.uint8);self.refs={}
  for a,b,i,k in m['heads']:
   if not k:continue
   self.heads[np.where(m['index'][:,0]==a)[0][0]]=k
   self.uv[a:b]=m['uv'+str(i)]
   file=base/'skin'/str(k)/'face.png';self.refs[str(k)]=sha(file)
   self.skins[k]=cv2.resize(cv2.imread(str(file),0),(1024,1024),interpolation=cv2.INTER_CUBIC)
  col=np.maximum(m['palette'][:,:3],0.)**(1./2.2)
  self.pal=np.column_stack((col@np.array([.299,.587,.114],'f'),col[:,0]-col[:,2],m['palette'][:,3])).astype('f')
  self.paper=rag(self.w,self.h)
  self.style=1 if pl in ('inn','guo','home','last','bed','stop','deal')else(2 if pl in ('grove','shut','snow','pine','journey','turn')else(3 if pl in ('raid','road','shed')else 0))
  # World bounds for conservative, whole-object camera culling. Leave facial and cloth deformations to per-triangle checks.
  count=len(m['index']);self.lohi=np.zeros((count,6),'f')
  shapable=set(int(x[0])for x in m['heads'])
  for u,(v,n,tc,actor) in enumerate(m['index']):
   if int(v)in shapable:continue
   verts=m['points'][v:v+n]
   lower=verts.min(axis=0);upper=verts.max(axis=0)
   self.lohi[u,:3]=(lower+upper)*.5;self.lohi[u,3:]=(upper-lower)*.5+.00017
  self.cd=np.array([-.51,.65,.56],'f')
  self.haze=(.039,.024,.046,.037)[self.style]
 def frame(self,f):
  m=self.m
  for a,b,i,k in m['heads']:
   self.pts[a:b]=m['points'][a:b]+(m['head'+str(i)]*m['weights'][f,i,:len(m['head'+str(i)]),None,None]).sum(0)
  surfaces=area(self.pts,m['normals'],self.uv,m['index'],self.pal,m['triangles'],self.heads,m['matrices'][f],m['view'][f],m['lens'][f,0],self.skins,self.w,self.h,self.cd,self.lohi)
  shade=sinking(surfaces[0],self.w,m['lens'][f,0])
  shade=cv2.resize(cv2.GaussianBlur(shade,(7,7),1.51),(self.w,self.h))
  out=wash(*surfaces,shade,self.paper,self.haze,self.style,self.w/1920.)
  if self.ds!=1:out=cv2.resize(out,(self.width,self.height),interpolation=cv2.INTER_AREA)
  # Depth sampled from the projected scene. Slight pooling of pigment outside the focal plane.
  focus=m['lens'][f,1];fl=m['lens'][f,0]
  dof=np.clip((np.abs(cv2.resize(surfaces[0],(self.width,self.height))-1/max(.24,focus))-.092)*fl*1.82,.0,.86)
  small=cv2.resize(out,(self.width//2,self.height//2),interpolation=cv2.INTER_AREA)
  soft=cv2.resize(cv2.GaussianBlur(small,(7,7),1.84),(self.width,self.height),interpolation=cv2.INTER_LINEAR)
  # Thin helical fibres in the hair alternate rapidly when they fall below a pixel. 
  # Stabilise only isolated single-pixel specks after sampling, preserving intentional long ink lines.
  if self.width>=1600:
   smooth=cv2.medianBlur(out,3)
   mix=cv2.addWeighted(out,.46,smooth,.54,0.)
   out=mix
  return cv2.blendLinear(out,soft,1.-dof,dof)
 def loop(self,prova=False):
  folder=self.root/os.environ.get('TARGET','sample' if prova else 'impressions')
  folder.mkdir(exist_ok=True)
  active=set(os.environ.get('SID','').split())
  stamp=folder/'batch.json'
  bind={'geometry':self.check['sha256'],'model':self.check['parent'],'performances':self.check['model'],'sequence':self.meta['sequence'],'faces':self.refs,'renderer':sha(Path(__file__)),'resolution':[self.width,self.height],'ss':self.ds,'frames':self.check['frames']}
  if not prova and stamp.exists():assert read(stamp)==bind
  stamp.write_text(json.dumps(bind,indent=1),'utf8')
  todo=[(q['n'],(q['start']+q['end'])//2-1)for q in self.meta['cuts']if not active or q['sid']in active]if prova else [(f+1,f)for f in range(self.check['frames'])]
  if active and not prova:active=set(i for q in self.meta['cuts']if q['sid'] in active for i in range(q['start'],q['end']+1))
  start=time.perf_counter();ct=0
  for number,f in todo:
   target=folder/(('%03d' if prova else '%04d')%number+'.jpg')
   if not prova and active and number not in active:continue
   if not prova and target.exists()and target.stat().st_size>20000:continue
   pic=self.frame(f)
   if pic[::16,::16].std()<3.:raise ValueError((self.pl,number,f,'no contrast'))
   temp=target.with_suffix('.part.jpg')
   assert cv2.imwrite(str(temp),pic,[cv2.IMWRITE_JPEG_QUALITY,95]);temp.replace(target)
   ct+=1
   if ct==1 or ct%50==0 or prova:print('版画' ,self.pl,number,round(time.perf_counter()-start,2),'s',flush=True)
  print('DONE',self.pl,ct,round(time.perf_counter()-start,2),'s',flush=True)
if __name__=='__main__':
 for pl in sys.argv[2:]:
  Set(pl,int(os.environ.get('PX','1920')),float(os.environ.get('SS','1'))).loop(sys.argv[1]=='test')

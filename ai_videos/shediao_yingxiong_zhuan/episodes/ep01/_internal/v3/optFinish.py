"""第一集 · 动画摄影收尾。用原相机、实际纵深和帧间速度出连续曝光，不作光流补帧。"""
from opticsO import *
from functools import lru_cache
import hashlib
import json,sys,os,time
import numpy as np,math,cv2
from numba import njit
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)
master=V/'photography'
mount=set(get(V/'tailor.json'))
tag='camera2'
def gbase(pl):return V/('glassO' if pl in mount else 'glass')/pl
@lru_cache(21)
def setting(pl):
 root=alternate(pl)/'cinema'
 source=get(root/'raster/source.json');b=get(root/'scene_binding.json')
 binding=get(gbase(pl)/'binding.json')
 assert binding['w']==640 and binding['h']==360
 assert binding['program']==sha(V/('opticsO.py' if pl in mount else 'optics.py'))
 assert binding['master']==source['model']==b['digest']and binding['motion']==source['sha256']
 with np.load(root/'raster/motion.npz') as m:
  view=m['view'];lens=m['lens']
 assert len(lens)==len(view)==source['frames']
 return root,binding,np.array(view[:,:3],dtype='f'),lens
@lru_cache(226)
def shot(sid):
 q=next(q for q in tl if q['sid']==sid)
 cp=next(q1 for q1 in scene(q['place'],True)['cuts']if q1['sid']==sid)
 return q,cp
def decode(p):
 b=streamcheck(p)
 pix=cv2.imdecode(np.frombuffer(b,np.uint8),1)
 assert pix.shape==(1080,1920,3)
 return pix,hashlib.sha256(b).hexdigest()
@njit(cache=True,fastmath=True)
def shutter(img,data,open_angle):
 # Integrate in an approximation to linear light. Disallow far/near cross-talk.
 # World motion samples on initial and last frames are one-sided at each edit.
 h,w=img.shape[:2];out=np.empty_like(img);angle=open_angle/360.
 for y in range(h):
  t=y//3
  for x in range(w):
   i=x//3;dv=data[t,i]
   vx=(int(dv[1])-32768.)*(angle/128.);vy=(int(dv[2])-32768.)*(angle/128.)
   length=vx*vx+vy*vy
   if length<1.94:
    out[y,x,0]=img[y,x,0];out[y,x,1]=img[y,x,1];out[y,x,2]=img[y,x,2]
    continue
   length=math.sqrt(length)
   if length>18.6:vx*=18.6/length;vy*=18.6/length;length=18.6
   b=float(img[y,x,0]);g=float(img[y,x,1]);r=float(img[y,x,2])
   b*=b;g*=g;r*=r
   z=int(dv[0]);p=int(dv[3])
   tol=36.+.066*z;num=min(7.,math.ceil(length*.431))
   ui=int(num);weight=1.
   for j in range(-ui,ui+1):
    if j==0:continue
    f=j/(2.*num+1.);sx=x+vx*f;sy=y+vy*f
    if sx<.0 or sy<.0 or sx>=w-1 or sy>=h-1:continue
    u=int(sx);v=int(sy)
    q=data[v//3,u//3];delta=float(q[0])-z
    if delta< -tol and int(q[3])!=p:continue
    wt=1.-1.55*f*f
    if delta>tol or -delta>tol*2:wt*=.463 if q[3]==p else .192
    dx=sx-u;dy=sy-v
    for c in range(3):
     u0=img[v,u,c]*(1.-dx)+img[v,u+1,c]*dx
     u1=img[v+1,u,c]*(1.-dx)+img[v+1,u+1,c]*dx
     vv=u0*(1.-dy)+u1*dy
     if c==0:b+=wt*vv*vv
     elif c==1:g+=wt*vv*vv
     else:r+=wt*vv*vv
    weight+=wt
   out[y,x,0]=int(math.sqrt(b/weight)+.5);out[y,x,1]=int(math.sqrt(g/weight)+.5);out[y,x,2]=int(math.sqrt(r/weight)+.5)
 return out
def palette(q):
 # RGB accents and exposure are fixed to sequences. Never meter frame by frame.
 k=q['place'];sid=q['sid']
 if k=='yard' and sid=='a41':k='grove'
 if k=='bed' and sid not in ('e23','e24'):k='room'
 # haze reference, attenuation / metre, fog max, negative exposure on the background,
 # key gain, saturation, lift shadows towards cyan, blue minus amber, knee diffusion
 presets={
 'inn': ((141,132,115),.014,.212,.245,.986,.827,.864,-.138,.854),
 'yard':((175,144,111),.02,.362,.154,1.011,.861,.82,-.52,.86),
 'bank':((183,154,133),.018,.365,.136,1.005,.877,.684,-.338,1.09),
 'grove':((43,62,77),.029,.592,.112,1.245,.773,1.07,.59,.62),
 'shut':((147,167,177),.027,.591,.154,1.045,.763,.96,.52,.96),
 'home':((116,107,93),.008,.107,.178,1.012,.779,.94,-.126,.995),
 'guo': ((116,101,85),.009,.139,.148,1.041,.822,.858,-.195,.901),
 'snow':((81,113,144),.028,.429,.107,1.014,.801,.871,.325,.936),
 'pine':((76,93,111),.033,.427,.203,.91,.878,.918,.733,1.051),
 'shed':((103,96,82),.012,.141,.128,1.066,.81,1.,.031,1.012),
 'deal':((106,83,63),.009,.173,.173,1.078,.807,.971,-.38,1.03),
 'raid':((103,69,53),.028,.235,.122,1.06,.811,.91,-.019,1.26),
 'turn':((87,116,141),.022,.438,.129,1.013,.784,.914,.169,.948),
 'road':((69,95,114),.024,.421,.121,1.027,.802,.863,.248,1.003),
 'bed': ((114,93,84),.01,.137,.165,1.031,.79,.928,.08,.925),
 'room':((127,119,102),.013,.221,.116,1.062,.811,.839,-.164,.893),
 'stop':((118,112,93),.012,.214,.143,1.062,.811,.974,.134,.891),
 'journey':((186,164,128),.024,.515,.141,1.022,.862,.87,-.27,1.01),
 'market':((201,177,141),.019,.479,.168,1.034,.864,.807,-.395,.962),
 'last':((118,96,82),.011,.172,.166,1.044,.836,.831,-.324,.936)}
 h,t,maxfog,dark,gain,sat,teal,cold,bloom=presets[k]
 # Lower the courtyard winter exteriors after dusk. Preserve the reflected sky on a dark roof.
 if k=='snow'and sid.startswith('c'):
  h=(79,98,111);gain*=1.024;teal*=1.06
 if k=='raid'and sid in ('d11','d13','d14','d15'):h=(47,61,79);maxfog=.322
 if k=='raid'and sid in ('d30','d31','d32','d33','d34','d35','d36','d37','d38'):t=.047;maxfog=.337
 if k=='inn'and sid in ('a17','a20'):gain*=1.131;dark*=.82
 if k=='grove' and sid=='a31':gain*=1.04
 return np.array((*h,t,maxfog,dark,gain,sat,teal,cold,bloom),np.float32)
def optical_maps(data,img,lens,fog):
 # Smooth only the finishing mattes. Lens defocus and its focus pulls have already
 # been rendered through the physical nine-blade aperture in the colour master.
 z=data[:,:,0].astype(np.float32)*(1./512.)
 idf=data[:,:,3];actors=((idf>0)&(idf<=24)).astype(np.float32)
 front=cv2.GaussianBlur(actors,(13,13),2.2)
 t,foc=lens
 zfar=np.minimum(fog[4],1.-np.exp(-fog[3]*np.maximum(.0,z-.47)))
 # Defocused trees and windows carry backlight; do not outline the foreground.
 haze=cv2.GaussianBlur(zfar,(11,11),1.89)
 back=np.clip((z-1.07*foc)*(.673/max(.27,foc)),0,1)
 separation=cv2.GaussianBlur(back*(1.-actors),(25,25),5.)
 mids=cv2.resize(img,(640,360),interpolation=cv2.INTER_AREA)
 y=cv2.cvtColor(mids,cv2.COLOR_BGR2GRAY).astype(np.float32)
 glow=np.clip((y-111.)/144.,0,1)
 # Wide, low amplitude diffusion lobe and a fine edge bloom.
 g1=cv2.GaussianBlur(glow*glow,(17,17),3.18)
 g2=cv2.GaussianBlur(cv2.resize(glow*glow,(213,120),interpolation=cv2.INTER_AREA),(25,25),5.36)
 b=g1*.39+cv2.resize(g2,(640,360),interpolation=cv2.INTER_LINEAR)*.61
 return cv2.resize(cv2.merge([front,separation,haze,b]),(1920,1080),interpolation=cv2.INTER_LINEAR)

def kneepoints():
 # Subtle toe. Fixed scene exposure keeps fire pulses and night silhouettes legible.
 xs=[0,4,10,22,39,56,88,123,160,196,220,240,267,310,351,420,530]
 ys=[1.93,4.55,8.91,18.87,35.77,55.17,93.41,134.8,174.88,206.38,222.29,232.87,241.45,248.9,251.11,253.13,254.78]
 def deriv(i):
  if i==0 or i==len(xs)-1:return 0.47 if i==0 else .004
  a=(ys[i]-ys[i-1])/(xs[i]-xs[i-1]);b=(ys[i+1]-ys[i])/(xs[i+1]-xs[i]);return 2*a*b/(a+b)
 vals=[]
 for i in range(len(xs)-1):
  n=xs[i+1]-xs[i]
  t=np.arange(n*4,dtype='f')/(4*n)
  vals.append((1-3*t*t+2*t*t*t)*ys[i]+(3*t*t-2*t*t*t)*ys[i+1]+n*(t*(1-t)*(1-t)*deriv(i)+(t-1)*t*t*deriv(i+1)))
 return np.concatenate(vals)
curve=kneepoints()
noise=np.random.default_rng(72610).normal(0,1.,size=(853,1571)).astype('f')
noise+=cv2.GaussianBlur(noise,(5,5),.911)*.89
@njit(cache=True,fastmath=True)
def dye(base,mask,g,curve,grain,idx,scale_grain,optical):
 h,w=base.shape[:2]
 dye=np.empty_like(base)
 # Falloff respects the entire 16:9 image.
 for yy in range(h):
  py=(yy+.5)*2./h-1.;oy=py*py
  yy1=(yy+197*idx)%grain.shape[0]
  for xx in range(w):
   u=(xx+.5)*2./w-1.
   d2=(u*u*.841+oy*.634)
   vign=1.-(.065+.043*d2)*d2
   m=mask[yy,xx]
   act=float(m[0]);bg=float(m[1]);fog=float(m[2]);fog=min(.7,fog)
   fog*=1.-.47*act
   bloom=float(m[3])*g[10]
   b=float(base[yy,xx,0]);y=float(base[yy,xx,1]);r=float(base[yy,xx,2])
   sy=.222*r+.69*y+.088*b
   high=min(1.,max(0.,(sy-84.)/121.));sl=1.-high
   lows=max(.0,1.-sy/87.)
   # A very small warm diffuse reflection is already present in the CPU glow.
   light=bloom*27.62
   accent=1.-min(1.,max(.0,(sy-154.)/101.))
   ambient=1.-act
   exposure=vign*g[6]*(1.-g[5]*(.33*ambient+.67*bg)+.039*act)
   expfactor=exposure*(1.-fog)
   # The skin key is allowed some local colour. The graded blacks carry a small blue/cyan bias.
   # Avoid an orange edge on casts lit both by oil lamps and the window fill.
   complexion=act*min(1.,max(0.,(r-b-9.)/31.))*min(1.,max(.0,(r-y-6.)/15.))*min(1.,max(.0,(y-b+1.)/14.))
   sat=(g[7]+.078*act-.077*high-.128*complexion)*(.812+.188*min(1.,sy/65.))
   teal=g[8]*lows;cool=g[9]*(.136+.864*sl)
   tone=sy*(1.-sat)
   r1=((r*sat+tone)*(1.-.072*cool)+light*(1.679-.569*high))*expfactor+fog*g[0]
   y1=((y*sat+tone)*(1.+.019*cool)+light*(.959-.21*high))*expfactor+fog*g[1]
   b1=((b*sat+tone)*(1.+.123*cool)+light*(.738-.18*high))*expfactor+fog*g[2]
   # Avoid amplifying optical bloom in the near black areas of an already dark negative.
   glow=teal*(.26+.74*min(1.,sy/13.))
   r1=r1*.997-2.324*glow+1.325*high+1.18*complexion
   y1=y1*1.007+1.58*glow
   b1=b1*.994+4.875*glow-1.21*high-.88*complexion
   if optical:
    # A little veiling glare is enough. Keep the detail painted onto the faces.
    local=1.-.033*bg
    r1=r1*local+3.34*bg
    y1=y1*local+3.78*bg
    b1=b1*local+4.18*bg
   dk=min(1.,sy/57.)
   jiggle=(.392+dk*.606)*scale_grain*(1.-.196*high)
   ran=jiggle*grain[yy1,(xx+347*idx)%grain.shape[1]]
   for c in range(3):
    z=(b1 if c==0 else y1 if c==1 else r1)
    z=curve[min(len(curve)-1,max(0,int(z*4.+.5)))]+ran
    dye[yy,xx,c]=int(min(255.,max(.0,z+.5)))
 return dye
# Atmospherics evaluated with the shot's real focal length and world-to-camera matrices.
# This layer is reprojected for both ends of a video frame. The first and last frame
# of each cut never look through the adjoining camera.
@lru_cache(128)
def air(pl,sid):
 q,cut=shot(sid)
 root,_,cams,lenses=setting(pl)
 snow=pl in ('shut','pine','snow')
 if pl=='road' and sid<'e12':snow=True
 blaze=pl=='raid'and sid>'d13'
 pollen=pl in ('inn','shed','home','yard','grove','deal','bed','guo','stop','last')
 if pl=='yard'and sid=='a41':pollen=False
 if not (snow or blaze or pollen):return None
 seed=20261228+q['n']*1571
 random=np.random.default_rng(seed)
 mid=(cut['start']+cut['end'])//2-1;cm=cams[mid]
 eye=-cm[:,:3].T@cm[:,3];l,f=lenses[mid]
 n=1154 if snow else 523 if blaze else 356
 if pollen and f<1.9:n=124
 p=random.uniform(-1.,1.,size=(n,3));maxd=min(15.8,max(4.,f*1.56))
 depth=random.uniform(.56,maxd,size=n)
 p[:,0]*=depth*1.16/l;p[:,1]*=depth*.879/l;p[:,2]=-depth
 p=p@cm[:,:3]+eye
 d=random.uniform(.0,math.tau,size=n)
 kind=1 if snow else 2 if blaze else 3
 # Diameter in m, velocity in m/s, intensity in exposed sRGB.
 if snow:
  rad=random.uniform(.00092,.0048,size=n);alpha=random.uniform(.14,.67,size=n)
  vel=random.uniform((.174,-.19,-1.07),(.51,.101,-.413),size=(n,3))
 elif blaze:
  rad=random.uniform(.0012,.0043,size=n);alpha=random.uniform(.44,.99,size=n)
  vel=random.uniform((-.087,-.16,.417),(.226,.18,1.456),size=(n,3))
 else:
  rad=random.uniform(.00019,.00123,size=n);alpha=random.uniform(.047,.149,size=n)
  vel=random.uniform((-.034,-.023,-.043),(.032,.022,-.006),size=(n,3))
 return (kind,p,d,vel,rad,alpha,mid)
@njit(cache=True,fastmath=True)
def scatter(out,z,visible,rad,kind,alpha,clr):
 # Occlude individual pieces behind hands, weapons and connected architecture.
 for j in range(len(visible)):
  cx,cy,cz=visible[j,0:3];vx,vy=visible[j,3:5]
  r=rad[j];stretch=math.sqrt(vx*vx+vy*vy)
  scale=min(1.,16./max(.01,stretch));vx*=scale;vy*=scale
  if r<.2:continue
  extra=min(16.,r*2.16+min(10.,.5*stretch))
  if cx+extra<0 or cy+extra<0 or cx-extra>=1920 or cy-extra>=1080:continue
  r2=max(.29,r*r)
  inv=1./max(.0001,vx*vx+vy*vy)
  for y in range(max(0,int(cy-extra)),min(1080,int(cy+extra+1))):
   for x in range(max(0,int(cx-extra)),min(1920,int(cx+extra+1))):
    if z[y//3,x//3]<cz*512.-.35:continue
    ax=x-cx;ay=y-cy
    u=min(.5,max(-.5,(ax*vx+ay*vy)*inv))
    ax-=u*vx;ay-=u*vy
    s=(ax*ax+ay*ay)/r2
    if s>4.:continue
    a=min(.872,alpha[j]*math.exp(-s*1.579))
    for k in range(3):
     c=clr[k]
     if kind==2:c=min(255.,c*(1.22-.326*s))
     orig=out[y,x,k]
     out[y,x,k]=min(255,max(0,int(orig+max(0.,c-orig)*a+.5)))
def particles(out,q,f,z,cams,lenses):
 values=air(q['place'],q['sid'])
 if values is None:return
 kind,xyz,phase,v,rad,alpha,mid=values
 _,cp=shot(q['sid'])
 i=f-1;a=max(cp['start']-1,i-1);b=min(cp['end']-1,i+1)
 def pos(n):
  t=float(n-mid)/24.
  x=xyz+v*t
  wind=np.sin(phase+1.72*t)
  x[:,0]+=(.115 if kind!=3 else .015)*wind
  x[:,1]+=(.036 if kind!=3 else .006)*np.cos(phase*2+t*.89)
  mo=cams[n];l=lenses[n,0]
  co=x@mo[:,:3].T+mo[:,3]
  depth=np.maximum(.13,-co[:,2]);u=1920.*l/depth
  return np.column_stack((960.+u*co[:,0],540.-u*co[:,1],depth))
 x=pos(i)
 good=(x[:,0]>-16.)&(x[:,1]>-16.)&(x[:,0]<1936.)&(x[:,1]<1096.)&(x[:,2]>.27)
 if not np.any(good):return
 vel=(pos(b)-pos(a))[good,:2]*.372/(b-a)
 p=x[good]
 visible=np.column_stack((p,vel)).astype('f')
 l,focus=lenses[i];depth=p[:,2]
 # Increase circle of confusion with dioptric error, taper the distractingly close particles.
 r0=rad[good]*1920.*l/depth
 coc=np.minimum(8.,9.217*l*l*np.abs(1./depth-1./max(.24,focus)))
 blur=np.minimum(11.,np.sqrt(.19+coc*coc+r0*r0))
 gain=np.minimum(1.,(.23+r0)/(blur+.13))**1.57
 gain*=np.clip(.735+np.sin(phase[good]*2.47+(i-mid)*.12)*.22,.4,1.)
 gain/=np.sqrt(1.+.33*np.minimum(19.,np.linalg.norm(vel,axis=1))/np.maximum(.5,blur))
 clr=[212,179,163]if kind==1 else [42,138,255]if kind==2 else [172,207,231]
 scatter(out,z,visible,blur.astype('f'),kind,(gain*alpha[good]).astype('f'),np.array(clr,'f'))

def finish(pic,data,pl,f,sid,shutter_angle=149.,grain=1.147):
 q,cp=shot(sid);assert q['place']==pl and cp['start']<=f<=cp['end']
 idx=q['frame']+f-cp['start']
 root,signature,cams,lens=setting(pl)
 settings=palette(q)
 raw=shutter(pic,data,shutter_angle)
 maps=optical_maps(data,raw,lens[f-1],settings)
 out=dye(raw,maps,settings,curve,noise,idx,grain,True)
 particles(out,q,f,data[:,:,0],cams,lens)
 return out
def shotimage(sid,f=-1,test='',full=False):
 q,c=shot(sid);pl=q['place']
 path,bnd,cams,lens=setting(pl)
 if f<0:f=(c['start']+c['end'])//2
 assert c['start']<=f<=c['end']
 p=path/f'{f:04d}.jpg'
 if test:p=alternate(pl)/test/f'{f:04d}.jpg'
 if test and not p.is_file():p=alternate(pl)/test/f'{f:04d}.png'
 image=cv2.imdecode(np.frombuffer(p.read_bytes(),np.uint8),1)
 data=pixels(gbase(pl)/f'{f:04d}.png')
 if test:image=cv2.resize(image,(1920,1080),interpolation=cv2.INTER_CUBIC)
 assert image.shape==(1080,1920,3)
 m=time.perf_counter()
 out=finish(image,data,pl,f,sid)
 t=time.perf_counter()-m
 directory=master/'tests'/tag
 directory.mkdir(parents=True,exist_ok=True)
 def save(stem,arr):cv2.imencode('.jpg',arr,[cv2.IMWRITE_JPEG_QUALITY,97])[1].tofile(directory/(stem+'.jpg'))
 save(sid+(f'_{f}'if full else ''),out)
 # A and B are the same instant. This is a comparison sheet, never input to the film.
 save(sid+'_ab',cv2.resize(np.hstack((image,out)),(1536,432),interpolation=cv2.INTER_AREA))
 print(sid,pl,f,'avg',round(image.mean(),2),round(out.mean(),2),'sec',round(t,3),flush=True)
if __name__=='__main__':
 for what in sys.argv[1:]:
  parts=what.split(':')
  shotimage(parts[0],int(parts[1])if len(parts)>1 else -1,parts[2]if len(parts)>2 else '',len(parts)>1)

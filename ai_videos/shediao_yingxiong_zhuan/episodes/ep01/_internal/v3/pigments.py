"""第一集水墨试映 · 从 Python 光栅图和原始几何的距离层印制。
不读取彩色 Cycles 图片。保持相机和骨骼运动、24 帧节奏和全部对白字幕。
"""
from optFinish import *
active_test='ink2'
# Paper fibres used in the contact shadow calculation only. Keep roughness within one tone stop.
rng=np.random.default_rng(861271)
paper2=cv2.GaussianBlur(rng.normal(0.,1.,(1080,1920)).astype('f'),(11,3),1.771,sigmaY=.674)*3.16
wet=cv2.resize(rng.normal(0.,1.,(124,227)).astype('f'),(1920,1080),interpolation=cv2.INTER_CUBIC)
@njit(fastmath=True,cache=True)
def printdye(src,edges,b,g2,paper,wet,weights,ink):
 nocturne,fire,interior,day,warm=weights
 h,w=src.shape[:2]
 result=np.empty_like(src)
 for y in range(h):
  py=y/h
  for x in range(w):
   px=x/w
   f=b[y,x,0]
   far=b[y,x,1]
   distance=b[y,x,2]
   sky=b[y,x,3]
   edge=float(edges[y,x]);glow=g2[y,x]
   depth=max(.0,min(1.,(distance-.2)*1.042))
   # Preserve local texture and the original engraved edge; use a warmer paper white for skin.
   blue=src[y,x,0]*1.;green=src[y,x,1]*1.;red=src[y,x,2]*1.
   luma=blue*.102+green*.669+red*.229
   g=max(.0,min(1.,(luma-119.)/90.))
   cast=f*min(1.,max(0.,(red-blue+.8)*.083))*min(1.,max(0.,(luma-114.)/68.))
   strength=1.-.36*far
   tex=paper[y,x];water=wet[y,x]
   # Dry border stroke follows the edge of each object, including lids and clothing folds.
   line=min(32.,edge*(.69+.159*water+.183*tex))*ink*strength
   val=1.-luma/255.
   shadow=max(.0,min(1.,val*1.643))
   deep=min(1.,max(0.,(124.-luma)/83.))
   contrast=1.071+.052*f+.019*day
   low=117.-contrast*117.
   tone=low+contrast*luma
   tone-=line+min(21.,max(0.,(tone-187.)*.372))*g+10.884*cast
   tone+=1.12*tex*strength+.867*water+.075*line*tex
   v=1.-.196*(1.19*(px-.5)**2+.849*(py-.5)**2)**1.62
   tonemap=tone*(v*(1.-.138*interior*(1.-f)-.116*nocturne*(1.-.52*f)))
   tonemap+=3.141*deep+glow*13.
   s=1.081-.024*f-.192*depth+.114*warm
   # Amber unbleached paper indoors, pale blue-green mineral wash on snow.
   r=tonemap+s*(red-luma)+cast*9.18-deep*3.6+warm*2.36-6.127*nocturne
   g0=tonemap+s*(green-luma)-cast*1.8+warm*.833+1.439*deep
   b0=tonemap+s*(blue-luma)-cast*13.956+deep*5.11+9.831*nocturne-warm*1.577
   # A faint silver frame where the coldest sky meets the road, smoke only in firelight.
   atm=depth*(1.-f)
   if nocturne:
    a=atm*.108*nocturne
    r=r*(1-a)+a*95
    g0=g0*(1-a)+a*142
    b0=b0*(1-a)+a*174
   if fire:
    a=(1.-f)*max(.05,shadow)*fire*.234
    side=1.-abs(px-.377)*.73
    r+=a*63.*side+glow*8.
    b0-=a*30.*side
    g0+=a*2.
   for n in range(3):
    v0=b0 if n==0 else g0 if n==1 else r
    if v0<17.:v0=4.2+(v0-2.)*.641
    if v0>237.:v0=237.+(v0-237.)*.406
    result[y,x,n]=int(min(255.,max(0.,v0+.5)))
 return result
def ink_finish(src,depth,pl,f,sid,amount=1.):
 q,c=shot(sid)
 _,s,cams,fl=setting(pl)
 raw=shutter(src,depth,94.)
 luma=cv2.cvtColor(raw,cv2.COLOR_BGR2GRAY)
 # Pool dark pigments at the outline. A DoG band and a smaller local edge constrain paper grain.
 lo=cv2.GaussianBlur(luma,(5,5),.912)
 upper=cv2.GaussianBlur(lo,(13,13),2.118)
 f0=cv2.subtract(upper,lo)
 weight=cv2.subtract(cv2.dilate(lo,np.ones((3,3),np.uint8)),lo)
 edge=cv2.addWeighted(f0,1.346,weight,.719,0.)
 cloud=cv2.resize(luma,(480,270),interpolation=cv2.INTER_AREA).astype('f')
 glow=cv2.resize(cv2.GaussianBlur(np.clip((cloud-136.)/118.,0,1)**2,(19,19),4.116),(1920,1080))
 d=depth[:,:,0].astype('f')/512.;actor=depth[:,:,3];actors=((actor>0)&(actor<=24)).astype('f')
 dof=np.clip(np.abs(1./np.maximum(.037,d)-1./max(.19,fl[f-1,1]))*fl[f-1,0]*1.3-.117,.0,1.)
 g=cv2.merge([actors,dof,np.minimum(1.,d*.067),(d>39.).astype('f')])
 g=cv2.resize(cv2.GaussianBlur(g,(7,7),1.174),(1920,1080))
 n=0.;flame=0.;room=0.;day=0.;warm=0.
 if pl in ('snow','pine','shut','road','grove','turn'):n=.831
 if pl=='raid':flame=1.;n=.196
 if pl in ('inn','stop','shed','deal','bed','home','guo','last'):room=1.;warm=.447
 if pl in ('bank','journey','yard','market'):day=1.;warm=.848
 if pl=='yard'and sid=='a41':n=.824;day=0.;warm=.227
 if pl=='bed'and sid not in ('e23','e24'):day=.16;room=.45
 out=printdye(raw,edge,g,glow,paper2,wet,np.array([n,flame,room,day,warm],'f'),amount)
 particles(out,q,f,depth[:,:,0],cams,fl)
 return out
def checkpaint(sid):
 q,cp=shot(sid);pl=q['place'];f=(cp['start']+cp['end'])//2
 p=alternate(pl)/'cinema/ink'/f'{f:04d}.jpg'
 a,_=decode(p)
 data=pixels(gbase(pl)/f'{f:04}.png')
 start=time.perf_counter()
 b=ink_finish(a,data,pl,f,sid)
 print(sid,f,round(a.mean(),2),round(b.mean(),2),round(time.perf_counter()-start,3),flush=True)
 dest=master/'tests'/active_test;dest.mkdir(parents=True,exist_ok=True)
 for suffix,c in [('_ab',cv2.resize(np.hstack((a,b)),(1536,432),interpolation=cv2.INTER_AREA)),('',b)]:
  cv2.imencode('.jpg',c,[cv2.IMWRITE_JPEG_QUALITY,97])[1].tofile(dest/(sid+suffix+'.jpg'))
if __name__=='__main__':
 for sid in sys.argv[1:]:checkpaint(sid)

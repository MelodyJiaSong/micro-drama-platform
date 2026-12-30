# -*- coding:utf-8 -*-
# Motion study 01. All lengths in metres, Z up. Camera and solid geometry are shared by the blend and the playblast.
import bpy, math, random, json, sys, os
from pathlib import Path
from mathutils import Vector as V, Matrix as M, Quaternion as Q
from math import sin,cos,sqrt,pi,atan2,exp
import numpy as np
here=Path(__file__).parent;os.chdir(here)
fps=24; end=384
def xyz(a=0,b=0,c=0):return V((a,b,c))
X=xyz(1);Y=xyz(0,1);Z=xyz(0,0,1);O=xyz()
def clamp(x,a=0.,b=1.):return max(a,min(x,b))
def smooth(a,b,x):
 t=clamp((x-a)/(b-a));return t*t*(3-2*t)
def pulse(t,a,b,c,d):return smooth(a,b,t)*(1-smooth(c,d,t))
def lerp(a,b,w):return a+(b-a)*w
def move(t,arr):
 if t<=arr[0][0]:return arr[0][1]
 for i in range(1,len(arr)):
  b,q=arr[i];a,p=arr[i-1]
  if t<=b:
   z=(t-a)/(b-a)
   c,r=arr[max(0,i-2)];d,s=arr[min(i+1,len(arr)-1)]
   m=(q-r)*(b-a)/(b-c) if i>1 else (p-p)
   n=(s-p)*(b-a)/(d-a) if i+1<len(arr) else (q-q)
   return lerp(p,q,z*z*(3-2*z))+z*(1-z)*((1-z)*m-z*n)
 return arr[-1][1]
def rx(x):return M.Rotation(x,3,'X')
def ry(x):return M.Rotation(x,3,'Y')
def rz(x):return M.Rotation(x,3,'Z')
I=M.Identity(3)
def tf(p=O,r=I):return M.Translation(p)@r.to_4x4()
def orient(z,x=X):
 z=z.normalized()
 if abs(z.dot(x.normalized()))>.985:x=Y if abs(z.y)<.96 else Z
 y=z.cross(x).normalized()
 return M((y.cross(z),y,z)).transposed()
def axis(a,x=X):
 v=a.normalized()
 if v.length<.99:return I
 return orient(v,x)
def norm(a):return a.normalized()
def compose(p,r=I,scale=(1,1,1)):
 return M.LocRotScale(p,r,V(scale))
def spin(k):return pi*2*k
# palette: neutral clay, pooled shadow, two restrained motion accents
clay=(.875,.91,.915);face=(.99,.952,.85);trim=(.49,.64,.675);hem=(.76,.813,.81);ink=(.14,.20,.245);jade=(.052,.356,.326);hair=(.13,.185,.228);sole=(.17,.237,.27)
silver=(.76,.82,.79);ghost=(.077,.243,.207);robe=(.058,.145,.139);horn=(.065,.105,.136);violet=(.50,.341,.685,.71);spell=(.768,.695,.93,1.12);fu=(.528,.764,.869,.247);gold=(1.,.79,.32,1.9);fog=(.666,.79,.84)
# local mesh forms: closed lathed shapes. flat normals on rocks, soft normals on cloth
shapes={};objects={};tape={};static=[];refmap={}
def addmesh(name,v,f,soft=False):
 shapes[name]=(v,f,soft)
def revolve(name,profiles,n=14,soft=True,offset=0):
 v=[];f=[]
 for ring in profiles:
  z,a,b,*zxy=ring;px,py=zxy if zxy else (0,0)
  v.extend([(px+a*cos(spin(i/n)+offset),py+b*sin(spin(i/n)+offset),z)for i in range(n)])
 for j in range(len(profiles)-1):
  for i in range(n):
   a=j*n+i;b=j*n+(i+1)%n;f.append((a,b,b+n,a+n))
 f.append(tuple(reversed(range(n))));f.append(tuple(range(len(v)-n,len(v))))
 addmesh(name,v,f,soft)
revolve('ovoid',[(sin(p),cos(p),cos(p)) for p in np.linspace(-1.559,1.559,10)],16)
revolve('rod',[(-.5,1,1),(.5,1,1)],10)
revolve('taper',[(-.5,.96,.96),(-.36,1.,1.),(.37,.76,.76),(.5,.61,.61)],12)
revolve('thorn',[(-.5,1.,1.),(-.31,.96,.96),(.5,.005,.005)],9)
revolve('box',[(-.5,.707107,.707107),(.5,.707107,.707107)],4,False,pi*.25)
revolve('skull',[(-.128,.035,.046,.04,0),(-.102,.071,.079,.025,0),(-.052,.098,.094,.013,0),(.008,.104,.103,.006,0),(.084,.095,.092,-.004,0),(.121,.061,.066,-.008,0),(.134,.023,.025,-.014,0)],20)
revolve('boots',[(-.001,.131,.055,.045,0),(.021,.15,.062,.057,0),(.05,.148,.065,.057,0),(.077,.125,.061,.039,0),(.103,.075,.052,.01,0),(.138,.06,.052,-.004,0)],16)
revolve('chest',[(-.055,.114,.148),(.115,.107,.143),(.241,.121,.164,.015,0),(.379,.127,.199,.014,0),(.466,.102,.207),(.505,.079,.14),(.53,.066,.082)],20)
revolve('pants',[(-.55,.077,.074),(-.38,.09,.082),(0,.085,.083),(.28,.067,.067),(.55,.068,.068)],14)
revolve('sleeve',[(-.56,.087,.086),(-.414,.097,.094),(.02,.088,.091),(.32,.08,.093),(.5,.099,.098),(.531,.091,.093)],14)

revolve('coat',[(-.29,.185,.229,-.06,0),(-.235,.167,.215,-.043,0),(-.03,.143,.19,-.012,0),(.086,.111,.152)],18)
revolve('wrap',[(-.07,.123,.166),(-.046,.13,.17),(.047,.122,.164),(.063,.113,.163)],18)
revolve('cuff',[(-.273,.087,.087),(-.247,.087,.087),(-.196,.08,.079),(.061,.071,.068),(.481,.056,.055),(.535,.049,.049)],20)

# A straight, two edged forged jian. Cross-section from edge to spine, tip, double shoulders and waisted handguard.
bladeStations=[(-1.07,.127,.030),(-.92,.127,.030),(-.82,.123,.029),(.55,.104,.026),(1.006,.088,.022),(1.308,.064,.017),(1.55,.0005,.001)]
def panel(key,pp):
 v=[];f=[]
 for j,(x,d,w) in enumerate(bladeStations):
  v.extend([(x,y*d,z*w) for y,z in pp])
  if j:
   a=j*2;f.append((a-2,a,a+1,a-1))
 addmesh(key,v,f)
for i,(a,b)in enumerate([((0,1),(.13,.79)),((.13,.79),(.78,.43)),((.78,.43),(1,0))]):
 for side in [-1,1]:
  for z in [-1,1]:
   panel('facet'+str((i,side,z)),[(side*y,z*k)for y,k in [a,b][::side*z]])
# Cloud scrolls and faceted quillons
def emboss(key,points,h):
 n=len(points);v=[];f=[]
 x=sum(a for a,b in points)/n;y=sum(b for a,b in points)/n
 for j,(a,b) in enumerate([(.76,-1),(1,-.45),(1,.45),(.76,1)]):
  v.extend([(x+(u-x)*a,y+(w-y)*a,b*h) for u,w in points])
  if j:
   for k in range(n):
    f.append(((j-1)*n+k,(j-1)*n+(k+1)%n,j*n+(k+1)%n,j*n+k))
 f.extend([tuple(reversed(range(n))),tuple(range(n*3,n*4))])
 addmesh(key,v,f)
emboss('guard',[(-1.154,0),(-1.114,-.133),(-1.019,-.222),(-.953,-.237),(-.88,-.215),(-.972,-.177),(-1.012,-.117),(-.988,-.073),(-.88,0),(-.988,.073),(-1.012,.117),(-.972,.177),(-.88,.215),(-.953,.237),(-1.019,.222),(-1.114,.133)],.061)
emboss('seal',[(-1.177,0),(-1.064,-.093),(-.866,0),(-1.064,.093)],.071)
emboss('eyelet',[(-1.125,0),(-1.064,-.058),(-.933,0),(-1.064,.058)],.079)
emboss('stone',[(-1.101,0),(-1.053,-.035),(-.981,0),(-1.053,.035)],.084)
emboss('pommel',[(-1.682,-.036),(-1.64,-.079),(-1.56,-.068),(-1.504,0),(-1.56,.068),(-1.64,.079),(-1.682,.036)],.044)
def mesh(n,geo,col,p,r=I,sc=(1,1,1),group='world'):
 # Exclude the same decoration layers as the second recorded pass.
 if str(n).startswith(('skirt','train','mane','ribbon','branch','mistPine','treeStem','crack','fracture')):return
 if str(n).startswith('start'):p=p-Z*6
 k=group+'/'+str(n)
 if k not in objects:objects[k]=(geo,col,group)
 m=compose(p,r,sc)
 if FRAME<0:static.append((k,m))
 else:tape[k]=m
def geom(g):
 def emit(n,kind,col,p,r=I,sc=(1,1,1)):mesh(n,kind,col,p,r,sc,g)
 return emit
def link(fn,n,a,b,rad,c,shape='rod',guide=X):
 d=b-a
 if d.length<.00005:return
 ra,rb=(rad,rad)if isinstance(rad,(float,int))else rad
 fn(n,shape,c,(a+b)/2,axis(d,guide),(ra,rb,d.length))
def ell(fn,n,p,sc,c,r=I):fn(n,'ovoid',c,p,r,sc)
def strip(fn,k,points,width,c,orientv=Y,thickness=.013):
 for i,(a,b)in enumerate(zip(points,points[1:])):
  w=width[i]if isinstance(width,list)else width
  link(fn,k+str(i),a,b,(w,thickness),c,'taper',orientv)
def two(a,b,L1,L2,dir):
 v=b-a;d=max(.00001,v.length);u=v/d
 n=norm(dir-u*dir.dot(u));h=clamp((d*d+L1*L1-L2*L2)/(2*d),-.97*L1,L1)
 return a+u*h+n*sqrt(max(0,L1*L1-h*h))

revolve('ball',[(sin(a),cos(a),cos(a)) for a in np.linspace(-pi/2+.0001,pi/2-.0001,33)],48)
revolve('limb',[(-.5,.99,.99),(-.45,1.,1.),(.46,1.,1.),(.5,.99,.99)],28)
prev_pole={}
def neutral(fn,side,a,target,pole,foe=False):
 # A fixed elbow-to-sphere span includes the distance from wrist to palm centre.
 L,H,arm_rad,r,colour=(.440,.414,.079,.105,(.196,.421,.344)) if foe else (.302,.333,.050,.069,clay)
 delta=target-a
 axis0=norm(delta)
 dist=clamp(delta.length,.163,L+H-.00065)
 point=a+axis0*dist
 # Transport the elbow plane and limit orientation flips at extension.
 def planar(vec):return vec-axis0*vec.dot(axis0)
 bend=norm(planar(pole))
 last=prev_pole.get((foe,side))
 if last is not None:
  old=norm(planar(last))
  if old.length>.9:
   theta=atan2(axis0.dot(old.cross(bend)),old.dot(bend))
   bend=Q(axis0,clamp(theta,-.50,.50))@old
 if bend.length<.9:bend=norm(planar(Y))
 prev_pole[foe,side]=bend
 along=(dist*dist+L*L-H*H)/(2*dist)
 e=a+axis0*along+bend*sqrt(max(0,L*L-along*along))
 tag=('dark' if foe else 'light')+str(side)
 upper=ghost if foe else clay
 up_r=.127 if foe else .076
 link(fn,'upper_'+tag,a,e,up_r,upper,'limb')
 fn('elbow_'+tag,'ball',upper,e,I,(up_r,)*3)
 link(fn,'span_'+tag,e,point,arm_rad,upper,'limb')
 fn('ball_'+tag,'ball',colour,point,I,(r,)*3)
 return point


end=384
# Coordinates in metres. A faceless stunt proxy and two botanical training targets.
FRAME=-1; states=[];cams=[];probe=[];over=[];T=1e6
rec=json.loads((here.parent/'plan.json').read_text('utf8'))[here.name]
land=geom('Ground');wood=geom('Grove');fig=geom('Stunt');tool=geom('Single blade');bud=geom('Leaf');linkage=geom('Tethers');stone=geom('Basin')
rad=pi/180
def flow(t,r):
 if t<=r[0][0]:return r[0][1:]
 for i,(a,*u) in enumerate(r[:-1]):
  b,*v=r[i+1]
  if t<=b:
   x=(t-a)/(b-a);l,*w=r[max(0,i-1)];h,*z=r[min(len(r)-1,i+2)]
   def slope(a,b):return 0. if a*b<=0 else 2*a*b/(a+b)
   result=[]
   for j,k in enumerate(v):
    d=(k-u[j])/(b-a)
    m=slope((u[j]-w[j])/max(.00001,a-l),d)if i else 0
    n=slope(d,(z[j]-k)/max(.00001,h-b)) if i<len(r)-2 else 0
    result.append(lerp(u[j],k,x*x*(3-2*x))+x*(1-x)*(b-a)*((1-x)*m-x*n))
   return result
 return r[-1][1:]
def Vt(t,keys):return V(flow(t,keys))
def arc(t,x,y,u,v):return lerp(x,y,smooth(u,v,t))
def frame(fn,key,p,s,c,r=I):fn(key,'box',c,p,r,s)
def tuft(name,fn,p,d,l,w,clr,up=Z):
 u=norm(d);side=norm(up.cross(d))
 if not side.length:side=Y
 r=M((u,side,u.cross(side))).transposed()
 fn(name,'sheet',clr,p,r,(l,w,w))
v=[];faces=[]
for i in range(8):
 f=i/7;w=.023+sin(pi*f)**.78
 for j in range(5):
  y=(j-2)/2
  v.append((f,y*w,.4*sin(pi*f)-.18*y*y*w-.22*f))
  if j and i:
   a=i*5+j;faces.append((a-6,a-1,a,a-5))
addmesh('sheet',v,faces,False)
revolve('leafBlock',[(-.53,.15,.11),(-.31,.86,.19),(.08,1,.29),(.36,.69,.226),(.55,.018,.015)],9)
revolve('knot',[(-.48,.57,.6),(-.23,.97,1),(.18,.94,.91),(.33,.72,.74),(.47,.46,.52)],10,False)
revolve('palm',[(-.5,.86,.89),(-.13,.82,.85),(.31,.78,.77),(.5,.59,.66)],10,False)
revolve('back',[(-.195,.03,.07),(-.148,.084,.144),(-.032,.097,.155),(.098,.080,.123),(.156,.045,.069)],14)
revolve('steel',[(.072,.031,.014),(.157,.034,.015),(.60,.033,.012),(.81,.028,.011),(.912,.0001,.0001)],6,False)
teal=(.039,.235,.264);clay=(.955,.971,.99);linen=(.78,.844,.876);shade=(.193,.299,.361)
gold=(.91,.55,.167);brass=(.51,.29,.15);bronze=(.29,.275,.174);bark=(.255,.329,.336);soil=(.47,.527,.530);dark=(.11,.185,.197)
bowl=(.215,.525,.53);rush=(.149,.412,.366);moss=(.28,.447,.389);wool=(.64,.717,.733)
def human(t,legs,arm,foot,mode=0):
 x,y,z,tilt,spin0,look=flow(t,legs)
 if take=='z':
  u=pulse(t,3.852,4.56,8.23,9.614)
  x-=.242*u+.334*smooth(11.62,12.32,t);y-=.095*u
 if take=='b':
  b0=pulse(t,8.28,9.24,9.68,10.73)
  x-=.358*b0
  shock=pulse(t,11.302,11.481,11.515,11.945)
  tilt+=9*pulse(t,1.103,1.32,1.39,1.557)-9*pulse(t,1.36,1.52,1.61,1.849)-21*shock
  spin0-=19*shock
  look-=21*shock
  z-=.075*shock
 x+=approach(t)
 left,right=foot
 # Translate each support at touchdown, and keep it planted through push off.
 if take=='b':
  def fix(points):
   ret=[]
   for j,r in enumerate(points):
    time,loc,*other=r;dx=approach(time)
    if ret and points[j-1][1:5]==r[1:5]:dx=ret[-1][1]-loc
    ret.append((time,loc+dx,*other))
   return ret
  left,right=fix(left),fix(right)
 if take=='a':
  thrust=pulse(t,5.365,5.792,5.867,6.42)
  tilt+=25*thrust;spin0+=23*thrust;z-=.089*thrust;x+=.173*thrust
 points=[];joints=[]
 for seq,i in [(left,1),(right,-1)]:
  (u,v,h,az)=seq[0][1:];al=0
  for j in range(len(seq)-1):
   a,*a0=seq[j];b,*b0=seq[j+1];a0=a0[:4]
   if t<a:break
   if t>b:u,v,h,az=b0[:4];continue
   f=(t-a)/(b-a);q=f*f*(3-2*f)
   rise=b0[4]if len(b0)==5 else 0.
   u,v,h,az=[lerp(a0[k],b0[k],q) for k in range(4)]
   h+=rise*(sin(pi*f)**1.22);al=rise*1.54*sin(2*pi*f);break
  points.append([xyz(u,v,h),rz(az*rad)@ry(al)])
 p=xyz(x,y,z);tor=rz(spin0*rad)@ry(tilt*rad)
 for (ank,B),i in zip(points,(1,-1)):
  if take=='b':ank.x-=.358*pulse(t,8.28,9.24,9.68,10.73)
  if take=='z':ank.x-=.225*pulse(t,3.87,4.58,8.87,9.672)+.334*smooth(11.62,12.32,t)
  j=p+tor@xyz(0,.093*i,0)
  if ank.z<.009 and (ank+Z*.1-j).length>.908:
   # Maintain the contact patch through the push-off, let the non-support leg follow the hip.
   keep=ank.z;delta=ank-j;rad0=sqrt(max(.03,.908**2-(delta.z+.1)**2))
   if delta.xy.length>rad0:
    v=delta.xy.normalized()*rad0;ank.x=j.x+v[0];ank.y=j.y+v[1]
   continue
  if (ank+Z*.1-j).length>.908:
   d=norm((ank+Z*.1)-j);a=j+d*.908-Z*.1
   ank.x=a.x;ank.y=a.y;ank.z=max(.002,a.z)
 def pos(a,b,c):return p+tor@xyz(a,b,c)
 fig('tunic','chest',clay,p,tor)
 fig('hips','coat',linen,p,tor,(.93,.98,.62))
 fig('belt','wrap',teal,pos(0,0,.064),tor,(1.,1.,.65))
 # Single narrow carry pouch attached rigidly to the same side of the belt.
 fig('satchel','back',(.376,.486,.517),pos(-.167,.118,.212),tor@rx(-.17),(.87,.79,.84))
 link(fig,'collar',pos(0,0,.435),pos(0,0,.602),.068,linen)
 hr=rz(spin0*.38*rad+(headturn if take in route else 0.))@ry(look*rad)
 head=pos(.023,0,.645)
 fig('mask','skull',clay,head,hr)
 ell(fig,'facing',head+hr@xyz(.094,0,-.012),(.016,.066,.013),shade,hr)
 fig('neckband','rod',shade,pos(0,0,.528),tor,(.078,.081,.038))
 a,b,c,beta,gamma,ad,bd,cd=flow(t,arm)
 for j,((at,B),i) in enumerate(zip(points,(1,-1))):
  k=str(i);r=at+B@xyz(0,0,.10);l=p+tor@xyz(0,.093*i,0)
  kne=two(l,r,.475,.464,xyz(.94,.37*i+.36*sin(spin0*rad),.04))
  link(fig,'leg'+k,l,kne,(1.1,1.1),linen,'pants',X)
  ell(fig,'kneecap'+k,kne,(.081,.074,.078),linen)
  link(fig,'shin'+k,kne,r,(.92,.97),wool,'cuff',X)
  link(fig,'boot top'+k,lerp(kne,r,.37),r,.061,shade,'taper')
  fig('shoe'+k,'boots',shade,at,B)
  ell(fig,'pad'+k,at+B@xyz(.055,0,.016),(.155,.061,.017),dark,B)
  shoulder=pos(.018,i*.207,.426)
  ell(fig,'shoulder'+k,shoulder,(.085,.084,.091),clay,tor)
  target=p+(xyz(ad,bd,cd)if i==1 else xyz(a,b,c))
  ball=neutral(fig,i,shoulder,target,xyz(-.62,i*.94,-.96))
  if i==-1:grip=ball
  joints.append([*at,*kne,*ball])
 direction=rz(gamma*rad)@ry(-beta*rad)@X
 orientblade=axis(direction,Z if abs(direction.z)<.99 else X)
 # Solid proxy for blade. Elbow and palm use fixed-radius joints.
 tool('blade','steel',(.845,.889,.917),grip,orientblade)
 link(tool,'spine',grip+direction*.122,grip+direction*.817,.013,shade)
 link(tool,'hilt',grip-direction*.186,grip+direction*.125,.024,dark)
 ell(tool,'pommel',grip-direction*.178,(.035,)*3,brass)
 tool('quillon','ovoid',gold,grip+direction*.097,orientblade,(.123,.046,.022))
 tip=grip+direction*.912
 return p,head,grip,direction,tip,joints
def target(prefix,center,R,radius,flex=0.,collapse=0.,big=False):
 emerald=(.056,.334,.236)if big else (.27,.525,.122)
 lime=(.14,.49,.296)if big else (.53,.708,.19)
 colors=[emerald,lime,(.1,.413,.261)if big else(.41,.605,.156)]
 def rel0(x,y,z):return center+R@xyz(x,y,z)*radius
 ell(bud,prefix+'heart',center,(radius*.65,radius*.71,radius*.65),dark,R)
 for i in [-1,1]:
  j=str(i)
  ell(bud,prefix+'socket'+j,rel0(-.575,i*.256,.066),(radius*.113,radius*.158,radius*.10),dark,R)
  ell(bud,prefix+'eye'+j,rel0(-.68,i*.252,.067),(radius*.06,radius*.104,radius*.068),(.985,.353,.037,.36),R@rx(-.26*i))
  for k in [-1,1]:
   a=rel0(.24*k,.26*i,-.34);b=rel0(.49*k,i*.46,-.69);c=rel0(.69*k-i*.058,.57*i,-.93)
   link(bud,prefix+'l'+j+str(k),a,b,.135*radius,bronze,'taper')
   link(bud,prefix+'f'+j+str(k),b,c,.097*radius,brass,'taper')
 for ring in [0,1]:
  for j in range(8):
   phi=pi*2*(j+.5*ring)/8
   z1=.21+ring*.44;w=rz(phi)@X;open0=.30*flex+.27*collapse
   u=.96+open0-ring*.235
   climb= -.50+.25*ring+flex*.54
   off=(.13 if ring else .01)*sin(phi*4+t*3.5)
   if 2.0<phi<4.3:climb-=.29 if ring==0 else -.36
   ori=norm(w*u+Z*(climb+off))
   ori=R@ori
   at=center+R@(w*(u*.59)+Z*(z1+climb*.51-.113))*radius
   bud(prefix+str(ring)+'scale'+str(j),'leafBlock',colors[(j+ring)%3],at,axis(ori,R@rz(phi)@Y),(radius*(.32+.14*ring),radius*.59,radius*(1.04-.23*ring)))
 tuft(prefix+'point',bud,rel0(0,0,.51),R@xyz(.43,.01,.81),radius*.85,radius*.26,lime,R@X)
 if big:
  for k in [-1,1]:
   for j in range(9):
    def curl(f):
     u=1.8*pi*f;return rel0(.06+.28*sin(u)*f,k*(.36+.26*sin(u)*(.8-.48*f)),.51+.74*f-.22*f*cos(u))
    link(bud,prefix+'roll'+str(k)+'_'+str(j),curl(j/9),curl((j+1)/9),radius*(.084-.005*j),lime,'taper')
def ground():
 rng=random.Random(193)
 frame(land,'level',xyz(16,0,-.17),(108,77,.34),soil)
 for i in range(150):
  p=xyz(rng.uniform(-20,29),rng.uniform(3.5,23),0);r=rng.uniform(.12,.44);h=rng.uniform(7,12)
  b=p+xyz(rng.uniform(-1,1),.32,h)
  link(wood,'ash'+str(i),p-Z*.4,b,r,(.324,.43,.431) if i%3 else bark,'palm')
  if i%3==0:ell(wood,'cap'+str(i),b-Z*1.6,(3,3,1.7),moss)
  if i<55:
   ell(wood,'outcrop'+str(i),p,(r*4,r*3,r*2.8),(.36,.435,.46),rz(i))
   for j in range(6):tuft('fan'+str(i)+'_'+str(j),wood,p+Y*.26,rz(j)@xyz(.5,0,rng.uniform(.04,.81)),rng.uniform(.5,1.74),rng.uniform(.14,.29),moss)
 for i in range(94):
  p=xyz(rng.uniform(-6,13),rng.uniform(-4,3.5),0)
  ell(land,'gravel'+str(i),p,(rng.uniform(.035,.14),.049,.023),(.35,.42,.43),rz(i))
 for i in range(58):
  p=xyz(rng.uniform(-4,12),rng.choice([rng.uniform(-3.75,-2.3),rng.uniform(2.35,3.8)]),-.04)
  for j in range(5):tuft('fern'+str(i)+'_'+str(j),wood,p,rz(j*1.36+i)@xyz(.54,0,rng.uniform(.06,.52)),rng.uniform(.33,.71),.077,moss)
 for j,(x,y,w)in enumerate([(-1.26,.32,.594),(11.54,2.55,.60),(4.25,3.25,.47),(-4.7,1.44,.51),(3.49,1.57,.504)]):
  base=xyz(x,y,0);key='tree%d_'%j
  link(wood,key+'trunk',base-Z*.35,base+Z*9+X*.21,w,bark,'palm')
  for i in range(7):
   d=rz(i*spin(1/7)+.41*j)@X
   link(wood,key+'root'+str(i),base+d*w*.42+Z*.48,base+d*w*1.53-Z*.088,.19,bark,'thorn')
  link(wood,key+'fork',base+Z*3.2,base+xyz(1.41,-.74,5.73),w*.55,bark,'taper')
  if j==0:link(wood,key+'reach',base+Z*3.4,base+xyz(3.,1.,4.5),.19,bark,'taper')


# The floor, foot plants and contacts all share one coordinate system.
idle=(.39,-.35,.045,-22,-13,.20,.37,.086)
ready=(.49,-.29,.21,33,2,.39,.32,.34)
high=(.38,-.29,.78,125,-18,.47,.31,.30)
low=(.52,-.19,.015,-33,27,.03,.49,.33)
guard=(.53,-.23,.275,71,6,.48,.16,.36)
def A(u,*q):return (u,*q[0])if len(q)==1 else(u,*q)
def step(x,y,r=0):return (0,x,y,.003,r)
def plant(a,b,x,y,r=0,h=.145):
 old=a[-1];a.extend([(b[0],*old[1:5]),(b[1],x,y,.003,r,h)])
def run(t):
 a=.5+.5*cos(spin(t));return (.28+a*.31,-.36,.18+.12*sin(spin(t)),22-39*a,-21,.58-.65*a,.34,.03+.36*(1-a))
def sequence(t):
 if take=='a':
  L=[step(-.81,-.91,33)];R=[step(-.29,-1.196,14)]
  plant(R,(.878,1.173),.093,-.943,7,.084);plant(L,(1.29,1.751),-.463,-.428,28,.08)
  plant(R,(2.146,2.569),.27,-.14,0,.133);plant(L,(2.568,3.09),-.27,.145,27,.145)
  plant(L,(3.96,4.23),-.592,-.172,17);plant(R,(4.20,4.54),-.047,-.14,9)
  plant(R,(5.911,6.237),.543,-.126,-3,.081);plant(L,(6.182,6.426),-.053,.32,19,.109)
  plant(L,(6.64,6.913),-.544,-.135,18,.111);plant(R,(6.912,7.29),-.047,-.14,9,.098)
  plant(L,(7.56,7.91),-.48,.87,33,.13);plant(R,(7.84,8.21),.08,.58,6,.18)
  plant(L,(8.26,8.67),-.145,.686,9,.075);plant(R,(8.79,9.14),.75,.07,-37,.21);plant(L,(9.35,9.69),.29,.42,6)
  plant(L,(10.84,11.38),1.26,.15,0);plant(R,(11.47,11.95),1.72,-.18,0);plant(L,(12.37,12.73),.99,.26,22)
  k=[(0,-.54,-1.056,.759,17,7,13),(.533,-.597,-1.045,.703,25,12,6),(1.1,-.439,-.938,.818,17,-7,18),(1.755,-.247,-.663,.773,25,-13,17),(2.071,-.205,-.61,.734,12,16,8),(2.75,-.117,-.349,.834,17,-12,6),(3.055,-.079,-.058,.786,19,8,6),(3.31,-.049,0,.774,19,9,8),(3.71,.041,-.02,.82,12,10,-1),(3.89,.106,0,.84,5,11,-3),(4.1,-.203,.034,.757,-12,-8,2),(4.42,-.41,.058,.693,17,-19,8),(4.83,-.44,.09,.748,24,-9,21),(5.82,-.36,.078,.811,8,-10,23),(6.155,-.035,.113,.792,23,29,17),(6.382,.214,.136,.814,17,21,12),(6.615,.212,.131,.669,37,-16,16),(6.878,-.016,.165,.823,12,11,1),(7.191,-.268,.056,.78,15,22,8),(7.37,-.315,.079,.741,24,13,8),(7.64,-.16,.18,.69,26,20,17),(7.93,-.22,.62,.787,19,-11,17),(8.23,-.18,.73,.693,26,-32,17),(8.69,-.057,.621,.809,17,-35,19),(9.0,.345,.326,.80,16,-23,23),(9.28,.562,.206,.701,31,28,31),(9.64,.611,.178,.67,36,34,40),(10.16,.57,.192,.734,25,-21,34),(10.82,.674,.174,.79,19,-13,22),(11.34,1.11,.08,.917,14,-11,11),(11.92,1.51,-.03,.883,16,12,21),(12.47,1.341,.014,.82,11,2,7),(13.48,1.277,.05,.838,11,4,-4)]
  a=[A(0,idle),A(1.4,.27,-.38,.067,-24,-22,.15,.42,.104),A(2.2,.34,-.36,.153,6,-22,.32,.38,.19),A(3.14,ready),A(3.61,.24,-.45,.183,29,-21,.422,.275,.44),A(3.87,guard),A(4.082,.32,-.224,.42,81,-16,.34,.124,.45),A(4.51,.485,-.427,.225,25,-25,.042,.52,.36),A(5.04,idle),A(5.46,.229,-.467,.45,53,-23,.342,.341,.31),A(5.811,.772,-.184,.33,-3,1,.061,.454,.37),A(6.01,.57,-.121,.347,12,31,.17,.353,.27),A(6.31,.34,-.45,.14,5,-21,.27,.418,.16),A(6.567,.405,-.446,.137,-11,-16,.176,.479,.334),A(6.926,half),A(7.43,.387,-.48,.205,27,-22,.38,.35,.31),A(7.93,.293,-.57,.52,90,-18,.19,.62,.252),A(8.38,.193,-.51,.422,84,-16,.061,.492,.17),A(8.86,high),A(9.043,.561,-.456,.651,43,-32,.20,.515,.292),A(9.213,.702,-.275,.127,-20,-22,.053,.547,.425),A(9.37,.63,-.123,-.041,-34,42,-.087,.528,.283),A(9.62,low),A(10.24,idle),A(11.45,.39,-.37,.128,-21,-29,.35,.304,.22),A(12.05,idle),A(13.5,ready)]
 elif take=='b':
  L=[step(.99,.26,22)];R=[step(1.72,-.18)]
  plant(R,(.009,.413),2.232,-.428,5,.159);plant(L,(.318,.685),1.564,.089,21,.121)
  plant(L,(.928,1.247),.99,.26,22,.079);plant(R,(1.148,1.533),1.72,-.18,0,.129)
  plant(L,(2.19,2.5),.78,.17,21,.084);plant(R,(2.48,2.76),1.57,-.23,1,.12)
  plant(L,(3.1,3.46),.76,.46,33);plant(R,(3.41,3.78),1.49,.04,3)
  # Foot slides only once the tightened vine has taken the weight.
  R.extend([(4.22,1.49,.04,.003,3),(4.55,2.16,-.046,.22,-2),(4.93,2.37,-.063,.09,-6),(5.31,2.71,-.045,.036,1),(6.95,2.71,-.045,.036,1),(7.55,2.32,-.17,.003,2,.13)])
  L.extend([(4.34,.76,.46,.003,33),(4.67,1.18,.54,.078,29),(5.36,1.94,.543,.003,14),(6.83,1.94,.543,.003,14),(7.33,1.58,.24,.003,22,.08)])
  plant(L,(7.99,8.42),2.76,.19,3,.22);plant(R,(8.22,8.68),3.47,-.22,2,.27);plant(L,(8.51,8.925),4.24,.17,-3,.27);plant(R,(8.78,9.21),5.12,-.18,5,.28);plant(L,(9.12,9.34),4.47,.23,21,.11)
  plant(L,(9.88,10.24),4.032,.232,22,.122);plant(R,(10.18,10.47),4.78,-.24,8,.087)
  plant(L,(10.73,11.15),3.62,.18,34,.2);plant(R,(11,11.42),3.12,-.28,24,.165);plant(L,(11.27,11.7),2.43,.07,32,.193);plant(R,(11.56,12.02),1.83,-.365,22,.165)
  plant(L,(11.86,12.32),1.01,-.012,22,.20);plant(R,(12.18,12.66),.52,-.48,12,.16);plant(L,(12.53,13.02),-.36,.073,22,.16);plant(R,(12.86,13.26),.378,-.45,5,.10)
  k=[(0,1.277,.05,.838,11,4,-4),(.412,1.59,-.074,.792,25,-17,17),(.805,1.869,-.151,.774,24,12,13),(1.139,1.643,-.123,.79,22,-11,3),(1.386,1.424,.018,.815,9,2,5),(1.554,1.27,.024,.721,-8,-12,10),(1.896,1.336,.046,.814,16,6,6),(2.14,1.24,.04,.815,13,-13,9),(2.46,1.26,-.023,.64,44,-24,33),(2.75,1.115,-.07,.50,66,-11,39),(3.03,1.03,-.06,.505,59,7,26),(3.42,1.18,.145,.786,24,7,11),(3.89,1.079,.245,.815,9,-21,21),(4.21,1.145,.18,.757,28,-17,31),(4.42,1.21,.178,.77,-9,7,18),(4.71,1.48,.12,.256,-47,18,-8),(4.94,1.56,.11,.18,-61,6,-12),(5.36,1.92,.15,.171,-42,0,8),(5.86,1.92,.15,.23,4,0,37),(6.234,1.91,.17,.247,-4,-20,24),(6.545,1.919,.154,.24,35,19,37),(6.84,1.93,.13,.21,28,29,34),(7.23,1.96,.059,.38,43,10,24),(7.71,1.96,.02,.705,30,-14,13),(8.03,2.117,.001,.803,38,4,7),(8.41,2.62,0,.861,31,12,3),(8.68,3.36,0,.873,24,-15,3),(8.947,4.13,.0,.869,28,14,8),(9.21,4.79,.0,.798,17,-18,8),(9.433,4.96,0,.683,31,22,16),(9.691,4.82,0,.751,18,16,2),(10.053,4.45,0,.831,-8,-9,-4),(10.4,4.396,-.024,.752,9,-17,7),(10.755,4.326,-.068,.77,16,-2,9),(10.972,4.11,.0,.812,-11,11,-4),(11.174,3.742,-.04,.729,-25,17,-2),(11.431,3.16,-.16,.775,-11,-16,7),(11.72,2.444,-.136,.81,-3,17,9),(12.034,1.823,-.147,.848,3,-12,5),(12.35,1.10,-.182,.815,-4,12,6),(12.651,.53,-.29,.794,-12,-9,4),(13.01,.04,-.214,.664,33,-17,28),(13.44,-.051,-.22,.534,48,-14,29),(14.5,.0,-.188,.637,31,-7,4)]
  a=[A(0,ready),A(.92,idle),A(1.335,guard),A(1.537,.34,-.213,.43,94,-5,.317,.17,.411),A(1.83,.51,-.358,.19,11,-13,.39,.34,.27),A(2.16,ready),A(2.758,.536,-.528,.067,-26,-16,.452,.421,-.23),A(3.14,.48,-.44,.19,-11,-17,.471,.42,.119),A(3.494,.55,-.3,.31,43,-9,.37,.24,.37),A(3.699,.28,-.459,.372,66,-21,.22,.33,.41),A(3.933,ready),A(4.203,idle),A(4.46,.165,-.59,.668,129,-25,.227,.68,.497),A(4.86,.121,-.608,.182,15,-24,-.442,.47,-.07),A(5.37,.26,-.523,.228,22,-14,-.38,.391,-.076),A(5.92,.31,-.496,.336,55,-16,-.24,.44,-.149),A(6.225,high),A(6.36,.517,-.38,.674,30,10,.12,.57,.28),A(6.55,.681,-.322,.205,-18.5,13,.098,.581,.13),A(6.755,.73,-.272,.118,-14,12,.04,.604,.066),A(7.28,.614,-.434,.098,-15,-11,.537,.32,-.174),A(7.85,idle)]
  for n,tm in enumerate([8.12,8.396,8.674,8.936]):a.append(A(tm,run(n/2+.5)))
  a.extend([A(9.194,high),A(9.32,.49,-.39,.695,38,-28,.214,.451,.33),A(9.46,.553,-.207,.34,35,8,.097,.54,.306),A(9.678,.525,-.252,.378,43,-5,.147,.535,.24),A(10.12,.32,-.45,.421,82,-24,.416,.236,.23),A(10.47,ready),A(10.838,guard),A(11.064,.241,-.233,.417,90,-13,.23,.19,.39),A(11.275,.303,-.339,.493,62,13,.367,.302,.257),A(11.507,-.089,-.501,.544,126,-22,.325,.321,.114),A(11.96,ready),A(12.26,idle),A(12.69,ready),A(13.411,.59,-.401,-.076,-23,-9,.525,.28,-.375),A(14.5,idle)])
 elif take=='c':
  L=[step(-.36,.073,22)];R=[step(.378,-.45,5)]
  plant(R,(.046,.467),.641,-.842,-11,.087);plant(L,(.42,.954),.173,-.517,21,.106)
  plant(R,(.898,1.367),.982,-.641,1,.154);plant(L,(1.472,1.855),-.071,-.282,24,.109)
  plant(R,(1.849,2.245),.392,-.699,-4,.094);plant(L,(2.15,2.661),-.36,.073,22,.108)
  plant(R,(2.62,3.04),.125,-.269,-7,.091)
  plant(L,(3.33,3.77),-1.133,-.89,-48,.28);plant(R,(3.651,4.043),-1.768,-.417,11,.18)
  plant(L,(4.034,4.45),-2.436,.284,6,.17);plant(R,(4.31,4.67),-1.975,-.144,18,.105)
  plant(L,(4.919,5.34),-2.815,.523,17,.067);plant(R,(5.217,5.742),-2.217,.354,12,.152)
  plant(L,(5.71,6.19),-2.836,1.046,7,.096);plant(R,(6.375,6.926),-2.114,.418,12,.135)
  plant(L,(6.943,7.373),-2.498,.289,9,.079);plant(R,(7.423,7.842),-1.975,-.144,18,.138)
  plant(L,(7.89,8.305),-2.436,.284,6,.097)
  plant(R,(9.335,9.704),-1.611,-.886,-14,.15);plant(L,(9.562,9.98),-.929,-.724,7,.19)
  for j,f in enumerate([10.229,10.489,10.749,11.009,11.269,11.529,11.79,12.067]):
   plant(R if j%2==0 else L,(f-.437,f),-.186+j*.769,(-.898 if j%2==0 else -.536)+.09*j,3,.276)
  plant(R,(11.934,12.302),5.387,-.171,3,.22);plant(L,(12.14,12.55),4.66,.2,37,.1)
  k=[(0,0,-.188,.637,31,-7,4),(.421,.131,-.362,.716,25,-14,2),(.91,.419,-.618,.847,16,12,-7),(1.35,.606,-.595,.763,24,-14,-12),(1.764,.411,-.556,.837,16,19,-3),(2.22,.184,-.516,.747,26,-14,7),(2.616,-.08,-.167,.759,21,2,-5),(3.22,-.22,-.235,.68,26,-18,8),(3.495,-.485,-.521,.716,34,-32,23),(3.77,-1.033,-.864,.641,48,-54,29),(4.105,-1.824,-.665,.529,35,-26,12),(4.51,-2.208,-.054,.512,28,19,4),(5.32,-2.239,.25,.447,33,-17,16),(5.78,-2.349,.432,.657,22,12,12),(6.289,-2.363,.772,.693,18,27,-9),(6.861,-2.316,.591,.582,25,9,2),(7.38,-2.163,-.017,.553,23,-17,-14),(8.16,-2.141,-.159,.63,18,-28,-11),(8.96,-2.14,-.149,.701,33,-31,8),(9.41,-2.064,-.28,.624,39,-32,11),(9.716,-1.643,-.801,.79,35,-29,7),(9.991,-.999,-.79,.864,26,9,1)]
  for j,f in enumerate([10.229,10.489,10.749,11.009,11.269,11.529,11.79,12.067]):
   v=1 if j%2 else -1;u=-.263+j*.769
   k.extend([(f,u,-.687+j*.08,.855,27,14*v,5),(f+.12,u+.37,-.681+j*.08,.938,22,-9*v,8)])
  k.extend([(12.358,5.136,-.013,.737,17,-24,24),(12.566,5.194,-.005,.592,39,27,39),(12.787,5.155,.023,.564,46,35,43),(13.32,5.11,.06,.674,29,12,28),(14.66,4.99,.081,.792,22,-15,26),(15.95,5.01,.046,.892,11,-18,8)])
  a=[A(0,idle),A(1.69,ready),A(3.06,guard),A(3.49,.317,-.56,.46,68,-10,.451,.106,.621),A(4.13,.233,-.55,.116,-8,-18,.312,.238,.487),A(4.55,.38,-.4,.074,-12,-26,.38,-.084,.574),A(5.61,.482,-.478,.107,-22,-13,.454,-.104,.526),A(6.64,.49,-.352,.281,24,-14,.354,-.066,.612),A(7.595,.36,-.426,.241,18,-20,.341,.007,.463),A(8.61,idle),A(9.541,.2,-.56,.262,11,-11,.402,.216,.21)]
  for j,tm in enumerate([9.966,10.229,10.489,10.749,11.009,11.269,11.529,11.79,12.012]):a.append(A(tm,run(j/2)))
  a.extend([A(12.286,high),A(12.43,.499,-.47,.739,53,-32,.40,.312,.198),A(12.58,.753,-.263,.217,-25,12,.102,.54,.306),A(12.777,.639,-.081,.003,-31,34,.083,.56,.225),A(13.312,low),A(14.678,idle),A(16,.261,-.361,.113,-24,-23,.124,.342,.011)])
 else:
  L=[step(-3.074,.129)];R=[step(-2.56,-.114)]
  k=[(0,-2.76,0,.915,9,5,7)];a=[A(0,idle)]
  for j in range(4):
   tm=.55+.59*j;x=-2.015+j*.537
   plant(L if j%2==0 else R,(tm-.49,tm),x,.119*(-1)**j,0,.091)
   k.extend([(tm-.26,x-.51,0,.949,8,5*(-1)**j,10),(tm,x-.213,0,.90,9,6*(-1)**j,13)])
   a.append(A(tm,.30+.144*(-1)**j,-.331,.03,-26,-14,.24-.134*(-1)**j,.357,.115))
  k.extend([(2.84,-.603,.01,.923,11,4,19),(4.65,-.58,.018,.902,18,3,24),(6.49,-.621,0,.945,4,9,3),(9.146,-.614,0,.927,8,-12,6),(12,-.613,0,.941,6,0,2)])
  a.extend([A(3.51,.25,-.354,.09,-33,-18,.13,.32,.062),A(6.38,.25,-.35,.07,-26,-8,.12,.349,.079),A(12,.239,-.348,.06,-24,-13,.138,.34,.061)])
 return human(t,k,a,[L,R])


def pond():
 rand=random.Random(73)
 # The only foreground land ends at x=0. Water stays 47 cm below it.
 frame(stone,'pool',xyz(27,0,-.585),(85,103,.23),(.154,.399,.469))
 for j in range(14):
  for i in range(-3,3):
   frame(stone,'deck%02d_%02d'%(j,i),xyz(-.52-1.04*j,i*.898+.449,-.482),(1.035,.891,.964),(.60,.675,.686)if (j+i)%3 else (.56,.629,.641))
 for i in [-1,1]:
  for j in range(10):
   x=-.248-.845*j
   frame(stone,'edge%d_%d'%(i,j),xyz(x-.17,i*2.68,-.32),(.839,.19,.92),(.44,.562,.59))
   if j%3==0:
    p=xyz(x-.17,i*2.68,.32);key='rail%d_%d'%(i,j)
    frame(stone,key,p,(.28,.28,.81),wool);frame(stone,key+'h',p+Z*.42,(.339,.339,.12),shade)
    stone(key+'s','knot',wool,p+Z*.57,I,(.168,.168,.28))
 # Low stone dividers, offset openings. No exit, mountain or statue in the reveal.
 for j in range(10):
  x=4.65+4.24*j;gap=(-1,1,-2,1,0,3,-1,2,0,-2)[j]
  for n in range(-9,10):
   if n in [gap,gap+1,gap-5,gap+6]:continue
   pos=xyz(x,2.13*n,-.14);name='bend%02d_%02d'%(j,n)
   frame(stone,name,pos,(.48,2.118,.95),(.40,.528,.567))
   frame(stone,name+'rim',pos+Z*.511,(.59,2.122,.09),wool)
   if (n+j)%2==0:
    frame(stone,name+'post',pos+Y+Z*.29,(.514,.523,1.051),(.44,.57,.592))
    frame(stone,name+'cap',pos+Y+Z*.852,(.61,.64,.131),wool)
   if (n+j)%4==0:
    frame(stone,name+'lane',pos+X*2.12-Y,(4.19,.375,.978),(.436,.558,.569))
    frame(stone,name+'laneH',pos+X*2.12-Y+Z*.519,(4.19,.437,.076),wool)
 for j in range(22):
  for n in range(-8,9):
   if j%2==0 and j>1 and n>2 and rand.random()<.32:continue
   x=1.14+j*2.118
   p=xyz(x+rand.uniform(-.154,.154),n*2.127+rand.uniform(-.284,.28),-.39)
   if j==0 and n==0:p=xyz(1.07,0,-.38)
   r=rand.uniform(.49,.845)
   if n==0 and j<2:r=.9
   key='pad%02d_%02d'%(j,n);tilt=rz(2*pi*rand.random())@ry(rand.uniform(-.037,.037))
   stone(key,'lotus',[(.238,.516,.406),(.292,.539,.418),(.164,.427,.35)][(n+j)%3],p,tilt,(r,r,.12))
   if j<5 and abs(n)<=4:
    for k in range(9):
     h=tilt@rz(k*2*pi/9)@X
     link(stone,key+'line'+str(k),p+Z*.053,p+Z*.07+h*r*.92,.009,(.403,.623,.476),'taper')
   if rand.random()<.27 or (j==0 and abs(n)==1):
    stem=p+Y*.61;tip=stem+Z*rand.uniform(.5,.98)
    link(stone,key+'stem',stem,tip,.035,rush)
    for q in range(7):tuft(key+'lot'+str(q),stone,tip,rz(q*2*pi/7)@xyz(.13,0,.17),.245,.109,(.935,.754,.709))
 for i in range(53):
  x=rand.uniform(14,54);y=rand.choice([-1,1])*rand.uniform(19,27)
  h=rand.uniform(2.5,5.)
  p=xyz(x,y,0)
  link(stone,'forest'+str(i),p,p+Z*h,.37,bark,'palm');ell(stone,'top'+str(i),p+Z*h,(2.6,2.4,1.4),moss)
def boss(t):
 active=take=='b'
 if active:
  rise=smooth(.37,1.688,t);open0=.24*pulse(t,1.44,2.,2.52,3.0)+.29*pulse(t,3.4,3.82,4.28,4.55)+.14*pulse(t,10.33,10.64,11.39,12.14)
  recoil=.10*pulse(t,9.428,9.603,9.65,9.96);q=xyz(8.573-.272*rise+recoil,.072,.855+.063*rise+recoil*.14)
  r=.919;R=ry(-.07+.13*rise+recoil*1.54);fall=0
 else:
  rise=1;burst=pulse(t,.53,2.87,5.8,7.15)
  spent=pulse(t,6.14,7.49,12.55,13.33)
  fall=smooth(12.597,13.616,t)
  open0=.89*burst+.97*spent+.047*sin(t*13)*spent
  recoil=.18*pulse(t,3.15,3.41,3.49,4.05)+.14*pulse(t,4.34,4.59,4.72,5.4)
  q=xyz(8.301+recoil+.884*fall,.072,.918+.104*burst+.254*spent-.618*fall)
  r=.919-.609*fall;R=ry(.06+recoil-.15*burst-.21*spent+.76*fall)
 q.z+=.023*sin(4*t)
 target('boss',q,R,r,open0,fall,True)
 if take=='c':
  # Exposed prop root comes out below the opened armour.
  p=xyz(8.30-.252*spent,-.144,.04)
  if t>12.622:p+=xyz(.57,0,.12)*fall
  link(linkage,'root',p,q+xyz(-.29,-.16,-.10),.147,(.81,.47,.157),'taper')
  if spent>.001:
   ell(linkage,'budWeak',lerp(p,q+xyz(-.29,-.16,-.10),.346),(.184*spent,.157*spent,.135*spent),gold)
  if fall>.05:ell(linkage,'offcut',xyz(7.97,-.167,.068),(.149,.14,.09),bronze)
 return q
def lash(code,base,end,ext=.0,lift=.0,r=.057):
 prev=base
 for n in range(20):
  f=(n+1)/20
  b=lerp(base,end,f)+xyz(0,ext*sin(2*pi*f+t*2.7),lift*sin(pi*f))*sin(pi*f)
  link(linkage,code+str(n),prev,b,r*(1.13-.236*f),(.667,.376,.139)if code!='secondary'else (.384,.27,.113),'taper')
  if n%3==1:ell(linkage,code+'knot'+str(n),b,(r*1.23,)*3,brass)
  prev=b
def tether(t,q,p,grip,d,joints,probe_head):
 # Upper feint, snaring sweeper, taut section, recoil. No point passes through the actor's legs.
 basal=q+xyz(-.48,-.16,-.34);ca=V(joints[1][:3])+Z*.151
 # A pair of independent counterbeats, each vine stops at the sword.
 for code,start,hit,end,along,curve in [('snap',.794,1.346,1.8,.397,-.5),('flick',2.989,3.525,3.941,.453,.38)]:
  if start<t<end:
   f=pulse(t,start,hit,hit+.08,end)
   lash(code,basal,lerp(basal,grip+d*along,f),curve*(1-f),.07+.46*(1-f),.067)
 if 1.76<t<3.60:
  g=pulse(t,1.76,2.619,2.926,3.59)
  v=lerp(basal,xyz(.39,.154,1.524),g)+Y*(.39*sin((t-2.619)*7)*g)
  lash('secondary',basal,v,.36*(1-g),.45*(1-g),.06)
 if 3.441<t<7.19:
  f=smooth(3.441,4.075,t);anchor=ca+xyz(.091,-.057,.012)
  v=lerp(basal,anchor,f)
  if 6.575<=t<6.841:link(linkage,'stump',anchor,lerp(xyz(3.245,-.061,.262),anchor,smooth(6.575,6.841,t)),.043,brass)
  if t>=6.575:v=lerp(xyz(3.245,-.061,.262),basal,smooth(6.575,7.19,t))
  lash('snare',basal,v,.21*(1-f)+.05,.281*(1-f)+.024,.057)
  if 4.04<t<6.905:
   count=smooth(4.04,4.256,t)*(1-smooth(6.575,6.905,t))
   for j in range(19):
    def loop(x):return ca+xyz(.137*cos(x*2.54*pi),-.134*sin(x*2.54*pi),.143*x)
    link(linkage,'loop'+str(j),loop(j/19),loop((j+1)/19),.043*count,brass)
 if 10.22<t<11.286:
  f=pulse(t,10.22,10.882,10.966,11.286)
  spot=grip+d*.302
  lash('reply',basal,lerp(basal,spot,f),-.51*(1-f),.26+.32*(1-f),.073)
 # Counterwhip passes below the high guard and catches the exposed ribs once.
 if 10.935<t<11.95:
  g=pulse(t,10.935,11.29,11.357,11.95)
  target=lerp(p,V(probe_head),.428)+xyz(.112,-.075,0)
  strike=q+xyz(-.35,-.39,-.53)
  lash('rib',strike,lerp(strike,target,g),-.76*(1-g),-.17*(1-g),.082)
 return ca
def small(t,p,grip,d):

 first=grip+d*.427+xyz(.265,.02,.003)
 last=grip+d*.70+xyz(.12,.0,-.009)
 def hop(a,b,lo,hi,h):
  f=(t-a)/(b-a)
  return lerp(lo,hi,f)+Z*4*h*f*(1-f)
 # The lower lane scout hits steel and springs back. Its second leap meets a thrust.
 if t<7.105:
  q=Vt(t,[(0,5.02,-.82,.354),(1.81,4.721,-.607,.414),(2.31,4.636,-.54,.375),(2.74,4.31,-.49,.463),(3.145,3.831,-.364,.261)])
  if 3.145<=t<3.875:q=hop(3.145,3.875,xyz(3.831,-.364,.261),xyz(1.053,-.171,1.524),.481)
  if 3.875<=t<4.71:q=hop(3.875,4.71,xyz(1.053,-.171,1.524),xyz(3.352,-.42,.34),.34)
  q=lerp(q,first,pulse(t,3.718,3.872,3.918,4.03))
  if t>=4.71:q=Vt(t,[(4.71,3.352,-.42,.34),(4.844,3.489,-.42,.225),(5.067,3.419,-.38,.388),(5.209,3.338,-.32,.21)])
  if 5.209<=t<5.81:q=hop(5.209,5.81,xyz(3.338,-.32,.21),xyz(1.368,-.124,1.013),.294)
  if t>=5.81:q=Vt(t,[(5.81,1.368,-.124,1.013),(6.08,2.106,-.65,.88),(6.394,2.827,-1.135,.183),(6.64,2.948,-1.237,.081),(7.105,2.988,-1.263,.034)])
  q=lerp(q,grip+d*.861+xyz(.058,0,0),pulse(t,5.605,5.782,5.851,5.99))
  fall=smooth(5.807,6.676,t)
  r=.361-.291*fall-.087*pulse(t,2.81,3.03,3.16,3.46)-.065*pulse(t,4.92,5.17,5.19,5.32)-.063*smooth(6.67,7.105,t)
  m=ry(-.18*pulse(t,1.29,1.74,3.085,3.44)+.95*pulse(t,3.74,4.34,4.432,4.76)+1.45*fall)
  target('front',q,m,r,.27*pulse(t,1.45,1.86,2.51,2.96),fall)
  near=q
 # Second scout waits on the far side of the clearing. It follows the first at ground level.
 q=Vt(t,[(0,7.41,.964,.372),(1.58,7.178,1.264,.341),(2.22,6.951,1.351,.518),(2.76,6.711,1.41,.347),(4.381,6.34,1.55,.354),(5.439,5.933,1.344,.355),(6.129,5.317,1.245,.318),(6.531,4.74,.818,.466),(7.016,4.239,.335,.331),(7.255,4.054,.234,.22),(7.358,4.022,.197,.289),(8.925,1.91,-.153,.368),(9.225,1.974,-.243,.437),(9.8,2.761,-.332,.18),(10.34,2.83,-.348,.085)])
 if 7.358<=t<8.11:q=hop(7.358,8.11,xyz(4.022,.197,.289),xyz(.092,-.299,.274),.56)
 if 8.11<=t<8.925:q=Vt(t,[(8.11,.092,-.299,.274),(8.19,.064,-.315,.244),(8.32,.109,-.313,.21),(8.56,.793,-.298,.55),(8.78,1.51,-.234,.338),(8.925,1.91,-.153,.368)])
 q=lerp(q,last,pulse(t,9.03,9.206,9.24,9.43))
 fall=smooth(9.22,9.98,t)
 r=.348-.256*fall-.09*pulse(t,2.51,3.079,3.215,3.4)-.099*pulse(t,7.01,7.23,7.34,7.46)
 m=ry(-.18*pulse(t,1.29,1.74,3.085,3.44)+.95*pulse(t,3.74,4.34,4.432,4.76)+1.25*fall)
 m=rz(pi*pulse(t,7.99,8.372,8.739,9.07))@m
 if t<10.78:target('flank',q,m,max(.005,r-.089*smooth(10.25,10.78,t)),.31*pulse(t,5.661,6.342,6.852,7.11),fall)
 global farScout
 farScout=list(q)if t<10.78 else None
 if t<7.105:return near
 return q


# Curves of movement in seconds, authored on the joint rig, sampled at 24 fps.
def source(sec):
 return float(np.interp(sec,rec['times']+[rec['frames']/24],rec['timing']))

# No air geometry, particles or lights in either camera.
def riseShift(t,a,b):return max(0.,min(1.,(t-a)/(b-a)))
def approach(t):
 if take=='b':
  return 1.76*min(riseShift(t,8.0,9.33),1-riseShift(t,11.36,13.06))

 return 0

# Timed metres, heading (degrees), forward lean and pelvis height. Strides follow the path, not the clock.
take=here.name
route={
'e':[(0,-3.79,-1.476,13,18,.864),(1.43,-2.55,-.217,7,23,.813),(2.07,-2.467,.013,-23,32,.645),(2.784,-2.327,-.358,-27,24,.747),(3.479,-2.186,-.713,-14,27,.797),(4.146,-1.39,-.995,9,19,.791),(4.75,-.827,-.943,17,20,.722),(5.364,-.535,-.817,14,12,.791),(5.581,-.799,-.928,6,-11,.716),(6.129,-1.29,-1.121,17,26,.697),(6.984,-1.446,-.944,7,21,.758),(7.676,-1.569,-.892,2,26,.63),(8.129,-2.021,-.603,-27,32,.687),(8.55,-2.298,.131,-58,31,.582),(8.97,-2.346,.32,-46,28,.564),(9.663,-2.384,.25,-27,17,.701),(10.372,-2.282,-.159,-24,18,.721),(10.96,-1.879,-.698,-9,23,.694),(11.433,-1.461,-.904,8,25,.794),(11.964,-1.075,-.985,18,14,.801),(12.174,-1.327,-1.051,13,-7,.74),(12.623,-1.502,-1.123,10,26,.704),(13.57,-1.26,-1.021,11,21,.766),(14.269,-.878,-1.256,4,24,.815),(15,-.54,-1.056,21,17,.759)]}
def root_at(z):
 a=flow(z,route[take]);return xyz(a[0],a[1],0),a[2]*rad,a[3],a[4]
def running(t):
 p,r,tilt,z=root_at(t)
 return min(3.6,(root_at(t+.0625)[0]-root_at(t-.0625)[0]).length/.125)
route.update({
'f':[(0,1.277,.05,0,11,.838),(1.33,2.33,.212,6,14,.889),(2.048,2.777,.206,-3,12,.879),(2.62,2.74,.309,6,21,.75),(3.19,2.546,.539,-14,25,.648),(3.59,2.328,1.175,-31,31,.638),(4.054,2.22,1.966,-59,34,.59),(4.48,2.247,2.09,-72,40,.49),(5.405,2.244,2.086,-57,20,.655),(6.173,2.252,1.599,-40,25,.696),(6.667,2.267,.903,-17,26,.653),(7.103,2.314,.485,17,18,.73),(7.62,2.105,.61,7,32,.628),(8.121,1.788,1.337,-10,37,.611),(8.59,1.433,1.949,-13,43,.52),(9.594,1.187,1.961,-5,66,.391),(10.37,.932,1.914,-13,54,.485),(11.03,.757,1.485,-15,26,.658),(11.65,.812,1.106,-18,17,.83),(11.94,1.144,.973,5,36,.701),(12.229,1.174,.767,14,28,.637),(12.838,1.142,.326,17,33,.686),(13.769,1.234,.012,6,14,.792),(14.571,1.27,.057,9,18,.782),(15,1.277,.05,0,11,.838)],
'g':[(0,0,-.188,1,31,.637),(.689,.064,-.259,8,26,.734),(1.404,-.066,-.191,5,21,.759),(1.73,-.157,-.305,-18,34,.661),(2.058,-.526,-.809,-32,32,.693),(2.359,-1.137,-.993,-34,43,.589),(2.654,-1.947,-.72,-27,41,.561),(3.138,-2.379,.109,-52,35,.562),(3.742,-2.464,.282,-61,39,.51),(4.793,-2.523,.351,-51,41,.519),(5.488,-2.412,.147,-43,26,.621),(6.159,-2.339,-.197,-21,17,.716),(6.818,-2.121,-.589,-14,20,.828),(7.237,-2.326,-.187,-53,42,.53),(7.766,-2.441,.071,-48,38,.561),(8.453,-2.449,.067,-41,27,.651),(8.938,-2.406,-.391,-17,23,.635),(9.524,-2.129,-.813,-3,21,.718),(10.107,-1.982,-.988,3,12,.816),(10.29,-2.178,-.96,-4,-6,.696),(10.717,-2.345,-.59,-19,26,.675),(11.281,-2.53,.411,-52,39,.577),(11.862,-2.063,1.402,31,34,.64),(12.392,-1.138,1.904,8,43,.598),(12.951,-.385,2.092,-13,41,.518),(13.415,.238,2.157,-14,44,.451),(14.066,.997,2.139,-17,53,.465),(14.556,1.833,2.06,-34,35,.592),(15.246,2.273,2.123,-58,31,.612),(16,2.218,1.928,-49,21,.719)],
'c':[(0,2.218,1.928,-49,21,.719),(.474,2.108,1.613,-27,33,.656),(.936,1.972,1.356,-9,62,.416),(1.483,2.041,.812,-16,48,.585),(2.15,2.339,.341,-16,17,.778),(2.715,2.474,.079,12,24,.741),(3.112,2.842,.212,25,38,.63),(3.386,2.764,.028,12,37,.688),(3.914,2.748,-.207,16,12,.792),(4.341,2.714,-.352,8,23,.706),(4.628,2.452,-.878,18,12,.791),(4.855,2.158,-1.197,19,-7,.645),(5.391,2.234,-1.319,31,26,.671),(5.913,2.754,-1.133,32,20,.761),(6.298,3.136,-.793,23,31,.756),(6.752,3.232,-.739,19,26,.678),(7.142,3.486,-.678,17,10,.814),(7.433,3.349,-.667,22,26,.655),(7.846,3.68,-.493,21,29,.722),(8.323,4.33,-.267,16,26,.823),(8.739,4.799,-.152,13,16,.839),(9.057,5.143,-.029,9,39,.585),(9.352,5.157,.056,14,42,.551),(9.985,5.018,.124,13,28,.692),(10.543,5.019,.033,18,21,.778),(11,5.112,.046,14,11,.832)]})


if take in route:
 duration=rec['frames']/24;steps=[];cc=0
 for i in range(end+1):
  s=i/24;v=running(s)
  steps.append(cc);cc+=min(4.73,1.65*v,.741+1.07*v)/24
 phases=np.asarray(steps);times=np.arange(end+1)/24
 plants=[]
 for j in range(-1,int(cc)+3):
  toe=float(np.interp(j,phases,times))
  center,rot,_,_=root_at(toe);sgn=1 if j%2==0 else -1
  v=running(toe)
  lateral=.118+(.087 if take!='h'else .021)*max(0,1-v/2.74)
  world=center+rz(rot)@xyz(-.038-sgn*.108*max(0.,1-v/2) if take!='h' else -.042,sgn*lateral,0)
  plants.append((j,world,rot+sgn*rad*max(0,11-v*4),toe))
def body(t):
 p,r,tilt,z=root_at(t);v=running(t)
 phase=steps[FRAME]
 halves=math.floor(phase)
 heel=abs(sin(pi*phase))
 burst=min(1,v/2.87)
 z+=(-.037+.071*heel)*(1 if take=='h' else .69+.19*burst)
 jump=0
 feet=[]; R=rz(r)
 for i in [0,1]:
  j=halves-((halves-i)%2)
  aj,aa,ar,st=plants[j+1];bj,bb,br,et=plants[j+3]
  support=.554-.199*burst if take!='h'else .541-.083*burst
  g=clamp((phase-j-support)/(2-2*support))
  smoothg=smooth(0,1,g);lift=sin(pi*g)
  pt=lerp(aa,bb,smoothg)
  yaw=lerp(ar,br,smoothg)
  pt.z=.003+(.113+.152*burst)*lift**1.46+jump*1.24
  if jump:pt+=R@X*(.24 if not i else -.07)*jump
  local=R.transposed()@(pt-p)
  feet.append([(0,*local,(yaw-r)/rad)])
 bob=sin(pi*phase)
 sway=cos(pi*phase)
 swing=.68+.42*burst
 arm=(.274+.203*swing*bob,-.389,.022+.095*burst+.059*sway,-19+17*bob+26*burst,-14,.215-.298*swing*bob,.357,.034+.139*burst-.091*bob)
 facing=0;twist=0;look=9;runarm=.42
 facing,twist,look,runarm=flow(t,beats[take])
 arm=[lerp(m,n,runarm)for m,n in zip(flow(t,blade_keys[take]),arm)]
 global headturn
 headturn=facing*rad
 k=[(0,0,.028*sway,z,tilt,twist-8*bob,look)]
 start=len(tape)
 root,h,g,u,tip,joint=human(0,k,[(0,*arm)],feet)
 B=tf(p,R)
 for key in list(tape)[start:]:tape[key]=B@tape[key]
 j0=[]
 for row in joint:
  j0.append([v for n in [0,3,6]for v in B@V(row[n:n+3])])
 return B@root,B@h,B@g,R@u,B@tip,j0


# Body weight and eye line react before the held object.
beats={
'e':[(0,18,-12,16,.54),(1.77,-11,-7,14,.49),(2.86,9,17,7,.13),(4.08,5,-17,14,.08),(4.92,-5,-34,8,0),(5.392,-6,17,2,0),(5.682,11,24,2,0),(6.41,25,-16,11,.342),(7.679,-4,-18,-2,.19),(8.445,-5,21,8,0),(9.139,4,4,11,.112),(10.09,43,28,13,.1),(10.946,19,4,11,.21),(11.678,0,-33,2,.12),(12.089,4,19,8,0),(13.623,-16,22,17,.358),(15,2,-12,13,.07)],
'f':[(0,0,4,-4,.0),(1.537,27,2,12,.52),(2.157,11,-11,17,.58),(2.713,-4,12,-4,.08),(3.35,9,17,8,.083),(4.046,0,-19,16,.089),(4.761,8,18,17,.26),(5.814,4,18,3,.448),(6.513,1,-21,7,.01),(6.931,3,17,-2,0),(7.576,-3,12,11,.241),(8.18,7,4,25,.0),(8.543,0,6,28,0),(9.078,0,-17,15,0),(9.86,0,27,18,0),(10.571,1,11,8,.3),(11.717,7,-5,3,.215),(12.044,12,-36,12,.1),(12.74,1,-9,6,.18),(14.459,11,9,9,0),(15,0,4,-4,0)],
'g':[(0,0,-7,4,0),(.519,21,-18,23,0),(1.121,-19,-12,7,.138),(2.44,24,11,14,.652),(3.265,0,-2,11,.752),(4.23,42,4,7,.794),(5.231,0,14,-21,.771),(5.897,0,11,-15,0),(6.652,0,21,2,.185),(7.625,0,-17,-4,0),(8.46,5,19,10,.18),(9.31,-2,-22,-4,.153),(9.73,2,19,-11,0),(10.77,9,9,12,.31),(11.717,15,-15,11,.24),(12.97,0,23,12,.07),(13.474,9,21,-13,0),(14.381,7,12,3,.24),(15.242,0,-16,1,.16),(16,0,-7,4,0)]}
brace=(.372,-.268,.409,91,-18,.332,.133,.386)
half=(.479,-.287,.32,43,-9,.326,.245,.24)
floor=(.281,-.473,.098,-3,-24,.48,.411,.17)
blade_keys={
'e':[A(0,idle),A(1.918,.19,-.32,.13,-14,-21,.25,.37,.16),A(3.154,ready),A(4.102,low),A(4.983,.266,-.416,.23,12,-26,.33,.31,.382),A(5.369,guard),A(5.61,brace),A(5.887,.419,-.336,.513,49,34,.11,.46,.21),A(6.391,idle),A(7.095,ready),A(7.841,half),A(8.319,.337,-.41,.433,77,-25,.365,.392,.497),A(8.814,.287,-.432,.51,113,-17,.357,.524,.21),A(9.291,high),A(9.571,half),A(10.61,ready),A(11.29,idle),A(11.69,.368,-.438,.15,14,-38,.317,.31,.28),A(11.988,.563,-.22,.256,39,9,.324,.174,.41),A(12.218,.332,-.311,.47,84,31,.156,.376,.35),A(12.61,ready),A(13.84,half),A(15,idle)],
'f':[A(0,ready),A(1.21,idle),A(2.349,idle),A(2.778,half),A(3.207,ready),A(3.856,half),A(4.338,brace),A(5.042,idle),A(6.093,ready),A(6.49,.29,-.49,.239,19,-24,.36,.45,.391),A(6.831,guard),A(7.11,brace),A(7.369,half),A(7.872,idle),A(8.177,floor),A(8.54,.424,-.487,.548,82,-26,.379,.49,.517),A(8.889,.364,-.477,.354,88,-18,.437,.48,.496),A(9.295,ready),A(9.607,.176,-.485,.213,15,-18,.287,.361,.163),A(9.861,.796,-.112,.339,7,9,.016,.519,.305),A(10.136,.414,-.29,.416,42,22,.185,.312,.479),A(10.729,low),A(11.411,half),A(11.981,floor),A(12.298,ready),A(13.065,half),A(14.398,idle),A(15,ready)],
'g':[A(0,idle),A(.65,.333,-.394,.1,-12,-8,.178,-.032,.243),A(1.399,ready),A(2.79,floor),A(3.318,.375,-.38,.364,48,-26,.264,.385,.208),A(4.517,idle),A(5.431,ready),A(5.938,half),A(6.326,guard),A(7.073,ready),A(7.693,floor),A(8.18,.17,-.465,.244,28,-31,.287,.397,.342),A(8.949,ready),A(9.393,.249,-.501,.164,1,-26,.381,.32,.241),A(9.761,.617,-.291,.328,66,16,.339,.197,.388),A(9.967,brace),A(10.37,ready),A(11.062,low),A(11.55,ready),A(12.28,.387,-.495,.311,83,-5,.2,.463,.317),A(12.701,half),A(13.297,ready),A(13.724,guard),A(14.63,half),A(15.391,ready),A(16,idle)]}
def vault(t,a,b,start,finish,h):
 v=clamp((t-a)/(b-a));return lerp(xyz(*start),xyz(*finish),v)+Z*(4*h*v*(1-v))
def exchange(t,p,g,d):
 far=None
 if take=='e':
  q=Vt(t,[(0,4.989,-.69,.252),(1.679,4.643,-.672,.324),(3.45,4.576,-.71,.353),(4.15,4.054,-.573,.293),(4.569,3.869,-.523,.22),(6.266,3.016,.132,.354),(6.473,3.204,.259,.24),(6.741,3.328,.288,.388),(8.003,3.91,.224,.38),(9.458,3.625,.084,.355),(10.616,2.73,-.426,.38),(11.29,2.671,-.623,.219),(12.92,3.079,-.932,.34),(13.238,3.347,-1.103,.221),(13.53,3.566,-.961,.412),(15,5.02,-.82,.354)])
  for l,m,b,y0,z,y2,k0 in [(4.569,5.375,6.266,(3.869,-.523,.22),(.32,-.751,1.275),(3.016,.132,.354),.357),(11.29,12,12.92,(2.671,-.623,.219),(.205,-.777,1.44),(3.079,-.932,.34),.586)]:
   if l<t<b:
    q=vault(t,l,m,y0,z,.516)if t<m else vault(t,m,b,z,y2,.36)
    q=lerp(q,g+d*k0+xyz(.223,.006,0),pulse(t,m-.155,m-.019,m+.042,m+.201))
  second=Vt(t,[(0,6.921,1.327,.291),(1.97,6.73,1.47,.377),(3.915,6.169,1.23,.387),(5.419,5.673,.965,.408),(6.614,4.76,-.73,.319),(7.233,4.353,-.766,.432),(7.928,4.077,-.567,.207),(9.74,2.372,.443,.287),(10.22,2.576,.466,.348),(11.817,4.782,.628,.312),(12.226,5.153,.846,.486),(13.595,6.779,1.221,.364),(15,7.41,.964,.372)])
  if 7.928<t<8.959:second=vault(t,7.928,8.959,(4.077,-.567,.207),(-.38,.124,.754),.941)
  if 8.959<=t<9.74:second=vault(t,8.959,9.74,(-.38,.124,.754),(2.372,.443,.287),.377)
  for k,q0,sz in [('front',q,.36),('flank',second,.347)]:
   angle=math.atan2(p.y-q0.y,p.x-q0.x)+pi
   if k=='flank':angle*=1-pulse(t,8.41,8.8,9.05,9.78)
   target(k,q0,rz(angle)@ry(.174*sin(t*5.1)),sz-.08*max(0,(.31-q0.z)*7.8),.212*abs(sin(3.873*t)))
  far=list(second)
  c=Vt(t,[(0,-7.91,-4.616,2.43),(2.21,-3.091,-10.593,2.223),(4.38,1.425,-10.2,2.628),(5.627,1.79,-9.16,1.832),(7.29,1.533,-9.193,2.495),(8.916,-.918,-7.739,3.643),(10.396,-.47,-7.733,2.897),(12.091,.732,-8.751,1.677),(13.821,1.119,-10.125,2.249),(15,1.61,-9.446,2.64)])
  a=Vt(t,[(0,-1.441,-.651,1.03),(2.123,1.665,0,.86),(4.03,2.187,.071,1.01),(5.778,1.91,-.388,.847),(7.51,1.161,-.316,.92),(8.985,.484,0,.742),(10.366,.548,0,.884),(12.386,1.365,.168,.866),(15,3.451,.25,.93)])
  return q,far,c,a,33

hide=(.188,-.422,.276,65,-44,.351,.032,.531)
kneel=(.46,-.417,.046,1,-17,.327,.344,.115)
beats.update({
'f':[(0,0,4,-4,.04),(1.568,8,-9,9,.481),(2.491,4,16,0,.08),(3.65,24,11,8,.14),(4.292,34,13,13,0),(5.912,36,14,8,.088),(6.997,-8,-16,4,0),(8.491,1,-9,9,.09),(9.732,2,-14,14,0),(10.906,3,-27,14,.012),(11.729,3,-28,18,0),(11.962,1,26,18,0),(12.547,1,22,5,.067),(13.594,4,-14,9,.131),(15,0,4,-4,.0)],
'g':[(0,0,-7,4,0),(.937,2,9,-9,.0),(1.587,14,-13,23,.052),(2.61,23,-16,12,.177),(3.94,36,13,4,0),(5.13,37,8,-16,0),(6.369,11,15,11,0),(7.614,31,17,7,0),(8.921,14,-11,12,.03),(9.734,-2,-21,13,.07),(10.14,3,10,4,0),(10.431,9,13,11,.04),(11.269,33,13,15,.071),(12.73,-9,9,14,.27),(13.806,-3,-11,9,.06),(14.927,25,-4,13,.09),(16,23,9,17,.02)],
'c':[(0,23,9,17,.02),(.928,3,-16,8,.022),(1.708,11,-11,17,.11),(2.46,17,-23,23,.06),(2.84,9,-26,28,.0),(3.126,5,25,28,.0),(3.666,2,14,18,.08),(4.376,4,-17,-7,.0),(4.687,-2,8,-4,.0),(5.185,4,3,7,.025),(6.218,3,-14,18,.074),(6.907,3,-9,14,0),(7.19,0,9,11,0),(7.68,-2,14,12,.05),(8.278,0,-14,23,.31),(8.806,-5,-23,24,0),(9.062,4,19,28,0),(9.743,-4,12,16,0),(11,0,-14,19,0)]})
blade_keys.update({
'f':[A(0,ready),A(1.462,idle),A(2.132,low),A(2.812,ready),A(3.12,half),A(4.02,hide),A(4.16,brace),A(4.65,hide),A(5.958,hide),A(6.557,ready),A(7.23,half),A(7.908,low),A(8.732,floor),A(9.771,kneel),A(10.677,ready),A(11.476,high),A(11.791,.473,-.401,.604,26,-13,.332,.448,.348),A(11.921,.67,-.096,.243,-10,13,.155,.363,.32),A(12.18,.624,.013,.139,-18,24,.119,.407,.311),A(12.777,low),A(13.444,ready),A(14.203,half),A(15,ready)],
'g':[A(0,idle),A(1.012,ready),A(1.71,guard),A(2.137,brace),A(2.846,hide),A(4.363,.348,-.443,.212,22,-39,.331,-.038,.53),A(5.714,hide),A(6.618,ready),A(7.187,hide),A(8.237,.253,-.488,.273,39,-35,.386,.114,.354),A(9.468,ready),A(9.876,.251,-.439,.227,23,-19,.418,.28,.362),A(10.079,guard),A(10.298,brace),A(10.914,hide),A(11.22,hide),A(11.462,.072,-.443,.268,86,-12,.358,.054,.513),A(11.823,.113,-.432,.361,88,-6,.336,.113,.426),A(12.147,kneel),A(13.294,floor),A(14.434,kneel),A(15.31,hide),A(16,hide)],
'c':[A(0,hide),A(.48,half),A(.908,kneel),A(1.477,floor),A(2.068,ready),A(2.735,high),A(2.947,.581,-.346,.631,43,-16,.337,.372,.296),A(3.099,.677,-.097,.243,-1,14,.203,.459,.251),A(3.272,.67,-.047,.148,-18,26,.119,.41,.311),A(3.67,low),A(4.18,ready),A(4.608,guard),A(4.854,brace),A(5.271,half),A(5.83,idle),A(6.454,ready),A(6.863,.334,-.441,.287,19,-28,.294,.41,.276),A(7.114,.524,-.25,.236,53,-11,.41,.295,.33),A(7.353,.461,-.131,.146,6,23,.341,.421,.284),A(7.733,low),A(8.392,ready),A(8.708,high),A(8.886,.487,-.41,.715,38,-27,.297,.421,.319),A(9.05,.747,-.273,.217,-24,7,.102,.54,.31),A(9.316,.631,-.061,.013,-29,36,.083,.567,.212),A(9.84,low),A(10.532,idle),A(11,.243,-.347,.111,-24,-18,.134,.345,.094)]})


def stand(t,p,h,g,d,v):
 # Fixed marks in metres. Attack aims are selected before the character clears them.
 def drive(tag,s0,s1,s2,s3,to,ramp=.21,side=.11,base=None):
  if s0<t<s3:
   u=pulse(t,s0,s1,s2,s3);a=q+xyz(-.399,-.183,-.284)if base is None else base
   lash(tag,a,lerp(a,to,u),side*(1-u),ramp*(1-u),.068)
 def wrap(tag,s0,s1,s2,s3,knot,dest):
  if s0<t<s3:
   u=pulse(t,s0,s1,s2,s3)
   lash(tag,knot,lerp(knot,dest,u),-.131*(1-u),.11*(1-u),.059)
 if take=='f':
  q=Vt(t,[(0,10.34,1.524,.68),(1.67,10.114,1.523,.745),(2.648,8.859,.504,.995),(3.811,8.328,.296,.918),(4.501,8.353,.359,.847),(5.84,8.301,.334,.916),(7.118,8.341,.282,1.038),(8.808,8.342,.201,.928),(10.863,8.216,.08,.979),(12.286,8.498,.131,.841),(13.632,8.674,.116,.914),(15,8.573,.072,.855)])
  target('boss',q,ry(.06+.069*sin(t*2)),.919,.231*pulse(t,1.87,2.578,3.476,4.027)+.24*pulse(t,6.127,6.769,8.062,9.242)+.136*pulse(t,10.829,11.616,11.87,12.61),0,True)
  # First lash stops at the face of the forward tree, with recoil.
  wall=xyz(3.981,1.397,1.077)
  drive('bark',3.524,4.148,4.434,5.385,wall,.64,-.433)
  # Ground lash reaches from below the tree into the gap just vacated by the fighter.
  drive('shut',6.883,7.713,7.935,8.637,xyz(1.644,.391,.079),.243,-.48)
  drive('brush',8.71,9.453,9.749,10.109,xyz(.658,1.577,1.489),.48,-.53)
  drive('search',10.29,11.349,11.845,12.666,xyz(1.971,1.013,.855),.19,-.26)
  drive('door',12.971,13.512,13.771,14.407,xyz(3.963,1.443,.61),.426,.729)
  cam=Vt(t,[(0,1.14,-6.59,1.617),(1.55,.46,-6.974,1.717),(2.753,3.277,-8.533,2.439),(4.328,3.74,-7.581,2.415),(6.372,4.167,-7.997,2.283),(7.762,4.32,-9.376,3.476),(9.444,3.639,-9.133,2.744),(10.694,3.761,-8.787,2.137),(11.943,1.544,-5.56,1.687),(13.17,1.549,-7.835,2.409),(15,3.347,-10.136,2.361)])
  aim=Vt(t,[(0,2.061,0,.96),(1.49,3.385,.251,1.034),(2.791,5.49,.628,.985),(4.286,5.168,1.26,.971),(6.127,5.208,1.005,1.036),(8.556,4.442,.802,.876),(10.2,4.356,.769,1.072),(11.934,2.455,1.053,.915),(13.089,3.226,.472,.956),(15,4.711,.107,.955)])
  return q,cam,aim,34
 if take=='g':
  # The single upright funnel at the old footmark will be generated later.
  cast=pulse(t,.238,1.822,4.63,6.07);shock=pulse(t,1.748,2.222,2.56,3.11)
  q=xyz(8.301+.146*shock,.072,.918+.124*cast+.026*sin(4*t))
  target('boss',q,ry(.06-.196*cast),.919,.818*cast+.192*pulse(t,6.37,6.872,7.62,8.031)+.128*pulse(t,11.63,12.389,13.207,14.513),0,True)
  drive('after',6.731,7.361,7.794,8.653,xyz(-.665,.182,1.013),.531,.644)
  drive('riposte',9.312,10.073,10.176,10.984,g+d*.411,.41,-.46)
  drive('blind',12.487,13.399,13.67,14.863,xyz(-1.037,1.182,.234),.217,-.144)
  cam=Vt(t,[(0,3.034,-12.785,1.865),(2.533,2.724,-13.312,2.921),(4.653,1.142,-13.669,3.963),(6.678,1.778,-13.327,3.761),(7.746,.518,-12.773,3.153),(9.344,.121,-10.982,2.176),(10.158,-.382,-8.263,1.767),(11.631,-1.748,-10.937,5.454),(13.604,1.719,-12.091,6.318),(16,4.381,-8.201,3.097)])
  aim=Vt(t,[(0,3.871,0,1.02),(2.764,2.798,-.209,1.35),(4.162,2.689,.065,1.635),(6.159,2.852,.144,1.11),(7.863,2.546,.12,1.159),(9.016,1.93,.117,1.018),(10.153,.298,-.203,.912),(11.183,.53,.135,1.192),(13.876,3.557,.921,.77),(16,5.062,1.026,1.01)])
  return q,cam,aim,34
 # After the wind: snag, cut, a second physical charge, a last whip, then a low finish.
 q=Vt(t,[(0,8.301,.072,.918),(.883,8.253,.112,1.028),(1.974,8.327,.129,.85),(3.174,8.614,.17,.997),(3.621,8.507,.219,.673),(4.634,4.115,-.433,1.069),(5.294,5.251,.015,.756),(5.443,5.487,.019,.662),(5.84,5.934,.097,.906),(6.582,6.51,.117,.915),(7.187,6.596,.118,.913),(8.508,6.721,.148,.951),(9.063,6.736,.103,.962),(9.53,7.087,.043,.814),(10.351,7.439,.134,.319),(11,7.426,.126,.282)])
 if 3.621<t<4.634:q=vault(t,3.621,4.634,(8.507,.219,.673),(4.115,-.433,1.069),1.163)
 if 4.634<=t<5.294:q=vault(t,4.634,5.294,(4.115,-.433,1.069),(5.251,.015,.756),.31)
 q=lerp(q,g+d*.478+xyz(.919,.098,0),pulse(t,4.482,4.594,4.661,4.856))
 fall=smooth(9.069,10.233,t)
 target('boss',q,ry(.037-.158*pulse(t,5.345,6.517,8.842,9.433)+.876*fall),.919-.611*fall,.112+.51*pulse(t,5.243,6.462,9.109,9.776)+.16*pulse(t,3.099,3.66,4.479,5.123),fall,True)
 # Tip extends past the trunk below the guard. The near end is severed and falls before the longer end retracts.
 knot=xyz(3.662,1.086,.763)
 drive('caught',.084,1.164,3.114,3.877,knot,.218,-.338)
 if .698<t<3.566:
  tip=Vt(t,[(.69,3.647,1.073,.774),(1.013,1.854,1.041,1.324),(1.511,1.599,.686,1.049),(1.912,2.217,.836,.727),(3.105,2.711,.813,.682),(3.491,2.66,.759,.048)])
  pos=lerp(knot,xyz(3.407,.968,.046),smooth(3.122,3.439,t))
  if t<1.163:pos=lerp(q+xyz(-.399,-.183,-.284),knot,smooth(.084,1.164,t))
  lash('tail',pos,tip,.052,.085,.062)
 drive('last',6.529,7.101,7.229,7.93,g+d*.355,.113,.187)
 if t>5.298:
  r=xyz(q.x-.424,-.125,.041)
  tip=q+xyz(-.289,-.189,-.013)
  link(linkage,'root',r,tip,.138,(.81,.47,.157),'taper')
  ell(linkage,'rootSpot',lerp(r,tip,.412),(.149,.157,.141),gold)
  if fall>.03:ell(linkage,'stub',xyz(6.229,-.09,.076),(.167,.146,.09),bronze)
 cam=Vt(t,[(0,4.381,-8.201,3.097),(1.336,3.944,-8.623,3.334),(2.282,2.006,-5.827,2.48),(3.131,2.565,-4.611,1.76),(3.836,4.364,-8.129,2.496),(4.644,3.121,-7.04,2.231),(5.52,2.828,-6.978,1.61),(7.241,4.266,-6.659,1.947),(8.582,4.247,-5.723,1.37),(9.528,5.737,-5.549,1.61),(11,6.009,-5.99,1.513)])
 aim=Vt(t,[(0,5.062,1.026,1.01),(1.277,4.782,.756,.811),(2.461,3.339,.409,.97),(3.17,3.25,.583,.733),(3.887,5.478,.13,1.389),(4.57,3.75,-.454,1.13),(5.973,4.414,-.326,.985),(7.312,4.833,-.226,.837),(8.953,5.816,-.13,.961),(10.871,6.108,.1,.938)])
 return q,cam,aim,33


def hollow():
 rng=random.Random(949)
 # Two usable trunks, and a band of tall ferns behind their roots.
 for j,(x,y,r)in enumerate([(-2.92,.92,.79),(-2.1,1.65,.763),(-.508,1.29,1.11),(.061,1.395,1.18),(.697,1.49,1.25),(1.281,1.486,1.239),(1.887,1.394,1.14),(2.37,1.294,.995),(3.126,2.391,.86),(3.857,2.086,.804),(4.349,1.85,.716),(3.093,-1.963,.619),(5.43,-1.923,.763),(6.65,1.856,.934),(-2.633,-1.144,.749)]):
  p=xyz(x,y,0)
  # Upright feather fronds. The broken top line keeps eye movements visible.
  for k in range(9):
   tag=f'brake{j}.{k}a';phi=spin(rng.uniform(0,1));side=rz(phi)@X
   rise=r*(.68+.32*rng.random());reach=r*(.29+.318*rng.random())
   u=side*reach+Z*rise
   p0=p+rz(k*2.44)@X*.118
   tuft(tag,wood,p0,u,u.length,r*.134,[(.173,.397,.259),(.218,.487,.324),(.235,.442,.258)][k%3])
   if k%3==0:
    for chain in range(4):
     a=.19+.157*chain
     tip=p0+u*a
     for sign in [-1,1]:tuft(tag+'leaf'+str(chain)+str(sign),wood,tip,side*.83+Z*.916+(rz(phi)@Y)*(sign*1.31),(.35-a*.167)*r,.064*r,(.278,.495,.29))
 for j,(x,y,r)in enumerate([(3.96,2.332,.38),(-1.597,1.19,.338),(2.867,1.082,.28),(-2.961,1.884,.352),(.147,1.262,.219),(3.832,1.047,.247),(6.493,2.055,.413)]):
  ell(land,'scree'+str(j),xyz(x,y,.05),(1.17*r,.791*r,.81*r),(.316,.399,.407),rz(.15*j))


take=here.name
revolve('lotus',[(-.51,.57,.54),(-.28,.86,.847),(.077,1,.99),(.43,.988,.979),(.58,.93,.914),(.46,.75,.746),(.34,.11,.115)],19,False)
if take=='d':pond()
else:ground()
hollow()
def lens(t,p):
 if take=='a':
  a=Vt(t,[(0,1.56,0,.94),(2.86,1.41,0,.91),(4.63,1.03,.0,.93),(6.85,.99,0,.86),(8.35,.615,.11,.796),(9.69,1.285,-.04,.84),(11.5,1.831,0,.85),(13.5,2.061,0,.96)])
  c=Vt(t,[(0,-.22,-6.32,1.47),(3.1,1.334,-5.72,1.134),(5.69,1.7,-5.91,1.53),(7,1.74,-5.96,2.221),(8.46,1.021,-5.35,3.098),(10.325,.87,-5.31,1.64),(13.5,1.13,-5.363,1.18)])
  return c,a,36
 if take=='b':
  a=Vt(t,[(0,2.061,0,.96),(1.617,4.013,0,1.056),(3.18,3.645,0,1),(4.247,3.481,0,.869),(5.48,2.993,0,.645),(6.55,2.994,-.06,.65),(7.934,3.233,0,.924),(9.27,5.495,0,.97),(10.52,5.428,0,.96),(11.76,4.47,0,1.044),(13.195,3.121,0,1.006),(14.5,3.011,0,1.02)])
  c=Vt(t,[(0,1.13,-5.363,1.18),(1.866,1.432,-8.16,2.23),(4.21,2.934,-8.273,2.384),(5.934,2.604,-4.914,1.683),(7.87,3.345,-5.772,1.68),(9.28,4.121,-5.625,1.168),(10.464,4.345,-6.044,1.42),(12.52,3.25,-9.885,2.434),(14.5,2.174,-10.405,1.865)])
  return c,a,35
 if take=='c':
  a=Vt(t,[(0,3.011,0,1.02),(2.75,2.893,0,1.531),(4.682,2.17,0,1.72),(6.213,2.183,0,1.67),(8.21,2.451,0,1.345),(9.61,2.534,0,1.14),(10.716,3.21,0,1.011),(12.417,5.748,-.076,.934),(13.73,6.096,.0,.88),(16,5.952,0,.82)])
  c=Vt(t,[(0,2.174,-10.405,1.865),(2.912,2.31,-10.886,2.12),(4.82,1.144,-11.644,2.64),(7.886,.565,-11.533,3.55),(9.53,1.44,-11.879,3.21),(10.94,3.637,-10.178,2.356),(12.46,4.767,-5.29,1.174),(14.26,5.123,-5.41,1.22),(16,5.84,-4.835,1.45)])
  return c,a,35
 a=Vt(t,[(0,-1.46,.32,.9),(2.71,.072,.158,.709),(4.41,1.253,-.093,.115),(6.44,3.42,.307,.185),(9.28,8.31,.521,.26),(12,11.388,.61,.444)])
 c=Vt(t,[(0,-6.123,-3.731,1.641),(2.686,-4.553,-2.469,1.905),(4.627,-3.29,-1.578,1.885),(6.522,-3.364,-.764,2.564),(9.71,-4.337,.015,4.956),(12,-4.834,.517,5.924)])
 return c,a,34
for FRAME in range(end):
 sec=FRAME/24;t=source(sec);tape={}
 p,h,g,d,v,j=body(t)if take in route else sequence(t)
 q=w=f=farScout=None

 if take=='a':q=small(t,p,g,d)
 if take=='b':
  q=boss(t)
  if take=='b':f=tether(t,q,p,g,d,j,h)

 if take in 'fgc':q,c,a,mm=stand(t,p,h,g,d,v)
 elif take=='e':q,farScout,c,a,mm=exchange(t,p,g,d)
 else:c,a,mm=lens(t,p)
 if take=='a':
  # Open the field for both lanes, then follow the change in lead.
  blend=smooth(.08,2.109,t)*(1-smooth(6.26,8.39,t))
  c=Vt(t,[(0,1.61,-9.446,2.64),(2.61,2.08,-9.17,2.573),(4.099,2.053,-8.921,2.933),(5.84,1.51,-8.97,2.3),(7.146,1.287,-8.,2.48),(8.169,.61,-6.34,3.51),(9.211,.62,-5.994,1.647),(11.912,.985,-6.67,1.571),(13.5,1.14,-6.59,1.617)])
  a=Vt(t,[(0,3.451,.25,.93),(2.85,3.14,.183,.90),(4.53,2.762,.23,.876),(5.939,2.30,.14,.903),(7.18,1.85,.075,.869),(8.34,.845,.092,.795),(9.57,1.461,-.073,.846),(12.563,2.061,0,.96),(13.5,2.061,0,.96)])
  mm=34
 if take=='b':
  w1=(smooth(.0,1.25,t)*(1-smooth(4.26,5.627,t))+smooth(6.64,8.89,t))if take=='b'else 1.
  if take=='b':
   near=pulse(t,8.034,9.245,10.996,12.74)
   out=1-smooth(0,1.306,t)
   c.y-=1.225*out;c.z+=.436*out;mm-=out
  else:near=smooth(10.396,12.295,t)
  dx=w1*(.86+.90*near)
  a.x+=dx;c.x+=dx
  c.y-=w1*(2.38-1.32*near)
  a.z-=.37*(pulse(t,1.251,2.517,6.789,8.997) if take=='c'else 0.)
 cams.append([*c,*a,mm,0.,*a]);states.append(tape)
 mid=xyz(3.051,0,.2) if take in 'bc' else xyz(3.076,0,.21)
 alt=mid+xyz(.172,-5.2,12.994) if take in 'bc' else mid+xyz(.0,-4.016,9.053)
 if take in 'efgc':
  mid=xyz(2.022 if take=='e' else 4.82 if take=='f'else 3.15 if take=='g'else 5.36,0,.5)
  alt=mid+xyz(.118,-4.45,12.091 if take!='g' else 14.12)
 over.append([*alt,*mid,34,0.,*mid])
 probe.append(dict(t=sec,source=t,base=list(p),head=list(h),hand=list(g),point=list(v),skeleton=j,foe=list(q)if q else None,flank=farScout,foot=list(f)if f else None))
(here/'poses.json').write_text(json.dumps(probe),'utf8')
(here/'keys.json').write_text(json.dumps(list(objects)))
np.save(here/'over.npy',np.asarray(over,dtype=np.float32))


# Generate editable scene. The animation records are keyed in world coordinates.
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.frame_start=1;scene.frame_end=end;scene.render.fps=fps
scene.render.resolution_x=1280;scene.render.resolution_y=720;scene.render.resolution_percentage=100
scene.render.engine='BLENDER_WORKBENCH'
sh=scene.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_cavity=True;sh.cavity_type='WORLD'
scene.world=bpy.data.worlds.new('Haze');scene.world.color=(.475,.601,.646)
scene.view_settings.view_transform='Standard'
ids={k:i for i,k in enumerate(objects)}
frames=np.zeros((end,len(ids),3,4),np.float32)
for k,m in static:frames[:,ids[k]]=np.asarray(m)[:3]
for i,s in enumerate(states):
 for k,m in s.items():frames[i,ids[k]]=np.asarray(m)[:3]
parts={};mats={};groups={};light=[];batch=[];ii=[]
def mat(c):
 if c not in mats:
  m=bpy.data.materials.new('Clay_%02d'%len(mats));m.diffuse_color=(*c[:3],1)
  m.roughness=.81;mats[c]=m
 return mats[c]
def create(k,g,c,group):
 if group not in groups:
  col=bpy.data.collections.new(group);scene.collection.children.link(col);groups[group]=col
 if (g,c)not in parts:
  verts,fac,soft=shapes[g]
  me=bpy.data.meshes.new(g);me.from_pydata(verts,[],fac);me.update()
  if soft:me.polygons.foreach_set('use_smooth',[True]*len(fac))
  me.materials.append(mat(c));me.calc_loop_triangles()
  parts[g,c]=me
 me=parts[g,c]
 ob=bpy.data.objects.new(k.split('/')[-1],me);groups[group].objects.link(ob)
 return ob
vertex=[];offset=0;cache={}
for k,(g,c,group)in objects.items():
 ob=create(k,g,c,group)
 me=ob.data
 if (g,c) not in cache:
  pts=[];index=[];vv={}
  for tri in me.loop_triangles:
   for n in tri.vertices:
    v=me.vertices[n]
    normal=tuple(v.normal)if shapes[g][2]else tuple(tri.normal)
    key=(n,normal)
    if key not in vv:
     vv[key]=len(pts)
     pts.append([*v.co,*normal,*c[:3],c[3]if len(c)>3 else 0.])
    index.append(vv[key])
  cache[g,c]=(np.array(pts,np.float32),np.array(index,np.uint32))
 pts,index=cache[g,c]
 vertex.append(np.column_stack((pts,np.full(len(pts),ids[k],np.float32))))
 ii.append(index+offset);offset+=len(pts)
fixed=dict(static)
np.save(here/'mats.npy',frames)
np.savez(here/'geometry.npz',vert=np.vstack(vertex),ind=np.concatenate(ii),cam=np.asarray(cams,np.float32),dyn=len(objects)-len(static))
(here/'camera.json').write_text(json.dumps(dict(fps=24,reels=[[1,end]],units='m',columns=['camera.xyz','target.xyz','lens_mm','roll_rad','pelvis.xyz'],frames=cams)),'utf8')
print('Exported',offset,len(ii),flush=True)
if '--draft' in sys.argv:sys.exit(0)
def key(o,track,cam=False):
 o.rotation_mode='QUATERNION'
 anim=o.animation_data_create()
 action=bpy.data.actions.new('Motion_'+o.name);anim.action=action
 qs=[];prior=None
 for frame,m in track:
  p,q,s=m.decompose()
  if prior and q.dot(prior)<0:q.negate()
  prior=q
  qs.append([frame,*p,*q,*s])
 ar=np.asarray(qs,np.float32)
 def fc(id,path,idx,col):
  f=action.fcurve_ensure_for_datablock(id,path,index=idx)
  f.keyframe_points.add(len(ar));f.keyframe_points.foreach_set('co',ar[:,[0,col]].copy().ravel())
  f.keyframe_points.foreach_set('interpolation',np.full(len(ar),1,np.int32));f.update()
 for i in range(3):
  fc(o,'location',i,1+i);fc(o,'scale',i,8+i)
 for i in range(4):fc(o,'rotation_quaternion',i,4+i)
lookup={o.name:o for o in bpy.data.objects}
for group,col in groups.items():
 keys=[k for k,(_,_,g)in objects.items()if g==group]
 for k,o in zip(keys,col.objects):
  if k in fixed:o.matrix_world=fixed[k];continue
  record=[];older=None
  for idx,frame in enumerate(states):
   if k not in frame:
    if older!=None:record.append((idx+1,compose(older.translation,I,(.00001,)*3)))
    older=None;continue
   a=frame[k]
   if older==None and idx:record.append((idx,compose(a.translation,I,(.00001,)*3)))
   record.append((idx+1,a));older=a
  if record:key(o,record)
cd=bpy.data.cameras.new('Optics 36');camera=bpy.data.objects.new('Camera | Island',cd);scene.collection.objects.link(camera);scene.camera=camera
cd.sensor_width=36;cd.clip_start=.055;cd.clip_end=340
def CM(row):
 c,a=V(row[:3]),V(row[3:6]);return tf(c,(a-c).to_track_quat('-Z','Y').to_matrix()@rz(row[7]))
key(camera,[(j+1,CM(x))for j,x in enumerate(cams)])
for i,row in enumerate(cams):cd.lens=row[6];cd.keyframe_insert(data_path='lens',frame=i+1)
for f,name in [(1+round(v*24),k) for k,v in zip(rec["shots"],rec["times"])]:
 scene.timeline_markers.new(name,frame=f)
scene.frame_set(98)
for sc in bpy.data.screens:
 for ar in sc.areas:
  if ar.type=='VIEW_3D':
   sp=ar.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.overlay.show_overlays=False
   sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True
scene['notes']='EP03 | Stunt rehearsal | body and contact points | hand spheres, 24 fps'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(here/'island.blend'),compress=True)
print('DONE',flush=True)


# -*- coding:utf-8 -*-
# Motion study 01. All lengths in metres, Z up. Camera and solid geometry are shared by the blend and the playblast.
import bpy, math, random, json, sys, os
from pathlib import Path
from mathutils import Vector as V, Matrix as M, Quaternion as Q
from math import sin,cos,sqrt,pi,atan2,exp
import numpy as np
here=Path(__file__).parent;os.chdir(here)
fps=24; end=720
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

def sword(base,S,t):
 fn=geom('01_Jian')
 steel=(.278,.382,.454);bright=(.816,.866,.912); patina=(.126,.179,.20);brass=(.68,.488,.236);old=(.36,.257,.14);leather=(.052,.064,.078)
 def pt(x=0,y=0,z=0):return base+S@xyz(x,y,z)
 def bar(k,a,b,r,c,mode='rod'):link(fn,k,pt(*a),pt(*b),r,c,mode,S@Y)
 for i,c in enumerate([patina,steel,bright]):
  for side in [-1,1]:
   for z in [-1,1]:
    n=str((i,side,z));fn('BLADE' if n=='(1, -1, 1)' else 'plane'+n,'facet'+n,c if side*z>0 or i!=1 else (.412,.524,.59),base,S)
 for key,c in zip(['guard','seal','eyelet','stone','pommel'],[old,brass,patina,jade,old]):fn(key,key,c,base,S)
 for j in [-1,1]:
  bar('ridge'+str(j),(-.871,0,j*.029),(1.039,0,j*.022),.0035,bright)
  for side in [-1,1]:
   paths=[(-1.074,.079),(-1.063,.133),(-1.007,.193),(-.957,.203),(-.946,.195)]
   for l,((x,y),(a,b)) in enumerate(zip(paths,paths[1:])):
    bar(str((j,side,l)),(x,y*side,.053*j),(a,b*side,.053*j),.007,brass)
  bar('cap'+str(j),(-1.611,0,.041*j),(-1.611,0,.049*j),.049,brass)
  bar('coin'+str(j),(-1.611,0,.049*j),(-1.611,0,.055*j),.03,jade)
 for j in [-1,1]:
  a=[pt(-1.106+.012*i,j*(.123+.075*sin(i*.21)),.026*cos(i*.24))for i in range(13)]
  strip(fn,'braid'+str(j),a,.006,brass,Y,.006)
 bar('grip',(-1.572,0,0),(-1.101,0,0),(.044,.039),leather)
 for direction in [-1,1]:
  co=[pt(-1.513+i*.334/99,.044*cos(i*.51),.040*sin(i*.51*direction))for i in range(100)]
  strip(fn,'wrap'+str(direction)+'_',co,.0057,(.122,.204,.209)if direction>0 else (.123,.15,.16),Y,.005)
 for i,(x,r,w)in enumerate([(-1.58,.057,.043),(-1.53,.047,.012),(-1.347,.046,.011),(-1.179,.046,.012),(-1.157,.059,.053)]):
  bar('ferrule'+str(i),(x,0,0),(x+w,0,0),r,brass if i!=4 else old)
  bar('lip'+str(i),(x,0,0),(x+.006,0,0),r+.004,brass)
 # A single knotted sword cord. Its weight swings through the abrupt stop.
 u=max(0,t-T);a=smooth(0,.38,u);ang=(1-a)*1.34-a*1.01*exp(-u*.83)*sin((u-.14)*8.2)
 b=pt(-1.668);q=[b]
 for i in range(9):
  g=ang+.11*sin(12*t-i*.77)*(1-a)+a*.21*cos(i*.48-t*9)*exp(-u*.9)
  dr=norm(xyz(-sin(g),-.22-.1*sin(t*9-i*.38)*(1-a),-cos(g)))
  q.append(q[-1]+dr*(.036 if i<4 else .051))
 strip(fn,'cord',q,[.008,.008,.009,.011,.021,.024,.021,.018,.012],jade,Y,.009)
 ell(fn,'cordKnot',q[3],(.019,.019,.022),brass)
def head(fn,h,R,t,demon=False):
 def pt(x,y,z):return h+R@xyz(x,y,z)
 skin=(.48,.60,.535)if demon else face;cap=silver if demon else hair
 fn('face','skull',skin,h,R,(1.09,1.14,1.01) if demon else (1,1,1))
 ell(fn,'cranium',pt(-.036,0,.049),(.111,.112,.119),cap,R)
 ell(fn,'nose',pt(.105,0,-.018),(.024,.021,.035),skin,R@ry(-.24))
 ell(fn,'tip',pt(.12,0,-.032),(.016,.022,.014),skin,R)
 ell(fn,'jaw',pt(.079,0,-.1),(.027,.043,.027),skin,R)
 link(fn,'mouth',pt(.105,-.029,-.078),pt(.105,.029,-.078),.004,ink)
 for i in [-1,1]:
  s=str(i)
  ell(fn,'ear'+s,pt(-.012,i*.101,-.014),(.022,.021,.045),skin,R@ry(-.28))
  ell(fn,'eye'+s,pt(.105,i*.044,.005),(.009,.021,.009),violet if demon else ink,R@rz(i*.32))
  link(fn,'brow'+s,pt(.119,i*.018,.019),pt(.093,i*.076,.041 if demon else .033),.011 if demon else .007,horn,'taper')
  ell(fn,'part'+s,pt(-.018,i*.095,.063),(.093,.024,.061),cap,R@ry(-.4))
  if demon:
   ell(fn,'jowl'+s,pt(.054,i*.069,-.055),(.048,.041,.064),skin,R)
   for j in range(3):link(fn,'age'+s+str(j),pt(.117-j*.004,i*.026,.047+.011*j),pt(.101-j*.005,i*.066,.052+.011*j),.002,robe)
   strip(fn,'horn'+s,[pt(-.012,.112*i,.079),pt(-.046,.156*i,.153),pt(-.122,.151*i,.21),pt(-.205,.108*i,.214)],[.038,.025,.015],horn,R@Y,.023)
   link(fn,'tooth'+s,pt(.108,i*.028,-.072),pt(.131,i*.026,-.12),.014,clay,'thorn')
 ell(fn,'knot',pt(-.10,0,.177 if demon else .121),(.109,.107,.108)if demon else (.075,.067,.081),cap,R)
 link(fn,'pin',pt(-.12,-.157,.139),pt(-.108,.155,.159),.009,trim if not demon else (.69,.5,.29))
 if not demon:
  link(fn,'hair tie',pt(-.12,0,.124),pt(-.18,0,.125),.053,clay)
# Position only. One featureless sphere, no rotating transform or moving fingers.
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

def hero(t,p,R,feet,hands,look,wind):
 fn=geom('02_Xiao')
 def pt(x,y,z):return p+R@xyz(x,y,z)
 fn('coat','coat',hem,p,R);fn('torso','chest',clay,p,R)
 fn('sash','wrap',jade,pt(0,0,.089),R)
 fn('buckle','box',(.86,.64,.32),pt(.13,0,.086),R,(.021,.093,.069))
 ell(fn,'belt drop',pt(.076,-.149,.083),(.027,.025,.052),jade,R)
 for sign in [-1,1]:
  a=pt(.012,sign*.083,.521);b=pt(.117,sign*.077,.398);c=pt(.137,-sign*.016,.292);d=pt(.11,-sign*.112,.149)
  strip(fn,'lapel'+str(sign),[a,b,c,d],[.041,.032,.027],trim if sign==1 else hem,R@Y,.013)
 link(fn,'neck',pt(0,0,.452),pt(.01,0,.6),.071,face)
 h=pt(.032,0,.663);hr=R@look
 head(fn,h,hr,t)
 pony=h+hr@xyz(-.148,0,.128)
 for j in range(3):
  a=pony;coord=[a]
  for i in range(1,9):
   w=i/8
   coord.append(a+wind*(w*(.47 if j==0 else .66+.15*j))+R@xyz(-.07*w,sin(t*6-6*w+j)*.07*w+j*.024*w,w*(.029+.119*sin(w*6-t*7+j))-.084*w))
  strip(fn,'ribbon'+str(j),coord,[(.059 if j==0 else .021)*(1-i*.1)for i in range(8)],hair if j==0 else clay,R@Y,.035 if not j else .009)
 for i in [-1,1]:
  sign=str(i)
  foot,soleR=feet[i];ankle=foot+soleR@Z*.1
  hip=p+R@xyz(-.01,i*.096,.008)
  knee=two(hip,ankle,.466,.453,lerp(xyz(1.,i*.06,0.),R@xyz(.8,i*.94,.046),smooth(1.94,2.62,t)))
  link(fn,'pants'+sign,hip,knee,(1.18,1.19),hem,'pants',R@X)
  ell(fn,'knee'+sign,knee,(.079,.079,.085),hem,R)
  link(fn,'shin'+sign,knee,ankle,(1.,1.),sole,'cuff',R@X)
  link(fn,'sock'+sign,knee,lerp(knee,ankle,.30),.079,hem,'taper',R@X)
  fn('boot'+sign,'boots',sole,foot,soleR)
  ell(fn,'shoe sole'+sign,foot+soleR@xyz(.058,0,.012),(.151,.062,.016),ink,soleR)
  shoulder=pt(.008,i*.198,.435)
  wrist,dir=hands[i]
  target=wrist+norm(dir)*.049
  pole=lerp(xyz(-1.,.10*i,-1.),R@xyz(-.51,.65*i,-1.),smooth(1.79,2.35,t))
  if t>=T:
   u=t-T
   # Move with the falling torso; lock the supporting sphere only on contact.
   reach=p+R@xyz(.012+.164*i+.05*sin(t*2.58),i*.699,.34+.135*sin(t*2.58)*i+.13*bank(T)*i)+R@norm(xyz(.1,i,-.119))*.049
   drop=shoulder+norm(xyz(.51,i*.29,-1.0))*.621
   aim=lerp(reach,drop,smooth(.00,.29,u))
   anchor=xyz(cross.x+(2.905 if i==-1 else 2.811),cross.y+(-1.108 if i==-1 else -.456),ground+(.066 if i==-1 else .151))
   aim=lerp(aim,anchor,smooth(.30,.58,u))
   target=lerp(aim,target,smooth(.795,1.18,u))
   pole=lerp(pole,xyz(-.74,i*.92,.34),pulse(u,.18,.49,.86,1.26))
  fist[i]=neutral(fn,i,shoulder,target,pole)
  ell(fn,'cap'+sign,shoulder,(.091,.084,.086),clay,R)
  # long split tails of the tunic, following wind and inertia
  a=pt(-.10,i*.107,.032);arr=[a]
  for j in range(1,7):
   w=j/6;arr.append(a+wind*(.78*w)+R@xyz(-.082*w,i*(.047+.17*w)+.043*sin(t*6-w*6)*w,-.25*w+.08*w*sin(t*5-5*w+i)))
  strip(fn,'skirt'+sign,arr,[.129,.131,.128,.12,.097,.065],clay if i==1 else hem,R@Y,.032)



rec=json.loads((here.parent/'plan.json').read_text('utf8'))[here.name];s=rec['n'];sub=rec['sub'];T=1e5
fist={};FRAME=-1;states=[];cams=[]
fn=geom('01_Terrain');fx=geom('06_Particles');props=geom('03_Prop')
sea=(.25,.49,.59);rock=(.36,.45,.5);cold=(.55,.59,.58);sand=(.65,.63,.57);fern=(.16,.56,.358);rose=(.83,.34,.22);saffron=(.88,.56,.18);lime=(.38,.62,.125)
def pill(f,k,a,b,rad,col):
 ell(f,k,(a+b)/2,(rad,rad,(b-a).length*.56),col,axis(b-a))
def disc(f,k,p,w,d,c):
 f(k,'rod',c,p,I,(w,w,d))
def debris(p,dt,mode=0):
 if not 0<=dt<1.45:return
 rng=random.Random(971)
 for j in range(37):
  a=dt-rng.uniform(0,.13)
  if a<0:continue
  v=xyz(rng.uniform(-.7,1.95),rng.uniform(-1.9,1.9),rng.uniform(.1,3.7))
  q=p+a*v-Z*4.9*a*a
  if q.z<0:continue
  r=rng.uniform(.012,.083)*(1-smooth(.69,1.45,a))
  fx('chip'+str(j),'box' if mode==0 else 'ovoid', [rock,cold,clay][j%3] if not mode else [fern,lime,jade][j%3],q,rz(j+a*3)@ry(j+a*8),(r,r*.53,r*.69))
def actor(t,p,tilt,yaw,feet,aim,off,look=.05):
 R=rz(yaw)@ry(tilt)
 hero(t,p,R,feet,{-1:(aim-X*.049,X),1:(off-Y*.049,Y)},rz(look)@ry(-tilt*.44+.10+(.195*pulse(FRAME,123,181,371,385) if rec["n"]==32 else 0)),-X*.16)
 return fist[-1]
def pad(f,k,p,r):
 ell(f,k,p,(r,r,.09*r),fern)
 for z in range(9):
  v=rz(z*pi*2/9)@X
  link(f,k+'v'+str(z),p+Z*.087*r,p+v*r*.90+Z*.045*r,.012*r,(.44,.68,.43))
def landscape():
 rng=random.Random(9)
 for k in range(50):
  u=rng.uniform(-22,39);w=rng.uniform(1.3,4.)
  ell(fn,'rock'+str(k),xyz(u,rng.uniform(10,22),.8),(w,w,rng.uniform(1.6,8)),(.35,.474,.48))
 if s<34:return
 for j in range(31):
  x=j-12
  for z,y in enumerate((4.6,7.1,-4.7)):
   a=xyz(x,y+sin(x*.77)*.8,-.55);link(fn,'post%d_%d'%(j,z),a,a+Z*(1.39+.1*cos(j)),.21,rock)
   if z==0 or j%3==0:pad(fn,'leaf%d_%d'%(j,z),a-Y*1.2+Z*.55,.58)
 for j in (-1,1):
  a=xyz(16,j*2,-.6);link(fn,'exit'+str(j),a,a+Z*5.3,.49,cold)
  disc(fn,'exitCap'+str(j),a+Z*5.2,.68,.4,rock)
 q=xyz(6,5.6,0);disc(fn,'plinth',q,1.3,.84,rock);disc(fn,'plinth2',q+Z*.47,.96,.35,clay)
 link(fn,'robe',q+Z*.63,q+Z*3.23,(.91,.43),clay,'taper')
 ell(fn,'mercy',q+Z*3.5,(.4,.395,.52),clay)
 ell(fn,'crown',q+Z*3.98,(.22,.22,.27),clay)
 for j in (-1,1):pill(fn,'hands'+str(j),q+Z*3.05+X*j*.5,q+Z*2.16-Y*.65,.25,clay)
def trees():
 rng=random.Random(4)
 if s==33:
  fn('pool','box',sea,xyz(20.75,0,-.081),I,(17,21,.19))
  for j in range(24):
   a=xyz(12.56+j//5*2.21,-4.3+(j%5)*2.19+.31*sin(j),.076)
   if j%3==0:disc(fn,'pondpost'+str(j),a,.19,1.1,rock)
   else:pad(fn,'arrival'+str(j),a,.82)
 fn('earth','box',(.49,.46,.41),xyz(0,0,-.13),I,(70,45,.24))
 for j in range(32):
  x=rng.uniform(-8,19);y=rng.uniform(3.1,10);r=rng.uniform(.18,.58)
  if not j:x=-.9;y=1.02;r=.32
  p=xyz(x,y,0)
  link(fn,'trunk'+str(j),p-Z*.5,p+Z*6,(r,r*.53),rock,'taper')
  for w in range(4):
   d=rz(w*pi*.5+.3)@X
   link(fn,'root'+str(j)+str(w),p+Z*.47,p+d*r*2.53-Z*.08,(r*.61,.04),rock,'taper')
  ell(fn,'canopy'+str(j),p+Z*5.8,(2.4,2.1,1.8),(.24,.45,.41))
 for j in range(52):
  x=rng.uniform(-4,16);y=rng.uniform(1.46,4);r=rng.uniform(.1,.54)
  ell(fn,'stone'+str(j),xyz(x,y,0),(r,.7*r,r*.66),sand)
def monster(k,p,t,r,lean,open):
 f=geom('Leaf'+str(k));col=lime if r<.5 else jade
 z=rz(.10*sin(t*1.55))@ry(lean)
 q=p+Z*r*.62
 ell(f,'bulb',q,(r*.76,r*.84,r*.59),ghost,z)
 for i in range(9):
  a=rz(i*.6981)@X
  b=z@(a*.88-Z*(.22+.127*cos(4*t-i)+open*.18))
  pill(f,'frond'+str(i),q+z@Z*r*.4,q+b*r,r*.246,col)
  link(f,'stalk'+str(i),q+b*r*.53,q+(a-Z*.78)*r*.74,.037,ink,'taper')
 for i in [-1,1]:
  if open>0:ell(f,'red'+str(i),q+z@xyz(-.706,i*.287,.015)*r,(r*.081,r*.09,r*.1*max(.05,open)),(1,.132,.043,1.),z)
  arc=q+z@xyz(0,.25*i,.41)*r
  for j in range(6):
   b=arc+z@xyz(-.08*cos(j),i*(.13-.043*j),.224-.066*j)*r
   link(f,'curl'+str(i)+str(j),arc,b,.053*(r+.27),col)
   arc=b
def ease(keys,t):
 a,z=keys[0]
 for b,w in keys[1:]:
  if t<b:return lerp(z,w,smooth(a,b,t))
  a,z=b,w
 return z
def vecs(keys,t):return ease([(a,xyz(*b))for a,b in keys],t)
def track(t):
 u0=FRAME/24.;ff=FRAME;first=rec["n"]==32
 shifted=0. if first else 6.24*(1.-smooth(290,325,ff))
 clock=t
 delta=clamp(t-23.31,0,4.5)
 t-=delta
 burst=pulse(delta,.98,1.59,1.78,2.42)
 braced=pulse(delta,1.28,2.09,2.7,3.86)
 flinch=pulse(delta,.47,1.05,1.37,1.95)
 foot={-1:xyz(-3.64,-.142,0),1:xyz(-3.35,.142,0)}
 steps=[(.34,.95,-1,-2.84,-.136),(1.04,1.65,1,-2.3,.144),(1.76,2.36,-1,-1.86,-.13),(2.4,3,1,-1.34,.146),(3.13,3.69,-1,-.94,-.147),(3.82,4.46,1,-.53,.144),(5.32,5.9,-1,-.19,-.17),(7.4,7.92,1,.17,.15),(10.28,10.7,-1,-.54,-.22),(11.53,11.93,1,-.04,.08),(12.1,12.48,-1,-.72,-.21),(14.04,14.43,1,.07,.20),(15.72,16.05,-1,.47,-.21),(16.22,16.66,1,.18,.19),(18.14,18.67,-1,.81,-.19),(19.06,19.6,1,1.19,.15),(20.9,21.4,-1,1.61,-.15),(21.66,22.16,1,1.99,.14),(24.6,24.97,-1,1.34,-.21),(25.05,25.44,1,1.71,.17),(26.25,26.66,-1,1.16,-.32),(27.25,27.65,1,1.54,.02),(29.34,29.71,-1,1.97,-.27),(29.91,30.34,1,1.58,.11),(31.67,32.07,1,1.31,.15),(32.33,32.8,-1,1.88,-.18),(33.35,33.85,1,2.12,.35),(34.35,34.7,-1,2.65,.03),(35.02,35.48,1,2.3,.37),(38.34,38.91,-1,2.69,-.3),(39.24,39.88,1,3.04,-.55),(40.05,40.64,-1,3.54,-.85),(40.82,41.45,1,4.04,-.58),(41.58,42.24,-1,4.5,-.75),(42.36,43.05,1,4.97,-.43)]
 lift=0
 for a,b,i,x,y in steps:
  u=smooth(a,b,t);z=sin(pi*u);lift+=z
  foot[i]=lerp(foot[i],xyz(x,y,0),u)+Z*.102*z
 for side,a0,b0,c0,d0 in [(-1,1.11,1.59,3.58,4.21),(1,1.61,2.21,3.13,3.64)]:
  u=pulse(delta,a0,b0,c0,d0)
  foot[side]+=xyz(-.54*u,.046*u,.114*sin(pi*u))
 if first:
  for i,aa,bb,cc,dd in [(1,521,536,555,576),(-1,527,542,563,581)]:
   v=pulse(ff,aa,bb,cc,dd)
   foot[i]+=xyz(-.16*v,.737*v,.137*sin(pi*v))
 feet={i:(v,rz(i*.23))for i,v in foot.items()}
 def wave(*times):return sum(pulse(t,*row)for row in times)
 wind=wave((14.98,15.64,15.71,16.12),(28.46,29.09,29.27,29.8),(33.38,34.2,34.28,34.84))
 cut=wave((15.78,16.12,16.43,17.65),(29.38,29.8,30.04,30.9),(34.42,34.84,35.18,36.64))
 defense=wave((10.39,10.92,11.57,12.72),(24.42,25.06,25.57,26.34))
 dodge=wave((11.54,12.15,12.42,13.64),(26,26.51,27.35,28.2),(31.22,31.89,32.54,33.38))
 guard=wave((7.36,8.76,17.06,18.43),(22.02,23.25,36.61,38.24))
 # Weight transfers precede contact, then the torso absorbs impact.
 recoil=wave((11.04,11.32,11.45,11.91),(25.1,25.33,25.39,25.88))
 launch=wave((15.16,15.65,15.71,16.13),(28.8,29.27,29.33,29.79),(33.72,34.26,34.35,34.78))
 avoid=pulse(ff,521,539,557,576) if first else 0.
 dodge+=.84*avoid
 x=(foot[-1].x+foot[1].x)*.5+.145*cut-.068*dodge-.088*recoil-.072*launch
 y=(foot[-1].y+foot[1].y)*.5+.026*sin(4*t)
 h=.917+.04*lift-.071*guard-.052*cut-.23*dodge-.054*recoil-.052*launch+.01*sin(t*3)
 p=xyz(x-.14*burst,y-.068*burst,h-.19*braced);tilt=-.41*burst+.39*braced+.082+.305*cut+.15*wind+.47*dodge+.059*defense-.196*recoil
 yaw=-.116-.54*wind+.69*cut+.28*defense+.065*sin(3.48*t)
 right=xyz(.126+.026*sin(4*t),-.296,.017+.04*sin(t*3))
 for vec,amt in [(xyz(.357,-.3,.29),guard),(xyz(.444,-.3,.435),defense),(xyz(.308,-.422,.157),dodge),(xyz(-.127,-.36,.8),wind),(xyz(.607,-.152,-.044),cut)]:right=lerp(right,vec,amt)
 left=xyz(.176-.062*sin(t*4),.266,.082+.12*guard)
 left=lerp(left,xyz(.38,.19,.447),wind+defense)
 left=lerp(left,xyz(-.242,.36,.292),cut+dodge)
 right=lerp(right,xyz(.27,-.221,.641),flinch)
 right=lerp(right,xyz(.41,-.32,.028),braced)
 left=lerp(left,xyz(.14,.13,.72),flinch)
 left=lerp(left,xyz(-.24,.37,.11),burst)
 scan=ease([(0,.26),(32,.66),(53,-.54),(85,-.24),(130,.31),(190,-.35),(213,-.34),(239,.23),(272,-.16),(307,0),(520,0),(550,-.57),(579,0),(624,.16),(669,.33),(719,-.16)],ff) if first else .125*sin(clock*2)
 yaw+=.41*scan
 if first:
  tilt+=.108*pulse(ff,137,202,240,293)
  p.z+=.017*sin(u0*4.1)
 grip=actor(clock,p,tilt,yaw,feet,p+right,p+left,scan-.09*dodge)
 def turn(base):
  return ease([(0,base),(7.36,base),(8.78,.52),(10.5,.43),(10.98,1.137),(11.52,1.31),(12.34,.17),(13.63,.32),(15.1,.42),(15.69,1.99),(16.01,-.17),(16.25,-.6),(17.61,-.18),(18.35,base),(22.05,base),(23.25,.51),(24.53,.51),(25.02,1.2),(25.54,1.44),(26.46,.22),(28.29,.35),(29.26,1.95),(29.72,-.19),(29.95,-.52),(30.8,.17),(31.73,.04),(33.39,.38),(34.28,2.03),(34.73,-.15),(34.98,-.57),(36.8,.29),(38.2,base)],t)
 angle=turn(-.595)+.04*sin(t*3)+1.17*flinch-1.17*braced
 V0=rz(.29*cut-.34*wind-.07)@ry(-angle)
 direction=V0@X
 link(props,'grip',grip-direction*.177,grip+direction*.112,.028,ink)
 link(props,'cross',grip+V0@xyz(.11,0,-.124),grip+V0@xyz(.11,0,.124),.023,saffron)
 ell(props,'pommel',grip-direction*.18,(.033,)*3,saffron)
 props('longsword','box',silver,grip+direction*.505,V0,(.792,.028,.066))
 link(props,'swordtip',grip+direction*.893,grip+direction*1.017,(.034,.001),silver,'taper')
 point=grip+direction*.726
 # Grounded opponents. Each impact is measured against the animated grip and blade.
 if first:
  # A standing leaf turns over in the slipstream. The creature isn't revealed until frame 285.
  if ff<313:
   for j in range(29):
    w=u0-j*.127
    if w<0:continue
    backwards=j in [8,9,11,14,16,21,25,28]
    b=smooth(4.16,7.45,u0-.024*j) if backwards else 0.
    # Normal drift is towards the sea (-X), amber strays travel inland (+X).
    xx=3.91-1.05*w+.2*sin(j*7)+b*(1.24*w-2.35)
    yy=.23+.54*sin(.97*j)+.21*sin(w*3+j)
    zz=max(.027,(2.07-.302*w)+.105*cos(j+4*w)+b*.072)+.23*sin(pi*b)
    if backwards and u0>7.25:
     v=smooth(7.25,9.4,u0)
     xx=lerp(xx,1.81+.34*sin(j),v);yy=lerp(yy,.07+.22*cos(j),v);zz=lerp(zz,.039,v)
    ell(fx,'leaf'+str(j),xyz(xx,yy,zz),(.13*(1.-.99*smooth(274,313,ff)),.049*(1.-.99*smooth(274,313,ff)),.013),saffron if backwards else fern,rz(w+2*j)@ry(.4*sin(w*4)))
  if 270<=ff<657:
   spawn=smooth(282,309,ff)
   fold=pulse(ff,356,381,383,389)+pulse(ff,508,526,530,534)
   r=.428*max(.013,spawn)*(1.-.975*smooth(625,655,ff))
   # Two distinct ballistic approaches and a low rebound. Hero steps out of the second line.
   def arc(a,b,t,h):u=clamp((t-a)/(b-a));return 4*h*u*(1-u)
   base=vecs([(0,(1.82,.10,-.21)),(305,(1.82,.10,0)),(358,(1.73,.06,0)),(382,(1.93,.03,-.078)),(401,(.61,-.287,.95)),(419,(2.23,.10,0)),(511,(2.12,-.46,0)),(530,(2.35,-.62,-.06)),(558,(-.80,-.72,0)),(570,(.12,-.69,0)),(585,(2.05,-.19,0)),(596,(1.95,-.18,.015)),(607,(1.11,-.13,.48)),(626,(2.45,.53,0)),(652,(2.47,.55,.02))],ff)
   base.z+=arc(383,400,ff,.81)+arc(402,419,ff,.42)+arc(530,558,ff,1.62)+arc(558,586,ff,.55)+arc(596,606,ff,.29)+arc(606,626,ff,.55)
   base=lerp(base,grip+direction*.52+xyz(.245,0,-.266),pulse(ff,396,400,402,406))
   base=lerp(base,point+xyz(.195,0,-.19),pulse(ff,603,605,607,610))
   if ff>=558 and ff<585:
    base.y-=.58*sin(pi*(ff-558)/27)
   monster(1,base,u0,r,-.12-.55*fold+.60*recoil+2.*smooth(610,631,ff),smooth(306,317,ff))
   if ff>395:debris(xyz(.74,-.11,1.48),(ff-400)/24,1)
   if ff>579:debris(xyz(1.21,-.246,.916),(ff-606)/24,1)
   if ff<361:
    for j in range(11):
     theta=2*pi*j/11;rr=.27+spawn*.42
     ell(fx,'sheath'+str(j),xyz(1.82+rr*cos(theta),.1+rr*sin(theta),.061+.073*sin(pi*spawn)),(.205,.091,.032),fern,rz(theta)@ry(.23))
  if ff>=649:
   for j in range(9):
    ell(fx,'quiet'+str(j),xyz(2.40+.26*sin(j),.48+.25*cos(j),.043),(.091,.031,.012),lime,rz(j))
 if not first:
  f=geom('Root')
  cycle=(FRAME-108)/24
  if 0<cycle<7.3:
   q=pulse(cycle,0,2.94,5.31,7.29)
   vortex=xyz(9.40-8.32*smooth(3.02,5.64,cycle),.08-.19*q,0.)
   for j in range(5):
    for ix in range(21):
     v=ix/20
     phi=1.2566*j+cycle*(5.4+.2*j)-v*8.2
     h=(.12+2.17*v)*q
     r=(.144+.461*v+.04*sin(6*cycle+v*8))*q
     a=vortex+xyz(cos(phi)*r,sin(phi)*r,h)
     if ix>0 and (ix+2*j)%7<5:link(f,'wind%d_%d'%(j,ix),last,a,(.005+.008*sin(pi*v))*q,(.44,.921,.958))
     last=a
   for i in range(64):
    phase=(cycle*(.28+(i%5)*.08)+.618*i)%1
    r=.28+1.36*(1-phase)**4+.42*phase
    ang=cycle*(4.5+.24*(i%7))+2.39*i
    r*=.82+.16*sin(i*4)
    u=vortex+xyz(cos(ang)*r,sin(ang)*r,.05+q*phase**1.8*2.47)
    ell(fx,'whorl'+str(i),u,(.077*q,.028*q,.012*q),[jade,lime,sand,cold][i%4],rz(ang+1.5)@ry(phase*4))
  if 1.48<delta<2.59:debris(xyz(1.26,-.35,.054),delta-1.48,1)
  hop=sin(pi*clamp((ff-290)/35))
  emerge=smooth(5,46,ff)
  center=xyz(3.86+shifted,.30+2.18*(1-emerge),1.65*hop-.30*(1-emerge))
  collapse=smooth(34.86,35.91,t)
  monster(2,center+xyz(.477,.48,0)*collapse+Z*.16*flinch,clock,(.85-.39*collapse)*(.39+.61*emerge),-.4*flinch+.03+.06*sin(3*t)+1.22*collapse,smooth(30,60,ff))
  for i in [-1,1]:
   tip=xyz(3.34+shifted,center.y+i*.98,.24+1.58*hop+1.12*(1-emerge))
   targets=[(19,tip),(22.4,tip),(23.68,(3.15,-.61,1.64)),(24.33,(3.28,-.49,1.94)),(25.16,(2.29,-.39,1.78)),(25.35,(2.32,-.27,1.87)),(26.22,(3.08,-.74,1.27)),(28.5,(3.01,-.68,.77)),(29.37,(2.94,-.25,.74)),(29.74,(2.82,-.3,.55)),(30.77,tip)]if i<0 else [(19,tip),(25,tip),(25.75,(3.48,.68,1.451)),(26.46,(1.57,.31,1.74)),(27,(1.11,-.45,1.77)),(28.47,tip),(30.4,tip),(31.21,(2.93,.74,1.52)),(31.97,(1.51,.01,1.77)),(32.51,(1.19,-.68,1.72)),(33.79,tip)]
   v=ease([(a,xyz(*b))for a,b in targets],t)
   if ff<325:v=lerp(tip,v,smooth(312,325,ff))
   if i<0:
    v=lerp(v,point,pulse(t,24.86,25.08,25.23,25.66))
    v=lerp(v,point,pulse(t,29.49,29.68,29.77,29.98))
   dead=smooth(29.76,30.61,t) if i<0 else collapse
   origin=center+xyz(-.12+.47*collapse,.39*i,.64-.43*collapse)
   v=lerp(v,origin+xyz(-.22,.3*i,-.19),dead)
   last=origin
   for j in range(1,18):
    u=j/17;z=lerp(origin,v,u)+xyz(-.2,i*.22,.34+.16*sin(6*t))*sin(pi*u)*(1-dead)
    link(f,'reed%d_%d'%(i,j),last,z,.057-.019*u,jade)
    last=z
   ell(f,'claw'+str(i),v,(.07,)*3,lime)
  if 325<=ff<350:debris(xyz(3.72,.16,.05),(ff-325)/24,0)
  debris(xyz(2.76,-.29,.727),t-29.708,1)
  debris(xyz(3.47,.15,.702),t-34.75,1)
 if first:
  if ff<64:
   focus=p+xyz(.38,0,.41);cam=p+xyz(2.11-.93*smooth(0,64,ff),-2.29,.91);lens=39.
  elif ff<109:
   focus=p+xyz(2.6,.21,1.33-1.03*smooth(64,109,ff));cam=p+xyz(-1.20,-.69,1.01);lens=33.
  elif ff<181:
   focus=xyz(.55+1.23*smooth(109,181,ff),.11,.82-.42*smooth(109,181,ff));cam=focus+xyz(-.45,-2.28,.352);lens=34.
  elif ff<237:
   focus=p+xyz(.066,0,.537);cam=focus+xyz(1.35,-1.03,.12);lens=49.
  elif ff<285:
   focus=xyz(.36,.11,.89);cam=focus+xyz(-1.25,-5.61,.38);lens=39.
  elif ff<345:
   focus=xyz(1.82,.01,.24);cam=focus+xyz(-1.53,-1.32,.27);lens=44.
  elif ff<383:
   focus=p+xyz(.14,-.12,.44);cam=focus+xyz(1.44,-1.82,.03);lens=37.
  elif ff<422:
   focus=xyz(.811,-.17,1.018+.18*pulse(ff,382,393,401,413));cam=focus+xyz(-.15,-4.58,.23);lens=35.
  elif ff<455:
   focus=xyz(.88,-.1,.94);cam=focus+xyz(1.79,-4.47,.99);lens=36.
  elif ff<527:
   focus=p+xyz(.14,-.18,.435);cam=focus+xyz(1.44,-1.77,.15);lens=42.
  elif ff<590:
   focus=xyz(.61,-.058,.92);cam=focus+xyz(.23,-4.45,2.02);lens=31.
  elif ff<661:
   focus=xyz(.98,.04,.83);cam=focus+xyz(.87-1.27*smooth(590,661,ff),-4.84,.49);lens=37.
  else:
   focus=p+xyz(.51,.03,.399);cam=focus+xyz(2.2,-3.6,.546);lens=43.
  hits=[400,606]
 else:
  if ff<49:
   focus=xyz(10.03,1.9-1.36*smooth(0,49,ff),.64);cam=focus+xyz(-2.88,-1.78,.11);lens=43.
  elif ff<93:
   focus=p+xyz(4.07,.353,.48);cam=p+xyz(-2.46,-1.36,.88);lens=31.
  elif ff<128:
   focus=xyz(5.63,.048,1.07);cam=focus+xyz(-1.86+.93*smooth(85,135,ff),-11.06+.72*smooth(85,135,ff),2.31-.57*smooth(85,135,ff));lens=29.
  elif ff<173:
   focus=xyz(9.63,.01,1.19);cam=focus+xyz(-2.42,-3.85,.44);lens=32.
  elif ff<232:
   focus=xyz(5.55,.02,1.3);cam=focus+xyz(-.36,-10.18,1.26);lens=29.
  elif ff<254:
   focus=p+xyz(.29,-.03,.286);cam=focus+xyz(1.38,-3.9,.093);lens=34.
  elif ff<290:
   focus=p+xyz(.051,0,.18);cam=focus+xyz(1.28,-3.35,.461);lens=33.
  elif ff<328:
   focus=xyz(5.52-2.79*smooth(290,328,ff),.12,1.23);cam=focus+xyz(-.5,-10.1+4.3*smooth(290,328,ff),.71);lens=29.
  elif ff<376:
   focus=xyz(2.48,0,1.165);cam=focus+xyz(1.27,-5.15,.46);lens=35.
  elif ff<411:
   focus=xyz(2.49,-.05,.98);cam=focus+xyz(.05,-4.05,.17);lens=32.
  elif ff<464:
   focus=xyz(2.61,-.094,.932);cam=focus+xyz(-.99,-3.68,.56);lens=34.
  elif ff<517:
   focus=xyz(2.76,-.12,1.03);cam=focus+xyz(.38,-5.08,.77);lens=35.
  elif ff<563:
   focus=xyz(2.64,-.05,.942);cam=focus+xyz(-.97,-4.87,.28);lens=37.
  elif ff<632:
   focus=xyz(3.03,-.02,1.04);cam=focus+xyz(.72-1.65*smooth(563,632,ff),-5.13,.74);lens=36.
  else:
   focus=lerp(p+xyz(.84,.03,.242),xyz(13.6,.06,.33),smooth(635,715,ff))
   cam=p+xyz(-2.82,-1.94+1.08*smooth(635,715,ff),1.48+1.462*smooth(635,715,ff));lens=30.
  hits=[238,325,355,486,578]
 for hit in hits:
  elapsed=(ff-hit)/24
  if 0<elapsed<.29:cam+=xyz(.05,-.075,.045)*sin(23*elapsed)*(1.-elapsed/.29)

 return p,cam,focus,lens
landscape()
s=33
trees()
# Layered forest floor and ferns with space left clear for the attack.
rng=random.Random(317)
joint=xyz(-2.58,2.16,-.13)
for j,tip in enumerate([xyz(-2.37,2.08,1.25),xyz(-1.53,2.05,2.61),xyz(-1.92,1.98,4.13),xyz(-1.64,2.2,5.88)]):
 link(fn,'oldwood'+str(j),joint,tip,.32-j*.043,(.236,.297,.294))
 if j==2:
  link(fn,'spur',joint,joint+xyz(1.32,.27,.93),(.20,.08),rock,'taper')
  ell(fn,'spurleaf',joint+xyz(1.53,.39,1.04),(1.06,.73,.47),(.176,.422,.324))
 joint=tip
for j in range(28):
 x=rng.uniform(-4.8,14.2);y=rng.uniform(1.51,3.67)
 if x>8 and y<2.6:continue
 for a in range(7):
  z=rz(a*.91+.36*j)@ry(-(.12+.58*rng.random()));r=rng.uniform(.12,.37)
  ell(fn,'brush%d_%d'%(j,a),xyz(x,y,.02)+z@X*r,(r,.086,.017),(.11,.37,.235) if a%2 else (.19,.51,.277),z)
for j in range(105):
 x=rng.uniform(-5.8,12.5);y=rng.uniform(-1.37,1.54)
 ell(fn,'litter'+str(j),xyz(x,y,.013),(.063,.022,.008),(.51,.417,.26) if j%2 else (.29,.39,.18),rz(j))
for FRAME in range(end):
 f=FRAME+round(rec['offset']*24);tape={}
 t=next(aa+(bb-aa)*(f-i)/(j-i) for (i,aa),(j,bb) in zip(rec['knots'],rec['knots'][1:])if i<=f<j)
 p,c,a,l=track(t)
 cams.append([*c,*a,l,0.,*p]);states.append(tape)
(here/'keys.json').write_text(json.dumps(list(objects)))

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
scene.frame_set(215)
for sc in bpy.data.screens:
 for ar in sc.areas:
  if ar.type=='VIEW_3D':
   sp=ar.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.overlay.show_overlays=False
   sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True
scene['notes']='EP03 | ep1_s33_g1 | body and contact points | hand spheres, 24 fps'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(here/'island.blend'),compress=True)
print('DONE',flush=True)


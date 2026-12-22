# -*- coding:utf-8 -*-
# Motion study 01. All lengths in metres, Z up. Camera and solid geometry are shared by the blend and the playblast.
import bpy, math, random, json, sys, os
from pathlib import Path
from mathutils import Vector as V, Matrix as M, Quaternion as Q
from math import sin,cos,sqrt,pi,atan2,exp
import numpy as np
here=Path(__file__).parent;os.chdir(here)
fps=24; end=827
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
  neutral(fn,i,shoulder,target,pole)
  ell(fn,'cap'+sign,shoulder,(.091,.084,.086),clay,R)
  # long split tails of the tunic, following wind and inertia
  a=pt(-.10,i*.107,.032);arr=[a]
  for j in range(1,7):
   w=j/6;arr.append(a+wind*(.78*w)+R@xyz(-.082*w,i*(.047+.17*w)+.043*sin(t*6-w*6)*w,-.25*w+.08*w*sin(t*5-5*w+i)))
  strip(fn,'skirt'+sign,arr,[.129,.131,.128,.12,.097,.065],clay if i==1 else hem,R@Y,.032)


# The two camera reels meet at frame 469 under the waterfall.
T=30.02
def distance(t):
 d=t-1.55
 return 4.6*t+(0 if d<=0 else 5.4*d*d/3 if d<1.5 else 5.4*(d-.75))
def flight(t):
 # cubic through the center of the free air corridor
 return xyz(distance(t), move(t,[(0,0),(5,0),(8,-.6),(10.2,0),(11.52,-1.23),(13.5,.6),(15,0),(16.7,0),(18.7,-.6),(19.64,-.08),(21.52,-5.22),(23.96,5.28),(26.33,-5.21),(27.51,-2.1),(28.13,-.33),(28.43,-.04),(28.99,2.51),(29.48,5.22),(29.85,6.01),(30.23,6.92)]),
 move(t,[(0,0),(1.4,0),(1.88,.32),(2.32,.37),(2.59,.314),(3.52,2.15),(5.38,7.65),(7.8,9.32),(9.56,9.06),(10.72,9.03),(11.63,11.24),(12.79,12.09),(14.18,11.49),(15.98,10.73),(16.4,10.5),(18.43,3.4),(19.48,3.84),(21.62,6.34),(23.93,4.12),(25.41,6.09),(26.19,5.97),(27.26,2.18),(27.95,3.98),(28.28,4.62),(29.08,2.05),(29.48,2.38),(30.02,3.31),(30.33,3.81)]))
def bank(t):
 return move(t,[(0,0),(5,0),(7.5,-.065),(10,0),(10.82,.16),(11.6,-.36),(12.6,-.18),(14.4,.11),(15.85,.06),(17,.31),(19.28,.03),(20.48,.41),(21.49,-.48),(22.64,-.12),(23.95,.54),(25.1,.06),(26.22,-.57),(27.4,-.16),(28.19,-.09),(28.94,-.38),(29.48,.42),(29.91,.33),(30.21,.18)])
def swordx(t):
 r=flight(t+.026)-flight(t-.026)
 return rz(atan2(r.y,r.x))@ry(-atan2(r.z,sqrt(r.x*r.x+r.y*r.y)))@rx(bank(t))
cross=flight(T);crossR=swordx(T)
tip=cross+crossR@xyz(1.55,0,0);handle=cross+crossR@xyz(-1.46,0,0)
ground=handle.z-2.14
def foe(t):
 return xyz(distance(t)-10.8-3.2*cos(t*.93),2.5+.84*sin(t*1.62),flight(max(5,t-.74)).z+.41+.9*sin(t*1.53)+.86*smooth(7.4,8.9,t))
def witch(t):
 fn=geom('03_Matron');p=foe(t)
 A=rz(-.22)@ry(.90+.147*sin(t*3.4))
 def pt(x,y,z):return p+A@xyz(x,y,z)
 fn('coat','coat',robe,p,A,(1.48,1.86,1.26));fn('mantle','chest',ghost,p,A,(1.78,1.74,1.48))
 fn('belt','wrap',horn,pt(0,0,.15),A,(1.85,1.86,1.74))
 h=pt(.02,0,1.02);head(fn,h,rz(-.688)@ry(.108),t,True)
 for s in [-1,1]:
  k=str(s); shoulder=pt(0,s*.297,.635)
  cast=pulse(t,8.72,9.63,9.84,10.6) if s==1 else pulse(t,12.81,13.77,14.1,14.58)
  swat=pulse(t,8.02,9.05,9.22,9.60) if s==1 else pulse(t,12.42,13.33,13.52,13.79)
  d=norm(xyz(-.44+1.54*cast+.63*swat,s*(.66-.63*cast),-.476+.239*cast+.635*swat))
  palm=shoulder+d*(.674+.11*cast)
  neutral(fn,s,shoulder,palm+norm(d)*.049,xyz(-.3,s,-.6),True)
  for i in range(5):
   coord=[h+xyz(-.063,s*.067,.069)]
   for j in range(1,7):
    q=j/6
    coord.append(h+xyz(-.06-q*(.59+.142*i),s*(.07+.16*q)+.04*sin(i+t*6-5*q)*q,.079+q*(.054+.06*i+.073*sin(t*7+i-q*4))))
   strip(fn,'mane'+k+str(i),coord,[.056,.045,.034,.023,.014,.008],silver,Y,.02)
 for i in range(10):
  a=spin(i/10);vec=xyz(0,sin(a),cos(a))
  coord=[p+vec*.169]
  for j in range(1,8):
   k=j/7;coord.append(p+xyz(-k*(1.98+.58*sin(i*4.1)),.24*k*sin(4*t-k*5),-.54*k+.28*k*sin(i+t*5-k*7))+vec*(.255+.44*k))
  strip(fn,'train'+str(i)+'_',coord,[.149,.225,.212,.174,.141,.102,.048],ghost if i%3 else robe,xyz(0,cos(a),-sin(a)),.073)
# A short approach run at 4.6 m/s with explicit world-space contacts and alternating push-off.
strikes=[-.674,-.339,-.015,.310,.622,.926,1.224,1.505,1.812,2.12]
def gait(t,leg):
 i=max(i for i in range(2,8) if strikes[i]<=t and (1 if i%2==0 else -1)==leg) if (leg==1 or t>=.310)else 1
 i=min(i,7)
 a=strikes[i]
 cycle=strikes[i+2]-a;final=i==7
 dt=t-a;end=.190 if final else .178
 step0=.253 if final else .259
 heel=.005
 if dt<=end:
  # Heel lifts around a planted toe. Keep the contact fixed, even during the final jump.
  pitch=(.94 if final else .81)*smooth(.086,end,dt)
  m=ry(pitch)
  q=xyz(distance(a)+step0+.205,leg*.094,heel)-m@xyz(.205,0,0)
  return q,m
 ph=(dt-end)/(cycle-end)
 sx=distance(a)+step0+.205*(1-cos(.81))+.10*sin(.81)-distance(a+end)
 x=move(ph,[(0,sx),(.10,-.616),(.191,-.66),(.302,-.607),(.398,-.473),(.514,-.245),(.642,.036),(.76,.303),(.862,.388),(.932,.357),(1,.259)])
 z=move(ph,[(0,.005+.205*sin(.81)+.1*cos(.81)),(.13,.339),(.295,.55),(.39,.566),(.56,.475),(.73,.29),(.865,.179),(.939,.129),(1,.105)])
 pitch=move(ph,[(0,.81),(.211,1.034),(.374,1.188),(.58,.793),(.81,.167),(.927,-.055),(1,0)])
 m=ry(pitch)
 ankle=xyz(distance(t)+x,leg*(.094+.035*sin(pi*ph)),z)
 return ankle-m@Z*.1,m
def runner(t,p,body,F,hands,look,P,R):
 k=max(i for i in range(2,8)if strikes[i]<=t)
 phase=(k-2)+(t-strikes[k])/(strikes[k+1]-strikes[k])
 # Blend out of the last opposite-arm drive into a balance reflex.
 launch=1.695
 unit=phase%1
 pre=smooth(1.265,1.6,t)
 z=move(unit,[(0,.928),(.255,.872),(.412,.902),(.59,.936),(.791,.964),(1,.928)])
 z-=pre*.037
 if t>=1.505:
  if t<=launch:
   z=move(t,[(1.505,.906),(1.544,.847),(1.602,.802),(1.632,.828),(1.661,.898),(1.695,.997),(1.745,1.15)])
  else:
   # A ballistic flight to the blade, with compression on contact.
   dt=t-launch
   z=.997+3.37*dt-4.905*dt*dt
   if t>2.265:z=move(t,[(2.265,1.324),(2.306,1.236),(2.39,1.099),(2.452,1.063),(2.565,1.093),(2.68,1.11)])
 fade=smooth(2.39,2.69,t)
 lateral=.027*cos(pi*(phase-.22))*(1-smooth(1.49,1.77,t))
 centre=lerp(xyz(distance(t),lateral,z),p,fade)
 drive=cos(pi*(phase+.071))
 twist=-.149*drive
 dip=.222+.034*cos(2*pi*(phase-.28))+.095*pre
 sway=.039*cos(pi*(phase-.44))
 a=smooth(1.534,1.814,t);b=smooth(1.83,2.58,t)
 trunk=rz(lerp(twist,-.196,a))@ry(lerp(dip,.184,a))@rx(sway*(1-a))
 trunk=lerpM(trunk,body,b)
 gaze=lerpM(rz(-twist*(1-a)*.77)@ry(-.172-.068*pre+.114*smooth(1.46,1.87,t)),look,b)
 for leg in [1,-1]:
  pos,m=gait(min(t,1.695),leg)
  # The lead knee drives upwards before the supporting foot leaves the ridge.
  if leg==1 and t>1.505:
   x=move(t,[(1.505,-.59),(1.57,-.428),(1.704,.033),(1.801,.211),(1.915,.353),(2.073,.472),(2.19,.453),(2.28,.396)])
   up=move(t,[(1.505,.395),(1.55,.317),(1.653,.396),(1.73,.469),(1.859,.553),(1.965,.584),(2.116,.66),(2.265,.771)])
   m=ry(move(t,[(1.505,1.18),(1.69,.798),(1.828,.458),(1.981,.304),(2.185,.01),(2.292,0)]))
   pos=xyz(distance(t)+x,.119,z-up)-m@Z*.1
   full=smooth(2.161,2.294,t)
  elif leg==-1 and t>launch:
   x=move(t,[(launch,-.455),(1.764,-.584),(1.864,-.598),(1.99,-.565),(2.139,-.504),(2.349,-.363)])
   up=move(t,[(launch,.768),(1.77,.634),(1.926,.416),(2.058,.437),(2.196,.572),(2.361,.65)])
   m=ry(move(t,[(launch,.94),(1.805,1.076),(1.954,1.105),(2.167,.529),(2.377,0)]))
   pos=xyz(distance(t)+x,-.12,z-up)-m@Z*.1
   full=smooth(2.085,2.378,t)
  else:full=0.
  rf=lerpM(m,F[leg][1],full)
  q=lerp(pos,F[leg][0],full)
  # During aerial recovery, keep the landing foot inside a reachable leg arc.
  if 1.75<t<2.29 and leg==1:
   hip=centre+trunk@xyz(-.01,leg*.096,.008)
   dv=q+rf@Z*.1-hip
   if dv.length>.912:q=hip+norm(dv)*.912-rf@Z*.1
  F[leg]=(q,rf)
  shoulder=centre+trunk@xyz(.008,leg*.198,.435)
  angle=lerp(-.253-.79*leg*cos(pi*(phase+.086)),-.175-.95*leg,smooth(1.555,1.799,t))
  bend=1.52+.204*max(0.,sin(angle))-.12*max(0.,-sin(angle))
  upper=norm(xyz(sin(angle),leg*.173,-cos(angle)))
  fore=norm(xyz(sin(angle+bend),-leg*.045,-cos(angle+bend)))
  aim=shoulder+upper*.302+fore*.333
  opent=smooth(1.797,2.437,t)
  target=lerp(aim,hands[leg][0]+norm(hands[leg][1])*.049,opent)
  hands[leg]=(target,xyz())
 return centre,trunk,F,hands,gaze


def play(t):
 fn=geom('05_Trail')
 z=min(t,T)
 P=flight(z);R=swordx(z)
 if t<2.28:
  # Stay visibly behind the trailing foot until the jump. Catch up under both boots at the apex.
  off=move(t,[(0,-4.53),(.81,-3.32),(1.42,-2.797),(1.685,-2.614),(1.793,-2.485),(1.866,-2.168),(1.94,-1.49),(2.032,-.545),(2.10,-.124),(2.161,-.011),(2.212,0),(2.28,0)])
  low=move(t,[(0,.279),(1.12,.191),(1.41,.154),(1.77,.129),(1.882,.141),(2.03,.239),(2.2,.351)])
  P=xyz(P.x+off,P.y-.29*(1-smooth(1.817,2.16,t)),lerp(low,P.z,smooth(2.01,2.154,t)))
  R=lerpM(ry(-.014),R,smooth(1.976,2.144,t))
 sword(P,R,t)
 # Feet target blade independently. Knee flex and torso counterbank do not move either sole.
 lean=pulse(t,1.36,1.67,1.69,1.96)*.2+pulse(t,2.32,2.60,2.71,3.32)*.23+pulse(t,10.45,11.16,11.74,12.38)*.18+pulse(t,16.01,16.99,19.1,19.82)*.22+pulse(t,26,26.81,27.33,27.95)*.324+pulse(t,28.17,28.71,29.23,29.88)*.34
 bounce=sin(t*2.8)*.017
 F={s:(P+R@xyz(.396 if s==1 else -.344,-.01*s,.028),R@rz(.05 if s==1 else -.59)) for s in [-1,1]}
 p=P+R@xyz(-.025-.035*lean,.025,.862-lean*.665+bounce)
 body=R@rz(-.29)@ry(.22+lean*.89)@rx(-.33*bank(z))
 look=rz(.23+.28*sin(t*2.34)*pulse(t,20,20.7,26.4,27.31))@ry(-.215-lean*.54)
 back=pulse(t,6.46,7.35,9.62,10.48)
 body=body@rz(-.62*back)
 scout=pulse(t,19.36,20.46,27.9,29.91)
 look=rz(.27-1.24*back+scout*(.325*sin(t*1.32+.78)+.21*sin(t*3.16)))@ry(-.24-.38*lean-.21*pulse(t,27.23,27.98,28.18,28.98))
 sway=sin(t*2.58)
 hints={s:(xyz(.012+.164*s+.05*sway,s*(.699-.21*lean),.34+.135*sway*s+.13*bank(z)*s),xyz(.1,s,-.119)) for s in [-1,1]}
 hands={s:(p+body@a,body@b)for s,(a,b)in hints.items()}
 wind=norm(xyz(-1,-.27*sin(t*2),-.04+.119*sin(t*2.66)))
 if t<2.69:
  p,body,F,hands,look=runner(t,p,body,F,hands,look,P,R)
 if t>=T:
  u=t-T;k=smooth(0,.56,u);brace=smooth(.29,.63,u)
  # Momentum across the ledge, recover under the hilt in two steps.
  local=[(0,xyz()),(.18,xyz(1.16,-.32,.06)),(.43,xyz(2.04,-.75,-.92)),(.61,xyz(2.28,-.94,ground-cross.z-.26)),(.8,xyz(2.34,-1.1,ground-cross.z-.31)),(1.22,xyz(2.02,-1.19,ground-cross.z-.056)),(1.61,xyz(1.35,-1.3,ground-cross.z+.07)),(2.04,xyz(.50,-1.34,ground-cross.z+.10)),(2.57,xyz(-.438,-1.37,ground-cross.z+.1)),(3.15,xyz(-1.057,-1.27,ground-cross.z+.12)),(3.77,xyz(-1.089,-1.203,ground-cross.z+.164)),(4.6,xyz(-1.112,-1.19,ground-cross.z+.17))]
  p=lerp(p,cross+move(u,local)+Z*.831,clamp(u/.12))
  ang=move(u,[(0,.04),(.56,.33),(.93,1.22),(1.4,2.94),(2.35,3.08),(3.27,2.13),(4.6,2.18)])
  pitch=move(u,[(0,.09),(.43,1.02),(.67,1.32),(1.1,.51),(1.5,.26),(2.77,.08),(3.44,-.084),(4.52,-.126)])
  body=lerpM(R@rz(-.3)@ry(.2),rz(ang)@ry(pitch),smooth(0,.34,u))
  wind=norm(xyz(-1+1.06*brace,-.23,-2*brace))
  look=ry(-.36-.47*smooth(.54,1.65,u))
  for s in [-1,1]:
   f=F[s][0]
   keys=([(0,.38),(.54,2.49),(1.0,2.49),(1.43,1.16),(1.92,1.16),(2.32,-.19),(2.58,-.19),(3.1,-1.02),(4.6,-1.02)]if s==1 else [(0,-.4),(.57,1.85),(1.55,1.85),(1.96,.38),(2.47,.38),(2.84,-.955),(4.6,-.955)])
   fx=move(u,keys)
   stepz=max([.181*sin(pi*clamp((u-a)/(b-a))) for (a,c),(b,d) in zip(keys[1:],keys[2:])if abs(c-d)>.04])
   heel=.093*smooth(3.04,3.78,u)
   foot=xyz(cross.x+fx,cross.y-1.19-s*.166,ground+stepz+heel)
   F[s]=(lerp(f,foot,k),lerpM(F[s][1],rz(ang)@ry(7.5*heel),k))
   a=p+body@xyz(.21,s*.313,-.044)
   a=lerp(a,xyz(cross.x+2.93,cross.y-.98+.3*s,ground+.085),pulse(u,.17,.6,.77,1.14))
   w=smooth(1.87,3.37,u)
   # left hand finds wall, right hand reaches a palm short of pommel
   a=lerp(a,(handle+xyz(.24,-.324,-.287+.059*sin(u*5))) if s<0 else p+body@xyz(.506,.37,.53),w)
   hands[s]=(lerp(hands[s][0],a,smooth(.0,.285,u)),norm(lerp(body@xyz(.34,s*.39,-.74),handle-a,w)) if s<0 else body@xyz(.13,.5,-.35))
 hero(t,p,body,F,hands,look,wind)
 if 4.2<t<18.55:witch(t)
 if t>2.65 and t<T:
  for i in range(2):
   pts=[flight(t-j*.049)+swordx(t-j*.049)@xyz(-1.079,(.128+sin(j*.4)*.037)*(-1 if i==0 else 1),.02)for j in range(9)]
   strip(fn,'slip'+str(i)+'_',pts,[.012*(1-j/9)for j in range(8)],fu,Z,.008)
 return p,body
def lerpM(a,b,t):return a.to_quaternion().slerp(b.to_quaternion(),t).to_matrix()


def cam(t):
 # One continuous tracked camera. Left and right reels share phase and camera velocity.
 r=flight(min(t,T))
 keys=[
 (0, (.85,-3.52,.77),(-.39,0,.85),34),
 (.60, (1.53,-3.79,.75),(-.97,0,.68),36),
 (1.38, (.42,-5.17,1.03),(-.57,0,1.03),35),
 (1.99,(-.5,-5.49,.87),(-.115,0,1.28),34),
 (2.77,(-1.96,-5.51,.97),(.516,0,.91),34),
 (3.62,(-4.5,-6.56,2.38),(.49,0,.52),33),
 (5.11,(-7.41,-11.44,6.24),(1.4,0,-.58),32),
 (6.2,(-1.28,-7.34,2.74),(-.83,0,.86),32),
 (7.12,(1.88,-3.39,1.95),(-.61,.05,1.34),41),
 (7.66,(1.55,-2.90,1.68),(-2.36,.75,1.47),39),
 (8.21,(-1.94,-4.4,1.91),(-7.72,2.12,1.28),36),
 (8.93,(-5.72,-2.41,2.67),(-8.68,2.51,1.26),43),
 (9.46,(-5.36,-1.28,2.83),(-7.93,2.87,1.34),48),
 (9.97,(-6.26,-2.67,2.54),(-6.54,2.58,1.12),42),
 (10.65,(-5.27,-7.71,2.2),(-3.32,1.13,.68),33),
 (11.51,(-1.35,-9.61,.18),(-.89,-.15,-.17),36),
 (12.44,(-3.95,-14.63,2.52),(-5.8,1.8,.78),32),
 (13.59,(-6.63,-18.57,3.88),(-6.94,1.67,1.08),32),
 (14.46,(-2.48,-19.62,5.74),(-1.19,.5,1.92),32),
 (15.53,(-2.63,-19.55,5.14),(6.93,0,2.52),31),
 (16.23,(-4.62,-19.66,3.37),(8.57,0,1.14),32),
 (17.02,(-6.18,-16.49,1.45),(5.9,0,-.94),32),
 (18.13,(-6.77,-7.08,2.12),(1.43,0,1.07),31),
 (18.97,(-5.62,-2.15,1.75),(.73,0,.84),30),
 (19.5,(-5.13,-.88,1.95),(1.73,0,1.12),28),
 (20.32,(-5.72,.38,2.21),(1.01,-.22,.59),30),
 (21.31,(-6.62,-.63,3.17),(1.34,.47,.35),33),
 (22.09,(-6.32,-2.28,3.72),(.83,.78,.27),33),
 (23.22,(-5.05,-1.23,2.23),(.74,.12,.72),28),
 (24.16,(-5.44,.43,1.72),(.27,-.65,.89),33),
 (25.36,(-6.42,2.88,4.1),(.87,-.53,.25),32),
 (26.48,(-5.75,-1.11,1.96),(1.49,.27,.87),28),
 (27.38,(-4.34,-2.45,1.11),(1.36,1.08,.84),27),
 (28.02,(-4.8,-3.18,1.71),(1.84,.11,1.18),27),
 (28.51,(-6.44,-4.09,4.74),(2.08,-.11,1.77),27),
 (29.09,(-7.47,-2.31,6.93),(.59,-.94,1.32),32),
 (29.44,(-6.74,-3.14,6.02),(.71,-.66,1.08),32),
 (29.78,(-4.61,-6.41,3.38),(.82,.18,.86),34),
 (30.0,(-2.82,-7.39,1.9),(.71,.24,.55),37),
 (30.43,(-.84,-7.75,1.62),(1.36,-.33,-.18),39),
 (30.88,(1.36,-7.88,1.14),(1.74,-.327,-.67),39),
 (31.64,(3.04,-6.5,.74),(.67,-.77,-.49),40),
 (32.62,(2.81,-5.26,.27),(-.406,-.759,-.43),43),
 (33.42,(1.49,-3.74,-.12),(-1.067,-.91,-.27),51),
 (34.5,(.02,-2.45,.245),(-1.275,-.85,-.318),47)]
 a=move(t,[(j,V(c))for j,c,_,_ in keys])
 q=move(t,[(j,V(c))for j,_,c,_ in keys])
 l=move(t,[(j,n)for j,_,_,n in keys])
 # ease absolute velocity into the crash instead of locking the camera to a stopped sword
 if 29.7<t<30.43:
  h=.34;t0=T-h;u=clamp((t-t0)/(2*h))
  r.x=distance(t0)+10*h*(2*u-u*u)
  r.y=flight(t0).y+(cross.y-flight(t0).y)*(2*u-u*u)
  r.z=flight(t0).z+(cross.z-flight(t0).z)*(2*u-u*u)
 sh=sum(exp(-max(0,t-hit)*10)*int(t>hit)*f for hit,f in [(2.56,.026),(16.13,.11),(29.2,.07),(30.00,.112),(30.62,.065)])
 pos=r+a;aim=r+q
 focus=pulse(t,7.84,8.78,9.69,10.27)
 center=foe(t)+xyz(.68,-.122,.62)
 aim=lerp(aim,center,focus)
 if 9.62<t<11.42:
  path=lerp(foe(9.54)+xyz(1.39,.21,.25),flight(11.41)+xyz(0,.08,-1.77),clamp((t-9.54)/1.87))
  aim=lerp(aim,path,pulse(t,9.62,10.19,10.43,11.31)*.92)
 # follow from behind with quiet tilt compensation
 aim.z-=.226*pulse(t,20.11,21.1,24.8,26.15)
 aim.z-=.16*pulse(t,27.83,28.28,28.45,29.01)
 aim.z+=.37*pulse(t,26.14,26.68,27.01,27.33)
 aim.z-=.55*pulse(t,30.12,30.67,31.1,31.86)
 aim+=xyz(0,sh*sin(71*t),sh*cos(t*92))
 roll=-bank(t)*.182*pulse(t,12,19,29.55,30.5)+.009*sin(t*3.1)
 return pos,aim,l,roll
def crag(seed,mode=0):
 rng=random.Random(4362+seed)
 v=[];f=[];n=16
 rings=[(0,1.1),(.28,.98),(.55,.91),(.68,.864),(.772,.84),(.82,.796),(.89,.78),(.91,.74),(.977,.61),(1.,.42)]if mode==0 else [(-.87,.38),(-.55,.88),(.11,1.),(.62,.73),(.94,.35)]
 radii=[rng.uniform(.73,1.09)for _ in range(n)]
 for j,(z,rad) in enumerate(rings):
  for i in range(n):
   a=spin(i/n);b=rad*radii[i]*rng.uniform(.884,1.148)
   v.append((cos(a)*b+.174*sin(5*z+seed),sin(a)*b+.116*cos(z*5+seed),z+rng.uniform(-.033,.033)*(.31 if j==len(rings)-1 else 1.)))
   if j:
    a=n*(j-1)+i;c=n*(j-1)+(i+1)%n
    f.extend([(a,c,c+n),(a,c+n,a+n)])
 f.append(tuple(range(n-1,-1,-1)));f.append(tuple(range(len(v)-n,len(v))))
 addmesh('rock'+str(seed),v,f)
def mountains():
 rng=random.Random(455);u=rng.uniform
 env=geom('10_Valley');inn=geom('11_Grotto')
 for i in range(18):crag(i,0 if i<10 else 1)
 stone=(.226,.31,.356);peak=(.314,.403,.437)
 def tint(c,t):return tuple(q*t for q in c)
 def tree(p,h):
  r=rz(u(-.4,.4))@ry(u(-.27,.27))
  link(env,'treeStem'+str(p),p,p+r@Z*h,.039*h,(.15,.24,.253),'taper')
  for j in range(6):
   a=j*2.4;b=p+r@Z*h*(.52+.08*j);c=b+h*xyz(.243*cos(a),.197*sin(a),.068)*(.97-j*.09)
   link(env,'branch'+str(p)+str(j),b,c,.017*h,ink,'taper')
   env('mistPine'+str(p)+str(j),'rock'+str(rng.randrange(10,18)),tint((.115,.23,.224),u(.77,1.14)),c,rz(a),(h*.24,h*.18,h*.078))
 def tower(name,x,y,z,rad,height,fn=env,trees=False):
  n=str(name);c=peak if fn==env else stone
  fn(n,'rock'+str(rng.randrange(10)),tint(c,u(.73,1.16)),xyz(x,y,z-height),rz(u(-.3,.3)),(rad,rad*u(.84,1.2),height))
  for j in range(4):
   a=spin(j/4)+.13;h=height*u(.572,.973)
   p=xyz(x+.63*rad*cos(a),y+.64*rad*sin(a),z-height)
   fn(n+' shard'+str(j),'rock'+str(rng.randrange(10)),tint(c,u(.73,1.21)),p,rz(a),(.46*rad,.46*rad,h))
  if trees:tree(xyz(x,y,z-.28),max(1.45,min(rad*.68,4.05)))
 for i in range(78):
  x=u(4,264);y=u(27,160);r=u(5,20);z=u(-26,7)+.128*y
  tower('ridge'+str(i),x,y,z,r,z+81,trees=i<16)
 for i in range(46):
  x=u(28,182);y=u(-58,20);r=u(2,7.5);z=u(-47,-7)
  tower('gulf'+str(i),x,y,z,r,z+66)
 for i,x in enumerate([39,58,85,113,128,155]):
  tower('parallax'+str(i),x,20 if i%2 else 13,[2,15,8,11,17,6][i],4.23,71,trees=True)
 ledge=distance(2.73)
 env('takeoff','box',(.393,.497,.513),xyz(ledge-12,0,-.414),I,(24,6.72,.83))
 tower('start',ledge-7,.31,-.28,8.63,74)
 for i in range(32):
  env('crust'+str(i),'rock'+str(rng.randrange(10,18)),peak,xyz(u(-3,ledge-.69),u(2.09,3.35)*(-1 if i%2 else 1),-.227),rz(u(-3,3)),(u(.3,1.1),u(.2,.7),u(.07,.41)))
 for i in range(10):tree(xyz(u(-4,ledge-1),u(2.52,3.1),-.1),u(2.64,6))
 # deep cave extends from the waterfall. No slab below the rider.
 e=distance(19.5)-5.13
 for i in range(15):
  x=e+5+i*9.65
  for sgn in [-1,1]:
   y=sgn*u(21.7,29)
   tower('caveWall'+str(i)+'_'+str(sgn),x,y,u(30,44),u(7.1,11.1),116,inn)
  inn('ceiling'+str(i),'rock'+str(10+i%8),(.117,.176,.211),xyz(x,0,u(29,37)),rz(u(-.26,.26)),(10.,29.,10.6))
 for i in range(38):
  x=u(e+4,310);y=u(-14,15);h=u(3.93,12.17)
  inn('stalactite'+str(i),'rock'+str(i%10),stone,xyz(x,y,27),rx(pi),(u(.51,2.96),u(.74,3.26),h))
 for i in range(52):
  x=u(e-4,319);y=u(-23,21);r=u(1.24,4.93);top=u(-47,-11)
  tower('depth'+str(i),x,y,top,r,top+69,inn)
 for i,(t,y,z,r)in enumerate([(21.41,.71,16.87,3.91),(23.91,-.61,18.3,4.357),(26.21,.82,15.21,4.1)]):
  tower('slalom'+str(i),distance(t),y,z,r,76,inn)
  inn('cap'+str(i),'rock'+str(11+i),stone,xyz(distance(t),y,z-1.86),rz(.26),(r*.772,r*.672,2.8))
 for i in range(5):
  h=[16.6,18.51,18.82,18.13,16.66][i]
  inn('teeth'+str(i),'rock'+str(10+i%8),stone,xyz(distance(27.49),-5.8+2.25*i,17.3),rx(pi),(2.7,2.02,7.2))
  inn('fang'+str(i),'thorn',stone,xyz(distance(27.51),-5.8+2.25*i,24.9-.5*h),rx(pi),(3.1,2.14,h))
 # entrance cliff. Shadowed throat under an overhanging bridge, with central break at impact.
 for i,y in enumerate([-18,-11,11,18]):tower('gateway'+str(i),e+4,y,31,6.38,96,inn)
 inn('lintel','rock14',stone,xyz(e+5,0,23.11),I,(8.64,16.12,12))
 for i in range(8):
  inn('arch'+str(i),'rock'+str(10+i),tint(stone,.82+u(-.1,.16)),xyz(e+4+i*.8,(-1 if i%2 else 1)*7.23,11.93),I,(5.83,3.51,5.63))
 # Back wall parallel to exit line. The tip intersects only the lip, never a full forward roadblock.
 inn('wall','box',(.191,.267,.285),xyz(tip.x+1,tip.y+6.78,-13),I,(21,10,65))
 for j in range(31):
  tower('beyond'+str(j),u(310,365),u(-34,42),u(12,51),u(5,10),83,inn)
 for j in range(38):
  inn('rift'+str(j),'rock'+str(rng.randrange(10,18)),tint(stone,u(.62,1.4)),xyz(tip.x+u(-6.7,8.7),tip.y+u(1.57,2.64),tip.z+u(-5.,8.1)),rx(.24)@rz(.12),(u(.8,2.),1.9,u(.7,4.74)))
 for q in range(9):
  a=spin(q/9)
  inn('crack'+str(q),'rock'+str(10+q%8),tint(stone,u(.71,1.3)),tip+xyz(cos(a)*1.52,.87,sin(a)*1.22),ry(-a)@rz(.05),(1.84,1.11,.74))
 for q in range(6):
  a=spin(q/6)+.4
  link(inn,'seam'+str(q),tip-xyz(.17,.21,0),tip+xyz(cos(a)*u(.32,.68),-.17,sin(a)*.6),.016,ink,'thorn')
 inn('impact','rock15',tint(stone,1.04),tip+xyz(.1,.46,.35),ry(.32),(1.16,.81,1.15))
 for i in range(19):
  inn('fracture'+str(i),'rock'+str(rng.randrange(10,18)),tint(stone,u(.69,1.04)),xyz(tip.x+u(-7.4,10.9),tip.y+u(1.5,2.13),tip.z+u(-8,12)),rz(.22),(u(1.,2.4),1.91,u(2,7.5)))
 inn('shelf','box',(.33,.396,.412),xyz(cross.x+1,cross.y-.15,ground-.593),I,(9.89,6.84,1.18))
 for j in range(33):
  inn('lip'+str(j),'rock'+str(10+j%8),tint(stone,u(.8,1.21)),xyz(cross.x+u(-3.8,5.67),cross.y+u(-3.48,-2.04),ground-.56),rz(j),(1.12,.83,.62))
 for i in range(18):
  inn('scree'+str(i),'rock'+str(10+i%8),stone,xyz(cross.x+u(-3.7,6),cross.y-3.343,ground-.83),rz(u(-2,2)),(u(.49,1.36),u(.42,1.11),u(.34,.861)))
 tower('base',cross.x+1,cross.y,ground-.79,6.78,64,inn)
 inn('floor','box',(.086,.224,.26),xyz(256,0,-58),I,(190,88,1))
 # distant cataracts establish vertical scale
 for j in range(10):
  x=e+u(8,132);y=u(12.1,17.11)
  for i in range(8):
   a=xyz(x+u(-1.5,1.5),y,17+u(2,5))
   link(inn,'stream'+str(j)+'_'+str(i),a,a+xyz(.4,-2,-84),u(.024,.27),(.49,.638,.69),'taper')
 return e


def fx(t):
 fn=geom('04_Force');rng=random.Random(264);u=rng.uniform
 for n,(a,b,p)in enumerate([(9.54,11.41,flight(11.41)+xyz(0,.08,-2.20)),(13.59,16.06,xyz(entrance-3.,1.,12.37))]):
  origin=foe(a)+xyz(1.39,.21 if not n else -.49,.25)
  def at(q):
   h=(q-a)/(b-a)
   return lerp(origin,p,h)+Z*((-1.56 if n==0 else 3.38)*sin(pi*h))
  if a-.76<t<b+.25:
   strength=smooth(a-.76,a,t)*(1-smooth(b,b+.25,t))
   g=at(max(a,t));radius=(.105+.78*smooth(a,a+.44,t))*strength
   if a-.76<t<a:
    joint=tape['03_Matron/ball_dark'+('1' if n==0 else '-1')].translation
    g=lerp(joint+X*.087,origin,smooth(a-.13,a,t))
   ell(fn,'focus',g,(radius*.26,radius*.29,radius*.34),spell)
   for j in range(3):
    co=[g+xyz(-.12*j*(q/8)**2,(q/8)*radius*(1.53+.45*j),cos(q*.26)*radius*.845-.22*j)for q in range(-8,9)]
    strip(fn,'ripple'+str(j)+'_',co,[radius*(.055 if not j else .019)*(.24+sin((i+.5)*pi/16))for i in range(16)],spell if j==0 else violet,Z,.027)
   if t>a:
    for j in range(4):
     co=[at(max(t-i*.043,a))+xyz(0,(j-1.5)*.186*sin(i*.27),.22*sin(t*14-i*.41+j)*sin(i*.26))*smooth(a,a+.41,t) for i in range(12)]
     strip(fn,'bolt'+str(j)+'_',co,[.029*(1-i/12)*strength for i in range(11)],violet,Z,.021)
 # rocks in the first overhang and flying fragments at strike
 if t<20.4:
  for j in range(36):
   a=max(0,t-16.047-u(0,.22));d=u(.67,1.94)
   p=xyz(entrance-1.41+u(-1.71,2.58),u(-3.38,4.55),u(11.34,15.68))
   v=xyz(u(-3.5,3.1),(-1 if p.y<0 else 1)*u(2.44,5.1),u(.52,3.74))
   p=p+v*a-Z*(a*a*4.9)
   fn('broken'+str(j),'rock'+str(10+j%8),(.302,.37,.403),p,rx(a*u(-2.2,2.73))@rz(j),(d,1.42*d,d))
  # waterfall as fine silver strands with a soft flash at camera crossing
  if t>12.5:
   for i in range(94):
    x=entrance+u(-.36,.34);y=u(-5.7,5.8);z=15-((20*t+u(0,48))%48)
    link(fn,'water'+str(i),xyz(x,y,z),xyz(x-.43,y,z-7.23),u(.011,.077),(.65,.79,.824),'taper')
 if t>26.58:
  m=t-29.09;z=4.53-10.4*m-4.905*m*m
  for i in range(18):
   k=1.89 if i==0 else u(.21,.83)
   p=xyz(distance(29.08)-1.74*m,-.42-.54*m,z)
   if i:p+=xyz(u(-2.11,2.1),u(-1.63,1.36),u(-1.48,3.18))
   fn('stone'+str(i),'rock'+str(10+i%8),(.385,.441,.446),p,rx(-1.51*m)@ry(.873*m+i),(k*1.41,k,k*1.05))
 for i in range(100):
  a=t-16.026 if t<24 else t-30.022
  if -.04<a<1.03:
   a-=u(-.03,.144)
   if not .0<a<.69:continue
   v=xyz(u(-3.6,3.74),u(-6.7,1.4),u(-3.1,5.6))*(2.94 if t<24 else .71)
   p=(xyz(entrance-3,1,12.37)if t<24 else tip)+v*a-4.91*a*a*Z
   link(fn,'flash'+str(i),p,p+v*.026,u(.007,.024),gold if t>24 else spell,'taper')
FRAME=-1
entrance=mountains();states=[];cams=[]
print('Geometry',len(static),flush=True)
for FRAME in range(end):
 t=FRAME/24;tape={}
 p,_=play(t);fx(t)
 c,a,l,b=cam(t)
 cams.append([*c,*a,l,b,*p])
 states.append(tape)
print('Animation',len(objects),flush=True);(here/'keys.json').write_text(json.dumps(list(objects)))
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
(here/'camera.json').write_text(json.dumps(dict(fps=24,reels=[[1,468],[469,827]],units='m',columns=['camera.xyz','target.xyz','lens_mm','roll_rad','pelvis.xyz'],frames=cams)),'utf8')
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
cd=bpy.data.cameras.new('Optics 36');camera=bpy.data.objects.new('Camera | Through water',cd);scene.collection.objects.link(camera);scene.camera=camera
cd.sensor_width=36;cd.clip_start=.055;cd.clip_end=340
def CM(row):
 c,a=V(row[:3]),V(row[3:6]);return tf(c,(a-c).to_track_quat('-Z','Y').to_matrix()@rz(row[7]))
key(camera,[(j+1,CM(x))for j,x in enumerate(cams)])
for i,row in enumerate(cams):cd.lens=row[6];cd.keyframe_insert(data_path='lens',frame=i+1)
for f,name in [(1,'A • Run'),(37,'Load'),(42,'Launch'),(56,'Leading foot'),(59,'Both feet'),(203,'Hunt'),(232,'Strike I'),(327,'Strike II'),(387,'Break'),(469,'B • Water'),(512,'Slalom I'),(572,'Slalom II'),(641,'Teeth'),(684,'Drop'),(721,'Impact'),(737,'Brace'),(777,'Reach')]:
 scene.timeline_markers.new(name,frame=f)
scene.frame_set(98)
for sc in bpy.data.screens:
 for ar in sc.areas:
  if ar.type=='VIEW_3D':
   sp=ar.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.overlay.show_overlays=False
   sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True
scene['notes']='Hand guides | 24fps | A 1–468 | B 469–827 | fixed-length arms, sphere centres only | pending director review'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(here/'chase.blend'),compress=True)
print('DONE',flush=True)


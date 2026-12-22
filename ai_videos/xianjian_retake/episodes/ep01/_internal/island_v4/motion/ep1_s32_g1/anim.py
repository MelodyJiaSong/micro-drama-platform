# -*- coding:utf-8 -*-
# Motion study 01. All lengths in metres, Z up. Camera and solid geometry are shared by the blend and the playblast.
import bpy, math, random, json, sys, os
from pathlib import Path
from mathutils import Vector as V, Matrix as M, Quaternion as Q
from math import sin,cos,sqrt,pi,atan2,exp
import numpy as np
here=Path(__file__).parent;os.chdir(here)
fps=24; end=631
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
 hero(t,p,R,feet,{-1:(aim-X*.049,X),1:(off-Y*.049,Y)},rz(look)@ry(-tilt*.45+.076),-X*.16)
 return fist[-1]
def pad(f,k,p,r):
 ell(f,k,p,(r,r,.09*r),fern)
 for z in range(9):
  v=rz(z*pi*2/9)@X
  link(f,k+'v'+str(z),p+Z*.087*r,p+v*r*.90+Z*.045*r,.012*r,(.44,.68,.43))
def effigy(n,pt,elapsed,level):
 f=geom('Statue'+str(n));dt=max(0,elapsed)
 disc(f,'footing',pt-Z*.07,.51,.23,rock)
 anchor=pt+Z*level
 def part(k,a,b,r,col,ix):
  dt1=max(0,dt-.025*ix)
  u=pt+(a+b)/2
  v=xyz(.33+.16*cos(ix),.42*sin(ix),.38+.23*sin(ix))
  z=u+v*dt1-Z*4.9*dt1**2
  z.z=max(r*.56,z.z)
  rot=ry(min(1.57,dt1*(2.2+.26*ix)))@rz(.371*ix*smooth(0,.55,dt1))
  if dt1>0:z.x+=.05
  if dt1>1.15:z.z-=1.8*smooth(1.15,1.85,dt1)
  f(k,'box',col,z,rot@axis(b-a),(r*1.74,r*1.84,(b-a).length))
 for side in (-1,1):
  part('leg'+str(side),xyz(0,.118*side,.026),xyz(0,.10*side,.81),.11,rock,side+1)
  part('arm'+str(side),xyz(0,.246*side,.87),xyz(0,.235*side,1.40),.092,rock,side+2)
 part('body',xyz(0,0,.73),xyz(0,0,1.38),.237,cold,4)
 part('head',xyz(0,0,1.34),xyz(0,0,1.64),.152,rock,5)
 part('crest',xyz(0,0,1.62),xyz(0,0,1.79),.09,cold,6)
 part('belt',xyz(0,0,.76),xyz(0,0,.92),.248,rock,7)
 debris(anchor,elapsed)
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
def pond(t):
 schedule={34:[(13.26,0,.98)],35:[(4.84,0,1.34),(10.12,5,1.31)],36:[(9.47,0,1.13),(12.37,3,1.20)],37:[(4.85,0,1.05)]}[s]
 hit,x,h=min(schedule,key=lambda row:abs(row[0]-t));a=t-hit
 u=smooth(7.35,12.4,t) if s==34 else smooth(.05,4.0,t)if s==35 else smooth(6.0,8.95,t)if s==36 else smooth(0,3.1,t)
 center=-3.35*(1-u)
 if len(schedule)>1:
  one,two=schedule[0][0],schedule[1][0]
  center+=schedule[1][1]*smooth(one+.63,two-.52,t)
 turn=(smooth(5.41,9.6,t)if s==35 else smooth(10.,11.95,t)if s==36 else 0)
 endbend= smooth(11.,14.68,t) if s==35 else 0
 center+=endbend*2.55
 drop=smooth(8.6,13,t)if s==37 else 0
 water=xyz(0,0,-.095-drop*.46);fn('water','box',sea,water-Z*.15,I,(95,85,.3))
 press=pulse(t,6.85,7.65,8.1,9.61)if s==34 else 0
 dip=-.06*press+.012*sin(t*3.77)+.021*sin(t*6)*press-.047*pulse(a,-.81,-.4,.03,.45)
 z=dip-.137*drop
 side=.75*sin(pi*turn)+1.7*endbend
 padpos=xyz(center,side,z)
 pad(fn,'rider',padpos,.877)
 if s==37:fn('bridge','box',cold,xyz(9,0,-.39),I,(16.4,1.86,.58))
 for j,(ht,px,hz)in enumerate(schedule):effigy(j,xyz(px+1.47,-.20,0),t-ht,hz)
 for j in range(7):
  x0=padpos.x-.92-.26*j
  for sign in [-1,1]:
   p0=xyz(x0,side+sign*(.25+j*.148),-.092)
   if drop<.3 and (0<u<1 or .01<turn<.99 or endbend>0):pill(fx,'wave'+str(j)+str(sign),p0,p0+xyz(-.28,.21*sign,0),.036,clay)
 foot=padpos+Z*.073
 feet={i:(foot+xyz(.23*i,.15*i,0),rz(.18*i+.62*endbend))for i in [-1,1]}
 load=pulse(a,-1.27,-.52,-.4,-.1);strike=pulse(a,-.41,.018,.125,.64)
 bob= .012*sin(t*3)
 p=foot+xyz(-.05*load+.123*strike+.089*press,0,.912-.073*load-.15*strike-.12*press-.108*endbend+bob)
 yaw=-.46*load+.36*strike+.52*endbend
 headturn=(-1.48*pulse(t,5.3,6.25,7.22,8.25)if s==36 else .22*sin(t*1.69))
 ready=xyz(.36,-.29,.16+.03*sin(t*2))
 aim=p+lerp(lerp(ready,xyz(-.14,-.36,.899),load),xyz(.605,-.2,h-.85),strike)
 off=p+xyz(.25-.55*strike,.34+.29*strike,.13+.22*load+.045*sin(t*3))
 grip=actor(t,p,.085+.19*strike,yaw,feet,aim,off,headturn)
 angle=.038+.109*sin(t*1.6)+1.42*load-.09*strike
 direction=xyz(cos(angle),0,sin(angle))
 head=grip+.441*direction
 link(props,'grip',grip-.122*direction,head,.032,ink)
 if s==37 and a>.091:
  dt=a-.091;head=xyz(1.17+.34*min(dt,1),-.21-.52*min(dt,1),max(-.055,1.10+.15*dt-4.9*dt*dt));angle=dt*4 if dt<.48 else 1.92
 props('metal','box',saffron,head,ry(-angle),(.205,.197,.306))
 if s==34 and t>13.6:
  pad(fn,'seedleaf',xyz(.78,-1.01,-.036),.33);ell(props,'seed',xyz(.78,-1.01,.079),(.095,.087,.105),clay)
 if s==36 and t>12.46:
  for j in range(5):props('talis'+str(j),'box',saffron,lerp(xyz(3.91,-.4+.178*j,.14+.35*pulse(t,12.46,12.95,13.14,13.78)),p+xyz(.035,.223,.143),smooth(14.64,15.73,t-.052*j)),rz(.1*j),(.32,.114,.023))
 focus=xyz(center+.48,side,1.0)
 c=focus+xyz(.85+sin(t*.51)*1.7,-4.36,1.06+.58*cos(.69*t));l=41.
 if s==34 and t<6.78:
  m=smooth(0,6.8,t);c=lerp(xyz(-10,-6,7.8),xyz(-6.6,-2.44,2.4),m);focus=lerp(xyz(2,2,.76),xyz(-1.85,.3,.75),m);l=31.
 elif s==34 and t<9.88:focus=foot+Z*.31;c=focus+xyz(1.2,-3.18,.75);l=48.
 elif s==34 and t>14.7:focus=xyz(.76,-.9,.079);c=focus+xyz(-.62,-2.27,1.42);l=47.
 elif s==36 and t<5.79:
  focus=xyz(6,5.6,2.1);c=xyz(3+t*.48,-3.2,1.85+.21*t);l=34.
 elif s==36 and t>13.33:focus=xyz(3.86,0,.25);c=focus+xyz(-.68,-1.81,1.84);l=48.
 elif s==37 and t>9.2:
  m=smooth(9.2,17.9,t);c=xyz(-3.4,-1.92+1.9*m,2.5+2.9*m);focus=xyz(3+7*m,0,1.1);l=31.+m*9
 elif s==37 and t>5.7:focus=xyz(1.19,-.19,.39);c=focus+xyz(.64,-3.05,.81);l=41.
 elif -.48<a<.48:focus=xyz(x+.76,-.20,1.07);c=focus+xyz(-.5,-3.32,.36);l=48.
 return p,c,focus,l
def trees():
 rng=random.Random(4)
 if s==33:
  fn('pool','box',sea,xyz(13.25,0,-.081),I,(17,21,.19))
  for j in range(24):
   a=xyz(5.7+j//5*2.21,-4.3+(j%5)*2.19+.31*sin(j),.076)
   if j%3==0:disc(fn,'pondpost'+str(j),a,.19,1.1,rock)
   else:pad(fn,'arrival'+str(j),a,.82)
 fn('earth','box',(.49,.46,.41),xyz(0,0,-.13),I,(70,45,.24))
 for j in range(32):
  x=rng.uniform(-8,19);y=rng.uniform(3.1,10);r=rng.uniform(.18,.58)
  if not j:x=-.9;y=.56;r=.46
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
def fire(q,t,level):
 for n in range(13):
  a=n*.483+t*4.14;v=xyz(cos(a)*.237,sin(a)*.31,cos(a*2)*.09)
  ell(fx,'charge'+str(n),q+v*level,(.025*level,.025*level,.048*level),fu)
def forest(t):
 first=s==32
 if first:
  evade=pulse(t,12.34,13.49,17.6,19.93)
  step=smooth(19.77,20.94,t)
  load=pulse(t,19.13,20.78,20.86,21.34)
  strike=pulse(t,20.9,21.42,21.63,22.64)
  parry=hop=0
  heal=pulse(t,16.18,17.43,19.14,19.75)
  fling=pulse(t,5.8,6.53,6.64,7.44)
  draw=pulse(t,8.35,9.04,9.17,10.12)
  x=-.23*evade+.35*step
 else:
  evade=pulse(t,9.8,11.46,14,17.5)+pulse(t,19.45,20.62,24.24,25.75)
  step=smooth(25.,26.69,t)
  load=pulse(t,25.26,26.9,27.27,27.85)
  strike=pulse(t,27.2,27.84,28.3,29.44)
  parry=pulse(t,8,9.39,11,12.26)
  hop=pulse(t,17.1,17.77,18.18,18.85)
  heal=pulse(t,20.75,22.32,24.16,25.32)
  fling=draw=0
  x=.35-.54*evade+.16*step
 footx=(.35 if not first else 0)+step*(.16 if not first else .35)
 feet={i:(xyz(footx+i*.238,.158*i,.23*hop if i==1 else 0),rz(i*.241))for i in (-1,1)}
 if first:
  feet[1]=(xyz(.235+.365*smooth(19.8,20.41,t),.15,.156*pulse(t,19.77,20,20.13,20.4)),I)
  feet[-1]=(xyz(-.235+.342*smooth(20.37,20.79,t),-.164,.101*pulse(t,20.34,20.5,20.58,20.8)),rz(-.33))
 else:
  feet[-1]=(xyz(.11-.48*smooth(10.04,11.21,t)+.71*smooth(24.9,26,t),-.157,.115*(pulse(t,10,10.55,10.67,11.21)+pulse(t,24.89,25.38,25.57,26.07))),rz(-.41))
  feet[1]=(xyz(.59-.52*smooth(18,19.16,t)+.63*smooth(25.43,26.44,t),.155,.23*hop+.11*pulse(t,25.45,25.86,26.09,26.52)),I)
 p=xyz(x+.11*strike-.065*load,.108*evade,.898-.139*evade-.094*strike-.123*draw+.021*sin(t*3)-.05*parry)
 tilt=.083+.205*strike+.195*draw+.106*heal
 yaw= -.68*load+.53*strike+.86*evade-.16*parry-.18*fling
 idle=xyz(.32,-.3,.133+.061*sin(2.13*t))
 aim=lerp(idle,xyz(-.11,-.36,.792),load)
 aim=lerp(aim,xyz(.56,-.125,-.087),strike)
 aim=lerp(aim,xyz(.53,-.26,.276),parry)
 aim=lerp(aim,xyz(.19,.15,.086),draw)
 aim=lerp(aim,xyz(.59,-.24,.47),fling)
 off=lerp(xyz(.283,.328,.144+sin(2.05*t)*.065),xyz(.198,-.037,.36),heal)
 grip=actor(t,p,tilt,yaw,feet,p+aim,p+off,.058-.74*evade)
 if heal>0:fire(p+xyz(.268,-.079,.37),t,heal)
 if not first or t>9.05:
  angle=.32+.16*sin(1.66*t)+1.05*load-1.01*strike+.88*parry
  if first:angle-=1.77*(1-smooth(9.05,10.05,t))+.95*pulse(t,13.9,15.16,18.56,19.92)
  vec=xyz(cos(angle),0,sin(angle))
  link(props,'handle',grip-vec*.15,grip+vec*.09,.028,ink)
  link(props,'guard',grip+vec*.09-Y*.09,grip+vec*.09+Y*.09,.026,saffron)
  props('blade','box',silver,grip+vec*.45,ry(-angle),(.721,.035,.079))
 focus=xyz(.92,0,.892);c=focus+xyz(-1+2.36*sin(.55*t),-5.1,1.05+.86*cos(.71*t));l=42.
 apple=xyz(.83,-.64,.099)
 if first:
  if t<5.21:
   m=smooth(0,5.18,t);c=lerp(xyz(-4.26,-1.67,2.5),xyz(-1.95,-3.23,1.44),m);focus=lerp(xyz(.93,0,1.21),xyz(1.42,.12,.59),m);l=32+6*m
  elif t<5.91:focus=xyz(2.29,.03,.27);c=focus+xyz(-1.32,-1,.45);l=52
  elif 6.48<t<8.54:focus=xyz(1.19,0,1.04);c=focus+xyz(-.55,-3.47,.59);l=35
  elif 10.66<t<13.08:focus=apple;c=focus+xyz(-.26,-1.57,.34);l=47
  elif 16.29<t<20:focus=p+Z*.44;c=focus+xyz(1.51,-2.1,.35);l=48
  elif t>23.4:focus=xyz(1.96,.29,1.03);c=xyz(-1.3,-2.15,1.8);l=34
  leap=pulse(t,6.88,7.63,7.85,8.65)
  lunge=smooth(13.1,14.61,t);rtn=smooth(14.64,16.21,t)
  foe=xyz(2.29-.81*leap-2.51*lunge+2.4*rtn-.56*smooth(19.77,21.53,t),-.345*lunge+.12*rtn,.89*leap+1.19*sin(pi*smooth(13.11,15.79,t))+.32*smooth(20.91,21.5,t))
  if t<21.51:monster(1,foe,t,.376,.17*sin(t*3),smooth(5.26,5.59,t))
  if 6.43<t<8.36:
   for j in range(24):
    u=clamp((t-6.43-.013*j)/1.46)
    q=lerp(xyz(.48,-.25,1.37),xyz(2.33,.44*cos(j),.86+.43*sin(j*5)),u)+Z*(.28*sin(pi*u))
    ell(fx,'petal'+str(j),q,(.045,.023,.055),violet if j%3 else gold)
  debris(xyz(1.54,-.1,.59),t-21.44,1)
  if t>=10.45:
   dx=clamp(t-10.45,0,.6);v=xyz(.05+.78*smooth(10.45,12.53,t),-.3-.34*smooth(10.45,12.53,t),max(.1,.86-4.9*dx*dx)+(.07*abs(sin(17*dx))if dx>.39 and dx<.60 else 0))
   ell(props,'apple',v,(.1,)*3,rose)
 else:
  z=xyz(3.09,.15,0);fall=smooth(27.94,30.46,t)
  monster(2,z-X*.45*fall,t,.733,-fall*1.48,1)
  for i in [-1,1]:
   fly=pulse(t,18.91,20.16,20.63,22.31) if i==1 else 0
   monster(4+i,xyz(2.14+i*.26-(2.72*fly)+.45*smooth(25.35,26.91,t),i*(1.02+.63*smooth(25.3,26.91,t))-.45*fly,.1+.075*cos(t*4+i)+.62*sin(pi*fly)),t,.339,.21*sin(t*3+i),1)
  if t<6.79:ell(props,'apple',apple,(.1,)*3,rose)
  pinch=smooth(3.72,6.4,t);snap=pulse(t,6.73,9.65,10.52,12.5)
  f=geom('Vine');fling=pulse(t,16.74,17.73,18.42,19.52)
  endpt=lerp(xyz(2.91,-.61,.3),apple,pinch)
  endpt=lerp(endpt,xyz(.956,-.26,1.34),snap)
  endpt=lerp(endpt,xyz(-.56,.45,.15),fling)
  endpt=lerp(endpt,xyz(.04,-.18,.11),smooth(20,23.49,t))
  split=smooth(27.83,28.54,t)
  for lobe in range(2):
   last=None
   for j in range(15):
    v=(j/14+lobe)*.5
    q=lerp(endpt,z+xyz(-.29,-.31,.53),v)
    q+=Z*(sin(pi*v)*.18)+Y*.16*sin(pi*v)*sin(t*4+.96*j)*(1-snap)*(1-fling)
    q+=xyz(1.41*(lobe*2-1),.22,0)*split*(1-abs(2*v-1))
    if j:link(f,str(lobe)+'vine'+str(j),last,q,.047,jade)
    last=q
  if 6.73<t<7.47:debris(apple,t-6.73,1)
  if 27.83<t<29.14:debris(xyz(1.43,-.19,.47),t-27.83,1)
  if t<2.96:focus=xyz(1.6,0,.73);c=xyz(-2.91,-2.13,2.48);l=33
  elif t<8:focus=apple+X*.35;c=focus+xyz(.4,-2.43,.54);l=41
  elif 11.58<t<14.33 or 20.4<t<25.65:focus=p+Z*.44;c=focus+xyz(1.64,-2.34,.31);l=48
  elif 14.33<t<16.75:focus=xyz(2.63,0,.81);c=xyz(.57,.17,1.74);l=31
  elif 16.75<=t<19.51:focus=xyz(.4,0,.47);c=focus+xyz(1.04,-2.56,.15);l=38.
  elif 27.26<t<28.97:focus=xyz(1.43,-.2,.56);c=focus+xyz(.21,-2.69,1.42);l=38
  elif t>31:focus=xyz(7.83,0,.32);c=xyz(-1.3+1.55*(t-31),-.37,2.03+.41*(t-31));l=33.
 return p,c,focus,l
landscape()
if s<=33:trees()
for FRAME in range(end):
 t=FRAME/24;tape={}
 p,c,a,l=pond(t)if s>=34 else forest(t+(16.75 if sub==2 else 0.0))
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
scene.frame_set(98)
for sc in bpy.data.screens:
 for ar in sc.areas:
  if ar.type=='VIEW_3D':
   sp=ar.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.overlay.show_overlays=False
   sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True
scene['notes']='EP03 | ep1_s32_g1 | body and contact points | hand spheres, 24 fps'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(here/'island.blend'),compress=True)
print('DONE',flush=True)


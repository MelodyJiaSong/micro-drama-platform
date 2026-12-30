"""修整井院的近景物件。保留原有控制集合、物件名称、工程锚点和两处街口。"""
from pathlib import Path
import sys,random,bpy,math
from math import sin,cos,pi,sqrt
from mathutils import Vector as V
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R))
from finish729 import tag,root,centre
import weather729 as w
def rebuild(ob,pts,faces,inds=None,mats=None,smooth=True):
 mesh=ob.data;inv=ob.matrix_world.inverted();assert mesh.users==1 and not mesh.library
 mesh.clear_geometry();mesh.from_pydata([inv@V(p)for p in pts],[],faces);mesh.update()
 if mats:
  mesh.materials.clear()
  for v in mats:mesh.materials.append(v)
 for f in mesh.polygons:
  if smooth:f.use_smooth=True
  if inds is not None:f.material_index=inds[f.index]
 assert not mesh.validate(),ob.name
 mesh.update()
def hem(o,p,idx):
 # The lower folds narrow as they gather, with a weighted hem and several uneven darts.
 n=68;steps=86;vs=[];fs=[];marks=[]
 blue=idx==86
 path=[(-.494,.121),(-.487,.205),(-.483,.328),(-.469,.465),(-.454,.559),(-.442,.579),(-.415,.583),(-.391,.578),(-.358,.523),(-.326,.416),(-.269,.375),(-.114,.341),(.015,.343),(.181,.357),(.273,.398),(.341,.467),(.359,.529),(.382,.573),(.411,.585),(.438,.58),(.452,.562),(.476,.453),(.488,.331),(.491,.286)]
 def interp(t,axis):
  q=t*(len(path)-1);j=min(len(path)-2,int(q));u=q-j
  a,b,c,d=[path[max(0,min(len(path)-1,i))][axis]for i in (j-1,j,j+1,j+2)]
  return b+.5*u*(c-a+u*(2*a-5*b+4*c-d+u*(3*b-3*c+d-a)))
 for j in range(steps+1):
  v=j/steps;rad=interp(v,0);z=interp(v,1)
  loose=max(0.,min(1.,(.579-z)/.18))if v<.231 or v>.843 else .46
  for i in range(n+1):
   t=i/n;u=t-.5
   sgn=1 if blue else -1
   wave=(.017*sin(12*u+1.78*v+.66*sgn)+.013*sin(28.41*u+4.51*v-idx)+.008*cos(40*u+8*v+sgn)+.0034*sin(83*u-3.78*v))
   wave*=.17+loose*(.75+.39*cos(u*4.1+3*v))
   fl=math.exp(-((u-.26+.095*sin(7*v))/.067)**2)
   pinch=math.exp(-((u+.273-.116*cos(9.21*v))/.054)**2)
   a=u*(.962 if blue else 1.084)+.065*sin(v*6.2+idx)+.139*sgn+.08*u*sin(7*v)
   radius=max(.382,abs(rad))
   x=sin(a)*radius+.007*sin(6.282*v+u*6.2)*loose
   y=cos(a)*rad+wave+(.009*fl-.006*pinch)*loose
   side=.033*sin(8.3*u+.58)*sgn+.05*cos(3.6*u)-.044*u*sgn+.016*fl-.012*pinch
   lift=side*((1-v)**8+v**9)
   seam=.00135 if min(i,n-i,j,steps-j)<2 else 0
   height=z+lift+.0057*cos(26.7*u-v*3.58+idx)+.0075*sin(11.3*u+v*7)+seam
   if .17<v<.34 or .747<v<.946:
    height+=max(0,.017-.51*abs(abs(rad)-.416))
   if not blue:height+=(.061*(1-v)**11-.083*v**9)
   vs.append((p.x+x,p.y+y,height))
   if j and i:
    q=j*(n+1)+i;fs.append((q-n-2,q-n-1,q,q-1))
    marks.append(int(j in (4,8,9,steps-2)or i in (2,n-1)))
 rebuild(o,vs,fs,marks,[w.cloth(blue,False),w.cloth(blue,True)])
 for m in o.modifiers:
  if m.type=='SOLIDIFY':m.thickness=.0034
def feet(o,seed):
 # Replace the radial spikes by irregular buttresses buried at the edge of the paving.
 rng=random.Random(5165+seed);rand=rng.uniform
 pts=[o.matrix_world@v.co for v in o.data.vertices];start=V(o.matrix_world.translation)
 end=sum(sorted(pts,key=lambda q:q.z)[:8],V())/8
 if len(pts)==16:end=sum(pts[8:],V())/8
 if end.z>start.z:end=sum(pts[:8],V())/8
 delta=end-start;delta.z=0
 r=delta.length
 if not .25<r<2.0:return False
 u=delta.normalized();axis=V((-u.y,u.x,0))
 height=rand(.65,1.25);w0=rand(.094,.149);stretch=rand(.669,.964)
 turn=rand(-.109,.109);v=[];f=[];n=13
 for i in range(15):
  t=i/14;frac=t**.975
  mid=start+u*(frac*r*stretch+.021)+axis*(turn*sin(pi*t)+.019*sin(t*8.6+seed))
  mid.z=.624*height*(1-t)**2.756-.026*t+.011*cos(10.11*t+seed)
  width=w0*(1.36-.946*t);up=(.186*height*(1-t)**1.122+.017)
  for j in range(n):
   angle=2*pi*j/n
   rough=1+.15*cos(3*angle+seed+t)+.048*sin(7*angle+3*t+seed)
   p=mid+axis*(width*cos(angle)*rough)+V((0,0,up*sin(angle)*rough))+u*(.098*sin(angle)*(1-t)**2)
   v.append(p)
   if i:
    a=i*n+j;b=i*n+(j+1)%n;f.append((a-n,b-n,b,a))
 f.append(tuple(range(n-1,-1,-1)));f.append(tuple(range(14*n,15*n)))
 rebuild(o,v,f)
 return True
def lichen(s,ob):
 # Closely hugging growth inside the joints, without a separate line of rope or bead silhouettes.
 import mathutils
 from mathutils.bvhtree import BVHTree
 bricks=[q for q in s.objects if tag(q)=='叠砌井砖']
 vs=[];fs=[]
 dg=bpy.context.evaluated_depsgraph_get()
 for q in bricks:
  e=q.evaluated_get(dg);mesh=e.to_mesh();b=len(vs)
  vs.extend(e.matrix_world@z.co for z in mesh.vertices);fs.extend(tuple(b+i for i in f.vertices)for f in mesh.polygons)
  e.to_mesh_clear()
 volume=BVHTree.FromPolygons(vs,fs)
 rng=random.Random(64158);U=rng.uniform;v=[];f=[];ids=[]
 mats=[]
 for col in ['29361D','4D5731','343E21','525D31','606534','232C1A']:
  p=w.P('贴石苔'+col);p.prop('Base Color',col);p.prop('Roughness',.91);p.prop('Specular IOR Level',.112);mats.append(p.m)
 for i in range(185):
  a=U(-pi,pi);h=rng.choice([.03,.105,.172,.176,.347,.351,.52,.689])
  width=U(.008,.125);grade=U(.006,.035)
  for _ in range(rng.randrange(13,44)):
   phi=a+rng.gauss(0,width);z=max(.009,min(.819,h+rng.gauss(0,grade)))
   ray=V((cos(phi),sin(phi),0));cross=V((-sin(phi),cos(phi),0))
   P,N,ix,d=volume.ray_cast(V((7.52,-20.731,z))+ray*1.08,-ray,.25)
   if ix is None or N.dot(ray)<.24:continue
   x=U(.002,.018);y=U(.001,.0067);ang=U(-.89,.89);t0=len(v)
   for j in range(6):
    A=pi*j/3
    v.append(P+cross*(x*cos(A)*U(.713,1.418))+V((0,0,y*sin(A)+x*cos(A)*ang*.38))+ray*U(-.0018,.0008))
   v.append(P+ray*U(.0011,.0032));color=rng.randrange(6)
   for j in range(6):
    f.append((t0+j,t0+(j+1)%6,t0+6));ids.append(color)
 assert len(f)>4800
 rebuild(ob,v,f,ids,mats,True)
def eave(h):
 # Split straw fibres in tapered, overlapping runs, avoiding the comb edge of evenly spaced rods.
 rng=random.Random(24922);u=rng.uniform;v=[];f=[];ids=[]
 mats=w.straw()
 for side in (1,-1):
  for n in range(3521 if side==1 else 1660):
   start=u(.0,1.49);span=u(1.849,2.038)+.036*sin(n/93)
   y=-18.238+u(-4.005,4.005);sag=u(.06,.189);wind=u(-.029,.029)
   tone=rng.choice([0,1,2,2,3,4,4,5,6]);width=u(.0024,.0081)
   lift=u(.05,.139);li=u(-.013,.032);th=u(.112,.536)
   for j in range(6):
    frac=j/5;r=(1-frac)*start+frac*span
    x=-9.481+side*r;yy=y+wind*frac+.0034*sin(4.91*r+li)
    z=4.181-.5829*r+lift+li*sin(r*4.57)-sag*max(0,(r-1.59)*2.661)**2
    p=V((x,yy,z));w0=width*(1-th*frac)
    e=V((.0017*side,w0,.0031))
    q=len(v);v.extend([p-e,p+e,p+V((.0042*side,0,.0057))])
    if j:
     f.extend([(q-3,q-1,q+2,q),(q-1,q-2,q+1,q+2)])
     ids.extend([tone,tone])
 o=h.mesh('西舍 · 逐层苫芦',v,f,mats[0])
 for m in mats[1:]:o.data.materials.append(m)
 for p in o.data.polygons:p.material_index=ids[p.index]
 for j in (-1,1):
  for t in (.33,1.049,1.729):
   x=-9.481+j*t;z=4.38-.589*t
   h.rod('压草篾',(x,-22.213,z),(x,-14.272,z),.026,'旧',.022,9)
def work(s,h):
 c=root(s,'井栏与洗濯用具')
 for event in (86,87):
  group=root(s,'事件'+str(event)+' · 人物自带衣盆')
  o,=[o for o in group.objects if tag(o)=='洗衣布']
  pot,=[o for o in group.objects if tag(o)=='洗衣盆']
  hem(o,pot.location,event)
 water=w.water()
 obsolete=[]
 for q in s.objects:
  if tag(q)=='背阴苔缝':obsolete.append(q)
  if tag(q)in ('盆中水','水面'):
   q.data.materials[0]=water
   if tag(q)=='盆中水' and q.location.x>10:obsolete.append(q)
 assert all(o.library is None and not o.children for o in obsolete)
 print('REPLACED',len(obsolete),flush=True)
 bpy.data.batch_remove(ids=tuple(obsolete))
 bpy.context.view_layer.update()
 lichen(s,s.objects['井石苔痕'])
 n=0
 for i,o in enumerate([o for o in s.objects if tag(o)=='根须']):
  if o.type=='MESH'and -28.05<o.location.y<-11.91 and -12.<o.location.x<16.8:
   n+=int(feet(o,i))
 eave(h)
 print('DRESSED',n,'roots',flush=True)
 return n


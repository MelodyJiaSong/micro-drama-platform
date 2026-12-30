import bpy as b, math, random, json, sys, os
from math import sin,cos,pi,tau,atan2,hypot,sqrt,exp
from mathutils import Vector as V,noise
from pathlib import Path
w=Path(__file__).resolve().parent
base=Path.cwd()/'ai_videos/xianjian_retake/2_世界观人设/_internal/stages/island'
D=base/'pond112';D.mkdir(exist_ok=True)
S=b.context.scene
random.seed(112);R=random.random;U=random.uniform;pick=random.choice
X=150
def collection(n):
 global C
 C=b.data.collections.new(n);S.collection.children.link(C)
collection('泉畔 01｜双池与驳岸')
def obj(n,d,p=(0,0,0)):
 o=b.data.objects.new(n,d);C.objects.link(o);o.location=(p[0]+X,p[1],p[2]);return o
def mesh(n,v,f,m,p=(0,0,0),smooth=True,ids=None):
 d=b.data.meshes.new(n);d.from_pydata(v,[],f);d.update()
 for x in m if isinstance(m,list) else [m]:d.materials.append(x)
 if smooth:d.polygons.foreach_set('use_smooth',[True]*len(f))
 if ids!=None:d.polygons.foreach_set('material_index',ids)
 return obj(n,d,p)
def mat(n,a,z=None,f=2,r=.65,rough=.16,scale=(1,1,1),moss=False):
 m=b.data.materials.new(n);m.diffuse_color=(*a,1);m.use_nodes=True
 t=m.node_tree;p=t.nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=r;p.inputs['Base Color'].default_value=(*a,1)
 if not z:return m
 def N(k,x,y):
  l=t.nodes.new('ShaderNode'+k);l.location=(x,y);return l
 def L(a,i,c,j):t.links.new(a.outputs[i],c.inputs[j])
 geom=N('NewGeometry',-1320,200);mul=N('VectorMath',-1100,130);mul.operation='MULTIPLY';mul.inputs[1].default_value=scale;L(geom,'Position',mul,0)
 tex=N('TexNoise',-880,180);tex.inputs['Scale'].default_value=f;tex.inputs['Detail'].default_value=6;tex.inputs['Roughness'].default_value=.69;L(mul,0,tex,0)
 cr=N('ValToRGB',-610,300);L(tex,0,cr,0)
 for e,k,c in zip(cr.color_ramp.elements,[.29,.69],[a,z]):e.position=k;e.color=(*c,1)
 if moss:
  m1=N('VectorMath',-850,550);m1.operation='DOT_PRODUCT';m1.inputs[1].default_value=(0,0,.32);L(geom,'Normal',m1,0)
  add=N('Math',-640,600);L(m1,1,add,0);L(tex,0,add,1)
  mm=N('ValToRGB',-450,630);L(add,0,mm,0)
  for e,k in zip(mm.color_ramp.elements,[.77,.83]):e.position=k
  mx=N('MixRGB',-220,480);L(mm,0,mx,0);L(cr,0,mx,1);mx.inputs[2].default_value=(.072,.117,.023,1);L(mx,0,p,'Base Color')
 else:L(cr,0,p,'Base Color')
 tt=N('TexNoise',-850,-150);tt.inputs['Scale'].default_value=24;tt.inputs['Detail'].default_value=4;L(mul,0,tt,0)
 bump=N('Bump',-420,-160);bump.inputs['Strength'].default_value=rough;bump.inputs['Distance'].default_value=.034;L(tt,0,bump,'Height');L(bump,0,p,'Normal')
 return m
rock=mat('青灰花岗岩 · 潮湿苔面',(.021,.029,.036),(.28,.254,.216),2.9,.53,.63,moss=True)
stone=mat('湿石 · 水线',(.008,.018,.019),(.141,.153,.137),4,.33,.55)
soil=mat('桃林草甸',(.019,.033,.014),(.146,.164,.046),1.7,.93,.65)
bark=mat('老桃树 · 纵向裂皮',(.004,.003,.002),(.138,.079,.04),2.3,.71,.64,(5,5,.42),True)
wood=mat('木心',(.032,.012,.006),(.26,.115,.042),4,.69,.47)
silk=mat('月白绢',(.55,.65,.73),(.99,.98,.88),4,.45,.11)
blue=mat('靛蓝绫',(.009,.025,.128),(.021,.149,.42),5,.42,.08)
trim=mat('绣缘',(.43,.72,.73))
grass=[mat('嫩草',c) for c in [(.119,.233,.024),(.198,.253,.035),(.025,.088,.018),(.059,.139,.025)]]
leaf=[mat('叶',c) for c in [(.049,.147,.026),(.109,.204,.041),(.188,.268,.026)]]
pink=[mat('桃花',c) for c in [(.99,.394,.387),(1,.66,.614),(.81,.123,.143),(1,.267,.239),(1,.804,.693)]]
gold=mat('花蕊',(.9,.41,.056))
water=mat('玄碧泉水',(.005,.028,.032),(.006,.048,.056),.51,.081,.168,(.42,.97,1))
wp=water.node_tree.nodes.get('Principled BSDF');wp.inputs['IOR'].default_value=1.333;wp.inputs['Coat Weight'].default_value=.42;wp.inputs['Coat Roughness'].default_value=.08
def grid(n,l,wrap=True):
 return [(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(l-1) for j in range(n if wrap else n-1)]
def ball(n,p,s,m,seed=0,k=16,amp=.18):
 v=[]
 for i in range(k//2+1):
  a=pi*(i/k*2-.5)
  for j in range(k):
   t=tau*j/k;d=V((cos(a)*cos(t),cos(a)*sin(t),sin(a)))
   h=1+amp*(noise.noise(d*2+V((seed,3,1)))+.3*noise.noise(d*5))
   v.append(tuple(math.copysign(abs(x)**.78,x)*h*y for x,y in zip(d,s)))
 return mesh(n,v,grid(k,k//2+1),m,p)
def xy(u,v):return ((u-520)/25,(342-v)/12.5)
sx,sy=xy(426,252);bx,by=xy(380,268)
pools=[(0,0,7.45,8.18),(*xy(492,132),3.22,3.54),(*xy(600,-75),4.3,4.7)]
def radius(a):return 1+.054*sin(3*a+1.2)+.045*sin(a*5)+.033*cos(8*a)+.022*sin(13*a)
def dist(x,y):
 return min((hypot((x-a)/rx,(y-b)/ry)-radius(atan2((y-b)/ry,(x-a)/rx)))*rx for a,b,rx,ry in pools)
def terrain(x,y):
 return .31+.058*sin(x*1.22+y*.4)+.055*cos(y*1.67-.3*x)+.038*sin(3*x+2*y)+.028*sin(7*x-6*y)+min(0,dist(x,y)*.94)
# 岛面折角按 M119 左上角 (720,1170) 的局部像素定位。
poly=[xy(*pt) for pt in [(-25,83),(185,188),(16,278),(289,414),(32,542),(319,686),(690,499),(848,578),(1230,387),(775,160),(1147,-26),(596,-301),(-435,208)]]
def inside(x,y):
 flag=False
 for (a,c),(d,e) in zip(poly,poly[1:]+poly[:1]):
  if (c>y)!=(e>y) and x<(d-a)*(y-c)/(e-c)+a:flag=not flag
 return flag
wall=mat('岸墙 · 雨蚀青砖',(.036,.038,.032),(.238,.213,.166),3.81,.63,.56)
v=[];f=[];ids=[]
for (a,c),(d,e) in zip(poly,poly[1:]+poly[:1]):
 L=hypot(d-a,e-c);dx=(d-a)/L;dy=(e-c)/L
 for row in range(6):
  t=0
  while t<L:
   l=min(L-t,U(.64,1.39) if row<5 else U(.5,.72))
   if L-t-l<.26:l=L-t
   q=len(v);th=.26+U(-.03,.03) if row<5 else .39
   for z in [-.996+row*.268,-.741+row*.268]:
    for r,h in [(t+.006,-th),(t+l-.006,-th),(t+l-.006,th),(t+.006,th)]:
     v.append((a+dx*r-dy*h,c+dy*r+dx*h,z))
   for face in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
    f.append(tuple(q+i for i in face));ids.append(1 if row==5 else pick([0,0,0,2]))
   t+=l
o=mesh('岛缘 · 青石砌台',v,f,[wall,rock,stone],smooth=False,ids=ids)
mod=o.modifiers.new('石缘磨圆','BEVEL');mod.width=.023;mod.segments=2
v=[];f=[];nn=401
for i in range(nn):
 for j in range(nn):
  x=(j-200)*.145;y=(i-200)*.145
  v.append((x,y,terrain(x,y)))
mesh('林床 · 两道水线',v,[face for face in grid(nn,nn,False) if inside(*v[face[0]][:2])],soil)
for a,c,rx,ry in pools:
 mesh('泉面 · 内池',[(rx*1.15*cos(t*tau/128),ry*1.15*sin(t*tau/128),0) for t in range(128)],[tuple(range(128))],water,(a,c,0))
mesh('外海 · 沉碧',[(-70,-70,-.82),(70,-70,-.82),(70,70,-.82),(-70,70,-.82)],[(0,1,2,3)],water)
for h,(x,y,rx,ry) in enumerate(pools):
 a=0
 while a<tau:
  s=U(.35,.88);t=radius(a);u=x+rx*t*cos(a);v=y+ry*t*sin(a)
  o=ball('泉岸 · 叠石',(u,v,.13),(s,U(.4,.81),s*U(.58,1.04)),rock,U(0,20),24,.28);o.rotation_euler=(U(-.3,.3),U(-.28,.28),a+pi/2+U(-.44,.44))
  for j in range(3):
   q=U(.09,.36);ball('水线 · 卵石',(u-.56*cos(a)+U(-.38,.38),v-.56*sin(a)+U(-.38,.38),.025),(q,q*.74,q*.66),stone,R()*15,12)
  a+=s*1.46/rx
collection('泉畔 02｜老桩与苔石')
def tube(v,f,path,rad,k=9):
 base=len(v);side=V((1,0,0))
 for i,p in enumerate(path):
  d=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
  side=(side-d*side.dot(d)).normalized();up=d.cross(side)
  for j in range(k):
   a=tau*j/k;v.append(p+(side*cos(a)+up*sin(a))*rad[i]*(1+.065*sin(5*a+i*.37)))
 f.extend(tuple(base+x for x in face)for face in grid(k,len(path)));f.append(tuple(range(len(v)-k,len(v))))
v=[];f=[];k=160
for i in range(41):
 h=i/40
 for j in range(k):
  a=tau*j/k;l=.91+.091*sin(5*a)+.071*cos(7*a)+.035*sin(18*a+h*3)+.027*sin(a*43)+.024*sin(a*85-h*6)
  r=l*(1+.46*(1-h)**5-.076*h);v.append((r*cos(a),r*sin(a),h*(1.45+.055*sin(a*4)+.043*sin(7*a)+.025*sin(a*24))))
f=grid(k,41)
for i in range(11):
 a=i*tau/11;l=U(1.45,2.1)
 tube(v,f,[V((cos(a+.12*sin(t*6))*q,sin(a+.12*sin(t*6))*q,.1+.87*(1-t)**2))for t,q in [(0,.59),(.27,.92),(.5,1.14),(.73,l*.79),(1,l)]],[.23,.223,.177,.107,.025],14)
mesh('盘根老桩',v,f,bark,(sx,sy,0))
vv=[];ids=[]
for i in range(77):
 h=i/76
 for j in range(k):
  x,y,z=v[40*k+j];rr=h+.018*sin(h*39+j*tau/k*3)*sin(h*pi)
  vv.append((x*rr,y*rr,1.33+(z-1.33)*h**3+.014*sin(i*2.2)))
mesh('年轮 · 断面',vv,[p[::-1]for p in grid(k,77)],[wood,bark],(sx,sy,0),ids=[int(i//k%4==1 or i//k>70)for i in range(k*76)])
ball('搭衣苔石',(bx,by,.36),(.75,.66,.747),rock,3,48,.115)
collection('泉畔 03｜可隐藏 · 月白衣与靛蓝披帛')
from mathutils.bvhtree import BVHTree
b.context.view_layer.update()
stoneobj=S.objects['搭衣苔石'];tree=BVHTree.FromPolygons([p.co for p in stoneobj.data.vertices],[q.vertices[:] for q in stoneobj.data.polygons])
v=[];n=129
for i in range(119):
 t=i/118
 for l in range(n):
  u=l/(n-1);x=(u-.49)*1.23+.028*sin(7*t)+.018*cos(4*t+12*u)
  a=-1.32+t*2.75+.085*sin(15*u+1.3)*abs(2*t-1)**3
  d=V((0,sin(a),cos(a)))
  hit,normal,idx,dist0=tree.ray_cast(V((x,0,0)),d)
  assert hit is not None
  fold=.5+.5*sin(51*u+1.43*sin(4*t+u*7)+1.13*sin(23*u-3*t))
  delta=.029+.045*fold**1.5+.012*sin(108*u+5*t)**2+.032*exp(-((u-.69)/.047)**2)
  v.append(hit*1.022+d*delta)
def fabric(i):
 a=i//128;c=i%128
 if a in (2,4,112,115) or c in (2,3,38,40,86,91,123,125):return 2
 if a in (7,109) and c%7<3:return 2
 return int(c>=88)
o=mesh('月白衣与靛蓝披帛',v,grid(n,119,False),[silk,blue,trim],(bx,by,.36),ids=[fabric(i) for i in range(128*118)])
o.modifiers.new('衣褶圆顺','SMOOTH').iterations=4
o.modifiers.new('绢厚','SOLIDIFY').thickness=.004
collection('泉畔 04｜桃林 · 枝梢与花萼')
def unit():
 a=R()*tau;z=U(-1,1);return V((cos(a)*sqrt(1-z*z),sin(a)*sqrt(1-z*z),z))
def make_tree(h,bare):
 v=[];f=[];pv=[];pf=[];colors=[]
 def sheet(p,d,w,up,idx):
  j=len(pv);pv.extend([p,p+d*.46-w,p+d*.54+up,p+d*.46+w,p+d*.91-w*.69+up,p+d*.91+w*.69+up,p+d+up*.85])
  pf.extend([(j,j+1,j+2,j+3),(j+1,j+4,j+6,j+2),(j+2,j+6,j+5,j+3)]);colors.extend([idx]*3)
 def bloom(p):
  z=unit();q=z.cross(V((0,1,0))).normalized();s=z.cross(q);r=U(.029,.051)
  for i in range(5):
   a=i*1.257+R()*.15;d=q*cos(a)+s*sin(a);sheet(p,d*r,z.cross(d)*r*.39,z*r*U(.21,.59),pick([0,0,1,2,3,4]))
  j=len(pv);pv.extend([p+q*.011,p+s*.011,p-q*.011,p-s*.011,p+z*.021])
  pf.extend([(j+i,j+(i+1)%4,j+4)for i in range(4)]);colors.extend([5]*4)
 def branch(p,d,l,r,level):
  path=[p];seg=6 if level==0 else 4
  for i in range(seg):
   d=(d+unit()*U(.13,.52)+V((0,0,.088))).normalized();path.append(path[-1]+d*l/seg)
  tube(v,f,path,[r*(1-.81*i/seg) for i in range(seg+1)],12 if level<2 else 6)
  if level<3:
   a=U(0,tau)
   for i in range([7,4,4][level]):
    a+=2.4;z=V((cos(a),sin(a),U(-.25,.9)))
    branch(path[seg-i%max(1,seg-1)],(d*.51+z).normalized(),l*U(.49,.79),r*U(.3,.53),level+1)
  elif not bare or R()<.06:
   for i in range(1,5):
    for _ in range(3):
     p=path[i]+unit()*.039
     bloom(p)
     if R()<.69:
      d=unit();sheet(p,d*.122,d.cross(V((0,0,1)))*.023,V((0,0,.023)),pick([6,7,8]))
 branch(V((0,0,-.16)),V((0,0,1)),h*.72,h*.041,0)
 o=mesh('桃枝',v,f,bark);q=mesh('五瓣桃花',pv,pf,pink+[gold]+leaf,ids=colors)
 return o,q
treepts=[(335,284),(385,256),(462,231),(527,223),(593,239),(644,265),(685,270),(311,337),(272,316),(216,306),(334,410),(419,472),(487,467),(552,473),(602,443),(670,430),(729,401),(721,368),(798,372),(762,257),(663,177),(542,191),(410,187),(325,211),(256,245),(201,210),(183,344),(251,365),(302,388),(373,445),(336,530),(429,545),(649,501),(561,546),(724,458),(837,429),(619,137),(362,98),(259,126),(80,187),(183,209),(132,301),(481,36),(736,107),(816,93),(310,14),(884,265)]
trees=[make_tree(U(3.5,4.65),i==4) for i in range(6)]
for j,(u,y0) in enumerate(treepts):
 x,y=xy(u,y0)
 if j==1 or not inside(x,y):continue
 if dist(x,y)<.27:continue
 a=R()*tau;s=U(.71,1.12)
 if j in (0,2):a+=.48
 for t in trees[j%6 if j not in (0,2) else 1]:
  o=obj(('桃树 · 西岸' if j==0 else '桃树 · 东岸' if j==2 else '桃树')if t.name.startswith('桃枝') else '花影',t.data,(x,y,terrain(x,y)))
  o.rotation_euler.z=a;o.scale=(s,s,s)
for i in range(35):
 x=U(9,21);y=U(-14,23)
 if inside(x,y) and dist(x,y)>1:
  a=R()*tau;s=U(.6,.89)
  for t in trees[i%6]:
   o=obj('东侧疏林',t.data,(x,y,terrain(x,y)));o.rotation_euler.z=a;o.scale=(s,s,s)
for pair in trees:
 for o in pair:b.data.objects.remove(o,do_unlink=True)
collection('泉畔 05｜湿草与落英')
v=[];f=[];ids=[]
for i in range(28800):
 x=U(-18,18);y=U(-14,21)
 if not inside(x,y) or dist(x,y)<.12 or abs(x+5)<1.2 and abs(y-9)<1 and R()<.76:continue
 size=U(.06,.31)*(1+.35*sin(3*y+x));c=pick([0,1,2,2,3])
 for j in range(7):
  a=R()*tau;dx=cos(a);dy=sin(a);u=x+dx*.078;t=y+dy*.078;z=terrain(u,t)-.026
  h=size*U(.44,1.25);l=U(.26,1.12)*h;ww=U(.006,.017)
  k=len(v)
  for m in (0,.54,1):
   for sign in (-1,1):v.append((u+dx*l*m*m+dy*ww*(1-m*.91)*sign,t+dy*l*m*m-dx*ww*(1-m*.91)*sign,z+h*(1.32*m-.44*m*m)))
  f.extend([(k,k+1,k+3,k+2),(k+2,k+3,k+5,k+4)]);ids.extend([c]*2)
mesh('驳岸野草',v,f,grass,ids=ids)
v=[];f=[];ids=[]
for i in range(11600):
 x=U(-16,16);y=U(-12,18);a=R()*tau
 if not inside(x,y):continue
 h=dist(x,y)
 if h<-.5 and R()<.81:continue
 z=.006 if h<-.48 else terrain(x,y)+.019
 k=len(v);s=U(.014,.038)
 for j in range(6):
  t=tau*j/6;u=s*cos(t);p=.63*s*sin(t);v.append((x+u*cos(a)-p*sin(a),y+u*sin(a)+p*cos(a),z+.008*sin(t)**2))
 f.append(tuple(range(k,k+6)));ids.append(pick([0,1,3,3,4]))
mesh('落英 · 漂瓣',v,f,pink,ids=ids)
for i in range(4):
 v=[];r=.29+i*.241
 for j in range(5):
  for l in range(112):
   a=tau*l/112;t=r+j*.018+.008*sin(a*8)
   v.append((t*cos(a),t*sin(a),.001+.009*sin(j*pi/4)))
 mesh('涟漪',v,[p[::-1]for p in grid(112,5)],water,(-2,4.31,.002))
collection('泉畔 05b｜贴地蕨丛与野花')
rng=random.getstate();random.seed(771)
v=[];f=[];ids=[]
def blade(p,tip,width,c):
 k=len(v);mid=(tip+p)/2;edge=V((p.y-tip.y,tip.x-p.x,0)).normalized()*width
 v.extend((p,mid+edge,mid+V((0,0,width*.55)),mid-edge,tip))
 f.extend([(k,k+1,k+2,k+3),(k+1,k+4,k+3,k+2)]);ids.extend([c,c])
for i in range(740):
 a=R()*tau
 if i<375:
  rr=radius(a)+U(.07,.42);x=rr*7.45*cos(a);y=rr*8.18*sin(a)
 else:x=U(-16,16);y=U(-13,22)
 if not inside(x,y) or dist(x,y)<.15 or abs(x-bx)<.86 and abs(y-by)<.95:continue
 p=V((x,y,terrain(x,y)-.02))
 for j in range(7):
  a=R()*tau;d=V((cos(a),sin(a),0));r=U(.16,.53);z=V((0,0,U(.14,.44)));c=pick([0,1,2,2])
  if j>2:
   blade(p,p+d*r+z*.74,r*.074,c);continue
  for l in range(11):
   t=l/11;s=(l+1)/11;u=p+d*r*t+z*(1.6*t-t*t);e=p+d*r*s+z*(1.6*s-s*s);blade(u,e,.003,c)
   if l>2:
    for sig in [-1,1]:blade(u,u+d*.034+V((-d.y,d.x,.19))*r*sig*.15*(1.52-t),.012*(1.42-t),c)
mesh('池边蕨丛',v,f,leaf,ids=ids)
random.setstate(rng)
collection('泉畔 06｜山岚与远树')
far=mat('远黛',(.031,.074,.094),(.102,.167,.162),.84,.95)
for i in range(48):
 a=tau*i/48;r=U(51,64);h=U(12,24)
 ball('远山',(r*cos(a),r*sin(a),-3),(U(8,16),U(7,13),h),far,i,24,.35)
for i in range(108):
 a=tau*i/108;r=U(38,44);x=r*cos(a);y=r*sin(a);z=U(4,8)
 v=[];f=[];tube(v,f,[V((0,0,-1)),V((.14,.2,2)),V((0,0,z))],[.38,.2,.11]);mesh('深林',v,f,bark,(x,y,0))
 for j in range(9):
  ball('远林冠',(x+U(-2,2),y+U(-2,2),z+U(-1,2)),(U(.9,2),U(.9,2),U(.9,2.1)),far,i+j,20,.29)
collection('泉畔 07｜晨光与镜位')
world=b.data.worlds.new('晓色');S.world=world;world.use_nodes=True
bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.54,.731,1,1);bg.inputs[1].default_value=.48
for o in S.objects:
 if o.type=='LIGHT':o.hide_render=True
sun=b.data.lights.new('晨曦','SUN');sun.energy=5.2;sun.angle=.092;sun.color=(1,.767,.514)
o=obj('晨曦',sun,(-7,9,14));o.rotation_euler=V((.64,-.55,-.65)).to_track_quat('-Z','Y').to_euler()
fog=b.data.materials.new('水雾');fog.use_nodes=True;t=fog.node_tree;t.nodes.remove(t.nodes.get('Principled BSDF'));node=t.nodes.new('ShaderNodeVolumeScatter');node.inputs['Density'].default_value=.0032;node.inputs['Color'].default_value=(.76,.865,1,1);node.inputs['Anisotropy'].default_value=.38;t.links.new(node.outputs[0],t.nodes.get('Material Output').inputs['Volume'])
o=mesh('晨雾界',[(-60,-60,-2),(60,-60,-2),(60,60,-2),(-60,60,-2),(-60,-60,26),(60,-60,26),(60,60,26),(-60,60,26)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],fog);o.display_type='WIRE';o.hide_set(True)
S.render.engine='CYCLES';S.cycles.device='GPU';S.cycles.samples=24;S.cycles.max_bounces=5;S.cycles.volume_bounces=1;S.cycles.use_denoising=True;S.cycles.sample_clamp_indirect=4
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.62
S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
cams={
 'front':((-6.5,10.37,2.34),(-4.44,6.55,.72),24,0),
 'reverse':((-2.15,1.16,1.38),(-4.92,7.54,.98),31,0),
 'side':((-11.53,4.44,2.34),(-4.28,6.67,.9),39,0),
 'wide':((-2,-20.4,17.9),(0,2.4,0),28,0),
 'plan':((0,5.9,43),(0,5.9,0),36,55),
 'game':((-.65,-19,16),(-.65,4,0),36,32),
 'arrival':((-3.21,11.2,2.2),(-5.35,7.0,1),28,0)}
views={}
for role,(eye,target,lens,span) in cams.items():
 n='willow_'+role
 o=S.objects.get(n) or obj(n,b.data.cameras.new(n))
 o.location=V(eye)+V((X,0,0));o.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler()
 cam=o.data;cam.type='ORTHO' if span else 'PERSP';cam.lens=lens;cam.clip_end=135;cam.clip_start=.035
 if span:cam.ortho_scale=span
 if role in ['front','side','reverse','arrival']:
  cam.dof.use_dof=True;cam.dof.focus_distance=(V(target)-V(eye)).length;cam.dof.aperture_fstop=3.5
 views[role]=dict(camera=n,eye=list(o.location),target=[target[0]+X,*target[1:]],lens=lens,span=span or None)
for j,n in enumerate(['willow_game','willow_arrival'],26):S.timeline_markers.new(n,frame=j).camera=S.objects[n]
S.frame_end=27
S.frame_set(next(m.frame for m in S.timeline_markers if m.name=='willow_front'))
S.camera=S.objects['willow_front']
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  sp=area.spaces.active;sp.overlay.show_overlays=False;sp.region_3d.view_perspective='CAMERA';sp.shading.color_type='MATERIAL'
data=json.loads((base/'map.json').read_bytes())
data['willow']=dict(anchors={n:[n,*list(S.objects[n].location)] for n in ['盘根老桩','搭衣苔石','月白衣与靛蓝披帛','桃树 · 西岸','桃树 · 东岸','泉面 · 内池','涟漪']},materials=[m.name for m in [rock,stone,soil,bark,wood,silk,blue,water,pink[0]]],views=views)
(D/'map.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
S['原始坐标']='M119，x=150+(u-1240)/25，y=(1512-v)/12.5。米制为估计，角色站位 (1088,1424)。'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(D/'island.blend'),compress=True)
print('SAVED',len(S.objects),flush=True)


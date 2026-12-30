import bpy, math, random, numpy as np, sys, json
from mathutils import Vector, Matrix, noise
from pathlib import Path
from math import pi,sin,cos,exp,sqrt,radians
root=Path(__file__).resolve().parent
stage=root/'新稿'
stage.mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:]
random.seed(89714)
R=random.uniform
C=random.choice
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene;s.name='华山论剑台'
s.unit_settings.system='METRIC'
def col(n):
 c=bpy.data.collections.new(n);s.collection.children.link(c);return c
ground=col('01  峰顶花岗岩 · 走位面')
edge=col('02  崖缘与西壁 · 遮挡')
scree=col('03  砾石与风草')
trees=col('04  风剪松')
hills=col('05  深谷 · 岭脊')
cams=col('06  相机 · 日照')
marks=col('07  站位 · 不入镜')
extra=col('08  美术备选 · 亭旗非原文')
def rgb(h):
 if isinstance(h,str):return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1.,)
 return h
def node(t,**kw):
 n=tree.nodes.new('ShaderNode'+t)
 for k,v in kw.items():setattr(n,k,v)
 return n
def setv(n,k,v):
 if isinstance(v,bpy.types.NodeSocket):tree.links.new(v,n.inputs[k])
 else:n.inputs[k].default_value=v
def mathn(op,a,b=0,c=0):
 n=node('Math',operation=op)
 for i,x in enumerate([a,b,c]):setv(n,i,x)
 return n.outputs[0]
def vec(op,a,b=0,c=0):
 n=node('VectorMath',operation=op);setv(n,0,a)
 if op=='SCALE':setv(n,'Scale',b)
 else:setv(n,1,b)
 return n.outputs['Value' if op=='DOT_PRODUCT'else 'Vector']
def colour(v,points):
 n=node('ValToRGB');setv(n,0,v)
 for i,(pos,t)in enumerate(points):
  e=n.color_ramp.elements[i]if i<2 else n.color_ramp.elements.new(pos)
  e.position=pos;e.color=rgb(t)
 return n.outputs[0]
def mix(a,b,x,op='MIX'):
 n=node('MixRGB',blend_type=op);setv(n,0,x);setv(n,1,rgb(a));setv(n,2,rgb(b));return n.outputs[0]
def tex(co,scale,det=5,rough=.57,dist=.18,color=False):
 n=node('TexNoise')
 for k,v in [('Vector',co),('Scale',scale),('Detail',det),('Roughness',rough),('Distortion',dist)]:setv(n,k,v)
 return n.outputs['Color'if color else 'Fac']
def layout(t):
 # Lay out procedural node chains from output towards inputs.
 ranks={}
 def add(n,d):
  if ranks.get(n,-1)>=d:return
  ranks[n]=d
  for k in n.inputs:
   for l in k.links:add(l.from_node,d+1)
 for n in t.nodes:
  if n.type.startswith('OUTPUT'):add(n,0)
 rows={}
 for n,depth in ranks.items():
  n.location=(-260*depth,rows.get(depth,0));rows[depth]=n.location.y-550
def shader(name):
 global tree
 m=bpy.data.materials.new(name);tree=m.node_tree;tree.nodes.clear();return m
def emit(c,power=1):
 e=node('Emission');setv(e,0,c);setv(e,1,power);return e.outputs[0]
def finish(m,base,bump=None,bump_d=.03,rough=.84,fog=0):
 bs=node('BsdfPrincipled');setv(bs,'Base Color',base);setv(bs,'Roughness',rough)
 if bump is not None:
  b=node('Bump');setv(b,'Height',bump);setv(b,'Strength',.65);setv(b,'Distance',bump_d);setv(bs,'Normal',b.outputs[0])
 sh=bs.outputs[0]
 if fog:
  dist=node('CameraData').outputs['View Distance']
  fac=mathn('SUBTRACT',1,mathn('POWER',2.71828,mathn('MULTIPLY',dist,-fog)))
  n=node('MixShader');setv(n,0,fac);setv(n,1,sh);setv(n,2,emit((.52,.656,.836,1),1.08));sh=n.outputs[0]
 setv(node('OutputMaterial'),0,sh);layout(tree)
 return m
def rockmat(name,colors,flat=False,far=False):
 m=shader(name);m.diffuse_color=rgb(colors[1])
 g=node('NewGeometry');pos=g.outputs['Position'];k=.08 if far else 1.
 flow=tex(pos,k*.58,5,.59,.22,True)
 warped=vec('ADD',pos,vec('SCALE',flow,.47/k))
 stretch=vec('MULTIPLY',warped,(1,1,1.8) if not flat else (1.1,1.6,1))
 a=tex(stretch,k*.73,7,.615,.32)
 grain=tex(pos,k*18,4,.62,.12)
 value=mathn('ADD',a,mathn('MULTIPLY',mathn('SUBTRACT',grain,.52),.33))
 cr=colour(value,[(.085,colors[0]),(.43,colors[1]),(.81,colors[2]),(.8,'ded1b9')])
 lichen=colour(tex(warped,2.3*k,5,.64,.1),[(.54,'000000'),(.695,'dbdbdb')])
 cr=mix(cr,'736947',lichen)
 fleck=colour(grain,[(.3,'24211e'),(.59,'bfc1b9'),(.69,'ffffff')])
 cr=mix(cr,fleck,.40,'MULTIPLY')
 height=mathn('ADD',mathn('MULTIPLY',a,1.65),mathn('MULTIPLY',grain,.32))
 for scale,strength,width in [(.55 if flat else .30,.82,.0031),(.92,.33,.0014)] if not far else []:
  v=node('TexVoronoi',feature='DISTANCE_TO_EDGE')
  setv(v,'Vector',stretch);setv(v,'Scale',scale*k)
  e=colour(v.outputs['Distance'],[(.0002,'000000'),(width,'444444'),(.010,'efefef'),(.014,'ffffff')])
  weather=colour(tex(pos,.94,4),[(.27,'171717'),(.49,'adadad'),(.68,'ffffff')])
  flake=mix('ffffff',e,weather)
  cr=mix(cr,flake,strength,'MULTIPLY');height=mathn('ADD',height,mathn('MULTIPLY',flake,.12))
 patina=tex(vec('MULTIPLY',pos,(1.3,1.1,.25)),3.5*k,6,.71,.32)
 mottled=colour(patina,[(.22,'262325'),(.47,'8c8176'),(.65,'dbd9ce'),(.78,'ffffff')])
 cr=mix(cr,mottled,.55,'MULTIPLY')
 cr=mix(cr,colour(tex(pos,k*53,3,.68),[(.28,'423a31'),(.70,'f7f5f1')]),.32,'MULTIPLY')
 if far:
  cr=mix(cr,'1e332a',colour(tex(warped,.18,5,.66),[(.42,'000000'),(.62,'ebebeb')]))
 else:
  cr=mix(cr,'b9b499',colour(tex(pos,6.0,5,.71),[(.65,'000000'),(.76,'cfcfcf')]))
 height=mathn('ADD',height,mathn('MULTIPLY',patina,.34))
 return finish(m,cr,height,.031 if flat else .052 if not far else .71,.81,.00225 if far else 0)
def simple(name,a,b,scale=6,rough=.8):
 m=shader(name);m.diffuse_color=rgb(a)
 val=tex(node('NewGeometry').outputs['Position'],scale,4)
 return finish(m,colour(val,[(.22,a),(.8,b)]),val,.012,rough)
floor=rockmat('风磨石坪 · 石英裂隙',['51493e','9c9487','ccc6b9'],True)
stone=rockmat('山壁 · 淡黄苔与灰麻',['282732','807a70','bfb8aa'])
slate=rockmat('深岩 · 断层',['262631','575453','918d80'])
farstone=rockmat('远山 · 空气透视',['232938','545461','898883'],False,True)
forest=rockmat('远山 · 林带',['111a18','233328','4c4e35'],False,True)
bark=simple('松皮','211415','685340',13)
needles=[simple('松针 '+str(i),a,b,4)for i,(a,b)in enumerate([('091813','334736'),('112118','676b30'),('131918','43492b')])]
dry=[simple('霜草 '+str(i),a,b,8)for i,(a,b)in enumerate([('51381c','dabc78'),('76663e','e3cc93'),('54451e','96944a')])]
timber=simple('旧木','331f1b','7c5033');tile=simple('陶瓦','1c202b','54555a');cloth=simple('素麻','8b7955','e7ddc2')
def obj(name,data,group):
 ob=bpy.data.objects.new(name,data);group.objects.link(ob);return ob
def mesh(name,group,v,fa,materials,idx=None,smooth=True):
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],fa);me.update()
 ob=obj(name,me,group)
 for m in materials:me.materials.append(m)
 if idx is not None:me.polygons.foreach_set('material_index',idx)
 if smooth:me.polygons.foreach_set('use_smooth',[True]*len(fa))
 return ob
def ns(x,y,z):return noise.noise((x,y,z),noise_basis='PERLIN_NEW')
def ridge(x):return 8.6+.44*sin(.85*x)+.34*cos(1.94*x)+.27*ns(3*x,0,1)+.082*ns(14*x,1,7)
def elev(x,y):
 z=.051*ns(x*.53,y*.62,7)+.031*ns(x*1.46,y*1.6,2)+.016*ns(x*4.1,y*4.4,2.8)+.005*ns(x*13,y*13,7)
 return z+.032*sin(x*.78+y*.33)-max(0,x-6.3)**1.33*.32-.42*max(0,abs(x)-10)-.1*max(0,-10-y)**1.6
def grid(nx,ny):
 return [(q,q+1,q+1+nx,q+nx)for j in range(ny-1)for q in range(j*nx,(j+1)*nx-1)]
nx,ny=451,355
def coords(i,j):
 x=-12.5+29*i/(nx-1);y=-14+(ridge(x)+14)*j/(ny-1)
 return x,y,elev(x,y)
vv=[coords(i,j)for j in range(ny)for i in range(nx)]
mesh('岩坪与东侧下山坡 · 一体曲面',ground,vv,grid(nx,ny),[floor])
# The summit edge and the entire descending cliff share the same boundary vertices.
outline=vv[:nx]+vv[2*nx-1::nx]+vv[-2:-nx-1:-1]+vv[-2*nx::-nx]
v=[];fa=[];l=len(outline)
for j in range(54):
 for i,(x,y,z) in enumerate(outline):
  t=j/53;d=t*113
  scale=1+min(1,d*.7)*(.02+.11*ns(x*.44,y*.44,d*.17))+.017*d
  v.append((x*scale,y*scale,z-d))
  if j:
   q=j*l+i;r=j*l+(i+1)%l;fa.append((q,r,r-l,q-l))
mesh('临谷断崖 · 高差 113 m',edge,v,fa,[slate])
def rock(name,x,y,z,rx,ry,h,mat=stone,grp=edge,n=33,rings=21,lean=0):
 a=R(0,6.28);v=[];fa=[];seed=R(0,100)
 strength=R(.13,.23);beta=R(.35,.83)
 for j in range(rings):
  t=j/(rings-1);p=(t-.5)*pi
  r=max(.0005,cos(p))**beta
  Z=.5+.5*math.copysign(abs(sin(p))**.68,sin(p))
  for i in range(n):
   th=2*pi*i/n;xx=math.copysign(abs(cos(th))**.72,cos(th))*r;yy=math.copysign(abs(sin(th))**.76,sin(th))*r
   dd=1+strength*(ns(xx*2,yy*2,seed+Z*2)+.5*ns(xx*5,yy*5,seed+Z*5)+.19*ns(xx*15,yy*15,seed+Z*14))
   v.append((x+rx*(dd*(xx*cos(a)-yy*sin(a))+lean*Z),y+ry*dd*(xx*sin(a)+yy*cos(a)),z+h*(Z+.065*xx+.04*yy+.059*ns(xx*3,yy*3,seed+Z))))
   if j:
    q=(j-1)*n+i;r2=(j-1)*n+(i+1)%n;fa.append((q,r2,r2+n,q+n))
 fa.extend([tuple(reversed(range(n))),tuple(range(n*(rings-1),n*rings))])
 ob=mesh(name,grp,v,fa,[mat])
 return ob
# Bare wall, near vertical toward east. Its central section is kept clear for the human shadow.
v=[];fa=[];W=182;H=102
def wallx(y,z):return -6.85+.098*z+.076*ns(1,y*1.4,z*1.4)+.038*ns(8,y*4,z*4)+.012*ns(8,y*10,z*10)+.045*sin(2*y+z*.6)
for j in range(H):
 for i in range(W):
  y=-3.45+i*7.3/(W-1);t=j/(H-1)
  z=-.33+t*(5.95+.44*sin(1.6*y)+.24*ns(2*y,1,1)-.092*y*y)
  v.append((wallx(y,z),y,z))
wall=mesh('光壁 · 受影区朝东',edge,v,grid(W,H),[stone])
mod=wall.modifiers.new('背岩厚度','SOLIDIFY');mod.thickness=1.58
for j in range(16):
 y=R(-3.58,3.98);x=R(-8.34,-7.76)
 rock('西嶂 · 板状断石',x,y,-1.3,R(.62,1.23),R(.54,1.2),R(4.7,6.1)+.76*cos(y*.83),C([slate,stone]),lean=R(-.35,.17))
for x,y,w1,w2,H1 in [(-6.94,-3.23,1.48,1,4.71),(-6.7,3.69,1.11,1.03,3.76),(-6.35,-3.6,1.12,.97,2.7),(-5.87,-4.53,1.21,.93,1.74),(-6.13,4.14,.91,1.28,2.0),(-5.6,4.7,.88,.75,1.21),(-4.6,-5.64,1.03,1.13,1.2),(4.89,-3.47,1.57,1.05,2.62),(4.88,-5.05,1.19,1.1,1.71),(5.75,-3.39,1,.96,2.04),(5.1,-2.34,.78,.87,1.1),(4.2,-5.3,.72,.64,.92),(-5.27,7.89,1.2,.8,1.41),(3.85,7.55,1.36,1.1,1.24),(5.38,6.7,1.44,1.32,2.68)]:
 rock('崖石 · 分景',x,y,-.44,w1,w2,H1,C([slate,stone]),n=51,rings=35,lean=R(-.32,.32))
rock('黄药师 · 坐石',4.23,2.55,-.41,1.03,.76,.91,stone,n=45,rings=24)
for i in range(50):
 a=R(-1,1);x=C([-1,1])*R(3.9,6.6);y=R(-10,-5.84)
 rr=R(.24,1.24);rock('前景 · 碎岩',x,y,elev(x,y)-.45*rr,rr,.7*rr,R(.57,1.42)*rr,C([slate,stone]),n=19,rings=13)
for i in range(46):
 x=R(-10,12);y=ridge(x)-.05
 if abs(x)<2.35 or -3.8<x<-1.2:continue
 r=R(.18,.76);rock('崖唇 · 嶙石',x,y,elev(x,y)-r*.87,r,r*.9,r*R(1,1.98),C([slate,stone]),n=17,rings=13)
# Jagged mountain chains: closed parametric crests with hundreds of receding spurs.
for j,(rad,amp,level)in enumerate([(55,27,-23),(112,45,-12),(219,65,-5),(362,92,14),(540,109,36),(828,166,67),(1150,210,93)]):
 N=1570;M=43;v=[];fa=[];mi=[]
 for l in range(M):
  t=l/(M-1)
  for i in range(N):
   ang=2*pi*i/N;dx=cos(ang);dy=sin(ang)
   a0=j*4+2
   H=sum([abs(ns(dx*f,dy*f,a0))*(3.8/f)**.81 for f in [3.8,8,17,38,86,162]])
   lift=(H-.59)*amp*.57-.034*rad+.008*rad*ns(dx*345,dy*345,9+j)+.017*rad*ns(dx*152,dy*152,9+j)
   fl=ns(dx*18,dy*18,6*t+j)+.5*ns(dx*38,dy*38,9*t+j)
   r=rad*(.49+.51*t+.084*fl+.165*ns(dx*6,dy*6,3+j))
   hh=level+lift-(1-t)**1.38*(rad*.83+103)+fl*amp*(1-t)*.26
   v.append((dx*r,dy*r,hh))
   if l:
    u=(l-1)*N+i;k=(l-1)*N+(i+1)%N
    fa.append((k,u,u+N,k+N));mi.append(int(fl<.03 or t<.89))
 mesh('云岭 · %d 米'%rad,hills,v,fa,[farstone,forest],mi)
saved_rng=random.getstate()
for i in range(12):
 x=R(-52,-14) if i<7 else R(36,57);y=R(63,105)
 r=R(5,17);top=R(-9,5)
 rock('山腰 · 切脊',x,y,-110,r,.93*r,110+top,farstone,hills,n=40,rings=37,lean=R(-.25,.25))
for i in range(17):
 x=C([-1,1])*R(21,44);y=R(76,104);r=R(6.3,12.8)
 rock('冠峰 · 断壁',x,y,-58,r,r*.97,59+R(-3,5),C([forest,farstone]),hills,n=39,rings=31,lean=R(-.38,.38))
random.setstate(saved_rng)
for i in range(70):
 side=C([-1,1]);x=side*R(39,139);y=R(21,143);r=R(5,22)
 top=R(-38,1)+(2 if side==1 else 0)
 if abs(x)/y<.31:top-=12
 rock('危峰 · 谷壑',x,y,-110,r,.82*r,110+top,farstone,hills,n=45,rings=34,lean=R(-.5,.5))
# Lightweight grouped meshes for twigs, long needles, and loose stone.
class Bag:
 def __init__(self):self.v=[];self.f=[];self.ids=[]
 def add(self,pts,faces,idx):
  base=len(self.v);self.v.extend(pts);self.f.extend([tuple(a+base for a in f)for f in faces]);self.ids.extend([idx]*len(faces))
 def flush(self,name,grp,mats,sm=True):
  return mesh(name,grp,self.v,self.f,mats,self.ids,sm)
 def stick(self,a,b,r,r2,idx=0,n=7):
  a=Vector(a);b=Vector(b);ax=(b-a).normalized()
  X=ax.orthogonal().normalized();Y=ax.cross(X)
  pts=[p+d*(X*cos(i*2*pi/n)+Y*sin(i*2*pi/n)) for p,d in [(a,r),(b,r2)]for i in range(n)]
  self.add(pts,[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]+[tuple(range(n,2*n))],idx)
def pine(x,y,z,scale,flip=1):
 branches=Bag();need=Bag()
 def pos(a,b,c):return Vector((x+scale*flip*a,y+scale*b,z+scale*c))
 trunk=[(0,0,0),(-.13,.05,.56),(.09,.09,1.2),(.32,.12,1.56),(.34,.18,2.0),(.21,.13,2.33),(.28,.1,2.7),(.76,.12,3.1),(1.38,.07,3.32),(1.76,.11,3.44)]
 for j in range(1,len(trunk)):branches.stick(pos(*trunk[j-1]),pos(*trunk[j]),(.184-j*.015)*scale,(.172-j*.015)*scale,0,11)
 for j in range(27):
  k=C([3,4,5,6,6,7,7,8,8,9]);A=pos(*trunk[k])
  a=R(-pi,pi);L=scale*R(.91,2.24)*(1.47-.086*k);D=Vector((flip*cos(a),sin(a),0))
  B=A+D*.37*L+Vector((0,0,R(-.12,.28)*scale));F=A+D*L+Vector((flip*.32*scale,0,R(.14,.59)*scale))
  branches.stick(A,B,.038*L,.024*L);branches.stick(B,F,.027*L,.004*L)
  for e in range(7):
   q=R(.23,.99);p=B.lerp(F,q);aa=a+R(-1.31,1.31)
   end=p+Vector((cos(aa)*R(.19,.56)*scale,sin(aa)*R(.17,.54)*scale,R(.12,.34)*scale))
   branches.stick(p,end,.014*scale,.003*scale,0,5)
   for g in range(11):
    sprout=end+Vector((R(-.205,.205),R(-.19,.19),R(-.071,.125)))*scale
    branches.stick(end,sprout,.004*scale,.001*scale,0,4)
    for t in range(24):
     aa=R(0,6.28);length=R(.044,.167)*scale
     off=Vector((.009*sin(aa),-.009*cos(aa),.004))*scale
     tip=sprout+Vector((cos(aa),sin(aa),R(-.32,1.32)))*length
     need.add([sprout-off,sprout+off,tip],[(0,1,2)],C([0,0,0,1,2]))
 branches.flush('松 · 枝干',trees,[bark]);need.flush('松 · 针簇',trees,needles,False)
for args1 in [(-5.82,-5.82,-.24,1.19,1),(-6.86,8.07,-.08,.69,-1),(6.43,-4.15,-.28,.91,-1),(5.47,7.22,.01,.47,-1),(-9.53,-3.63,.14,.81,1),(8.51,6.24,-1.1,.59,-1)]:
 pine(*args1)
gr=Bag();rocks=Bag()
for i in range(5700):
 x=R(-8,9);y=R(-11,8)
 if y>-5.9 and abs(x)<3.85 and y<7.45:continue
 if -6.8<x<-3.7 and -2.75<y<3.19:continue
 if -3.4<x<2.92 and y>-7.35:continue
 if x>4 and -1.35<y<2:continue
 z=elev(x,y)-.009
 r=R(.015,.21)**1.22
 vv=[(x+r*cos(a),y+.74*r*sin(a),z+R(-.02,.02)) for a in [0,1.2,2.4,3.6,4.8]]
 rocks.add(vv+[(x+.18*r,y+.11*r,z+r*.69)],[(j,(j+1)%5,5) for j in range(5)],random.randrange(2))
 if i%3:continue
 length=R(.061,.46)
 for j in range(17):
  aa=R(0,6.28);L=R(.31,1.15)*length;X=x+R(-.09,.09);Y=y+R(-.09,.09)
  dx=cos(aa)*L*.62-.45*L;dy=sin(aa)*L*.64;sz=.006
  gr.add([(X-sz,Y,z),(X+sz,Y,z),(X+dx*.28+sz*.62,Y+dy*.32,z+L*.68),(X+dx*.28-sz*.62,Y+dy*.32,z+L*.68),(X+dx,Y+dy,z+L*.86)],[(0,1,2,3),(3,2,4)],random.randrange(3))
gr.flush('风草 · 崖隙',scree,dry,False);rocks.flush('碎屑',scree,[stone,slate],False)
# Atmosphere: physically separate cloud banks below the lip. 
def skies(sunvec,night=False):
 global tree
 wo=bpy.data.worlds.new('破晓' if night else '晴曦');tree=wo.node_tree;tree.nodes.clear()
 v=vec('SCALE',node('TexCoord').outputs['Normal'],-1);sp=node('SeparateXYZ');setv(sp,0,v);z=sp.outputs[2]
 z=mathn('ADD',z,.27)
 gradient=colour(z,[(0,'8592a3'),(.245,'fff1e2'),(.34,'fbe2c4'),(.46,'94b6d4'),(.74,'7692bb'),(1,'486695')])
 clouds=tex(vec('MULTIPLY',v,(3.1,2.5,12)),1.9,7,.63,.34)
 val=colour(clouds,[(.38,'000000'),(.56,'8c8c8c'),(.69,'f4f4f4')])
 gradient=mix(gradient,'fff1e2',val)
 dot=vec('DOT_PRODUCT',v,tuple(sunvec))
 for power,strength in [(13,.4),(76,.72),(630,3.3),(5500,4.2),(63300,14)]:
  fac=mathn('POWER',mathn('MAXIMUM',0,dot),power)
  gradient=mix(gradient,(strength,strength*.665,strength*.36,1),fac,'ADD')
 if night:gradient=mix(gradient,(.17,.245,.49,1),1,'MULTIPLY')
 n=node('Background');setv(n,'Color',gradient);setv(n,'Strength',.26 if night else 1.14)
 setv(node('OutputWorld'),0,n.outputs[0]);layout(tree);return wo
def mist():
 m=shader('谷雾 · 随地势断开')
 pos=node('NewGeometry').outputs['Position'];n1=tex(pos,.014,6,.61,.14);n2=tex(pos,.083,4)
 density=mathn('ADD',n1,mathn('MULTIPLY',n2,.17))
 fac=colour(density,[(.53,'000000'),(.65,'606060'),(.78,'e2e2e2')])
 n=node('MixShader');setv(n,0,fac);setv(n,1,node('BsdfTransparent').outputs[0]);setv(n,2,emit((1.15,1.25,1.41,1)))
 setv(node('OutputMaterial'),0,n.outputs[0]);layout(tree)
 for h in [-18,-34,-55,-79]:
  v=[]
  for j in range(149):
   for i in range(149):
    x=(i-74)*5;y=(j-74)*5;v.append((x,y,h+ns(x*.02,y*.018,h)*12+ns(x*.064,y*.064,h)*3))
  o=mesh('云谷 · '+str(h),hills,v,grid(149,149),[m]);o.visible_shadow=False;o.visible_diffuse=False
mist()
sunvec=Vector((.442,.872,.179)).normalized()
s.world=skies(sunvec)
sun=obj('朝日 · 投影光',bpy.data.lights.new('朝日','SUN'),cams)
sun.rotation_euler=(-sunvec).to_track_quat('-Z','Y').to_euler();sun.location=(8,11,9)
sun.data.energy=7.45;sun.data.color=(1,.759,.565);sun.data.angle=.014
def camera(name,xyz,tgt,lens):
 ca=obj(name,bpy.data.cameras.new(name),cams);ca.location=xyz
 ca.data.lens=lens;ca.data.clip_end=3500;ca.data.clip_start=.045
 ca.rotation_euler=(Vector(tgt)-ca.location).to_track_quat('-Z','Y').to_euler();return ca
hero=camera('A · 进场广角',(0,-11.68,3.09),(.06,1.36,1.67),22)
duel=camera('B · 对掌平视',(-.68,-6.97,1.42),(.01,.61,1.03),36)
reverse=camera('C · 崖缘反打',(.6,6.95,1.71),(0,-.62,1.13),30)
shadow=camera('D · 石壁受影',(-1.23,-2.28,1.55),(-6.66,.08,1.11),31)
drop=camera('E · 临崖俯视',(-.86,4.87,3.25),(.12,9.16,-.41),22)
reveal=camera('F · 崖后再入',(.51,-.93,1.55),(-5.11,4.26,1.18),32)
seated=camera('G · 坐石观战',(-.7,-1.35,1.78),(4.16,2.6,.99),35)
exitcam=camera('H · 迎日下坡',(2.31,-1.22,2.08),(8.7,1.22,.03),24)
def mark(name,x,y):
 o=obj(name,None,marks);o.empty_display_type='CIRCLE';o.empty_display_size=.32;o.location=(x,y,elev(x,y)+.025);return o
for nm,x,y in [('中场 · 郭靖',-1.58,.43),('中场 · 对手',1.58,.43),('黄蓉 · 旁观',-3.6,2.94),('洪七公 · 等候',-2.3,4),('欧阳锋 · 受影',-5.95,1.54),('欧阳锋 · 崖后',-10.44,.43),('石块 · 坠谷',.3,8.25),('下山 · 坡口',6,.28)]:
 mark(nm,x,y)
s.camera=hero
s['source_line']=13880;s['design']='第四十回 · 崖后、临谷、坐石、秃壁与下山口';s['stage']='场景制作候选 · 非实景测绘'
s.render.engine='CYCLES';s.cycles.max_bounces=3;s.cycles.transparent_max_bounces=5
s.cycles.samples=24;s.cycles.use_denoising=True
def gpu(s):
 prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX';prefs.refresh_devices()
 if any(t.type=='OPTIX' for t in prefs.devices):
  for t in prefs.devices:t.use=t.type=='OPTIX'
  s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
gpu(s)
s.render.resolution_x=3200;s.render.resolution_y=1800;s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=97;s.render.filepath='//../bg89_广角3D.jpg'
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
for screen in bpy.data.screens:
 for a in screen.areas:
  if a.type=='VIEW_3D':
   a.spaces.active.clip_end=3500;a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.shading.color_type='MATERIAL'
# Historic costume concept variant, explicitly off in the book layout.
def pavilion():
 T=Bag();x=-5.86;y=-7.87
 def box(a,b,z,w,d,h,idx):
  T.add([(x+a+u*w/2,y+b+v*d/2,z+j*h) for j in (0,1) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],idx)
 box(0,0,-.42,3.25,3.22,.99,2);box(0,0,.57,3.38,3.34,.1,2)
 for j in range(4):box(1.76+j*.28,0,.0,.29,1.8,.67-j*.165,2)
 for i in [-1,1]:
  for j in [-1,1]:
   a=x+i*1.31;b=y+j*1.31
   T.stick((a,b,.66),(a,b,.89),.168,.137,2,12);T.stick((a,b,.86),(a,b,3.1),.094,.088,0,14)
   for k in range(4):box(i*1.31,j*1.31,2.8+.092*k,.28+.11*k,.28+.11*k,.087,0)
  box(0,i*1.32,2.7,3.03,.13,.21,0);box(i*1.32,0,2.7,.13,3.03,.21,0)
  for j in [-1,1]:
   box(0,i*1.31,1.19,2.62,.116,.12,0)
   box(-1.31,0,1.19,.116,2.62,.12,0)
  for j in range(15):
   box((j-7)*.163,i*1.31,.68,.054,.073,.53,0)
   if i<0:box(-1.31,(j-7)*.163,.68,.06,.05,.54,0)
 for side in range(4):
  u=Vector((cos(side*pi/2),sin(side*pi/2),0));v=Vector((-u.y,u.x,0))
  def pt(q,t):
   return Vector((x,y,3.01+1.38*t**1.54+.31*abs(q)**4*(1-t)**3))+(u+v*q)*1.92*(1-.98*t)
  for i in range(37):
   q=i/18-1
   for j in range(9):
    t=j/9;e=(j+1)/9
    if i<36:T.add([pt(q,t),pt(q+1/18,t),pt(q+1/18,e),pt(q,e)],[(0,1,2,3)],1)
    T.stick(pt(q,t),pt(q,e),.038*(1-.79*t),.038*(1-.79*e),1,6)
    if i==0:T.stick(pt(q,t)+Vector((0,0,.059)),pt(q,e)+Vector((0,0,.059)),.079,.078,1)
 T.stick((x,y,4.29),(x,y,4.79),.175,.014,1,12)
 T.flush('观峰亭 · 可选',extra,[timber,tile,stone],False)
 for x,y,h in [(3.86,-5.87,4.23),(-3.71,6.94,2.81),(4.41,5.61,3.12)]:
  flag=Bag();flag.stick((x,y,-.31),(x,y,h),.054,.034,0,9);flag.stick((x-.51,y,h-.13),(x+.51,y,h-.13),.026,.023,0,9)
  flag.stick((x,y,h),(x,y,h+.18),.049,.001,1,9)
  v=[]
  for j in range(51):
   t=j/50
   for i in range(11):
    w=i/10-.5;v.append((x+w*.68*(1-.15*t)-t*t*.63,y+.108*sin(11*t+6*w)*t-.37*t*t,h-.145-1.81*t+.071*t*sin(22*w+3*t)))
  flag.add(v,grid(11,51),2);flag.flush('素幡 · 可选',extra,[timber,tile,cloth],False)
pavilion()
artcam=camera('J · 美术附景',(-2.16,-13.44,2.46),(-.73,.03,1.76),21)
extra.hide_render=True;extra.hide_viewport=True
day=col('09  日出 · 平行光');day.objects.link(sun);cams.objects.unlink(sun)
night=s.copy();night.name='华山论剑台 · 月隐'
night.view_layers[0].layer_collection.children[day.name].exclude=True
night.world=skies((-sunvec),True)
night.view_settings.exposure=-1.8
night.camera=duel;night.render.filepath='//../bg89_月隐.jpg'
nightlights=bpy.data.collections.new('10  月隐 · 天光');night.collection.children.link(nightlights)
light=obj('山口散射',bpy.data.lights.new('蓝调','AREA'),nightlights);light.location=(.3,4,9);light.data.energy=1900;light.data.size=17;light.data.color=(.50,.66,1.)
bpy.context.window.scene=s
def testfig():
 body=Bag()
 def pt(x,y,z):return (-5.95+x,1.54+y,.02+z)
 body.stick(pt(0,0,.79),pt(0,0,1.42),.146,.205)
 body.stick(pt(0,0,1.4),pt(0,0,1.58),.082,.08)
 body.stick(pt(0,0,1.53),pt(0,0,1.74),.096,.112,0,18);body.stick(pt(0,0,1.74),pt(0,0,1.8),.112,.048,0,18)
 for d1 in [-1,1]:
  body.stick(pt(0,d1*.087,.88),pt(-.12,d1*.16,.46),.103,.082)
  body.stick(pt(-.12,d1*.16,.46),pt(.07,d1*.22,.06),.079,.058)
  body.stick(pt(.1,d1*.22,.06),pt(-.15,d1*.22,.05),.065,.041)
  A=pt(0,d1*.16,1.38);B=pt(-.18,d1*.38,1.24 if d1<0 else 1.58)
  D=pt(-.54,d1*.46,1.51 if d1<0 else 1.79)
  body.stick(A,B,.075,.06);body.stick(B,D,.062,.044);body.stick(D,Vector(D)+Vector((-.11,0,.042)),.053,.044)
 return body.flush('测试标尺 · 仅供校验',marks,[timber])
bpy.ops.wm.save_as_mainfile(filepath=str(stage/'bg89.blend'),compress=True)
if 'test' in args:
 s.render.resolution_percentage=31;s.cycles.samples=10
 for ca in [hero,shadow,artcam]:
  if ca==artcam:extra.hide_render=False;extra.hide_viewport=False
  if ca==shadow:fig=testfig()
  s.camera=ca;s.render.filepath=str(root/(ca.name[0]+'试.jpg'));bpy.ops.render.render(write_still=True)
  if ca==shadow:bpy.data.objects.remove(fig,do_unlink=True)
 extra.hide_render=True;extra.hide_viewport=True
 night.render.resolution_percentage=31;night.cycles.samples=8;night.render.filepath=str(root/'I试.jpg')
 bpy.ops.render.render(write_still=True,scene=night.name)

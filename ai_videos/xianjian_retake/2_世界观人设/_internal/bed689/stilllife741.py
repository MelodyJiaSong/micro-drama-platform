"""厨下细节。在原物体坐标中细分，保持物件归属和受力支点。"""
import bpy,math,random
from mathutils import Vector as V
from math import pi,sin,cos
from balance741 import stain,mathinput
def shape(o,v,f):
 m=o.data;assert m.users==1 and not o.library and not m.library
 m.clear_geometry();m.from_pydata(v,[],f);m.update()
 assert len(m.vertices)==len(v) and len(m.polygons)==len(f)
 return m
def greens(o,rng,bunch):
 # 根茎仍落在菜篮、案面原来的支点。深绿叶片两侧不规则卷曲并随重力下垂。
 old=[q.co.copy()for q in o.data.vertices]
 v=[];f=[];tones=[];u=rng.uniform
 if bunch:
  start=V((0,0,min(q.z for q in old)))
  count=rng.randint(5,8);size=u(.85,1.27);angle=u(-pi,pi)
  length=max(q.z for q in old)-start.z
 else:
  root=sorted(old,key=lambda q:q.z)
  start=(root[0]+root[1])*.5;end=(root[-2]+root[-1])*.5
  count=1;size=u(.81,1.13);angle=math.atan2(end.y-start.y,end.x-start.x)
  length=max(q.z for q in old)-start.z
 n,m=11,8
 for k in range(count):
  yaw=angle+2.4*k;seed=u(0,6.28)
  d=V((cos(yaw),sin(yaw),0));cross=V((-d.y,d.x,0));z=V((0,0,1))
  width=u(.018,.039)*size if bunch else u(.023,.038)
  h=length*size*u(.79,1.08)
  r=(.021+.051*k/count)*size if bunch else (end-start).xy.length
  r=max(r,.018);curl=.21*k/count if bunch else .085
  base=len(v)
  for i in range(n+1):
   t=i/n
   a=start+z*(h*(t-curl*t**3))+d*(r*(.184*t+.816*t**2))+cross*(.006*sin(pi*t)*cos(t*3+seed))
   scale=.002+width*(max(.0,sin(pi*t**1.51))**.71)
   for j in range(m+1):
    b=2*j/m-1.;g=abs(b)
    edge=1+(.094*sin(t*19+seed)+.046*cos(t*39+seed))*g**2
    fold=.14*b*sin(3*t+seed)+.32*g**1.43+.104*cos(t*14+seed)*g*g
    p=a+cross*(b*scale*edge)+(z*.63-d*.81)*(scale*fold)
    v.append(p[:])
    if i and j:
     a0=len(v)-1;f.append([a0-m-2,a0-m-1,a0,a0-1]);tones.append(1 if j in (4,5) and t<.856 else 0)
 oldmat=o.data.materials[0]
 mesh=shape(o,v,f)
 pale=bpy.data.materials.get(oldmat.name+' · 叶筋')
 if not pale:
  pale=oldmat.copy();pale.name=oldmat.name+' · 叶筋'
  tr=pale.node_tree
  if tr:
   bs=next((q for q in tr.nodes if q.type=='BSDF_PRINCIPLED'),None)
   if bs:stain(tr,bs,(1.81,1.31,1.17),'浅茎')
 mesh.materials.append(pale)
 for p,i in zip(mesh.polygons,tones):p.use_smooth=True;p.material_index=i
 return len(mesh.vertices)
def billet(o,rng,wood):
 # 端面随机留出树皮、斧劈面及髓心。沿原有长轴插入弯曲中段。
 mesh=o.data;old=[p.co.copy()for p in mesh.vertices]
 assert len(old)==14 and len(mesh.materials)==1
 length=max(q.z for q in old);u=rng.uniform
 r=.04291;cut=u(.36,.82);theta=u(-.27,.27);front=u(.007,.136);back=length-u(.002,.063)
 n=19;v=[];f=[];color=[];twist=u(-.13,.14);seed=u(-3.14,3.14)
 for a in range(5):
  t=[.0,.004,.479,.994,1.][a]
  for j in range(n):
   angle=theta+2*pi*j/n+t*twist
   x=min(cut,cos(angle))*r; y=sin(angle)*r
   scale=(1.-.015*abs(.5-t))*(.944 if a in (0,4)else 1)*(.998+.045*cos(3*angle+seed)+.032*sin(angle*5+seed))
   z=front*(1-t)+back*t+(.009*sin(angle+seed)+.002*cos(3*angle+seed))*abs(t-.5)*2.
   v.append((x*scale,y*scale,z))
   if a:
    p=(a-1)*n+j;q=(a-1)*n+(j+1)%n
    f.append([p,q,q+n,p+n]);color.append(2 if x>=cut*r-.0001 else 0)
 f.extend([list(reversed(range(n))),list(range(4*n,5*n))]);color.extend([1,1])
 mesh=shape(o,v,f);mesh.materials.append(wood[0]);mesh.materials.append(wood[1])
 attr=mesh.attributes.new(name='树心',type='FLOAT_VECTOR',domain='CORNER')
 c=V((u(-.081,.048),u(-.077,.043),0))
 for p,i in zip(mesh.polygons,color):
  p.material_index=i
  if i!=1:continue
  for idx in p.loop_indices:
   src=mesh.vertices[mesh.loops[idx].vertex_index].co-c
   attr.data[idx].vector=(src.x*11.76,src.y*10.93,0)
 mesh.update()
 return dict(size=[round(front,4),round(back,4)],vertices=len(v))
def endgrain():
 # 使用本工程已打包的同一柴房树心材质，复制后仅在厨下使用。
 core=next(q for q in bpy.data.materials if q.library and q.name.startswith('逍 · 木芯0'))
 core=core.copy();core.name='灶旁 · 年轮'
 side=bpy.data.objects['灶旁劈柴'].data.materials[0].copy()
 side.name='灶旁 · 劈开的木芯'
 bs=next(q for q in side.node_tree.nodes if q.type=='BSDF_PRINCIPLED')
 stain(side.node_tree,bs,(1.982,1.717,1.572),'浅木质部')
 return [core,side]
def adjust(s):
 changes={};rng=random.Random(741215);wood=endgrain()
 for o in sorted(list(s.objects),key=lambda q:q.name):
  if o.library or o.hide_render or o.type!='MESH':continue
  n=o.name.split('.')[0]
  if n in ('青菜','叶菜'):changes[o.name]=greens(o,rng,n=='青菜')
  elif n=='灶旁劈柴':changes[o.name]=billet(o,rng,wood)
  elif n in ('桌面','椅背','椅背枨','椅搭脑','椅面','靠背','桌沿','椅板','腰枨','椅座'):
   for mod in o.modifiers:
    if mod.type!='BEVEL':continue
    r=mod.width
    if n=='椅背':mod.width=.0194
    else:mod.width=min(max(.00812,1.278*r),.014)
    mod.segments=max(5,mod.segments)
    changes[o.name]=[r,mod.width]
 assert sum(n.startswith('灶旁劈柴')for n in changes)==21
 assert sum(n.startswith('青菜')or n.startswith('叶菜')for n in changes)==34
 bpy.context.view_layer.update()
 return changes

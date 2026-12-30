"""X、Y 为卧房内西南角的米制局部坐标。+X 指向书案，+Y 指向两组格窗。"""
import bpy,math,random,bmesh,json,hashlib,sys,os
from pathlib import Path
from math import sin,cos,pi,sqrt,exp,radians,atan2
from mathutils import Vector as V,Matrix,Euler
w=Path(__file__).resolve().parent
BASE=V((5,-.5,3.6))
# The PAL98 bed backs onto planks. The first pair begins past the foot of the bed,
# the east pair frames the desk. Drive openings, sashes, diffusion and lighting together.
BEDROOM_WINDOWS=(2.544,5.003)
LATTICE_SPAN=1.76
random.seed(409)
U=random.uniform
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n','utf8')
def coords(at):return V(at)+BASE
def col(c):
 if isinstance(c,str):return tuple(((int(c[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))
 return c
def mat(name,hex,rough=.59,metal=0,style='',axis=0,glow=0):
 name='逍 · '+name+('XYZ'[axis] if style=='wood' else '')
 if (m:=bpy.data.materials.get(name)):return m
 m=bpy.data.materials.new(name);m.use_nodes=True
 c=col(hex);m.diffuse_color=(*c,1);m.roughness=rough;m.metallic=metal
 tree=m.node_tree;N=tree.nodes
 def node(t,x,y):
  n=N.new('ShaderNode'+t);n.location=(x,y);return n
 def link(a,out,b,inp):tree.links.new(a.outputs[out],b.inputs[inp])
 bs=N.get('Principled BSDF');bs.location=(500,0)
 bs.inputs['Base Color'].default_value=(*c,1)
 bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
 N.get('Material Output').location=(850,20)
 if glow:
  bs.inputs['Emission Color'].default_value=(*c,1);bs.inputs['Emission Strength'].default_value=glow
 if not style:return m
 co=node('TexCoord',-1320,100)
 v=node('VectorMath',-1130,100);v.operation='MULTIPLY'
 link(co,'Object',v,0)
 stretch={'wood':[1.735 if i==axis else 21.63 for i in range(3)],'linen':[74,98,107],'stone':[3]*3,'paper':[19,12,16],'rush':[27,55,19],'leaf':[18]*3}.get(style,[4,4,4])
 v.inputs[1].default_value=stretch
 info=node('ObjectInfo',-1050,-290)
 noise=node('TexNoise',-860,170);noise.noise_dimensions='4D'
 noise.inputs['Scale'].default_value=1.45 if style=='wood' else .83
 noise.inputs['Detail'].default_value=6.5;noise.inputs['Roughness'].default_value=.59;noise.inputs['Distortion'].default_value=.189 if style=='wood' else .07
 seed=node('Math',-865,-330);seed.operation='MULTIPLY';seed.inputs[1].default_value=600
 link(info,'Random',seed,0);link(seed,0,noise,'W');link(v,0,noise,'Vector')
 fine=node('TexNoise',-605,-300);fine.inputs['Scale'].default_value=8.3 if style=='wood' else 3;fine.inputs['Detail'].default_value=3
 fine.inputs['Distortion'].default_value=.46;link(v,0,fine,'Vector')
 mix=node('Math',-375,65);mix.operation='MULTIPLY_ADD'
 link(noise,'Fac',mix,0);mix.inputs[1].default_value=.78
 add=node('Math',-380,-155);add.operation='MULTIPLY';add.inputs[1].default_value=.22;link(fine,'Fac',add,0);link(add,0,mix,2)
 colors=node('ValToRGB',-140,160);ramp=colors.color_ramp
 ramp.elements[0].position=.21;ramp.elements[1].position=.8
 if style=='wood':stops=[(.21,.24),(.38,.42),(.411,.585),(.44,.496),(.51,.810),(.568,1.01),(.63,1.14),(.8,1.59)]
 else:stops=[(.21,.45),(.50,.93),(.8,1.32)]
 for i,(u,y) in enumerate(stops):
  el=ramp.elements[0] if i==0 else ramp.elements[-1] if i==len(stops)-1 else ramp.elements.new(u)
  el.color=(*[min(1,x*y**(1 if j==0 else 1.07))for j,x in enumerate(c)],1)
 link(mix,0,colors,0);link(colors,'Color',bs,'Base Color')
 bump=node('Bump',151,-250);bump.inputs['Strength'].default_value=.36 if style in ('wood','rush') else .23;bump.inputs['Distance'].default_value=.0057 if style=='wood' else .0014
 link(mix,0,bump,'Height');link(bump,'Normal',bs,'Normal')
 if style in ('linen','rush'):bs.inputs['Sheen Weight'].default_value=.23
 if style=='wood':
  bs.inputs['Specular IOR Level'].default_value=.22
  # hand-worn discolouration, grain and pore scale are independent
  pore=node('TexNoise',-586,-685);pore.inputs['Scale'].default_value=126;pore.inputs['Detail'].default_value=3.5
  link(co,'Object',pore,'Vector');second=node('Bump',122,-488)
  second.inputs['Strength'].default_value=.329;second.inputs['Distance'].default_value=.00124
  link(pore,'Fac',second,'Height');link(second,'Normal',bump,'Normal')
  rr=node('MapRange',158,10);rr.inputs['To Min'].default_value=rough+.17;rr.inputs['To Max'].default_value=rough-.166
  link(noise,'Fac',rr,'Value');link(rr,0,bs,'Roughness')
 return m
palette={
 '栗':'744B34','枣':'653823','旧':'5A3B2B','暖':'8B6144','墨':'38231C','焦':'402B21','柏':'995F37','柱':'4D3022','沿':'7B5033',
 '红':'713125','朱':'8D4331','剑':'B68759','边':'845638','柜':'6B4832','地A':'8E6950','地B':'89634C','地C':'936D51','地D':'805E47',
 '墙A':'704B34','墙B':'68442F','墙C':'79533B','墙D':'704C37',
}
def wood(kind,axis=0):
 c=col(palette[kind]);y=sum(i*j for i,j in zip(c,[.28,.575,.145]))
 col2=tuple((.767*v+.233*y)*(.81 if kind.startswith('墙')else .92)for v in c)
 return mat(kind,col2,.568 if kind.startswith('地') else .627,style='wood',axis=axis)
class Room:
 def __init__(self,scene,name):
  self.scene=scene;self.name=name;self.root=bpy.data.collections.new(name);scene.collection.children.link(self.root)
  self.cur=self.root;self.pins={};self.groups={};self.counts={};self.first=None
  self.collision={}
 def group(self,key,desc,block=False):
  label='逍 · '+desc
  if key not in self.groups:
   self.groups[key]=bpy.data.collections.new(label)
   self.root.children.link(self.groups[key]);self.collision[key]=block
  self.cur=self.groups[key];self.tag=key
  return self.cur
 def new(self,label,data):
  o=bpy.data.objects.new('卧 · '+label,data);self.cur.objects.link(o);o['part']=self.tag
  if self.collision[self.tag]:o['circulation']=True
  return o
 def pin(self,tag,o):self.pins[tag]=[o.name,*[round(v,5)for v in o.location]];return o
 def mesh(self,label,verts,faces,m,at=(0,0,0),smooth=False,b=0,rot=None):
  geo=bpy.data.meshes.new(label);geo.from_pydata(verts,[],faces);geo.update()
  if m:geo.materials.append(m)
  o=self.new(label,geo);o.location=coords(at)
  if rot is not None:o.rotation_euler=rot
  if smooth:
   for f in geo.polygons:f.use_smooth=True
  if b>0:
   be=o.modifiers.new('圆钝边角','BEVEL');be.width=b;be.segments=3 if b>.004 else 2;be.limit_method='ANGLE';be.harden_normals=True
   if not smooth:o.modifiers.new('面法向','WEIGHTED_NORMAL')
  return o
 def box(self,n,x,y,z,a,b,c,m,edge=.002,rot=None):
  if isinstance(m,str):m=wood(m,max(range(3),key=(a,b,c).__getitem__))
  v=[(a*i/2,b*j/2,c*k/2)for k in (-1,1)for j in (-1,1)for i in (-1,1)]
  f=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
  return self.mesh(n,v,f,m,(x,y,z),b=min(min(a,b,c)*.32,edge),rot=rot)
 def wall(self,n,x,y,z,x2,y2,z2,m,edge=.002):
  return self.box(n,(x+x2)/2,(y+y2)/2,(z+z2)/2,abs(x2-x),abs(y2-y),abs(z2-z),m,edge)
 def lathe(self,n,x,y,z,profile,m,N=36,rot=None,cap=True):
  v=[];f=[]
  for j,(h,r) in enumerate(profile):
   for i in range(N):
    a=i*pi*2/N;v.append((r*cos(a),r*sin(a),h))
    if j>0:
     t=j*N+i;l=j*N+(i+1)%N
     f.append((t-N,l-N,l,t))
  if cap:f.extend([tuple(range(N-1,-1,-1)),tuple(range(len(v)-N,len(v)))])
  o=self.mesh(n,v,f,m,(x,y,z),True,rot=rot)
  if cap:o.data.polygons[-1].use_smooth=o.data.polygons[-2].use_smooth=False
  return o
 def rod(self,n,a,b,r,m,r2=None,N=12,rect=False):
  a,b=V(a),V(b);u=b-a
  if isinstance(m,str):m=wood(m,2)
  rot=u.to_track_quat('Z','Y').to_euler()
  if rect:return self.box(n,*((a+b)/2),r,r if r2 is None else r2,u.length,m,.002,rot)
  return self.lathe(n,*a,[(0,r),(u.length,r if r2 is None else r2)],m,N,rot)
 def thread(self,n,pts,r,m,smooth=False,cyclic=False):
  cr=bpy.data.curves.new(n,'CURVE');cr.dimensions='3D';cr.bevel_depth=r;cr.bevel_resolution=1;cr.resolution_u=4
  sp=cr.splines.new('BEZIER' if smooth else 'POLY')
  a=sp.bezier_points if smooth else sp.points;a.add(len(pts)-1)
  for k,pt in enumerate(pts):
   p=a[k];p.co=pt if smooth else (*pt,1)
   if smooth:p.handle_left_type=p.handle_right_type='AUTO'
  sp.use_cyclic_u=cyclic;cr.materials.append(m)
  o=self.new(n,cr);o.location=BASE;return o
 def sheet(self,n,F,m,X=28,Y=28,thickness=.0):
  row=X+1;v=[F(i/X,j/Y)for j in range(Y+1)for i in range(X+1)]
  f=[(t,t+1,t+1+row,t+row)for j in range(Y)for i in range(X)for t in [j*row+i]]
  o=self.mesh(n,v,f,m,smooth=True)
  if thickness:o.modifiers.new('厚度','SOLIDIFY').thickness=thickness
  return o
 def light(self,n,pos,target,power,color=(1,.86,.73),size=1,h=0,kind='AREA',angle=1.1):
  lamp=bpy.data.lights.new(n,kind);lamp.color=color;lamp.energy=power
  if kind=='AREA':
   lamp.shape='RECTANGLE' if h else 'DISK';lamp.size=size
   if h:lamp.size_y=h
  elif kind=='SPOT':
   lamp.spot_size=angle;lamp.spot_blend=.34;lamp.shadow_soft_size=size
  else:lamp.shadow_soft_size=size
  o=self.new(n,lamp);o.location=coords(pos)
  o.rotation_euler=(V(target)-V(pos)).to_track_quat('-Z','Y').to_euler()
  return o
def color_set():
 return dict(
 linen=mat('旧亚麻','A89985',.83,style='linen'),seam=mat('缝线','AF9073',.8,style='linen'),
 ink=mat('松烟','2C2921',.84),brass=mat('旧黄铜','967441',.61,.69,'stone'),pot=mat('黄泥陶','886345',.51,style='stone'),
 paper=mat('素纸','D1B88B',.84,style='paper'),leaf=mat('盆叶','526021',.53,style='leaf'),
 mat=mat('草席','A78963',.76,style='rush'),dark=mat('沉褐','2E2119',.81,style='paper'),
 woodcut=mat('木炭轮廓','482E1B',.73),ceramic=mat('青白釉','DFD6BD',.28,style='stone'),
 tile=mat('青灰瓦','6B6763',.74,style='stone'),plaster=mat('石灰','D2BE9B',.84,style='stone'))


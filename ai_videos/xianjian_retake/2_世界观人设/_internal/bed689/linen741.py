"""仅余杭本楼。重铺原有床帐曲面，修出壶口，校正高架七坛，增加木案与陶面使用痕迹。"""
import sys,math,bpy,numpy as np
from pathlib import Path
from mathutils import Vector as V
from math import pi
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B))
from balance741 import stain,mathinput
from botany741 import data
def base(o):return o.name.split('.')[0]
def phase(i):return .347+int(i)*2.39996322
def crest(u,v,seed):
 p=phase(seed)
 # 每束布的收拢处与下沿宽度不同。上缘固定在帐架，不改床的挂点。
 a=pi*(29.1+math.sin(.723*p)*3.7)*u+p+1.43*np.sin(6*pi*u+p)+.72*np.cos(12.2*pi*u-.47*p)
 ridges=np.sin(a-.38*v)*(.013+.006*np.cos(5*pi*u-p))+.004*np.sin(2*a-.42*v+p)
 hem=-.018*(np.sin(3.16*pi*u+p*.63)**2)-.012*np.sin(5*pi*u-p)+.006*np.sin(a-.52)
 return ridges,hem*((1-v)**1.5)
def cloth(s):
 units={};tops={};edges=[];zips={}
 for o in s.objects:
  k=base(o)
  if k not in ('掖起的帐幔','纱幔额边','两侧幔纱','锦被','铺床夹被','帐沿缀带','衾边','衾脚','被口窄边'):continue
  assert not o.library and o.data.users==1
  if o.type=='CURVE':
   if k=='帐沿缀带':edges.append(o)
   continue
  if o.type!='MESH':continue
  v,_=data(o);n=len(v);f=int(o.name.split('.')[-1])if '.'in o.name else 0
  p=phase(f);original=v.copy()
  if k=='纱幔额边':
   assert n==165*8
   a=np.arange(n);u=(a%165)/164;t=(a//165)/7
   lateral,fall=crest(u,t,f)
   v[:,1]+=(lateral-.017*np.sin(u*52*pi))*(.92-.124*t)
   v[:,2]+=fall
   tops[o.name]=np.array([o.matrix_world@V(pt) for pt in v[:165]])
  elif k=='掖起的帐幔':
   assert n==55*30
   a=np.arange(n);u=(a%55)/54;t=(a//55)/29
   x,y,z=v.T.copy();sign=np.sign(x[54]-x[0]);height=np.maximum(0.,(t-.352)/.648)
   # 斜拉边由布带向上弯曲，布带高度原位。褶子在收束前后扇形张开。
   z0=abs(z[0]-.596)<.1 and f<=1
   topedge=(.286 if z0 else .843)*u*np.sin(pi*height)**1.28
   v[:,0]-=sign*(.154+.039*math.sin(p))*topedge
   v[:,0]+=.005*np.sin(p+27*u+t*6)*np.sin(pi*(t-.356))
   q=pi*(7.21+1.148*np.cos(p))*u+.843*np.sin(pi*2*u+p)+.67*np.sin(6*t+p)
   d=np.minimum(1.,abs(t-.356)*11.51)
   lift=np.sin(pi*height)*(.093+.032*np.cos(p))*u
   v[:,1]+=d*((.0218+.019*np.sin(pi*height))*np.cos(q)-.019*np.sin(q*2.04+.316)+.013*np.cos(11*t+5*u+p)-.027*np.sin(pi*height)*u)
   v[:,2]-=lift
   v[:,2]+=(.008*np.cos(q+p)+.016*np.sin(pi*u))*d*(1-t)**2
  elif k=='两侧幔纱':
   assert n==71*15
   a=np.arange(n);u=(a%71)/70;t=(a//71)/14
   sign=1 if f%2 else -1
   v[:,0]+=sign*(.024*np.sin(21.46*pi*u+p+.95*np.cos(12*u+t))+.011*np.sin(t*5+16*u-p)-.026*np.sin(26*pi*u))*(.82+t*.06)
   v[:,2]+=.0125*(1-t)*np.sin(27.22*u+5*t+p)
  elif k in ('锦被','铺床夹被'):
   cols=93 if k=='锦被'else 127
   assert n%cols==0
   rows=n//cols
   a=np.arange(n);u=(a%cols)/(cols-1);t=(a//cols)/(rows-1)
   surface=v[:,2].reshape(rows,cols)
   # 压掉连续正弦褶，保留被芯厚度、包边接触、床尾拐角。
   radius=5;blur=np.pad(surface,((0,0),(radius,radius)),mode='edge')
   blur=np.mean([blur[:,z:z+cols]for z in range(2*radius+1)],axis=0)
   surface[:]=.44*surface+.56*blur
   weight=(np.sin(pi*u)**.83)*np.clip(t*18,0,1)*np.clip((1-t)*16,0,1)
   height=.009*np.cos(11*u+4*t-p)+.012*np.sin(8*t-3.3*u+p)
   for j,(wx,wy,width,l,delta)in enumerate([(.18,.32,.043,.412,.042),(.571,.766,.089,.305,.036),(.683,.271,.059,.193,-.021),(.42,.482,.054,.335,.03),(.87,.614,.047,.38,.044)]):
    w=u-wx+.058*np.cos(p+j)+(.306*np.sin(p+12.11*j))*(t-wy)+.057*np.sin(5*t+p+j)
    core=np.exp(-((t-wy)/l)**2)
    height+=core*delta*(np.exp(-(w/width)**2)-.46*np.exp(-((w+.967*width)/(.79*width))**2))
   v[:,2]+=weight*height
   v[:,1]+=.0087*np.sin(8*u-p+6*t)*weight
  else:continue
  assert np.isfinite(v).all()
  dist=np.linalg.norm(v-original,axis=1)
  o.data.vertices.foreach_set('co',v.ravel());o.data.update()
  units[o.name]=dict(vertices=n,maxShift=float(dist.max()))
 for o in edges:
  controls=[pt for q in o.data.splines for pt in [*q.points,*q.bezier_points]]
  mid=o.matrix_world@V(controls[len(controls)//2].co[:3])
  name=min(tops,key=lambda n:(V(tops[n][82])-mid).length)
  rim=tops[name];mx=o.matrix_world.inverted_safe()
  for j,pt in enumerate(controls):
   pos=mx@V(rim[round(164*j/max(1,len(controls)-1))])
   if len(pt.co)==4:pt.co=(*pos,pt.co[3])
   else:
    delta=pos-pt.co;pt.co=pos;pt.handle_left+=delta;pt.handle_right+=delta
  units[o.name]=dict(trim=name,points=len(controls))
 assert len(tops)==5 and len(edges)==4
 return units
def jars(s):
 # 常态、事后两版共用七坛。保留原左格四坛、右格取三坛，各自移同组盖布与麻绳。
 key='hall · 柜台背后 · 陶瓶瓷碗'
 items=[q for c in bpy.data.collections if c.name.split('.')[0]==key for q in c.objects if q.name in s.objects and base(q)in ('黑陶酒坛','坛盖','坛口封','酒坛红布','扎绳')]
 jars=sorted([q for q in items if base(q)=='黑陶酒坛' and q.location.z>2.26],key=lambda q:q.location.x)
 assert len(jars)==9
 points=[];removed=[];changes={}
 for i,ob in enumerate(jars):
  x=ob.location.x
  group=[q for q in items if abs((q.matrix_world@(sum(map(V,q.bound_box),V((0,0,0)))/8)).x-x)<.064 and (q.matrix_world@(sum(map(V,q.bound_box),V((0,0,0)))/8)).z>2.25]
  assert len(group)==5 and all(not q.parent and not q.library for q in group),(i,[q.name for q in group])
  if i in (5,7):
   removed.extend(group)
  elif i>3:
   dx={4:.122,6:0.,8:-.131}[i]
   for part in group:
    if dx:part.location.x+=dx;changes[part.name]=dx
   points.append(ob.name)
  else:points.append(ob.name)
 names=[q.name for q in removed]
 assert len(names)==10 and len(points)==7
 for q in removed:bpy.data.objects.remove(q,do_unlink=True)
 return dict(retired=names,centres={q:list(s.objects[q].location)for q in points},moves=changes)
def mouth(o):
 m=o.data;v,idx=data(o);N=len(v)//2
 assert N==16 and len(v)==32 and m.users==1 and not m.library
 z0,z1=float(v[:,2].min()),float(v[:,2].max());assert z1>z0
 bottom=float(np.linalg.norm(v[:N,:2],axis=1).mean());top=float(np.linalg.norm(v[N:,:2],axis=1).mean())
 verts=[];faces=[];inside=[]
 # 实开口与深色内壁延至壶腹。外缘卷口，局部有烧制不匀和倾斜。
 profile=[(0,bottom),(.124,bottom*1.135),(.337,bottom*.926),(.616,top*1.153),(.863,top*.935),(.952,top*1.016),(.995,top*1.071),(1.009,top*1.02),(1.011,top*.891),(1.,top*.816),(.941,top*.765),(.784,top*.764),(.541,top*.846),(.27,bottom*.58),(.14,bottom*.61)]
 n=40
 for j,(t,r)in enumerate(profile):
  for i in range(n):
   a=i*math.tau/n;b=r*(1+.013*math.sin(3.014*a+t*1.48)+.007*math.sin(a*8-.4))
   verts.append((b*math.cos(a),b*math.sin(a),z0+t*(z1-z0)+.000428*math.sin(3*a+.52)))
   if j:
    k=(j-1)*n+i;h=(j-1)*n+(i+1)%n
    faces.append((k,h,h+n,k+n));inside.append(int(j>=11))
 a=m.materials[0];inner=a.copy();inner.name='壶口内胎 · '+o.name
 bs=next(q for q in inner.node_tree.nodes if q.type=='BSDF_PRINCIPLED')
 stain(inner.node_tree,bs,(.187,.172,.166),'内膛陶土色')
 mathinput(inner.node_tree,bs,'Roughness','MAXIMUM',.742,'内壁')
 m.clear_geometry();m.from_pydata(verts,[],faces)
 m.materials.append(inner)
 m.polygons.foreach_set('material_index',np.asarray(inside,np.int32))
 for p in m.polygons:p.use_smooth=True
 m.update()
 return dict(bore=2*top*.765,depth=(z1-z0)*.86,lips=n,vertices=len(verts))
def patina(mat,wood):
 # 避免单调的木面和瓷釉。图案按米制物体坐标采样，细颗粒只改变反光、口沿和底色。
 tr=mat.node_tree
 bs=next(b for b in tr.nodes if b.type=='BSDF_PRINCIPLED')
 def node(cls,x,y):
  n=tr.nodes.new('ShaderNode'+cls);n.location=(x,y);return n
 link=tr.links.new
 loc=node('TexCoord',-2104,-116);v=loc.outputs['Object']
 text=node('TexNoise',-1510,-211)
 text.inputs['Scale'].default_value=44.67 if wood else 133.16;text.inputs['Detail'].default_value=4.6;text.inputs['Roughness'].default_value=.717
 link(v,text.inputs['Vector'])
 chip=node('ValToRGB',-1270,-266);chip.color_ramp.elements[0].position=.277
 chip.color_ramp.elements[0].color=(.56,.438,.327,1) if wood else (.552,.506,.443,1)
 chip.color_ramp.elements[1].position=.637 if wood else .426
 chip.color_ramp.elements[1].color=(1.113,1.041,.958,1) if wood else (1.042,1.03,.99,1)
 link(text.outputs['Fac'],chip.inputs[0])
 main=bs.inputs['Base Color']
 tint=node('MixRGB',-700,-691);tint.label='露出原色的磨痕'if wood else '窑火微斑'
 tint.blend_type='MULTIPLY';tint.inputs[0].default_value=.756 if wood else .717
 if main.is_linked:link(main.links[0].from_socket,tint.inputs[1])
 else:tint.inputs[1].default_value=main.default_value
 link(chip.outputs['Color'],tint.inputs[2]);output=tint.outputs[0]
 if wood:
  # 吃茶留下的浅弧，中心随每件家具变化，绝不改变桌面几何。
  rs=node('ObjectInfo',-2527,-849)
  def value(fn,a,b,x,y):
   q=node('Math',x,y);q.operation=fn
   for i,t in enumerate((a,b)):
    if isinstance(t,(float,int)):q.inputs[i].default_value=t
    else:link(t,q.inputs[i])
   return q.outputs[0]
  centre=node('CombineXYZ',-1976,-842)
  rand=rs.outputs['Random']
  link(value('MULTIPLY',rand,.326,-2223,-841),centre.inputs[0]);centre.inputs[1].default_value=-.231
  dist=node('VectorMath',-1668,-688);dist.operation='DISTANCE'
  flatten=node('VectorMath',-1960,-494);flatten.operation='MULTIPLY'
  flatten.inputs[1].default_value=(1,1,0)
  link(v,flatten.inputs[0]);link(flatten.outputs[0],dist.inputs[0]);link(centre.outputs[0],dist.inputs[1])
  tt=value('SUBTRACT',dist.outputs['Value'],.0554,-1454,-718)
  aa=value('ABSOLUTE',tt,0.,-1266,-743)
  vv=value('MULTIPLY',aa,307.,-1056,-761)
  fall=value('MAXIMUM',value('SUBTRACT',1.,vv,-854,-827),0.,-645,-878)
  b=node('MixRGB',-342,-826);b.blend_type='MULTIPLY'
  link(output,b.inputs[1]);link(value('MULTIPLY',fall,text.outputs['Fac'],-485,-1113),b.inputs[0])
  b.inputs[2].default_value=(.476,.323,.218,1);output=b.outputs[0]
 link(output,main)
def crockery(s):
 mouths={};targets={};moved=[]
 for o in list(s.objects):
  if o.library or not o.material_slots or o.hide_render:continue
  tag=base(o)
  if tag in ('乌陶提壶','陶提梁') or (tag in ('壶嘴','壶盖','提梁耳')and 9.20<o.location.x<9.91 and -4.98<o.location.y<-4.05):
   a=o.material_slots[0].material
   if a and not a.library:
    m=a.copy();m.name='余杭陶作 · 北席乌陶 · '+o.name
    bs=next((b for b in m.node_tree.nodes if b.type=='BSDF_PRINCIPLED'),None)
    if bs:
     stain(m.node_tree,bs,(.395,.42,.462),'低温黑陶')
     mathinput(m.node_tree,bs,'Metallic','MULTIPLY',0,'陶胎')
     mathinput(m.node_tree,bs,'Roughness','MAXIMUM',.623,'涩釉')
     mathinput(m.node_tree,bs,'Specular IOR Level','MINIMUM',.209,'细亮口沿')
     o.material_slots[0].link='OBJECT';o.material_slots[0].material=m;moved.append(o.name)
  if tag=='壶嘴':mouths[o.name]=mouth(o)
  if tag in ('桌面','中席茶杯','翻茶杯','中席白壶','白瓷壶','乌陶提壶','南席净瓶','壶嘴','陶提梁','茶碗','斗笠碗'):
   mat=o.material_slots[0].material
   if mat and not mat.library and mat.node_tree and any(q.type=='BSDF_PRINCIPLED' for q in mat.node_tree.nodes):targets[mat.name]=(mat,tag=='桌面')
 for mat,iswood in targets.values():patina(mat,iswood)
 assert len(mouths)==7
 return dict(openings=mouths,ironware=moved,wear=list(targets))
def adjust(s):
 changes={'jars':jars(s)}
 print('JARS',len(changes['jars']['centres']),flush=True)
 changes['fabric']=cloth(s)
 print('LINEN',len(changes['fabric']),flush=True)
 changes['glaze']=crockery(s)
 bpy.context.view_layer.update()
 print('GLAZE',changes['glaze']['ironware'],flush=True)
 return changes

import bpy,math,sys,json,hashlib,os
from pathlib import Path
from mathutils import Vector,Quaternion
from math import sin,cos,pi,radians
base=Path(__file__).resolve().parent
drama=base.parents[3]
def read(p):return json.loads(p.read_text('utf8'))
allshots=read(base/'timeline.json')
places=read(base/'places.json')
idx={r['key']:r for r in read(drama/'2_世界观人设/_internal/asset_index.json')}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rgba(h):
 return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1.,)
def mat(h):
 n='cloth_'+h
 if n not in bpy.data.materials:
  m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=rgba(h);m.node_tree.nodes.get('Principled BSDF').inputs[0].default_value=m.diffuse_color
 return bpy.data.materials[n]
def add(n,obj=None,P=None,xyz=(0,0,0)):
 o=bpy.data.objects.new(n,obj);s.collection.objects.link(o);o.parent=P;o.location=xyz
 return o
def loft(n,P,c,rings,h,seg=16,flat=False):
 vs=[];fs=[]
 for j,ring in enumerate(rings):
  z,x,y,*shift=ring
  for k in range(seg):
   a=2*pi*k/seg;vs.append((x*cos(a),y*sin(a)+(shift[0]if shift else 0),z))
   if j:
    b=(j-1)*seg+k;e=(j-1)*seg+(k+1)%seg;fs.append((b,e,e+seg,b+seg))
 fs.extend([tuple(reversed(range(seg))),tuple(range(len(vs)-seg,len(vs)))])
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.materials.append(mat(h))
 if not flat:me.polygons.foreach_set('use_smooth',[True]*(len(fs)-2)+[False,False])
 return add(n,me,P,c)
def oval(n,P,pt,siz,h):
 x,y,z=siz
 return loft(n,P,pt,[(z*sin(j*pi/10),x*cos(j*pi/10),y*cos(j*pi/10))for j in range(-5,6)],h)
def rod(n,P,a,b,r,h,end=None,N=12):
 v=Vector(b)-Vector(a);end=r if end==None else end
 o=loft(n,P,a,[(0,r,r),(v.length,end,end)],h,N)
 o.rotation_euler=v.to_track_quat('Z','Y').to_euler();return o
def block(n,P,c,whd,h):
 a,b,z=whd;o=loft(n,P,c,[(-z/2,a/1.414,b/1.414),(z/2,a/1.414,b/1.414)],h,4,True)
 for v in o.data.vertices:
  x,y=v.co.x,v.co.y;v.co.x=a/2*(1 if x>0 or y>b*.1 else -1);v.co.y=b/2*(1 if y>b*.1 or x<-.1*a else -1)
 # corners in increasing azimuth
 for j,v in enumerate(o.data.vertices):v.co.x=[1,1,-1,-1][j%4]*a/2;v.co.y=[-1,1,1,-1][j%4]*b/2
 return o
def key(o,f,xyz=None,rot=None,sc=None):
 if xyz!=None:o.location=xyz;o.keyframe_insert('location',frame=f)
 if rot!=None:o.rotation_euler=tuple(map(radians,rot));o.keyframe_insert('rotation_euler',frame=f)
 if sc!=None:o.scale=(sc,sc,sc);o.keyframe_insert('scale',frame=f)
def bone(n,P,v):return add(n,None,P,v)
def info(pl):
 bg=places[pl][0];path=drama/idx[bg]['path']/'planning'/(bg+'.blend')
 if pl in ('bank','inn'):path=drama/'_internal/preview'/bg/('机位联动.blend' if pl=='inn'else bg+'.blend')
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
 s=bpy.data.scenes['布景检查'] if pl=='inn'else bpy.context.scene
 info={}
 for o in s.objects:
  if o.type=='MESH':
   bounds=[tuple(o.matrix_world@Vector(v))for v in o.bound_box]
   mi=[round(min(x),2)for x in zip(*bounds)]
   ma=[round(max(x),2)for x in zip(*bounds)]
   info[o.name]=[mi,ma,len(o.data.vertices),[m.name for m in o.data.materials if m]]
  elif o.type=='LIGHT':info[o.name]=[o.type,o.data.type,int(o.data.energy)]
 return info
data={};used=set()
for p in places:
 if (p not in ('bank','inn'))and places[p][0]in used:continue
 data[p]=info(p)
 if p not in ('bank','inn'):used.add(places[p][0])
(base/'source/survey.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')

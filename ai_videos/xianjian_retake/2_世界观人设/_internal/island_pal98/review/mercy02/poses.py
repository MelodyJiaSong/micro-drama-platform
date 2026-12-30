from pathlib import Path
import hashlib,json,sys,os
mine=Path(os.environ['REVIEW_DIR'])
root=mine.parent.parent
proj=root.parents[2]
rel=lambda p:Path(p).resolve().relative_to(Path.cwd()).as_posix()
read=lambda p:json.loads(Path(p).read_bytes())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
write=lambda name,obj:(mine/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2,default=lambda x:x.item() if hasattr(x,'item') else str(x))+'\n',encoding='utf-8',newline='\n')
kitpath=root/'kits/v2'/f"{os.environ['KIT_NAME']}.json"
import bpy,math,collections
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from mathutils.bvhtree import BVHTree
k=read(kitpath)
scene=bpy.context.scene
obs=scene.objects
assert bpy.app.version[:2]==(5,2) and Path(bpy.data.filepath).resolve()==Path(k["project"]["path"]).resolve()
def vec(v):return [round(x,6) for x in v]
def bounds(o):
 vs=[o.matrix_world@Vector(v) for v in o.bound_box]
 return [vec(f(v[j] for v in vs) for j in range(3))for f in (min,max)]
def record(o):
 return dict(pos=vec(o.matrix_world.translation),bounds=bounds(o),dims=vec(o.dimensions),collection=[c.name for c in o.users_collection],type=o.type,hide=o.hide_render,materials=[s.material.name if s.material else None for s in o.material_slots],data=o.data.name if o.data else None)
import numpy as np
from mathutils import Matrix
from math import sin,cos,radians,pi
meta=read(mine/'objects.json')
inv=read(mine/'inventory.json')
layout=read(k['layout']['path'])['mercy']
tech=read(k['technical']['path'])
now={o.name:o for o in obs}
statue=bpy.data.collections['水中白衣观音 · 不计守阵像']
cast=bpy.data.collections['mercy · 独立观音周围的观望位置']
S=[o.name for o in statue.objects]
P=[o.name for o in cast.objects]
def wh(n):
 obj=now[n]
 return obj.matrix_basis.copy() if obj.parent is None else obj.matrix_world.copy()
def allverts(n):
 o=now[n]
 m=o.data
 a=np.empty(len(m.vertices)*3,dtype=np.float32)
 m.vertices.foreach_get('co',a)
 mat=np.asarray(wh(n))
 return a.reshape((-1,3))@mat[:3,:3].T+mat[:3,3]
def bds(v):return [vec(v.min(axis=0)),vec(v.max(axis=0))]
def group(vv):
 return bds(np.concatenate(list(vv)))
origins={n:vec(wh(n).translation) for n in P}
out={'blender':bpy.app.version_string,'threads':scene.render.threads,'opened':rel(bpy.data.filepath),'source_sha256':k['project']['sha256'],'camera_setup':{},'proxy_basis':origins,'proxy_blender_location':{n:vec(now[n].location) for n in P},'unparented_static':all(not now[n].parent and not now[n].constraints and not now[n].modifiers for n in P),'proxy_materials':sorted(set(s.material.name for n in P for s in now[n].material_slots if s.material)),'proxy_layer':[(c.name,c.hide_viewport,c.hide_render)for c in bpy.data.collections if c==cast or c.name.startswith('18 ·')],'statue':[n for n in S],'objects':{},'materials':{},'anchor_deltas':{}}
print('proxy',out['unparented_static'],origins['左足.036'],origins['眉心.036'],out['proxy_layer'],flush=True)
print('mod',[(n,len(now[n].modifiers),now[n].type) for n in S if now[n].modifiers or now[n].type!='MESH'],flush=True)

def nearby(o):
 lo,hi=o['bounds']
 return lo[0]<-54.65 and hi[0]>-67 and lo[1]<-72 and hi[1]>-79.75 and lo[2]<3 and hi[2]>-.25
grounds=[n for n,o in meta.items() if nearby(o) and (o['collection'][0] in ('承重绿叶','褐色接驳叶','灰白水桩') or n in S[:10]) and o['type']=='MESH']
stone=[n for n in S if n.startswith(('台心.','八角台身.','八边包石.'))]
grounds=sorted(set(grounds+stone))
top=[n for n in S if n not in stone]
print('sets',len(grounds),len(stone),len(top),len(P),flush=True)
deps=bpy.context.evaluated_depsgraph_get()
def build(names):
 V=[];F=[];N=[]
 for n in names:
  o=now[n]
  if o.type!='MESH':continue
  mesh=(o.evaluated_get(deps).data if o.modifiers else o.data)
  at=wh(n);first=len(V)
  V.extend([at@v.co for v in mesh.vertices])
  F.extend([tuple(first+j for j in f.vertices)for f in mesh.polygons])
  N.extend([n]*len(mesh.polygons))
 return BVHTree.FromPolygons(V,F,all_triangles=False),N
def cast_ray(data,point,direction,distance=20):
 tree,names=data
 p,normal,fi,d=tree.ray_cast(Vector(point),Vector(direction).normalized(),distance)
 if p is None:return None
 return [names[fi],vec(p),round(d,6)]
base=build(grounds)
nature=build([n for n in grounds if n not in stone])
sacred=build(top)
architecture=build(S)
geom=build(grounds+top)
print('trees loaded',flush=True)
def drop(x,y,source=base,h=1):
 return cast_ray(source,(x,y,h),(0,0,-1),5.0)
def height(x,y):
 d=drop(x,y)
 return None if not d else d[1][2]
from collections import Counter
A=read(mine/'geometry.json')
statics={'project':k['project'],'version':bpy.app.version_string,'solver':'using unparented factory proxy mesh transformed from matrix_basis. yaw relative to delivered south-facing static mark. z corrected by first contact. no dynamic simulation.','stations':{},'valid_range_near_table':{},'camera_rays':{},'route':[]}
footnames=['左足.036','右足.036']
world0=np.array(A['proxy_origin'],dtype=np.float64)
body={n:allverts(n)-world0 for n in P}
H=body['头部.036'].mean(axis=0)
shoulder=body['双肩.036'].mean(axis=0)
def moved(P,deg,x,y,z):
 c=cos(radians(deg));s=sin(radians(deg))
 return P@np.array([[c,s,0],[-s,c,0],[0,0,1.]])+[x,y,z]
def align(x,y,a):
 h=height(x,y)
 if h is None:return None
 test={}
 for fn in footnames:
  xyz=moved(body[fn],a,x,y,h)
  spans=[]
  for xx,yy,zz in xyz:
   hit=drop(xx,yy)
   if hit:spans.append([float(zz-hit[1][2]),hit[0],hit[1]])
  if not spans:return None
  test[fn]=min(spans)
 correction=min(v[0]for v in test.values())
 spread=max(v[0]for v in test.values())-correction
 return {'yaw':a,'center_z':h,'min_gap_before':correction,'aligned_z':h-correction,'foot_delta':spread,'contact':test}
def uvxy(u,v):return (-64.17+.61*(u-40),-74.059-.65*(v+11))
for pt,dx in [((40,-11),-.10),((41,-11),.075),((45,-11),0),((44,-8),0),((45,-3),0)]:
 x,y=uvxy(*pt)
 x+=dx
 rows=[align(x,y,a) for a in range(0,360,15)]
 key=str(pt)
 statics['stations'][key]={'x':x,'y':y,'dx':dx,'sweep':rows}
 print(key,dx,'max_delta',max(q['foot_delta']for q in rows if q),'lowest_before',min(q['min_gap_before'] for q in rows if q),'hits',len([q for q in rows if q]),flush=True)
 if pt[0] not in (40,41):continue
 central=rows[18]
 z=central['aligned_z']
 occupied={n:moved(body[n],270,x,y,z)for n in P}
 fv=[];polys=[]
 for n,v in occupied.items():
  start=len(fv)
  fv.extend(v.tolist())
  polys.extend([tuple(start+j for j in face.vertices)for face in now[n].data.polygons])
 actor=BVHTree.FromPolygons(fv,polys,all_triangles=False)
 statics['stations'][key]['yaw270_overlaps']=Counter(sacred[1][j]for i,j in actor.overlap(sacred[0]))
 statics['stations'][key]['yaw270_ground_intersection']=Counter(base[1][j]for i,j in actor.overlap(base[0]))
 eyes=moved((np.array(origins['眉心.036'])-world0),270,x,y,z)
 line=Vector((-64.681,-74.059,.18))-Vector(eyes)
 statics['stations'][key]['look']={'eye':vec(eyes),'aim':[-64.681,-74.059,.18],'distance':line.length,'down_deg':math.degrees(math.asin(-line.z/line.length)),'hit':cast_ray(architecture,eyes,line,line.length+.02)}
 for cn in ('mercy_front','mercy_reverse','mercy_side','mercy_wide','mercy_plan','course_grace','course_arrival','course_letters'):
  camera=now[cn]
  tests={}
  for name in ['头部.036','双肩.036','胯部.036','左足.036','右足.036']:
   p=Vector(occupied[name].mean(axis=0))
   UV=world_to_camera_view(scene,camera,p)
   src=camera.matrix_world.translation.copy()
   if camera.data.type=='ORTHO':src=p-(camera.matrix_world.to_quaternion()@Vector((0,0,-1)))*UV.z
   d=p-src
   occ=cast_ray(geom,src,d,d.length-.0001) if d.length>.001 else None
   tests[name]={'uv':vec(UV),'hit':occ,'inside':0<=UV.x<=1 and 0<=UV.y<=1 and UV.z>camera.data.clip_start}
  statics['camera_rays'].setdefault(key,{})[cn]=tests
for pt in [(40,-11),(41,-11)]:
 x,y=uvxy(*pt)
 statics['valid_range_near_table'][str(pt)]={str(dx):align(x+dx,y,270)for dx in tuple(i/100 for i in range(-12,15))}
pts=[tuple(s['uv'])for s in A['grid']if s['own']]
for uv in pts:
 x,y=uvxy(*uv)
 yaw=270 if uv[1]==-11 else 0
 trial=align(x,y,yaw)
 statics['route'].append([uv,trial])
allgv=read(mine/'geometry.json')
statics['proxy_intersection_at_rear']={}
for anti in ['mercy_reverse','mercy_front','mercy_side','mercy_wide','mercy_plan']:
 camera=now[anti]
 pt=Vector(origins['头部.036'])
 src=camera.matrix_world.translation.copy()
 if camera.data.type=='ORTHO':src=Vector((pt.x,pt.y,src.z))
 statics['proxy_intersection_at_rear'][anti]=cast_ray(geom,src,pt-src,(pt-src).length-.00001)
write('poses.json',statics)
print('pose details',[(n,st.get('yaw270_overlaps'),st.get('yaw270_ground_intersection'),st.get('look')) for n,st in statics['stations'].items()if st.get('look')],flush=True)


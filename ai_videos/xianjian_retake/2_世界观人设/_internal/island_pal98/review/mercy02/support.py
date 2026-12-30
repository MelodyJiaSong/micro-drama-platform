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
import numpy as np,math,collections
r={'version':bpy.app.version_string,'threads':scene.render.threads,'project':k['project'],'facing':{},'visual_edges':{},'feet':{},'water':{}}
a=read(mine/'geometry.json')
f0=np.array(a['proxy_origin'])
names=['左足.036','右足.036']
verts={n:allverts(n)-f0 for n in P}
faces={n:[list(p.vertices)for p in now[n].data.polygons]for n in P}
def shift(n,angle,x,y,z):
 c=cos(radians(angle));s=sin(radians(angle))
 return verts[n]@np.array([[c,s,0],[-s,c,0],[0,0,1.]])+[x,y,z]
def hits(n,theta,x,y,floor):
 v=shift(n,theta,x,y,floor)
 bv=BVHTree.FromPolygons(v.tolist(),faces[n],all_triangles=False)
 hh=collections.Counter(base[1][j]for i,j in bv.overlap(base[0]))
 return dict(hh)
def fit(n,t,x,y,z):
 low=z-.012
 initial=hits(n,t,x,y,low)
 if not initial:return {'floor':None,'error':'no intersection below'}
 high=z+.025
 if hits(n,t,x,y,high):
  high=z+.18
  if hits(n,t,x,y,high):return {'floor':None,'error':'no free height'}
 for j in range(16):
  mid=(low+high)/2
  if hits(n,t,x,y,mid):low=mid
  else:high=mid
 return {'floor':high,'touch':hits(n,t,x,y,low),'precision':high-low}
def check(x,y,t):
 z=height(x,y)
 floor=[fit(n,t,x,y,z)for n in names]
 if not all(row['floor'] is not None for row in floor):return dict(x=x,y=y,t=t,feet=floor)
 f=max(p['floor']for p in floor)+.00018
 delta=abs(floor[0]['floor']-floor[1]['floor'])
 after=[hits(n,t,x,y,f)for n in names]
 hand0=shift('左掌.036',t,x,y,f).mean(axis=0)
 hand1=shift('右掌.036',t,x,y,f).mean(axis=0)
 look=shift('眉心.036',t,x,y,f).mean(axis=0)
 return dict(x=x,y=y,t=t,feet=floor,resolved=f,delta=delta,overlaps=after,hands=[vec(hand0),vec(hand1)],eye=vec(look))
for lab,fx,fy in [('40',-64.27,-74.059),('41',-63.485,-74.059),('45',-61.12,-74.059),('44side',-61.73,-76.009),('45post',-61.12,-79.259)]:
 tests=[check(fx,fy,ang)for ang in range(0,360,15)]
 r['feet'][lab]=tests
 print(lab,'n',len(tests),'max delta',max([t.get('delta',0)for t in tests]),'unresolved',len([t for t in tests if 'resolved' not in t]),'overlaps',len([t for t in tests if any(t.get('overlaps',[]))]),flush=True)
r['facing']['shifted_scan']=[check(-63.56+dx/100,-74.059,270)for dx in range(4,15)]
chosen=min([p for p in r['facing']['shifted_scan']if 'resolved'in p and not any(p['overlaps'])],key=lambda v:v['delta'])
def full_bvh(parameters):
 coords=[];polys=[]
 for n in P:
  start=len(coords)
  coords.extend(shift(n,parameters['t'],parameters['x'],parameters['y'],parameters['resolved']).tolist())
  polys.extend([tuple(j+start for j in tri)for tri in faces[n]])
 return BVHTree.FromPolygons(coords,polys,all_triangles=False)
for name,pose in [('41_best',chosen),('41_shift',r['feet']['41'][18]),('40_shift',r['feet']['40'][18])]:
 bv=full_bvh(pose)
 look=Vector(pose['eye'])
 d=Vector((-64.681,-74.059,.18))-look
 r['facing'][name]={'pose':pose,'scene_contacts':dict(collections.Counter(geom[1][j]for i,j in bv.overlap(geom[0]))),'stone_tablet_hit':cast_ray(architecture,look,d,d.length+.02),'inclination':math.degrees(math.asin(-d.z/d.length)),'range':d.length}
print('fit',r['facing']['41_shift'],flush=True)
write('support.json',r)
def toscreen(v,cam):
 c=now[cam]
 bias=np.asarray(c.calc_matrix_camera(deps,x=1152,y=648,scale_x=1,scale_y=1)@c.matrix_world.inverted())
 p=v@bias[:,:3].T+bias[:,3]
 uv=(p[:,:2]/p[:,3,None]+1)*.5
 return np.column_stack([uv[:,0]*1152,(1.-uv[:,1])*648])
def direct_ray(start,end,tree=architecture):
 d=Vector(end)-Vector(start)
 return cast_ray(tree,start,d,d.length-.00025)
for n in ['雕 · 右手印','雕 · 左手印','雕 · 左袂','雕 · 右袂','雕 · 交领与细刻衣纹','雕 · 裙褶重襞','雕 · 面轮廓','雕 · 立像裙裾','雕 · 仰覆莲瓣']:
 edge=collections.Counter(e for poly in now[n].data.polygons for e in poly.edge_keys)
 v=allverts(n)
 boundary=[(i,j)for (i,j),count in edge.items() if count==1]
 ans={'open_edges':len(boundary),'three_or_more':len([x for x in edge.values()if x>2]),'cameras':{}}
 if boundary:
  for cn in ['course_grace','course_arrival','mercy_front','mercy_reverse']:
   c=now[cn]
   pix=toscreen(v,cn)
   visible=[]
   for i,j in boundary:
    p=(pix[i]+pix[j])*.5
    if 0<p[0]<1152 and 0<p[1]<648 and not direct_ray(c.matrix_world.translation,(v[i]+v[j])*.5):
     visible.append([vec(p),float(np.linalg.norm(pix[i]-pix[j])),float(np.linalg.norm(v[i]-v[j]))])
   ans['cameras'][cn]={'n':len(visible),'exposed_pixel_length':sum(q[1]for q in visible),'longest':sorted(visible,key=lambda x:-x[1])[:4]}
 r['visual_edges'][n]=ans
 print(n,ans['open_edges'],[(cn,z['n'],round(z['exposed_pixel_length'],2)) for cn,z in ans['cameras'].items()],flush=True)
for n in ['根茎及纹脉 · 花与小浮叶','根茎及纹脉 · 花与小浮叶.001','根茎及纹脉 · 花与小浮叶.002']:
 v=allverts(n)
 pix=toscreen(v,'course_arrival')
 local=(v[:,0]>-67.1)&(v[:,0]<-64)&(v[:,1]<-74)&(v[:,1]>-76.45)
 active=np.flatnonzero(local)
 pol=[p for p in now[n].data.polygons if all(local[j] for j in p.vertices)]
 r['water'][n]={'bounds':bds(v[active]) if len(active) else None,'projected':bds(pix[active]) if len(active) else None,'polys':len(pol),'smooth':sum(p.use_smooth for p in pol),'mats':[m.name for m in now[n].data.materials if m]}
write('support.json',r)


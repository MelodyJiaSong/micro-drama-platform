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
import math
A=read(mine/'geometry.json')
measured={'project':k['project'],'version':bpy.app.version_string,'threads':scene.render.threads}
cx,cy=-65.085,-74.059
def getlocals(n,low,high):
 o=now[n]
 v=allverts(n)
 local=v[np.all((v>=np.array(low))&(v<=np.array(high)),axis=1)]
 return [len(local),bds(local) if len(local)>0 else []]
def hitsbox(lo,hi,n):
 ll,hh=meta[n]['bounds']
 return all(ll[i]<=hi[i] and hh[i]>=lo[i] for i in range(3))
lo=(cx-.40,cy-.40,.02701);hi=(cx+.40,cy+.40,.03799)
check=[n for n in meta if hitsbox(lo,hi,n) and meta[n]['type']=='MESH']
measured['other_occluders']={n:getlocals(n,lo,hi) for n in check}
print('gap_candidates',measured['other_occluders'],flush=True)
extra=build(check) if check else None
measured['gap_checks']=[]
for deg in range(0,360,5):
 a=radians(deg)
 ray=Vector((cos(a),sin(a),0))
 cross=[]
 for heightz in (.028,.0325,.037):
  pt=Vector((cx,cy,heightz))
  for trial in (architecture,extra):
   if trial is not None:
    crossing=cast_ray(trial,pt,ray,.6)
    if crossing:cross.append([heightz,crossing])
 for rad in (0,.18,.35,.36):
  pt=Vector((cx+cos(a)*rad,cy+sin(a)*rad,.0325))
  low=cast_ray(base,pt,(0,0,-1),.06)
  high=cast_ray(sacred,pt,(0,0,1),.06)
  measured['gap_checks'].append([deg,rad,low,high,cross])
measured['axis_40']={}
for n in ['浮行叶.004','浮行叶.006','浮行叶.008','浮行叶.009','浮行叶.011','浮行叶.016','浮行叶.015','浮行叶.012','浮行叶.013','浮行叶.023']:
 V=allverts(n)
 occluders=Counter()
 for xx,yy,zz in V:
  h=cast_ray(architecture,(xx,yy,zz+.00002),(0,0,1),.5)
  if h:occluders[h[0]]+=1
 measured['axis_40'][n]={'bounds':bds(V),'vertices':len(V),'occluded_by_platform':dict(occluders),'topmost_from_+Z':drop(*wh(n).translation[:2])}
print('axis 40',measured['axis_40']['浮行叶.004'],flush=True)
measured['iso_flora']=[]
for n in meta:
 if not hitsbox((-67,-79.8,-.2),(-60,-72,1),n) or not (meta[n]['type']=='MESH' and '花与小浮叶' in meta[n]['collection']):continue
 measured['iso_flora'].append([n,getlocals(n,(-67,-79.8,-.2),(-60,-72,1))])
measured['props']={n:[m.name for m in now[n].data.materials if m]for n in S}
measured['namedVessels']=[n for n in meta if any(s in n for s in ('瓶','壶','瓮','罐','杨枝','净水')) and hitsbox((cx-.95,cy-.95,.30),(cx+.95,cy+.95,2.5),n)]
for n in ['雕 · 右手印','雕 · 左手印','雕 · 立像裙裾','雕 · 花冠与顶珠','雕 · 面轮廓','雕 · 右袂','雕 · 左袂','雕 · 仰覆莲瓣','台心.016','莲座底.007','莲台题字','座东石额']:
 V=allverts(n)
 measured.setdefault('framing',{})[n]={}
 for cn in ['mercy_front','mercy_side','mercy_wide','mercy_reverse','course_arrival','course_grace','course_letters','mercy_plan']:
  ca=now[cn]
  bias=np.asarray(ca.calc_matrix_camera(deps,x=1152,y=648,scale_x=1,scale_y=1)@ca.matrix_world.inverted())
  c=V@bias[:,:3].T+bias[:,3]
  uv=(c[:,:2]/c[:,3,None]+1)*.5
  measured['framing'][n][cn]=bds(uv)
print('got projections',flush=True)
ink=[]
for iy in range(864):
 y=cy-.216+(iy+.5)*.0005
 for iz in range(94):
  z=.1565+(iz+.5)*.0005
  h=cast_ray(architecture,(-64.673,y,z),(-1,0,0),.016)
  if h and h[0]=='莲台题字':ink.append(h[1])
print('normal ink samples',len(ink),flush=True)
measured['visible_ink']={}
vis={n:r['src']for n,r in A['letters_sight'].items()}
vis['course_arrival']=list(now['course_arrival'].matrix_world.translation)
for loc,origin in vis.items():
 src=Vector(origin)
 samples=Counter()
 count=0
 blocks=Counter()
 for p in ink:
  direction=Vector(p)-src
  hit=cast_ray(architecture,src,direction,direction.length+.0004)
  if hit:samples[hit[0]]+=1
  if hit and hit[0]=='莲台题字':count+=1
  if loc.startswith('course_'):
   uv=world_to_camera_view(scene,now[loc],Vector(p))
   if 0<=uv.x<=1 and 0<=uv.y<=1:blocks['inside']+=1
 measured['visible_ink'][loc]={'src':list(src),'ink_samples':len(ink),'first_hit':dict(samples),'visible':count,'frame':dict(blocks)}
print('ink',measured['visible_ink'],flush=True)
write('contact.json',measured)


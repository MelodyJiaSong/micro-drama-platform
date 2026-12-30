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
for n,t in layout['views'].items():
 cam=now[t['camera']]
 forward=(cam.matrix_world.to_quaternion()@Vector((0,0,-1))).normalized()
 aim=(Vector(t['target'])-cam.matrix_world.translation).normalized()
 out['camera_setup'][n]={'cam':cam.name,'eye_delta':(cam.matrix_world.translation-Vector(t['eye'])).length,'dir_delta':(forward-aim).length,'lens_delta':abs(cam.data.lens-t['lens']),'ortho_scale_delta':abs(cam.data.ortho_scale-t['span']) if t['span'] else None,'ratio':scene.render.resolution_y/scene.render.resolution_x,'sensor':cam.data.sensor_width,'shift':[cam.data.shift_x,cam.data.shift_y]}
for name,items in layout['anchors'].items():
 n=items[0]
 v=allverts(n)
 out['anchor_deltas'][name]=(Vector((v.min(axis=0)+v.max(axis=0))/2)-Vector(items[1:])).length
def simple(v):
 if type(v) in (str,int,float,bool):return v
 try:return list(v)
 except:return str(v)
for mn in ['仙灵 · 水际观音 · 石灰岩','海雾 · 濡石1','海雾 · 濡石0','海雾 · 密林 · 睡莲2','月 · 莲潭.001','海雾 · 台心细青石','海雾 · 桩顶磨面','海雾 · 阴刻中苔黑']:
 m=bpy.data.materials[mn]
 def inputs(nd):
  return [[i.name,(i.links[0].from_node.name+'.'+i.links[0].from_socket.name if i.is_linked else simple(i.default_value))]for i in nd.inputs if i.enabled and hasattr(i,'default_value')]
 out['materials'][mn]={nd.name:{'type':nd.type,'op':getattr(nd,'operation',None),'image':nd.image.name if nd.type=='TEX_IMAGE' and nd.image else None,'projection':getattr(nd,'projection',None),'inputs':inputs(nd)}for nd in m.node_tree.nodes}
for n in S+P:
 o=now[n]
 if o.type=='MESH':
  v=allverts(n)
  out['objects'][n]=dict(bounds=bds(v),vertices=len(v),polys=len(o.data.polygons),smooth=sum(f.use_smooth for f in o.data.polygons),modifiers=[z.type for z in o.modifiers],parent=o.parent.name if o.parent else None)
write('geometry_started.json',out)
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
pverts={n:allverts(n)for n in P}
statverts={n:allverts(n)for n in top}
out['proxy_bounds']=group(pverts.values())
out['sculpture_bounds']=group(statverts.values())
out['stone_bounds']=group(allverts(n)for n in stone)
out['body_below_lotus']={'bottom':min(v[:,2].min() for v in statverts.values()),'floor':height(-65.085,-74.059),'gap_if_unbridged':min(v[:,2].min()for v in statverts.values())-height(-65.085,-74.059)}
out['plinth_face_hits']=[drop(-65.085+off,-74.059) for off in (0,.25,.4,.6,.915,1.03,1.1,1.14,1.21,1.245,1.3,1.45,1.525)]
print('measured',out['proxy_bounds'],out['sculpture_bounds'],out['stone_bounds'],out['body_below_lotus'],flush=True)
origin=np.array(tech['cast']['people'][0]['origin'])
feet=[n for n in P if n.startswith(('左足.','右足.'))]
def foot_test(v):
 samples=[]
 for x,y,z in v:
  h=height(x,y)
  if h is not None:samples.append(float(z-h))
 return {'verts':len(v),'tested':len(samples),'min_gap':min(samples) if samples else None,'under_1mm':sum(d<-.001 for d in samples)}
out['real_feet']={n:foot_test(pverts[n]) for n in feet}
out['proxy_origin']=list(origin)
out['hand_boxes']={n:out['objects'][n]['bounds']for n in ('雕 · 右手印','雕 · 左手印')}
out['closest_guards']={n:round(math.dist(r['pos'][:2],[-65.085,-74.059]),4) for n,r in meta.items()if '守阵像' in n and '力士玄武岩' in n}
for n,r in list(meta.items()):
 if n in out['closest_guards']:
  b=r['bounds']
  out['closest_guards'][n]=round(math.dist([(b[0][j]+b[1][j])/2 for j in range(2)],[-65.085,-74.059]),4)
def uvxy(u,v):return (-64.17+.61*(u-40),-74.059-.65*(v+11))
points=sorted({tuple(int(q)for q in v['uv']) for i in (1,2)for v in read(mine/f'route{i}/walk.json')})
grid=[tuple(int(q)for q in v) for v in read(k['measurements']['survey']['path'])['seen']]
out['grid']=[]
for g in grid:
 x,y=uvxy(*g)
 down=drop(x,y)
 leaf=drop(x,y,nature)
 out['grid'].append(dict(uv=g,own=g in points,xy=[x,y],ground=down,leaf_or_pile=leaf))
out['edges']=[]
for g in grid:
 for du,dv in [(1,0),(0,1)]:
  end=(g[0]+du,g[1]+dv)
  if end not in grid:continue
  z=[height(*uvxy(g[0]+du*i/30,g[1]+dv*i/30))for i in range(31)]
  out['edges'].append(dict(start=g,end=end,ours=g in points and end in points,uncovered=[i for i,v in enumerate(z) if v is None],max_step=max([abs(a-b)for a,b in zip(z,z[1:])if a!=None and b!=None]or[0])))
out['near_flora']=[]
for n,v in meta.items():
 if '花与小浮叶' in v['collection'] and nearby(v) and v['type']=='MESH':
  arr=allverts(n)
  local=arr[(arr[:,0]>-67)&(arr[:,0]<-60.6)&(arr[:,1]>-78.95)&(arr[:,1]<-72.5)]
  if len(local):out['near_flora'].append([n,len(local),bds(local)])
print('grid',len(out['grid']),out['grid'][:2],flush=True)
write('geometry_part.json',out)
act_vertices=np.concatenate(list(pverts.values()))
act_faces=[];start=0
for n,W in pverts.items():
 act_faces.extend([tuple(start+j for j in f.vertices)for f in now[n].data.polygons])
 start+=len(W)
def turn(coords,angle,at):
 a=radians(angle)
 return (coords-origin)@np.array([[cos(a),sin(a),0],[-sin(a),cos(a),0],[0,0,1.]])+at
def clearance(pos,deg,hit=False):
 W=turn(act_vertices,deg,pos)
 ans={'angle':deg,'feet':{n:foot_test(turn(pverts[n],deg,pos))for n in feet}}
 if hit:
  actor=BVHTree.FromPolygons(W.tolist(),act_faces,all_triangles=False)
  ans['overlap']=dict(collections.Counter(sacred[1][j] for i,j in actor.overlap(sacred[0])))
 return ans
targets={'practice':origin}
for cell in [(40,-11),(41,-11),(42,-11),(45,-11),(45,-12),(44,-8),(45,-8),(45,-4),(45,-3),(50,-3),(51,-6)]:
 x,y=uvxy(*cell)
 targets[str(cell)]=np.array([x,y,height(x,y)])
out['static']={}
for name,pt in targets.items():
 if pt[2]==None:continue
 out['static'][name]={'pos':list(pt),'sweep':[clearance(pt,angle,name in ('practice','(40, -11)','(41, -11)')) for angle in range(0,360,15)]}
out['actual_radius']=float(np.max(np.linalg.norm((act_vertices-origin)[:,:2],axis=1)))
out['raised_sweep']={}
for name,t in targets.items():
 if t[2]==None:continue
 checks=[]
 for h in (.06,.12,.20,.35,.55,.75,1.,1.2,1.4,1.6,1.74):
  p=Vector((t[0],t[1],t[2]+h))
  loc,normal,idx,d=sacred[0].find_nearest(p)
  checks.append([h,sacred[1][idx],round(d,5)])
 out['raised_sweep'][name]=checks
def wproj(o,co):
 d=world_to_camera_view(scene,o,Vector(co))
 return vec(d)
def viz(cam,p,data=architecture):
 src=cam.matrix_world.translation
 direct=Vector(p)-src
 UV=wproj(cam,p)
 ob=cast_ray(data,src,direct,direct.length-.001) if direct.length>.001 else None
 return {'uvd':UV,'inside':(0<=UV[0]<=1 and 0<=UV[1]<=1 and cam.data.clip_start<UV[2]<cam.data.clip_end),'occlusion':ob}
out['sight']={}
headp=origins['眉心.036']
head=origins['头部.036']
shoulder=origins['双肩.036']
for cn in ['mercy_front','mercy_reverse','mercy_side','mercy_wide','mercy_plan','course_grace','course_arrival','course_letters','arrays_west']:
 c=now[cn]
 info={}
 for name,pt in targets.items():
  if pt[2]==None:continue
  info[name]={n:viz(c,p-origin+pt,geom) for n,p in [('head',np.array(head)),('shoulder',np.array(shoulder)),('foot',np.array(origins[feet[0]]))]}
 info['camera_center']=cast_ray(geom,c.matrix_world.translation,c.matrix_world.to_quaternion()@Vector((0,0,-1)),100)
 info['image_z']=vec(c.matrix_world.translation)
 out['sight'][cn]=info
out['letters_sight']={}
for lab,src in [('camera',now['course_letters'].matrix_world.translation),('stand40',turn(np.array(headp),-90,targets['(40, -11)'])),('stand41',turn(np.array(headp),-90,targets['(41, -11)'])),('stand42',turn(np.array(headp),-90,targets['(42, -11)']))]:
 full=[]
 for part in range(8):
  y=-74.059+.216-.027-.054*part
  p=Vector((-64.684,y,.18))
  ray=p-Vector(src)
  full.append([round(ray.length,5),round(math.degrees(math.asin(-ray.z/ray.length)),3),cast_ray(architecture,src,ray,ray.length+.006)])
 out['letters_sight'][lab]={'src':vec(src),'rays':full}
out['plinth_section']=[]
for off in [0,.07,.12,.18,.25,.29,.305,.31,.32,.33,.34,.35,.36,.37,.38,.39,.40]:
 src=(-65.085+off,-74.059,.028)
 out['plinth_section'].append([off,cast_ray(sacred,src,(0,0,1),.35),cast_ray(base,src,(0,0,-1),.1)])
out['platform']={'actor_min':min(v[0]for v in out['proxy_bounds']),'actor_height':float(act_vertices[:,2].max()-act_vertices[:,2].min()),'actor_width':float(np.ptp(act_vertices[:,0])),'actor_depth':float(np.ptp(act_vertices[:,1]))}
out['pad_mesh']={}
for n in ['浮行叶.004','浮行叶.006','浮行叶.016','浮行叶.012','台心.016','八角台身.016','雕 · 仰覆莲瓣','莲座底.007','座东石额','莲台题字']:
 arr=allverts(n)
 out['pad_mesh'][n]={'bounds':bds(arr),'faces':len(now[n].data.polygons),'center':vec(wh(n).translation),'materials':[s.material.name for s in now[n].material_slots if s.material]}
out['actor_basis_error']={n:(Vector(loc)-Vector(origins[n+'.036'])).length for n,loc in tech['cast']['people'][0]['joints'].items()if n+'.036' in origins}
write('geometry.json',out)
print('finish',out['platform'],out['real_feet'],out['actor_basis_error'],flush=True)
print('visible',[(n,c['practice']['head']) for n,c in out['sight'].items()][:5],flush=True)


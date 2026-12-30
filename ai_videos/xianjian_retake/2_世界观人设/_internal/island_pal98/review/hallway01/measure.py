import bpy,sys,json,os,hashlib,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
from collections import Counter,defaultdict
from bpy_extras.object_utils import world_to_camera_view
out=Path(sys.argv[-1])
s=bpy.context.scene
file=Path(bpy.data.filepath)
m=json.loads(file.with_name(file.stem+'_map.json').read_bytes())['hallway']
r={'version':bpy.app.version_string,'project':file.name,'sha256':hashlib.file_digest(file.open('rb'),'sha256').hexdigest(),'objects':len(s.objects),'scene':s.name,'unit':[s.unit_settings.system,s.unit_settings.scale_length],'image':[s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage],'tone':[s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure,s.view_settings.gamma],'libs':[lib.filepath for lib in bpy.data.libraries],'textures':len(bpy.data.images),'unpacked':[(i.name,i.filepath,os.path.exists(bpy.path.abspath(i.filepath))) for i in bpy.data.images if i.source=='FILE' and not i.packed_file],'collections':[(c.name,c.hide_viewport,c.hide_render) for c in bpy.data.collections if any(x in c.name for x in ('替身','排演','廊','人偶','走位'))],'lights':dict(Counter(o.data.type for o in s.objects if o.type=='LIGHT'))}
def V(p):return [round(x,5) for x in p]
def box(o):
 q=[o.matrix_world@Vector(v) for v in o.bound_box];return [V([f(k) for k in zip(*q)]) for f in [min,max]]
def save(): (out/'independent.json').write_text(json.dumps(r,ensure_ascii=False,indent=1),encoding='utf-8')
save()
g=bpy.context.evaluated_depsgraph_get()
geo={};actors={};vs=[];fs=[];owners=[];materials=set()
for obj in s.objects:
 if obj.type not in ('MESH','CURVE','SURFACE'):continue
 b=box(obj)
 (x,y,z),(X,Y,Z)=b
 if X<-3 or x>3 or y>11.85 or Y<-.68 or z>5.5 or Z<-.09:continue
 ms=[i.name for i in obj.material_slots]
 n=obj.name
 if '替身' in str(ms) or '替身' in n or '排演' in n or '人偶' in n:
  actors[n]=[b,ms,obj.hide_render,obj.hide_viewport,[c.name for c in obj.users_collection]]
  continue
 if obj.hide_render or any(c.hide_render for c in obj.users_collection):continue
 geo[n]=[b,ms]
 materials.update(ms)
 if obj.type!='MESH' or len(obj.data.vertices)>130000:continue
 o=obj.evaluated_get(g);mesh=o.data;q=o.matrix_world;zero=len(vs)
 vs.extend(q@v.co for v in mesh.vertices)
 fs.extend(tuple(zero+i for i in p.vertices) for p in mesh.polygons)
 owners.extend([n]*len(mesh.polygons))
(out/'corridor-objects.json').write_text(json.dumps(geo,ensure_ascii=False,indent=1),encoding='utf-8')
(out/'standins.json').write_text(json.dumps(actors,ensure_ascii=False,indent=1),encoding='utf-8')
r['geo']=[len(geo),len(vs),len(fs)];r['actors']=len(actors)
r['anchors']={k:v for k,v in geo.items() if k=='金边长毯' or k.startswith(('南廊进殿','正门槛'))}
r['materials']={}
for n in sorted(materials):
 mat=bpy.data.materials.get(n)
 if not mat or not mat.node_tree:continue
 nodes=mat.node_tree.nodes
 r['materials'][n]=[dict(Counter(i.type for i in nodes)),[i.image.name for i in nodes if i.type=='TEX_IMAGE' and i.image],[k.name for i in nodes if i.type=='BSDF_PRINCIPLED' for k in i.inputs if k.is_linked]]
save()
bvh=BVHTree.FromPolygons(vs,fs,all_triangles=False)
def ray(p,v,L=30):
 a,b,i,d=bvh.ray_cast(Vector(p),Vector(v),L)
 return (round(d,5),owners[i],V(a)) if i is not None else (L,None,None)
r['sections']={}
for y in [0,.3,1,2,3,4,4.2,4.3,4.4,4.5,4.6,5,5.35,6,6.85,7.8,8.35,8.96,9.25,10,11.2]:
 k=r['sections'][str(y)]={}
 for z in [.13,1.2,2.2,3.0275]:
  a=ray((0,y,z),(-1,0,0));b=ray((0,y,z),(1,0,0));k[z]=[round(a[0]+b[0],5),a[:2],b[:2]]
 k['up']=ray((0,y,.32),(0,0,1));k['down']=ray((0,y,.32),(0,0,-1))
r['walk']={}
for x in [-.415,0,.415]:
 hits=[];levels=[];heights=[];cut=[]
 for j in range(599):
  y=-.5+j*.02
  down=ray((x,y,.35),(0,0,-1),1)
  if down[2] is None:cut.append(y);continue
  f=down[2][2];levels.append(f)
  for d in [-.29,0,.29]:
   u=ray((x+d,y,f+.055),(0,0,1),6)
   heights.append((round(u[0]+.055,5),u[1],round(y,4),d))
   if u[0]+.055<1.85:hits.append([y,x+d,u])
 r['walk'][str(x)]=[len(levels),len(cut),min(levels),max(levels),round(max(abs(a-b) for a,b in zip(levels,levels[1:])),5),min(heights),len(hits),hits[:6]]
r['turn']={}
for x,y in [(0,.92),(.36,5.35),(0,8.96)]:
 arcs=[]
 for z in [.14,.55,1.05,1.54,1.8]:
  for i in range(180):
   a=math.pi*i/90;arcs.append(ray((x,y,z),(math.sin(a),math.cos(a),0),3)[:2])
 r['turn'][str((x,y))]=[len(arcs),min(arcs)]
r['views']={}
for name,c in m['views'].items():
 cam=s.objects[c['camera']];eye=cam.matrix_world.translation;f=cam.matrix_world.to_quaternion()@Vector((0,0,-1))
 def project(p):return V(world_to_camera_view(s,cam,Vector(p)))
 corners=[project((x,y,.0165)) for y in [.55,8.28] for x in [-.94,.94]]
 near=cam.data.clip_start
 probes=[]
 for p in [(0,4.4,.025),(0,8.1,.025),(-.41,5.59,1.65),(.43,6.45,1.55),(0,10.2,1.55)]:
  d=Vector(p)-eye;l=d.length
  probes.append([p,project(p),ray(eye+d.normalized()*near,d.normalized(),max(.01,l-near-.01))[:2]])
 r['views'][name]=dict(cam=cam.name,eye=V(eye),dir=V(f),lens=round(cam.data.lens,3),type=cam.data.type,near=round(near,3),span=round(cam.data.ortho_scale,3),positionError=(eye-Vector(c['eye'])).length,lookError=(f-(Vector(c['target'])-eye).normalized()).length,testCorners=corners,sight=probes)
save()
print('SAVED',file,r['geo'],r['actors'],r['walk'],flush=True)

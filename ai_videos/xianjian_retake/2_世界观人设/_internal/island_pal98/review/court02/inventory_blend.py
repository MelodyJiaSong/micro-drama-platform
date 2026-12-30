import sys
sys.dont_write_bytecode=True
import bpy, json, hashlib, re, os, math
from mathutils import Vector
from pathlib import Path
from collections import Counter,defaultdict
x=Path(__file__).resolve().parents[2]
c=x/'review/court02'
p=x/'review/pond02'
assert bpy.app.version[:2]==(5,2)
scene=bpy.context.scene
fp=Path(bpy.data.filepath)
proj=hashlib.sha256(fp.read_bytes()).hexdigest()
assert proj=='661340f04e55d63287b0ec75be28d103faea4b038a2d0546b3e60a4db3445b19'
def put(f,s):
 assert f.parent in (c,p) and not (f.parent/'receipt.json').exists()
 with f.open('x',encoding='utf8') as out: json.dump(s,out,ensure_ascii=False,indent=1)
def v(a): return [round(float(i),6) for i in a]
def bounds(o):
 b=[o.matrix_world@Vector(corner) for corner in o.bound_box]
 return [v(map(min,zip(*b))),v(map(max,zip(*b)))]
def cam(o):
 return dict(pos=v(o.matrix_world.translation),direction=v(-o.matrix_world.col[2].xyz),type=o.data.type,lens=round(o.data.lens,4),sensor=round(o.data.sensor_width,4),clip=v((o.data.clip_start,o.data.clip_end)),ortho=round(o.data.ortho_scale,4))
print('OPEN',fp,scene.name,scene.render.threads,flush=True)
objs=scene.objects
data=dict(project=proj,version=bpy.app.version_string,threads=scene.render.threads,scenes=[s.name for s in bpy.data.scenes],objects=dict(Counter(o.type for o in objs)),units=[scene.unit_settings.system,scene.unit_settings.scale_length],render=[scene.render.engine,scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage,scene.view_settings.view_transform,scene.view_settings.exposure],mesh_count=len(bpy.data.meshes),vertices=sum(len(m.vertices) for m in bpy.data.meshes),collections={co.name:len(co.objects) for co in bpy.data.collections},cameras={o.name:cam(o) for o in objs if o.type=='CAMERA'},lights={o.name:[o.data.type,v(o.data.color),o.data.energy,v(o.matrix_world.translation),v(-o.matrix_world.col[2].xyz)] for o in objs if o.type=='LIGHT'},images={im.name:[im.source,im.filepath,bool(im.packed_file)] for im in bpy.data.images},libraries=[lib.filepath for lib in bpy.data.libraries],paths=[str(s) for s in bpy.utils.blend_paths(absolute=True,packed=False) if s])
data['missing']=[f for f in data['paths'] if not Path(f).exists()]
if scene.world and scene.world.node_tree: data['world']=[(n.name,n.type) for n in scene.world.node_tree.nodes]
data['materials']={}
for mat in bpy.data.materials:
 nodes=mat.node_tree.nodes if mat.node_tree else []
 mm=dict(base=v(mat.diffuse_color),nodes=Counter(n.type for n in nodes),bsdf=[])
 for n in nodes:
  if n.type=='BSDF_PRINCIPLED':
   z={}
   for name in ['Base Color','Roughness','Metallic','IOR','Transmission Weight','Normal','Alpha']:
    s=n.inputs.get(name)
    if s: z[name]=s.links[0].from_node.name if s.is_linked else round(s.default_value,5) if isinstance(s.default_value,float) else v(s.default_value)
   mm['bsdf'].append(z)
 data['materials'][mat.name]=mm
data['groups']={}
groups=defaultdict(list)
for ob in objs:
 if ob.type not in ('CAMERA','LIGHT'):groups[re.sub(r'\.\d+$','',ob.name)].append(ob)
for n,group in groups.items():
 ob=group[0]
 data['groups'][n]=[len(group),ob.type,ob.hide_render,bounds(ob),[m.name for m in getattr(ob.data,'materials',[]) if m],len(ob.data.vertices) if ob.type=='MESH' else 0,[mo.type for mo in ob.modifiers]]
for t in (c,p):
 put(t/'blend_inventory.json',data)
print(json.dumps({k:v for k,v in data.items() if k not in ('paths','cameras','groups','materials')},ensure_ascii=False)[:3500])
print('Cameras',len(data['cameras']),list(data['cameras'])[:50])
print('Materials',len(data['materials']),','.join(data['materials']))
print('Groups',len(groups), list(data['groups'])[:150])

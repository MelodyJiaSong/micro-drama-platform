from pathlib import Path
import hashlib,json,sys,os
mine=Path(os.environ['REVIEW_DIR'])
root=mine.parent.parent
proj=root.parents[2]
rel=lambda p:Path(p).resolve().relative_to(Path.cwd()).as_posix()
read=lambda p:json.loads(Path(p).read_bytes())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
write=lambda name,obj:(mine/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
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
r=dict(version=bpy.app.version_string,argv=sys.argv,project=rel(bpy.data.filepath),threads=scene.render.threads,engine=scene.render.engine,unit=scene.unit_settings.system,scale=scene.unit_settings.scale_length,exposure=scene.view_settings.exposure,gamma=scene.view_settings.gamma,view=scene.view_settings.view_transform,look=scene.view_settings.look,world=scene.world.name,res=[scene.render.resolution_x,scene.render.resolution_y],objects=len(obs),libraries=[lib.filepath for lib in bpy.data.libraries],missing=[p for p in bpy.utils.blend_paths(absolute=True,packed=False) if p and not Path(p).is_file()],images=[(i.name,i.filepath, i.packed_file is not None,list(i.size),i.source) for i in bpy.data.images],types=collections.Counter(o.type for o in obs))
r['collections']={c.name:[len(c.objects),[o.name for o in list(c.objects)[:4]],c.hide_render] for c in bpy.data.collections}
r['lights']={o.name:[vec(o.location),vec(o.rotation_euler),o.data.type,o.data.energy,vec(o.data.color)] for o in obs if o.type=='LIGHT'}
r['materials']={m.name:[m.users,[n.type for n in m.node_tree.nodes] if m.node_tree else []]for m in bpy.data.materials}
r['cameras']={o.name:[vec(o.matrix_world.translation),vec(o.matrix_world.to_quaternion()@Vector((0,0,-1))),o.data.type,o.data.lens,o.data.ortho_scale,o.data.clip_start,o.data.clip_end] for o in obs if o.type=='CAMERA'}
r['worldNodes']={n.name:[n.type,[(v.name,str(v.default_value)) for v in n.inputs if hasattr(v,'default_value') and not v.is_linked]] for n in scene.world.node_tree.nodes} if scene.world.node_tree else {}
print('env',str({key:r[key] for key in ['version','threads','engine','unit','scale','exposure','gamma','view','look','world','res','objects','libraries','missing','types']})[:1300])
print('data',len(r['collections']),len(r['images']),len(r['materials']),len(r['cameras']))
write('inventory.json',r)
write('objects.json',{o.name:record(o) for o in obs if o.type not in ('CAMERA','LIGHT')})
print('inventory saved')


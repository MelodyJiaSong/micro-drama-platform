from pathlib import Path
from collections import Counter
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import sys, json, hashlib, bpy
scene=bpy.context.scene
project=Path(bpy.data.filepath)
out=Path(sys.argv[-1]).resolve()
area=json.loads(project.with_name(project.stem+'_map.json').read_bytes())['tomb']
def xyz(v):return [round(x,5) for x in v]
def box(o):
 pts=[o.matrix_world@Vector(t) for t in o.bound_box]
 return [xyz(map(min,zip(*pts))),xyz(map(max,zip(*pts)))]
def info(o):
 return dict(name=o.name,pos=xyz(o.matrix_world.translation),bounds=box(o),size=xyz(o.dimensions),materials=[s.name for s in o.material_slots],type=o.type,hidden=o.hide_render,collection=[x.name for x in o.users_collection],parent=o.parent.name if o.parent else None)
def mat(m):
 if not m or not m.node_tree:return None
 return [{'node':n.type,'inputs':{k.name:(k.links[0].from_node.name if k.is_linked else (k.default_value if type(k.default_value)in(int,float,bool)else str(k.default_value)[:70]))for k in n.inputs if hasattr(k,'default_value') and (k.is_linked or k.name in ('Scale','Strength','Distance','Roughness','Detail','Base Color'))}}for n in m.node_tree.nodes]
bpy.context.view_layer.update()
r=dict(project=project.name,sha256=hashlib.sha256(project.read_bytes()).hexdigest(),version=bpy.app.version_string,dimensions=[scene.render.resolution_x,scene.render.resolution_y],units=(scene.unit_settings.system,scene.unit_settings.scale_length),scene=scene.name,engine=scene.render.engine,objects=len(scene.objects),world=scene.world.name if scene.world else None,render=scene.view_settings.view_transform,exposure=scene.view_settings.exposure,lights=[(o.name,o.data.type,o.data.energy,xyz(o.rotation_euler)) for o in scene.objects if o.type=='LIGHT'],libraries=[l.filepath for l in bpy.data.libraries],dependencies=[(str(p),Path(bpy.path.abspath(p)).exists()) for p in set(bpy.utils.blend_paths(absolute=True,packed=False)) if p],images=[(i.name,i.source,bool(i.packed_file)) for i in bpy.data.images],anchors={},cameras={},samples={},surfaces={})
for key,(name,*pos)in area['anchors'].items():
 o=bpy.data.objects.get(name)
 if o:
  r['anchors'][key]=info(o)
  r['anchors'][key]['delta']=(o.matrix_world.translation-Vector(pos)).length
for key,slot in area['views'].items():
 o=bpy.data.objects.get(slot['camera'])
 if o:
  hits={k:xyz(world_to_camera_view(scene,o,Vector(a['pos'])))for k,a in r['anchors'].items()}
  r['cameras'][key]=dict(name=o.name,lens=o.data.lens,ortho=o.data.ortho_scale if o.data.type=='ORTHO'else None,eye=xyz(o.matrix_world.translation),target=xyz(o.matrix_world.to_quaternion()@Vector((0,0,-1))),frame=hits,clipping=[o.data.clip_start,o.data.clip_end],shift=[o.data.shift_x,o.data.shift_y])
r['collections']={c.name:len(c.objects)for c in bpy.data.collections if len(c.objects)}
r['types']=dict(Counter(o.type for o in scene.objects))
for o in scene.objects:
 if any(x in o.name for x in ['替身','墓','矮碑','覆土','回转','头部','眉心','跪','枯草','碑文','膝盖','后园','断崖','土崖','脚掌','祭','墓地'])or any('tomb.'in c.name for c in o.users_collection):
  short=o.name.split('.')[0]
  if short not in r['samples']:r['samples'][short]=[]
  if len(r['samples'][short])<4:r['samples'][short].append(info(o))
  for slot in o.material_slots:
   if slot.name not in r['surfaces']:r['surfaces'][slot.name]=mat(slot.material)
(out/'blender_read.json').write_text(json.dumps(r,ensure_ascii=False,indent=1),encoding='utf8')
print('MEASURED',r['version'],r['sha256'],r['objects'],list(r['samples']),flush=True)

from pathlib import Path
import json, bpy
base=Path(__file__).resolve().parent
def inspect(pl,f0):
 p=base/'sets'/pl/'cinema'
 bpy.ops.wm.open_mainfile(filepath=str(p/json.loads((p/'scene_binding.json').read_text('utf8'))['file']),load_ui=False)
 s=bpy.context.scene;s.frame_set(f0)
 return s
def q(v):return tuple(round(x,3)for x in v)
def say(o):print(o.name,o.type,o.parent.name if o.parent else '-',q(o.location),q(o.rotation_euler),q(o.matrix_world.translation),q(o.dimensions),flush=True)
from mathutils import Vector
for pl,f in [('pine',111),('yard',45),('grove',36)]:
 s=inspect(pl,f)
 names={}
 for o in s.objects:
  if o.type not in ('CURVE','MESH') or o.parent or not o.visible_get() or o.hide_render:continue
  k=o.name.split('.')[0];names[k]=1+names.get(k,0)
  if k in ('痕迹','雪印','雪地足迹','脚印','半雪','雪地','滑痕','滴血','前后掌','累雪','雪团','落雪','血迹','雪点','雪块','荻草','笼','积雪','竹篮','近景 · 林木') and names[k]<3:say(o)
 print(names)
 if pl=='pine':
  s.frame_set(426)
  for o in s.objects:
   if o.name.startswith(('羽箭.003','箭杆.003','箭头.003','箭镞.003','衣痕','前后掌.001','一脚.001','手腕.004','活布头','积雪 ','布缘.005','止血')):say(o)
 if pl=='grove':
  s.frame_set(260)
  for o in s.objects['演员11'].children_recursive:
   if o.parent and o.parent.name.startswith('刀.002'):say(o)
  for o in s.objects:
   if o.name.startswith('近景 · 林木'):print(o.name,[q.name for q in o.data.materials])

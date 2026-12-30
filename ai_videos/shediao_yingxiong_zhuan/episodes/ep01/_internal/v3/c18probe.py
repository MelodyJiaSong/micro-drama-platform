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
s=inspect('pine',111);view=bpy.context.evaluated_depsgraph_get()
def look():
 cam=s.camera;matrix=cam.matrix_world
 lens=cam.data.lens
 eye=matrix.translation
 for uy in (.681,.741,.793,.87,.903):
  found={}
  for x in range(5,100,1):
   vec=matrix.to_quaternion()@Vector(((x/100-.50)*36,(.5-uy)*20.25,-lens))
   ok,p,no,idx,ob,m=s.ray_cast(view,eye,vec.normalized())
   if not ok:continue
   key=ob.name.split('.')[0];found[key]=found.get(key,[])+[q(p)]
  print(uy,[(x,len(z),z[len(z)//2])for x,z in found.items()])
look()
for o in s.objects:
 if o.name in ('雪地足迹','地形 · 前岸','痕迹','地表细部','风雪 · 车轮与断栅','手提灯.001'):
  say(o);print(len(o.data.vertices) if o.type=='MESH' else 0,[(m.name)for m in o.data.materials]if o.type=='MESH'else '-')

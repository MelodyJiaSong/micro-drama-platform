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
s=inspect('grove',261)
def show_names(o,k):
 print(k,' '.join(set(q.name.split('.')[0]for q in o.children_recursive)),flush=True)
for t in ['演员11','演员03','演员04','盗来的金壶','盗来的金杯','曲三 · 木拐']:
 o=s.objects[t];show_names(o,t)
 if t.startswith('盗来的'):
  for c in o.children[:4]:say(c)
for n in ['演员11','演员03']:
 for c in s.objects[n].children_recursive:
  if c.name.startswith(('刀','单刀','钢刀','剑','鞘','佩','兵','猎叉')):say(c)
for f in (248,258,263,269,275,283,290):
 s.frame_set(f)
 print(f)
 for o in [s.objects['行囊'],*(z for z in s.objects['演员11'].children_recursive if z.name.startswith(('掌根','肩'))and z.type=='EMPTY')]:print(o.name,q(o.matrix_world.translation))
for o in s.objects:
 if o.name.startswith(('林缘藏处','近林','叶冠','近景 · 林木','树冠'))and len(o.name.split('.'))<2:say(o)
s=inspect('yard',327)
for x in list(s.objects):
 if x.name.startswith(('菜','竹篮','竹篾','竹筐','青菜','蛋','篱笆','木篮','箩','井','院','鸡笼','鸡窝','篱','土坑','泥土','金器','竹篓'))and len(x.name.split('.'))<2:say(x)

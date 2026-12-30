from pathlib import Path
import json, bpy
base=Path(__file__).resolve().parent
for pl,fr in [('pine',260),('yard',327)]:
 p=base/'sets'/pl/'cinema'
 bpy.ops.wm.open_mainfile(filepath=str(p/json.loads((p/'scene_binding.json').read_text('utf8'))['file']),load_ui=False)
 s=bpy.context.scene;s.frame_set(fr)
 def q(v):return tuple(round(x,3)for x in v)
 def say(o):
  print(o.name,o.type,o.parent.name if o.parent else '-',q(o.location),q(o.rotation_euler),q(o.matrix_world.translation),q(o.dimensions),flush=True)
 for o in s.objects:
  if o.name.startswith(('羽箭','接触掌_06_c30','演员08','受伤的小鸡','小鸡','鸡喙','鸡头','鸡毛','雏鸡','鸡眼','鸡翅','裹布','灰翅')) or (o.parent and o.parent.name.startswith(('受伤的','小鸡','羽箭'))):say(o)
 o=s.objects.get('演员08')
 if o:
  body=next(u for u in o.children if u.name.startswith('躯干'));say(body)
  for u in body.children:
   if u.type=='EMPTY':say(u)
  for u in o.children_recursive:
   if u.name.startswith(('眉','左眉','眼球','头骨','鼻尖','脸','耳廓','眉锋','发髻','面部','鼻梁','眼白')):say(u)

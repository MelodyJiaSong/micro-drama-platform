import bpy,sys
from pathlib import Path
from mathutils import Vector
base=Path(__file__).resolve().parent
for pl in sys.argv[sys.argv.index('--')+1:]:
 bpy.ops.wm.open_mainfile(filepath=str(base/'sets'/pl/(pl+'.blend')),load_ui=False)
 print(pl)
 for o in bpy.context.scene.objects:
  if o.name.startswith(('近景 ·','山系','水域','水上','崖体','地形','乌柏','标志树','雪松','实景校订')) and '.0' not in o.name:
   pts=[o.matrix_world@Vector(v)for v in o.bound_box]
   print(o.name,[tuple(round(f(p[d]for p in pts),2)for d in range(3))for f in (min,max)],len(o.material_slots),len(o.data.vertices))
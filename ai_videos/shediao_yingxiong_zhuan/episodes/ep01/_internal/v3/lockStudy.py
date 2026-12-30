from pathlib import Path
import bpy,sys
V=Path(__file__).resolve().parent;sys.path.insert(0,str(V))
from sitprobe import opening
s,*_=opening('snow')
for n in [1253,1268,1288,1302,1319]:
 s.frame_set(n)
 print(n)
 for o in s.objects:
  if any(p in o.name for p in ('闩','掌法_rest_03_','掌腕.002','腕骨.002','腕骨.003','短戟.002','角门','门框','门拴')):
   print(o.name,o.parent.name if o.parent else '世界',*(round(y,4)for y in o.matrix_world.translation),'d',*(round(t,4)for t in o.dimensions),'scale',*[round(v,3)for v in o.matrix_world.to_scale()])

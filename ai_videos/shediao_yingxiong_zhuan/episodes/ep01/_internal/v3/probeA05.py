"""查脚与地板，排查人物悬空。"""
import bpy,sys,json,hashlib
from mathutils import Vector
from pathlib import Path
D=Path(__file__).resolve().parent
def sub(q,x):return next((o for o in q.children if o.name.startswith(x)),None)
def coord(q):return ' '.join(str(round(f,3))for f in q)
def xyz(o):
 p=[o.matrix_world@Vector(q) for q in o.bound_box]
 return coord(o.matrix_world.translation)+' '+str(round(min(r.z for r in p),3))+'..'+str(round(max(r.z for r in p),3))
def roots(s):return sorted([o for o in s.objects if o.name.startswith('演员')],key=lambda x:x.name)
def probe():
 path=D/'sets/bank/spatial/bank.blend'
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
 s=bpy.context.scene
 for f in [420,435,450,461,465,479,496]:
  s.frame_set(f)
  print('F',f,'CAM',coord(s.camera.location),'UNITS',s.camera.data.lens)
  for k in (1,2):
   root=s.objects[f'演员{k:02d}']
   b=sub(root,'躯干')
   print(k,'R',coord(root.location),tuple(round(z,1)for z in root.rotation_euler),'B',coord(b.matrix_world.translation))
   for j,sh in enumerate(sorted([q for q in b.children if q.name.startswith('肩')and q.type=='EMPTY'],key=lambda z:-z.location.x)):
    wr=sub(sub(sh,'肘'),'掌根')
    print('  ',j,'S',coord(sh.matrix_world.translation),'W',coord(wr.matrix_world.translation),' '.join(c.name for c in wr.children)if f==420 else '')
  if f==420:
   for c in s.objects:
    if c.name.startswith(('钱袋','赏钱','梨花板','两片','铜钱')):print(c.name,c.parent.name if c.parent else '-',coord(c.matrix_world.translation))
probe()

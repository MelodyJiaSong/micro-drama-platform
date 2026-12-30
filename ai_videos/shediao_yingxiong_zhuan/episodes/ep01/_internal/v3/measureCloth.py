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
def probe(pl):
 path=D/'sets'/pl/'spatial'/(pl+'.blend')
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
 s=bpy.context.scene;s.frame_set(1)
 for o in roots(s):
  if o.name not in ('演员01','演员06','演员07','演员10'):continue
  print(o.name)
  detected=set()
  for m in o.children_recursive:
   n=m.name.split('.')[0]
   if n in detected or m.type!='MESH' or not any(x in n for x in ['摆','袖','身','甲','袍','肩','靴','腰','衣','鞋']):continue
   detected.add(n)
   points=[v.co.copy() for v in m.data.vertices]
   print(m.name,m.parent.name,coord(m.location),coord(m.rotation_euler),coord(m.scale),len(points),m.animation_data is not None,[t.name for t in m.data.materials][:2])
   if o.name=='演员01':
    zz=sorted(set(round(q.z,3)for q in points))
    if len(zz)<40:
     print(' '.join(str(z)+':'+coord([max(abs(q[j])for q in points if round(q.z,3)==z)for j in range(2)])for z in zz))
for x in sys.argv[sys.argv.index('--')+1:]:probe(x)

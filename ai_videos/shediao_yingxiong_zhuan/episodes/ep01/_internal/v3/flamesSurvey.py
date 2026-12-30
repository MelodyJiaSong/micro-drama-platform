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
from collections import Counter
def emitpose(pl):
 m=D/'sets'/pl/'cinema'
 meta=json.loads((m/'scene_binding.json').read_text('utf8'))
 bpy.ops.wm.open_mainfile(filepath=str(m/meta['file']),load_ui=False)
 s=bpy.context.scene
 R=roots(s)
 for sid,a,roles in [('d18',457,[(3,0),(3,1),(6,0)]),('d19',545,[(3,0),(3,1),(6,0),(5,1)]),('d20',605,[(2,0),(3,1),(5,1)]),('d35',1505,[(2,0),(2,1),(3,0),(3,1)])]:
  s.frame_set(a)
  for k,j in roles:
   root=s.objects['演员%02d'%k]
   body=sub(root,'躯干')
   arm=sorted([o for o in body.children if o.type=='EMPTY'and o.name.startswith('肩')],key=lambda o:-o.location.x)[j]
   hand=sub(sub(arm,'肘'),'掌根')
   print('掌',sid,k,j,'腕',coord(hand.matrix_world.translation),'掌',coord(hand.matrix_world@Vector((0,0,-.096))),'附',[(o.name,coord(o.location),round(o.scale.x,3))for o in hand.children if o.scale.x>.1],flush=True)
 for o in s.objects:
  if o.parent or o.type!='MESH' or o.name.startswith(('余烬','树','风雪','雪','松','死','灯','山')):continue
  if any(i in o.name for i in ['梁','檐','顶','柱','瓦','门','茅','草','墙']):
   pts=[o.matrix_world@Vector(q)for q in o.bound_box]
   print('界',o.name,coord([min(p[i]for p in pts)for i in range(3)]),coord([max(p[i]for p in pts)for i in range(3)]),flush=True)
emitpose('raid')

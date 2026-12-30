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
 s.frame_set(1038 if pl=='snow' else 44)
 for k in ([8,10,11,12]if pl=='snow'else[9,10,11]):
  r=s.objects['演员%02d'%k];body=sub(r,'躯干')
  head=next(o.parent for o in s.objects if o.get('portrait','')and int(o.get('portrait'))==k)
  print('饰',pl,k,[o.name for o in list(head.children)if o.matrix_world.to_scale().length>.05][:19],flush=True)
  print('物',pl,k,[o.name for o in list(body.children)if o.matrix_world.to_scale().length>.05][:23],flush=True)
  if k in [9,10]:
   for o in list(body.children)+list(head.children):
    if o.type!='MESH'or o.matrix_world.to_scale().length<.05:continue
    pts=[o.matrix_local@Vector(q)for q in o.bound_box]
    print('界',pl,k,o.name,coord([min(p[i]for p in pts)for i in range(3)]),coord([max(p[i]for p in pts)for i in range(3)]),flush=True)
for pl in ['snow','raid']:emitpose(pl)

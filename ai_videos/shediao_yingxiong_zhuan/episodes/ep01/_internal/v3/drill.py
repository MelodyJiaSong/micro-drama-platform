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
 for sid,a,who in {'snow':[('c07',1286,[2,3]),('c09',1407,[2,7,10]),('c10',1516,[2,3]),('c03',1104,[7]),('c08',1320,[7,10])], 'raid':[('d18',456,[3,6]),('d19',523,[3,5,6]),('d21',674,[5,6]),('d35',1510,[3,5,6,2])],'yard':[('a26',522,[2,3,4])],'grove':[('a28',95,[2,3,4])]}[pl]:
  s.frame_set(a)
  print('镜头',sid,a,coord(s.camera.location),coord(s.camera.rotation_euler),flush=True)
  for k in who:
   r=next((o for o in R if int(o.name[2:4])==k),None)
   if r is None:continue
   body=sub(r,'躯干')
   print('人',sid,k,coord(r.location),coord(r.scale),coord(r.rotation_euler),'体',coord(body.matrix_world.translation),coord(body.rotation_euler),'胸口',coord(body.matrix_world@Vector((0,-.145,.348))),flush=True)
   if sid=='c03':
    for t in r.children:
     if t.name.startswith('膝上'):print('脚',xyz(sub(sub(t,'胫'),'鞋')),flush=True)
   for j,q in enumerate(sorted([o for o in body.children if o.type=='EMPTY'and o.name.startswith('肩')],key=lambda o:-o.location.x)):
    e=sub(q,'肘');wr=sub(e,'掌根')
    print('腕',sid,k,j,coord(q.matrix_world.translation),coord(wr.matrix_world.translation),coord(wr.matrix_world@Vector((0,0,-.105))),[o.name for o in wr.children if o.matrix_world.to_scale().length>.2 and '指' not in o.name][:12],flush=True)
  for o in s.objects:
   if not o.name.split('.')[0] in ('立足处','门闩','门栓','腰牌','密令','弓','腰带','文书','马镫','门边'):continue
   if o.matrix_world.to_scale().length>.2 and abs(o.matrix_world.translation.z)<5.:print('件',sid,o.name,xyz(o),o.parent.name if o.parent else '-',flush=True)
for pl in sys.argv[sys.argv.index('--')+1:]:emitpose(pl)

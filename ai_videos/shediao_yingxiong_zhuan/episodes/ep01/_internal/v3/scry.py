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
 m=D/'sets'/pl/'spatial'
 meta=json.loads((m/'scene.json').read_text('utf8'))
 bpy.ops.wm.open_mainfile(filepath=str(m/(pl+'.blend')),load_ui=False)
 s=bpy.context.scene
 H=sorted((obj for obj in s.objects if obj.name.startswith('坐骑')and obj.type=='EMPTY'),key=lambda x:x.name)
 R=roots(s)
 print('马匹',pl,[q.name for q in H],flush=True)
 for cp in meta['cuts']:
  sid=cp['sid'];a=cp['start'];b=cp['end']
  s.frame_set((a+b)//2)
  names=[o.name.split('.')[0]for o in s.objects if o.type in ('MESH','EMPTY','CURVE') and o.name not in meta['anchors']and not o.hide_render and o.matrix_world.to_scale().length>.07 and abs(o.matrix_world.translation.z)<9]
  print('物料',sid,' '.join(f'{n}={u}'for n,u in Counter(names).items()if any(p in n for p in ['铜','弓','角','箭','索','令','腰牌','树','枝','脚','地','掌根','灯','火','剑','雪','枪','杨','杨家','罩','马镫','窗','门','书','文','旗','枪','盆','刃','鞍','马头'])),flush=True)
  if sid in ['c01','c04','c08','c09','d11','d18','d22','d31','d33','d37','d38']:
   print('物件',sid,' '.join(sorted(set(names))),flush=True)
  for f in (a,(a+b)//2,b):
   s.frame_set(f)
   def fmt(o):
    return f'{o.name}:{coord(o.location)}@{coord(o.rotation_euler)}'
   print('采样',sid,f,' '.join(fmt(o)for o in R+H if abs(o.location.z)<11 and o.scale.x>.2),'眼',coord(s.camera.location),round(s.camera.data.lens,1),flush=True)
for pl in sys.argv[sys.argv.index('--')+1:]:emitpose(pl)

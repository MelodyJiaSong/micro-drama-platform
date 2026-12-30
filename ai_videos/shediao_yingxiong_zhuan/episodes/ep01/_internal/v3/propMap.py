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
 sel={'shut':('铜锁','锁环','锁眼','门插','窗棂','铜环','积雪'),'pine':('门板','拖痕','痕迹','鸡笼竹篾','雪印','柴房角柱','手提灯','灯笼纸','板条','白布结','雪地足迹'),'grove':('近林','林缘藏处','近景 · 林木','铁八卦','小枝','标志树','枝杈','中岭','近岭'),'yard':('竹篮','受伤的小鸡','金器','泥团','浮土','近岭','近景 · 林木','老干','木墙')}[pl]
 s.frame_set(dict(shut=120,pine=420,grove=305,yard=310)[pl])
 count={}
 for o in s.objects:
  n=o.name.split('.')[0]
  if n not in sel:continue
  count[n]=count.get(n,0)+1
  if count[n]>2:continue
  pts=[o.matrix_world@Vector(q)for q in o.bound_box]
  print('原型',pl,o.name,o.type,coord(o.location),coord([min(p[i]for p in pts)for i in range(3)]),coord([max(p[i]for p in pts)for i in range(3)]),len(o.material_slots),[t.material.name for t in list(o.material_slots)[:4] if t.material],flush=True)
 print('数量',pl,count,flush=True)
for pl in ['shut','pine','yard','grove']:emitpose(pl)

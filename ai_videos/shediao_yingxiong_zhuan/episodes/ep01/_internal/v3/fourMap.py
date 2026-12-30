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
 meta=json.loads((m.parent/'scene.json').read_text('utf8'))
 for q in meta['cuts']:
  a=(q['start']+q['end'])//2;s.frame_set(a);sid=q['sid']
  def loc(o):return f"{o.name} @ {coord(o.matrix_world.translation)}"
  print('镜',sid,a,coord(s.camera.location), round(s.camera.data.lens),flush=True)
  for r in R:
   if abs(r.matrix_world.translation.z)>12 or r.scale.x<.03:continue
   body=sub(r,'躯干')
   print('人',sid,r.name[2:4],coord(r.matrix_world.translation),coord(r.rotation_euler),coord(body.rotation_euler),'头',coord(body.matrix_world@Vector((0,-.107,.731))),flush=True)
  for o in s.objects:
   if abs(o.matrix_world.translation.z)>12 or o.matrix_world.to_scale().length<.05:continue
   stem=o.name.split('.')[0]
   if stem not in ('门板','断箭','羽箭','裹布','板','包裹','火把','酒','麻绳','铜锁','门把','窗框','灯','布','金器','金壶','索','鸡','小鸡','鸡笼','灯笼','血迹','冰块','笼','灯笼纸','青竹','酒旗','门','木门','双门','台阶','石阶','格扇','笆门','铁八卦','拐杖','药包','伤口','血痕','门环','木板','灯光','井口','树','老树','鸡冠','受伤母鸡','地面','小葫芦','酒葫芦','鸡翅','烛火','拉绳','灯罩','松树','灯籠','油灯','鸡舍','篱笆','金器','木拐','琉璃灯','板车','炉火','门扇','镖','金杯','银杯','器皿','银壶','砖','青瓷','酒坛','酒罐','碗','茶碗','竹篱'):continue
   print('件',sid,loc(o),o.parent.name if o.parent else '-',o.type,flush=True)
  names=set(o.name.split('.')[0]for o in s.objects if not o.parent and o.type in ('MESH','EMPTY','CURVE','LIGHT') and abs(o.matrix_world.translation.z)<9 and o.matrix_world.to_scale().length>.04 and not o.name.startswith('演员'))
  print('总',sid,' '.join(sorted(names)),flush=True)
for pl in ['pine','shut','yard','grove']:emitpose(pl)

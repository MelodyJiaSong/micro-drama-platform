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
 print('ROOM',pl,' '.join(o.name+':'+xyz(o)for o in s.objects if o.name.startswith(('地形','平地','地面','石板路','堤岸','官道','庭院石板','巷路','路面','河滩','河岸','户外','地板','大路','青石','官道路面'))and o.type=='MESH')[:385],flush=True)
 for i,o in enumerate(roots(s)):
  far=o.matrix_world.translation.length
  if far>22 or o.matrix_world.to_scale().length<.25:continue
  print('POSE',pl,o.name,coord(o.location),coord(o.scale),coord(o.rotation_euler))
  th=sub(o,'膝上')
  if not th:continue
  sh=sub(th,'胫');shoe=sub(sh,'鞋')
  print('FOOT',coord(shoe.location),coord(shoe.scale),coord(shoe.dimensions),xyz(shoe),flush=True)
  if i==0:
   def chain(O,n=1):
    for j in O.children:
     if j.name.startswith(('膝上','胫','鞋','靴','下摆','腰封','衣带','外袍','交领','腰','上衣','骨','背','身','下装','躯','袍','根','脊')):
      print(' '*n+j.name,coord(j.location),coord(j.scale),coord(j.dimensions),xyz(j),','.join(m.name for m in j.data.materials)if j.type=='MESH'else'')
      chain(j,n+1)
   chain(o)
   print('衣属',[j.name for j in o.children])
for x in sys.argv[sys.argv.index('--')+1:]:probe(x)

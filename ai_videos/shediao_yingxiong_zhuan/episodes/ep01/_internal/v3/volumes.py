import bpy,sys,json
from mathutils import Vector
from pathlib import Path
base=Path(__file__).parent
def get(p):return json.loads(p.read_text('utf8'))
def bbox(o):
 a=[o.matrix_world@Vector(p)for p in o.bound_box]
 return [[round(fun(x),3)for x in zip(*a)]for fun in(min,max)]
for pl in sys.argv[sys.argv.index('--')+1:]:
 d=base/'sets'/pl
 md=get(d/'scene.json');bpy.ops.wm.open_mainfile(filepath=str(d/(pl+'.blend')),load_ui=False)
 s=bpy.context.scene;s.frame_set(int(s.frame_end*.49));a=set(md['anchors'])
 data={}
 for ob in list(s.objects):
  if ob.name not in a or ob.type not in ('CURVE','MESH'):continue
  data[ob.name]=dict(extent=bbox(ob),mat=[t.material.name for t in ob.material_slots if t.material][:12],location=list(ob.location),rot=list(ob.rotation_euler))
 dest=base/'qc'/('bounds-'+pl+'.json')
 dest.write_text(json.dumps(data,ensure_ascii=False),'utf8')
 print(pl,len(data),flush=True)

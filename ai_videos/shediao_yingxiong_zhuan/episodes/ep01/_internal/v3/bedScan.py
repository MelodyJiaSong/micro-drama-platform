from pathlib import Path
import bpy, json, sys
from mathutils import Vector
V=Path(__file__).resolve().parent
def rr(v):return [round(x,3) for x in v]
def person(o):
 p=o
 while p.parent:p=p.parent
 return p.name
def sample(o):
 m=o.matrix_world
 c=[m@Vector(x)for x in o.bound_box]
 return dict(above=o.parent.name if o.parent else None,parent=person(o),kind=o.type,at=rr(m.translation),lo=rr(map(min,zip(*c))),hi=rr(map(max,zip(*c))),scale=rr(m.to_scale()),euler=rr(m.to_euler()),mat=[slot.material.name for slot in o.material_slots if slot.material],keys=bool(o.animation_data),hidden=o.hide_render)
for pl in sys.argv[sys.argv.index('--')+1:]:
 p=V/'sets'/pl;f=p/'cinema';bind=json.loads((f/'scene_binding.json').read_text('utf8'));bpy.ops.wm.open_mainfile(filepath=str(f/bind['file']),load_ui=False)
 s=bpy.context.scene
 for n in ([42,121,225,341,381,440,502]if pl=='stop' else [40,128,200,216,308,1115,1390]):
  s.frame_set(n)
  d={o.name:sample(o)for o in s.objects if o.type!='LIGHT'}
  data={o.name:[rr(o.location),o.data.type,round(o.data.energy,1),rr(o.data.color)]for o in s.objects if o.type=='LIGHT'}
  (V/'qc'/(pl+'-read-'+str(n)+'.json')).write_text(json.dumps(dict(objects=d,lights=data),ensure_ascii=False),'utf8')
 print(pl,len(d),data)

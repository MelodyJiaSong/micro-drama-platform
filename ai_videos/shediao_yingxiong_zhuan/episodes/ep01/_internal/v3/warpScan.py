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
 print('load',pl)
 for k in ['垂发','袖','小袖','下摆','肩线','发纹','交领袍','绣带','髻','鞋','白花','顶发','束发纹','肩','头颈','上切齿','甲片']:
  ob=s.objects.get(k)
  if ob is None:continue
  if ob.type=='MESH':
   vs=ob.data.vertices
   print(k,ob.type,len(vs),rr(ob.location),rr(ob.scale),[rr(tuple(v.co))for v in list(vs)[::max(len(vs)//4,1)]][:5],sorted(set(round(v.co.z,3)for v in vs))[:24])
  elif ob.type=='CURVE':print(k,ob.type,rr(ob.scale),len(ob.data.splines),ob.data.bevel_depth,[rr(k.co)for k in ob.data.splines[0].bezier_points])
  else:print(k,ob.type,rr(ob.location),rr(ob.rotation_euler))
 print([k.name for k in s.objects['原创演员06 · 头部'].data.shape_keys.key_blocks])

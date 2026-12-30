import bpy,json,collections,math
from mathutils import Vector as V
from pathlib import Path
d=Path(__file__).resolve().parent
s=bpy.context.scene
def nums(v):return [round(float(x),5) for x in v]
def bounds(o):
    p=[o.matrix_world@V(x) for x in o.bound_box]
    return [nums(f(q) for q in zip(*p)) for f in [min,max]]
objs={}
for o in s.objects:
    if o.type=='CAMERA' and ('stonegate' in o.name or o.name in ['hallway_front','courtyard_front']):
        objs[o.name]=dict(eye=nums(o.location),look=nums(o.matrix_world.to_quaternion()@V((0,0,-1))),type=o.data.type,lens=o.data.lens,clip=[o.data.clip_start,o.data.clip_end],ortho=o.data.ortho_scale)
    if o.type in ('MESH','CURVE','FONT'):
        b=bounds(o)
        if b[0][0]<8 and b[1][0]>-8 and b[0][1]<10 and b[1][1]>-13:
            objs[o.name]=dict(bounds=b,collection=[c.name for c in o.users_collection],material=[m.name if m else None for m in o.data.materials],hidden=o.hide_render)
out=dict(version=bpy.app.version_string,unit=[s.unit_settings.system,s.unit_settings.scale_length],unpacked=[i.filepath for i in bpy.data.images if i.source=='FILE' and not i.packed_file],missing=list(bpy.utils.blend_paths(absolute=True,packed=False)),libraries=[lib.filepath for lib in bpy.data.libraries],objects=objs)
(d/'bounds.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
for name,info in objs.items():
    if 'eye' in info:print(name,info)
print('Relevant objects',len(objs))
print('DONE')

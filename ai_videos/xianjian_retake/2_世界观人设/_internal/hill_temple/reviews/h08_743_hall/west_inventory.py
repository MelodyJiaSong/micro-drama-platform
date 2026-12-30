"""正殿。比对西墙矮木件、破损点、陶缸盖和红灯周边。"""
import bpy, json, os, hashlib
from pathlib import Path
from mathutils import Vector
here=Path(__file__).resolve().parent
source=json.loads((here/'registry.json').read_text(encoding='utf8'))['project']
project=here.parents[6]/source['path']
def check():
    with project.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==source['sha256']
check()
bpy.ops.wm.open_mainfile(filepath=str(project),load_ui=False,use_scripts=False)
s=bpy.context.scene
s.frame_set(1)
dep=bpy.context.evaluated_depsgraph_get()
def cast(a,b):
    v=Vector(b)-Vector(a)
    hit,point,normal,face,obj,m=s.ray_cast(dep,Vector(a),v.normalized(),distance=v.length)
    return [obj.name,[round(x,5) for x in point]] if hit else None
data=dict(pid=os.getpid(),project=source,version=bpy.app.version_string,objects=[],west={},pot={},south={})
for coll in s.collection.children:
    if not coll.name.startswith(('10 ','20 ')):
        continue
    for obj in coll.all_objects:
        if obj.type!='MESH':continue
        box=[obj.matrix_world@Vector(p) for p in obj.bound_box]
        low=[round(min(q),4) for q in zip(*box)]
        high=[round(max(q),4) for q in zip(*box)]
        if high[2] < .03:continue
        data['objects'].append([obj.name,low,high,obj.hide_render])
for i in range(29):
    x=-5.41+i*.08
    for j in range(41):
        y=4.45+j*.08
        q=cast((x,y,1.1),(x,y,-.2))
        if q and q[1][2]>.035:
            data['west'][f'{x:.2f} {y:.2f}']=q
for i in range(19):
    x=2.554+(i-9)*.03
    data['pot'][str(i)]=cast((x,10.988,1.65),(x,10.988,-.25))
for i in range(23):
    x=-4.15+i*.086
    for j in range(9):
        z=.1+j*.1
        data['south'][f'{x:.3f} {z:.2f}']=cast((x,-.6,z),(x,.6,z))
check()
data['unchanged']=True
with (here/'west_inventory.json').open('x',encoding='utf8') as f:json.dump(data,f,ensure_ascii=False,indent=1)
print('本体对象',len(data['objects']),'西墙低物',len(data['west']),'陶缸',len(data['pot']),'西窗',len(data['south']))


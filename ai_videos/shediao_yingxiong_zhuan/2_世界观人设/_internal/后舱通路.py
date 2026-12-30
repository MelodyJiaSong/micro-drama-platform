import bpy,math,json,hashlib
from pathlib import Path
from mathutils import Vector
base=Path(__file__).parent
f=next((base.parent/'background').rglob('bg46_蛇船后舱'))
bpy.ops.wm.open_mainfile(filepath=str(f/'planning/bg46.blend'),load_ui=False)
s=bpy.context.scene
side=s.objects['独立左侧小门 · 叔侄入场']
main=s.objects['独立主门 · 郭靖身后']
def check(a,b):
 delta=Vector(b)-Vector(a)
 r=s.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector(a),delta.normalized(),distance=delta.length)
 return r[4].name if r[0]else ''
assert check((-4.5,2.05,1),(-2.5,2.05,1))==side.name
assert check((0,-4.8,1),(0,-3.4,1))==main.name
routes={'主门至停步':[(0,-4.6),(.12,1.63)],'左门至逼近':[(-4.47,2.05),(-.67,1.91)],'左门至绕后':[(-4.47,2.05),(-1.38,1.68),(-.43,1.04),(.24,.83)]}
result={}
for name,pts in routes.items():
 side.location.y=0 if name.startswith('主门')else 1.18
 main.rotation_euler.z=math.pi/2 if name.startswith('主门')else 0
 bpy.context.view_layer.update()
 fail=[];count=0
 for a,b in zip(pts,pts[1:]):
  for i in range(12):
   for z in [.08,.45,.9,1.2,1.53,1.8]:
    offset=Vector((.26*math.cos(i*math.pi/6),.26*math.sin(i*math.pi/6),z))
    tag=check(Vector((*a,0))+offset,Vector((*b,0))+offset)
    if tag:fail.append(tag)
    count+=1
 result[name]={'points':pts,'rays':count,'blocked':len(fail),'objects':list(set(fail))}
print(result)
files=[f/'planning/bg46.blend',*f.glob('*.jpg')]
(f/'planning/_internal/门洞实测.json').write_text(json.dumps({'routes':result,'radius':.26,'height':1.8,'hashes':{p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in files}},ensure_ascii=False,indent=2),encoding='utf8')

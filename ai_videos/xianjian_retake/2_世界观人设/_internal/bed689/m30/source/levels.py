"""两层结构回读，各轮从未修改过的工程加载。"""
from pathlib import Path
import bpy,sys,json,bmesh
from mathutils import Vector as V
r=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
m=r/args[0]
for key in (args[1:] or ['yuhang']):
 folder=m/'planning';folder.mkdir(exist_ok=True)
 bpy.ops.wm.open_mainfile(filepath=str(m/(key+'_689.blend')))
 s=bpy.context.scene;out=[]
 for obj in s.objects:
  if obj.type not in ('MESH','CURVE','LIGHT','CAMERA') or obj.hide_render or obj.hide_viewport:continue
  bounds=[obj.matrix_world@V(a)for a in obj.bound_box] if obj.type in ('MESH','CURVE')else [obj.location]
  def b(vertices):return [round(t(v[i]for v in vertices),4) for t in (min,max) for i in range(3)]
  row=dict(key=obj.name,group=[k.name for k in obj.users_collection],kind=obj.type,b=b(bounds),o=[round(x,4)for x in obj.location],mod=bool(obj.library))
  x,y,z,X,Y,Z=row['b']
  if obj.type=='MESH'and max(X-x,Y-y)>2 and not row['mod'] and z<7.3 and Z>=-.1:
   pts=[]
   bm=bmesh.new();bm.from_mesh(obj.data);pool=set(bm.verts)
   while pool:
    first=pool.pop();part=[first];stack=[first]
    while stack:
     v=stack.pop()
     for e in v.link_edges:
      u=e.other_vert(v)
      if u in pool:pool.remove(u);stack.append(u);part.append(u)
    pts.append(b([obj.matrix_world@v.co for v in part]))
   bm.free()
   if len(pts)>1:row['components']=sorted(pts)
  out.append(row)
 (folder/(key+'.json')).write_text(json.dumps(out,ensure_ascii=False),'utf-8')
 print(key,len(out))

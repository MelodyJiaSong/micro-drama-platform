import bpy,sys,numpy as np
from pathlib import Path
v=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(v/'sets/inn/inn.blend'),load_ui=False)
s=bpy.context.scene;s.frame_set(220)
o=next(o for o in s.objects if o.get('portrait','')=='3')
print(o.name, o.location[:],o.parent.name)
print([(k.name,round(k.value,3))for k in o.data.shape_keys.key_blocks])
names=[(n.name,tuple(round(x,4)for x in n.location))for n in o.parent.children if n.name.startswith(('巩膜','顶发','目光','髻.'))]
print(names[:10])
with bpy.data.libraries.load(str(v/'source/head-hand.blend'),link=False)as(src,dst):dst.meshes=['GEO-head_animation_realistic']
verts=dst.meshes[0].vertices
print(len(verts),len(o.data.vertices))
for x0,z0 in [(0,.229),(.017,.229),(.0358,.31)]:
 print(x0,z0)
 samples=[]
 for j,p in enumerate(verts):
  x,y,z=p.co
  if abs(x-x0)<.0038 and abs(z-z0)<.012 and y<-.096:
   q=o.data.vertices[j].co
   samples.append((z,y,x,q.z,q.y,q.x))
 print(*[tuple(round(1000*n,2)for n in row)for row in sorted(samples,reverse=True)[:29]],sep='\n')
print('orphans',[(a.name,a.users)for a in bpy.data.meshes if a.name.startswith('GEO-head')])
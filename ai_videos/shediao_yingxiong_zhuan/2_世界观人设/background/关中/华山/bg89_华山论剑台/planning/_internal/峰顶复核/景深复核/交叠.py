import bpy,hashlib,json
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parent;p=root/'新稿/bg89.blend'
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False)
s=bpy.context.scene;alt=bpy.data.scenes['华山论剑台 · 亭旗备选'];bpy.context.window.scene=alt
def box(o):
 a=[[v for v in o.matrix_world@Vector(p)]for p in o.bound_box];return [(min(t),max(t))for t in zip(*a)]
def bvh(o):
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[f.vertices[:]for f in o.data.polygons])
hits={}
for o in next(c for c in s.collection.children if c.name.startswith('08')).objects:
 B=box(o);T=bvh(o)
 for ob in alt.objects:
  if ob.type!='MESH'or ob==o or ob.name.startswith(('云','岩坪','碎屑','风草','层峦')):continue
  if not all(a<=d and c<=b for (a,b),(c,d)in zip(B,box(ob))):continue
  n=len(T.overlap(bvh(ob)))
  if n:hits[o.name+' × '+ob.name]=n
counts={sc.name:[o.name for o in sc.view_layers[0].objects if o.name.startswith(('素幡','观峰亭'))]for sc in bpy.data.scenes}
print(hits,counts)
(root/'附景相交.json').write_text(json.dumps(dict(model=hashlib.sha256(p.read_bytes()).hexdigest(),hits=hits,visible=counts),ensure_ascii=False,indent=2),encoding='utf8')
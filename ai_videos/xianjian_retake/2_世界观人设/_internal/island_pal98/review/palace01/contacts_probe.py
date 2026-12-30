import bpy as b,sys,json,collections
from mathutils import Vector
from pathlib import Path
dest=Path(sys.argv[-1])
f=(dest/'contacts.txt').open('w',encoding='utf8')
def say(*args):print(*args,file=f,flush=True)
def fmt(v):return tuple(round(x,4) for x in v)
def box(ob):
 a=[ob.matrix_world@Vector(t) for t in ob.bound_box]
 return [fmt(min(t[i]for t in a)for i in range(3)),fmt(max(t[i]for t in a)for i in range(3))]
def reveal(a):
 if a.exclude:a.exclude=False
 if a.hide_viewport:a.hide_viewport=False
 if a.collection.hide_viewport:a.collection.hide_viewport=False
 for c in a.children:reveal(c)
reveal(b.context.view_layer.layer_collection)
b.context.view_layer.update()
from mathutils.bvhtree import BVHTree
import math,collections
dg=b.context.evaluated_depsgraph_get()
def mesh(o):
 a=o.evaluated_get(dg)
 if a.type=='MESH':g=a.data
 else:g=a.to_mesh()
 v=[a.matrix_world@j.co for j in g.vertices]
 f=[p.vertices[:] for p in g.polygons]
 if a.type!='MESH':a.to_mesh_clear()
 return v,f
def tree(data):return BVHTree.FromPolygons(*data)
def unite(objects):
 v=[];faces=[]
 for o in objects:
  if o.type not in ('MESH','CURVE'):continue
  verts,fs=mesh(o)
  faces.extend([tuple(i+len(v)for i in f)for f in fs])
  v.extend(verts)
 return v,faces
def extent(v):return fmt(min(p[i]for p in v)for i in range(3)),fmt(max(p[i]for p in v)for i in range(3))
def gap(v,t):
 return min(t.find_nearest(p)[3] for p in v)
def group(name):return list(b.data.collections[name].objects)
cast=group('palace · 三人相遇与拜礼')
for i in range(0,138,23):
 c=cast[i:i+23]
 body=unite(c)
 say('替身',i//23+1,extent(body[0]),min(((p.z,o.name)for o in c for p in mesh(o)[0])))
 if i in(0,23):
  pad=b.data.objects['跪垫'if not i else '跪垫.001']
  t=tree(mesh(pad))
  say('跪垫表面',extent(mesh(pad)[0]),'最短体表间隙',gap(body[0],t),'相交',len(tree(body).overlap(t)))
  for o in c:
   if '膝' in o.name or '脚' in o.name or '小腿'in o.name:
    g=mesh(o)
    say(o.name,extent(g[0]),gap(g[0],t))
if b.data.collections.get('实机 382 至 388 · 六处伏卧参考'):
 objs=group('实机 382 至 388 · 六处伏卧参考')
 base=unite(group('敞口兽足炉'))
 t=tree(base)
 for i in range(1,7):
  c=[o for o in objs if o.name.startswith('松青替身 '+str(i))]
  v,f0=unite(c)
  say('伏卧',i,extent(v),'炉体实面相交',len(tree((v,f0)).overlap(t)),'最近距离',gap(v,t))
  if i==1:
   for dy in (-.15,-.25,-.35,-.45,-.55,-.65,-.75):
    v1=[p+Vector((0,dy,0)) for p in v]
    say('仅试算平移',dy,len(tree((v1,f0)).overlap(t)),round(gap(v1,t),4))
 north=group('北墙受伤者与断杖 · 动作余量')
 for o in north:
  say('北侧',o.name,extent(mesh(o)[0]))
say('END')
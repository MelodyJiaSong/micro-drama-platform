import bpy as b,sys,json,collections
from mathutils import Vector
from pathlib import Path
dest=Path(sys.argv[-1])
f=(dest/'standins_world.txt').open('w',encoding='utf8')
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
say('场景',[(s.name,len(s.objects))for s in b.data.scenes],len(b.data.objects))
for c in b.data.collections:
 if c.objects and any(a in c.name for a in ['倒','伤','击','衣','袭','卧','跪','相遇','替身','负','杖','地面动','血','转动','复演','落点','遗','灯盏','人位']):
  say('group',c.name,len(c.objects),c.hide_render,c.hide_viewport,c.users)
  if any(a in c.name for a in ['倒','伤','击','衣','袭','卧','相遇','杖','血','复演','落点','遗','人位']):
   for o in c.objects:
    say(o.name,o.type,fmt(o.location),fmt(o.matrix_world.translation),box(o),[m.name for m in getattr(o.data,'materials',[])],o.hide_render,o.hide_viewport)
for o in b.data.objects:
 if any(a in o.name for a in ['挽','横卧','袭','侧倒','倒伏','倒卧','卧姿','断杖','受伤','滑落','血','迹','持杖','匣盖','跌','断枝']) or ('焰' in o.name and -8.75<o.matrix_world.translation.x<-8.2 and 12<o.matrix_world.translation.y<19):
  say('关键',o.name,fmt(o.matrix_world.translation),box(o),[c.name for c in o.users_collection])
for m in b.data.materials:
 if m.name in ['月 · 铜叶','月 · 旧铜深棕','月 · 器身铜绿','月 · 漆木Y','月 · 跪垫红','月 · 朱绒','月 · 石青大板','月 · 红蜡','月 · 池缘']:
  say('材质',m.name,collections.Counter(n.type for n in m.node_tree.nodes))
from mathutils.bvhtree import BVHTree
def bvh(ob):
 verts=[ob.matrix_world@j.co for j in ob.data.vertices]
 return BVHTree.FromPolygons(verts,[p.vertices[:]for p in ob.data.polygons])
if b.data.collections.get('实机 382 至 388 · 六处伏卧参考'):
 d=b.data.collections['实机 382 至 388 · 六处伏卧参考']
 e=b.data.collections['敞口兽足炉']
 seen={}
 for o in d.objects:
  if o.type!='MESH':continue
  p=bvh(o)
  for m in e.objects:
   if m.type!='MESH':continue
   if m.name not in seen:seen[m.name]=bvh(m)
   k=p.overlap(seen[m.name])
   if k:say('炉体穿插',o.name,m.name,len(k))
say('end')
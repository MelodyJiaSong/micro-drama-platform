"""One shared building. Move the unused lower guest setting by half turn onto its congruent vacant bay."""
from roomlib import *
from cellar import STORE
def relocate(s,layout):
 half=Matrix.Rotation(pi,4,'Z')
 moved=[];discard=[];reduced=[]
 def rotate(o):
  moved.append(o.name)
  o.matrix_world=half@o.matrix_world
 def pieces(o):
  # keep other rooms' merged ornaments intact, rotating the old room's tea cups in place
  mesh=o.data.copy();bm=bmesh.new();bm.from_mesh(mesh);pool=set(bm.verts);dead=set();mt=o.matrix_world
  while pool:
   v=pool.pop();stack=[v];chunk={v}
   while stack:
    v=stack.pop()
    for e in v.link_edges:
     u=e.other_vert(v)
     if u in pool:pool.remove(u);chunk.add(u);stack.append(u)
   at=sum((mt@v.co for v in chunk),V((0,0,0)))/len(chunk)
   if at.x<5.05 or at.y<2.01 or at.z>3.565:continue
   if at.x>9.81:
    dead.update(chunk);continue
   rot=mt.inverted()@half@mt
   for v in chunk:v.co=rot@v.co
  if dead:bmesh.ops.delete(bm,geom=list(dead),context='VERTS')
  bm.to_mesh(mesh);o.data=mesh;bm.free()
 for o in list(s.objects):
  if o.library:continue
  n=o.name.split('.')[0]
  if o.type=='CAMERA'and n.startswith('lower'):rotate(o);continue
  if any(c.name.startswith('房间 · lower')for c in o.users_collection):
   rotate(o);continue
  if o.type=='LIGHT' and (o.location-V((7.5,4.0,3.12))).length<.05:
   discard.append(o);continue
  if o.type=='LIGHT' and (o.location-V((4.9,4.0,3.18))).length<.05:
   discard.append(o);continue
  if o.type!='MESH':continue
  m=o.matrix_world;box=[m@V(a)for a in o.bound_box];x,y,z=sum(box,V((0,0,0)))/8
  if n.startswith('一层细作') and x>5.13 and y>2.01 and z<3.5:
   rotate(o);continue
  if n.startswith('构件与植被'):pieces(o);continue
  if n=='垫脚' and abs(x-5)<.02 and abs(y)<.02:
   o.dimensions.z=.048;o.location.z=.024;reduced.append(o.name)
  if z>3.37:continue
  if n in ('格窗','墙裙','棂','格','楣板','柱')and x>5.45 and y>5.79:
   discard.append(o);continue
  if n=='隔墙'and x>5 and y>1.99:discard.append(o);continue
  if n=='山墙'and x>9.89 and abs(y)<.15:
   o.dimensions.y=4;o.location.y=-4;reduced.append(o.name)
 print('lower',len(moved),len(discard),reduced,flush=True)
 for o in discard:bpy.data.objects.remove(o,do_unlink=True)
 bpy.context.view_layer.update()
 if 'lower'in layout:
  l=layout['lower']
  for v in l['views'].values():
   for k in ['eye','target']:v[k]=list(half@V(v[k]))
  for key,q in l['anchors'].items():
   if key in ('格窗','墙裙','隔墙'):
    o=s.objects[key]
   else:o=s.objects[q[0]]
   q[:]=[o.name,*[round(i,5)for i in o.location]]
 for room in layout.values():
  for v in room['anchors'].values():
   if v[0] in reduced:v[1:]=[round(i,5)for i in s.objects[v[0]].location]
 return dict(relocated=moved,resized=reduced)
def store_cameras(s,after):
 prefix='after_store' if after else 'store'
 axes={
  'front':((4.664,-.188,-2.133),(4.731,5.37,-2.311),20.246),
  'side':((6.387,2.92,-2.808),(2.676,5.358,-1.962),21.24),
  'reverse':((4.934,6.019,-2.13),(4.764,.164,-2.309),18.5),
  'wide':((3.776,.502,-1.259),(4.969,4.788,-2.242),14.62),
  'plan':((4.814,3.013,-.586),(4.814,3.013,-2.736),25,13.516),
  'pole':((5.15,4.348,-1.699),(2.591,5.193,-1.451),20.2),
  'foot':((5.232,2.985,-2.31),(3.023,4.997,-2.862),19.44),
  'ground':((5.522,2.868,-3.135),(3.495,5.37,-2.816),20.65),
  'textile':((4.494,3.616,-3.318),(3.819,4.445,-3.553),35.8),
  'steps':((4.644,3.207,-.768),(3.534,5.044,-3.113),22.13),
  'dark':((3.123,5.016,-1.153),(2.636,5.739,-.046),20.3),
  'walk':((4.612,-1.035,-2.094),(4.472,3.872,-2.34),17.81)}
 from setup_room import cameras,view
 c=bpy.data.collections.new('柴房 · 巡看机位');s.collection.children.link(c)
 out={}
 for name,vals in axes.items():
  cameras['warehouse_'+name]=vals;out[name]=view(s,'warehouse_'+name,prefix+'_'+name,c)
 view(s,'warehouse_front',prefix,c)
 return out


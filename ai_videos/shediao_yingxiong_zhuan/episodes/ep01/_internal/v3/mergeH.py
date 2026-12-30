"""Memory-only draw batching. Does not save over the master. All moving hinges stay independent."""
import numpy as np
from collections import defaultdict
def batch_mesh(s):
 dg=bpy.context.evaluated_depsgraph_get();groups=defaultdict(list);to_drop=[]
 for o in list(s.objects):
  if o.type not in ('MESH','CURVE')or o.animation_data or o.hide_render or o.children or o.constraints:continue
  if o.type=='MESH'and(o.data.shape_keys or len(o.data.uv_layers) or len(o.data.color_attributes)):continue
  if len(o.material_slots)!=1 or not o.material_slots[0].material:continue
  if o.name.startswith(('火舌','手印','渔火','水纹','灯笼纸','风雪','余烬')):continue
  if o.type=='MESH' and len(o.data.vertices)>4500:continue
  m=o.matrix_parent_inverse@o.matrix_basis;p=o.parent
  while p and not p.animation_data and not p.constraints:
   m=p.matrix_parent_inverse@p.matrix_basis@m;p=p.parent
  # Coin inserts and replaced strands are intentionally collapsed by the action artist.
  # Keep those nodes unbatched; do not bake a singular transform into the visible surface.
  if abs(m.to_3x3().determinant())<1e-10:continue
  groups[(p,tuple(o.color))].append((o,m))
 # Realize curves only at their original evaluated shape. Head blend shapes remain live.
 work=[]
 for (parent,white),obs in groups.items():
  if len(obs)<2:continue
  vs=[];sizes=[];links=[];col=[];smooth=[];mats=[];count=0
  for o,m in obs:
   ev=o.evaluated_get(dg);a=ev.to_mesh()
   if not a or not a.polygons:continue
   shader=o.material_slots[0].material
   if shader not in mats:mats.append(shader)
   v=np.empty(len(a.vertices)*3,'f');a.vertices.foreach_get('co',v)
   M=np.asarray(m,dtype='f');assert 1e-10<abs(np.linalg.det(M[:3,:3]))<1e7,(o.name,M);vs.append((v.reshape(-1,3)@M[:3,:3].T)+M[:3,3])
   zz=np.empty(len(a.loops),'i');a.loops.foreach_get('vertex_index',zz);links.append(zz+count);count+=len(a.vertices)
   q=np.empty(len(a.polygons),'i');a.polygons.foreach_get('loop_total',q);sizes.append(q)
   bump=np.empty(len(q),'?');a.polygons.foreach_get('use_smooth',bump);smooth.append(bump)
   col.append(np.full(len(q),mats.index(shader),dtype='i'));ev.to_mesh_clear();to_drop.append(o)
  if not vs:continue
  work.append((parent,white,mats,np.concatenate(vs),np.concatenate(links),np.concatenate(sizes),np.concatenate(smooth),np.concatenate(col)))
 bpy.data.batch_remove(to_drop)
 for parent,white,mats,v,ids,sizes,sm,col in work:
  m=bpy.data.meshes.new('联合表面');m.vertices.add(len(v));m.loops.add(len(ids));m.polygons.add(len(sizes))
  m.vertices.foreach_set('co',v.ravel());m.loops.foreach_set('vertex_index',ids)
  m.polygons.foreach_set('loop_start',(np.cumsum(sizes,dtype='i')-sizes));m.polygons.foreach_set('use_smooth',sm)
  for mat_ in mats:m.materials.append(mat_)
  m.polygons.foreach_set('material_index',col)
  m.update(calc_edges=True)
  o=add('随动表面',m,parent);o.color=white
 bpy.context.view_layer.update()
 print('DRAW',len(to_drop),len(work),len(s.objects),flush=True)

# Render optimisation. Only collapse static meshes, keep 100% of the animated transforms.
import numpy as np
import mathutils
from collections import defaultdict
t0=time.time()
g=bpy.context.evaluated_depsgraph_get()
s.frame_set(1)
def moving(o):
 while o:
  if o.animation_data:return True
  o=o.parent
 return False
batches=defaultdict(list);kill=[]
for ob in list(cine.objects):
 if ob.type!='MESH' or moving(ob)or ob.name.startswith(('莲池','峰','远山','入阵','林岸','出阵','石台','暗','折堤')):continue
 mat=ob.material_slots[0].material
 if not mat:continue
 p=ob.matrix_world.translation
 batches[mat,round(p.x/18),round(p.y/18)].append(ob)
for (mat,ix,iy),obs in batches.items():
 if len(obs)<2:continue
 nodes=[]
 for o in obs:
  ev=o.evaluated_get(g);mesh=ev.data;mesh.calc_loop_triangles()
  nn=len(mesh.vertices);po=np.empty(nn*3,np.float32);mesh.vertices.foreach_get('co',po)
  ff=np.empty(len(mesh.loop_triangles)*3,np.int32);mesh.loop_triangles.foreach_get('vertices',ff)
  m=np.array(o.matrix_world,np.float32)
  nodes.append((po.reshape(-1,3)@m[:3,:3].T+m[:3,3],ff.reshape(-1,3)))
  kill.append(o)
 me=bpy.data.meshes.new('Fixed')
 verts=np.vstack([r[0]for r in nodes]);ofs=np.cumsum([0]+[len(v) for v,_ in nodes]);faces=np.vstack([f+ofs[i] for i,(_,f) in enumerate(nodes)])
 me.from_pydata(verts.tolist(),[],faces.tolist());me.update()
 if mat.name in ('花尖','菡萏','碧叶','芯','薄水'):me.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
 me.materials.append(mat);neo=bpy.data.objects.new('Fixed',me);cine.objects.link(neo)
bpy.data.batch_remove(ids=kill)
print("Optimized",len(kill),time.time()-t0,flush=True)
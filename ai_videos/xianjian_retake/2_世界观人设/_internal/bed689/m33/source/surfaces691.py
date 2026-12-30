"""Static obstacle envelope by room floor. Sample only triangles that intersect the 1.74 m body band."""
from pathlib import Path
import sys,numpy as np,hashlib,bpy
r=Path(__file__).resolve().parent
version,proj=sys.argv[sys.argv.index('--')+1:]
m=r/version;project=m/(proj+'_689.blend')
bpy.ops.wm.open_mainfile(filepath=str(project))
out=m/'study';out.mkdir(exist_ok=True)
s=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get()
names=[]; idx=[]; triangles=[]
for ob in s.objects:
 if ob.type not in ('MESH','SURFACE','CURVE') or ob.hide_render or ob.hide_viewport:continue
 o=ob.evaluated_get(dg);mt=np.array(o.matrix_world,dtype='f')
 bbox=np.array(o.bound_box)@mt[:3,:3].T+mt[:3,3]
 low=np.min(bbox,axis=0);high=np.max(bbox,axis=0)
 if high[2]<.074 or low[2]>5.428 or low[2]>1.829 and high[2]<3.674:continue
 if high[0]<-16.9 or low[0]>17 or high[1]<-34 or low[1]>6.05:continue
 mesh=o.to_mesh()
 try:
  vs=np.empty(len(mesh.vertices)*3,'f');mesh.vertices.foreach_get('co',vs)
  t=np.empty(len(mesh.loop_triangles)*3,'i')
  if not len(t):continue
  mesh.loop_triangles.foreach_get('vertices',t)
  arr=(vs.reshape(-1,3)@mt[:3,:3].T+mt[:3,3])[t.reshape(-1,3)]
  triangles.append(arr)
  idx.append(np.full(len(arr),len(names),'i'));names.append(ob.name)
 finally:o.to_mesh_clear()
with project.open('rb')as reader:sha=hashlib.file_digest(reader,'sha256').hexdigest()
print(version,sha,'triangles',sum(len(q)for q in triangles),flush=True)
np.savez(out/(proj+'_envelope.npz'),triangles=np.concatenate(triangles),labels=np.concatenate(idx),name=names,project=sha)


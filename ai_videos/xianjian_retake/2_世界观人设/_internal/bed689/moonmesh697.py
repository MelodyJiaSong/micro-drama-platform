from pathlib import Path
import sys,bpy,json,hashlib,numpy as np
from mathutils import Vector
w=Path(__file__).parent
def digest(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(q):return json.loads(q.read_bytes())
def collect(folder,k):
 site=read(folder/(k+'_site.json'));cfg=folder/(k+'.blend');assert site['project']==digest(cfg)
 bpy.ops.wm.open_mainfile(filepath=str(cfg))
 s=bpy.context.scene;assert s.name==k
 study=folder/'study';study.mkdir(exist_ok=True)
 bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
 nts=[];tags=[];names=[]
 for o in s.objects:
  if o.type not in ['MESH','CURVE']or o.hide_render:continue
  if not o.get('circulation')and o.get('part') not in ('stonegate.bridge','stonegate.tree','stonegate.bush'):continue
  if o.name.startswith(('叶丛','山花','林叶','浮叶','莲瓣','云栏','青芒')):continue
  bounds=[o.matrix_world@Vector(a)for a in o.bound_box]
  if max(v.z for v in bounds)<(.018 if o.name.startswith("断烛")else .067) or min(v.z for v in bounds)>1.873:continue
  ob=o.evaluated_get(deps)
  g=ob.to_mesh()
  g.calc_loop_triangles()
  coords=np.empty(len(g.vertices)*3,dtype=np.float32);g.vertices.foreach_get('co',coords)
  triangles=np.empty(len(g.loop_triangles)*3,dtype=np.int32);g.loop_triangles.foreach_get('vertices',triangles)
  M=np.asarray(ob.matrix_world,dtype=np.float32)
  glob=coords.reshape((-1,3))@M[:3,:3].T+M[:3,-1]
  nts.append(glob[triangles].reshape((-1,3,3)))
  tags.extend([len(names)]*(len(triangles)//3));names.append(o.name)
  ob.to_mesh_clear()
 np.savez(study/(k+'_envelope.npz'),triangles=np.concatenate(nts),labels=np.array(tags,'i'),name=names,project=site['project'])
 print(k,len(names),len(tags),flush=True)
if __name__=='__main__':
 v,*keys=sys.argv[sys.argv.index('--')+1:]
 for k in keys:collect(w/v,k)

import bpy as b, numpy as np,json
from pathlib import Path
F=Path(__file__).parent/'oval6/open42'
sc=b.context.scene
assert sc.frame_start==1 and sc.frame_end==1008 and sc.render.fps==24
pose=json.loads((F/'positions.json').read_text())
body=b.data.objects['Chalk • coverall and boots'];rig=b.data.objects['Stunt • animation']
for name in next(c for c in b.data.collections if 'STUNT' in c.name).objects:
 if name.type=='MESH':
  for material in name.data.materials:
   x=material.diffuse_color[:3];assert max(x)-min(x)<1e-6,(name,x)
foot={}
for side in 'lr':
 i=body.vertex_groups[side+'5'].index
 foot[side]=np.array([v.index for v in body.data.vertices if v.co.z<.084 and any(g.group==i and g.weight>.68 for g in v.groups)])
stats=[];delta=[];blade=[]
for row in pose:
 sc.frame_set(row['f']);dg=b.context.evaluated_depsgraph_get()
 mesh=body.evaluated_get(dg).data
 vs=np.empty(len(mesh.vertices)*3,np.float32);mesh.vertices.foreach_get('co',vs);vs=vs.reshape(-1,3)
 stats.append([float(vs[foot[s],2].min()) for s in 'lr'])
 delta.append(max(abs((bone.tail-bone.head).length-bone.bone.length)for bone in rig.pose.bones))
 weap=b.data.objects['Forged blade'].evaluated_get(dg)
 blade.append(min((weap.matrix_world@p.co).z for p in weap.data.vertices))
 if row['f']%192==0:print('frame',row['f'],flush=True)
stats=np.array(stats);planted=np.min(stats,axis=1)
out=dict(frames=len(stats),lowest_sole=float(np.min(stats)),highest_support=float(planted.max()),long_bone_error_m=max(delta),lowest_blade_z=min(blade),blade_frame=int(np.argmin(blade))+1,non_gray=False)
for k in ['hip','rwrist','relbow','lwrist','lelbow','lknee','rknee','edge']:
 xyz=np.array([a[k] for a in pose]);dist=np.linalg.norm(np.diff(xyz,axis=0),axis=1)
 out[k]=(float(dist.max()),int(dist.argmax()+2))
for k in ['lsole','rsole']:
 a=np.array([j[k]for j in pose]);pairs=(a[1:,2]==0)&(a[:-1,2]==0)
 out[k]=float(np.max(np.linalg.norm(np.diff(a[:,:2],axis=0)[pairs],axis=1)))
print(out,flush=True)
(F/'verified.json').write_text(json.dumps(out,indent=2))

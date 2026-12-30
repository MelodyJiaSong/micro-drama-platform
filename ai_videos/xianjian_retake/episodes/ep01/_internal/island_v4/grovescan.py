import bpy as b, numpy as np,json
from pathlib import Path
F=Path(__file__).parent/'oval6/flow48';sc=b.context.scene;cam=sc.camera
body=b.data.objects['Chalk • coverall and boots'];blade=b.data.objects['Forged blade']
rig=b.data.objects['Stunt • animation']
boss=b.data.objects['Thorn crown']
obs=[o for o in b.data.objects if o.parent==boss and o.type=='MESH']
frames=json.loads((F/'positions.json').read_text());cuts=json.loads((F/'cuts.json').read_text())
foot={}
for side in 'lr':
 i=body.vertex_groups[side+'5'].index;foot[side]=np.array([v.index for v in body.data.vertices if v.co.z<.084 and any(g.group==i and g.weight>.68 for g in v.groups)])
def get(ob):
 q=ob.evaluated_get(dg);me=q.data;vs=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',vs)
 M=np.array(q.matrix_world);return vs.reshape(-1,3)@M[:3,:3].T+M[:3,3]
def project(a):
 v=a@mat[:3,:3].T+mat[:3,3]
 uv=(v[:,:2]*(-cam.data.lens/v[:,2:3])/cam.data.sensor_width-[0,cam.data.shift_y])*1280
 return np.r_[uv.min(axis=0),uv.max(axis=0)]
sp=[];stats=[];ts=[];bnds=[]
for j,row in enumerate(frames,1):
 sc.frame_set(j);dg=b.context.evaluated_depsgraph_get();mat=np.array(cam.matrix_world.normalized().inverted())
 p=get(body);q=get(blade)
 ts.append(max(abs((bone.tail-bone.head).length-bone.bone.length)for bone in rig.pose.bones))
 stats.append([float(p[foot[s],2].min())for s in 'lr']+[float(q[:,2].min())])
 sp.append(project(np.vstack((p,q))))
 bnds.append(project(np.vstack([get(o)for o in obs]))if 1010<j<1835 else np.zeros(4))
 if j%400==0:print('read',j,flush=True)
def summary(z,a,e):
 v=np.array(z)[a-1:e]
 return list(np.r_[v[:,:2].min(axis=0),v[:,2:].max(axis=0)])
info=[]
for c in cuts:
 k=c['no'];a=c['start'];e=c['end'];act=summary(sp,a,e);d=summary(bnds,a,e);info.append(dict(no=k,hero=act,opponent=d))
 print(k,np.round(act),np.round(d),flush=True)
stats=np.array(stats)
out=dict(frames=len(sp),shots=info,feet=[float(stats[:,:2].min()),float(stats[:,:2].min(axis=1).max())],minBlade=float(stats[:,2].min()),maxLimbError=max(ts),rigDelta=max(max(x['limbDelta'])for x in frames))
print(out['feet'],out['minBlade'],out['maxLimbError'],out['rigDelta'])
(F/'scan.json').write_text(json.dumps(out,indent=1))

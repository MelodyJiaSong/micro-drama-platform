from pathlib import Path
import bpy as b, numpy as np, json, math,sys
F=Path(__file__).parent/'oval6/open42';sc=b.context.scene;cam=sc.camera
b.context.preferences.filepaths.save_version=0
body=b.data.objects['Chalk • coverall and boots'];blade=b.data.objects['Forged blade'];out=[]
def points(ob):
 ob=ob.evaluated_get(dg);mesh=ob.data;vs=np.empty(len(mesh.vertices)*3,np.float32);mesh.vertices.foreach_get('co',vs)
 matr=np.array(cam.matrix_world.normalized().inverted()@ob.matrix_world)
 v=vs.reshape(-1,3)@matr[:3,:3].T+matr[:3,3]
 return v[:,:2]*(-cam.data.lens/v[:,2:3])/cam.data.sensor_width
xy=np.array([1280,720])
for j in range(1,1009):
 sc.frame_set(j);dg=b.context.evaluated_depsgraph_get()
 pts=np.vstack((points(body),points(blade)))
 out.append([*(pts.min(axis=0)*1280),*(pts.max(axis=0)*1280)])
key=[1,78,147,255,330,370,434,517,570,635,764,827,870,949,1009]
out=np.array(out);orig=cam.data.lens;dirty=[];log=[]
for a,e in zip(key,key[1:]):
 y=out[a-1:e-1];v=np.r_[y[:,:2].min(axis=0),y[:,2:].max(axis=0)]
 s=min(1.,594/max(abs(v[0]),abs(v[2])),320/max(abs(v[1]),abs(v[3])))
 if a==764:s=min(s,.855)
 if a==870:s=min(s,.86)
 if a in [255,370]:s=min(s,.89)
 l=math.floor(orig*s*4)/4 if s<1 else orig
 for j in [a,e-1]:
  cam.data.lens=l;cam.data.keyframe_insert('lens',frame=j)
 if l<orig:dirty.append('%d..%d'%(a,e-1))
 margin=(np.r_[xy,xy]/2-abs(v)*l/orig)
 print(a,e-1,orig,l,'before',np.round(v),'after',margin.astype(int),flush=True)
 assert min(margin)>=39
 log.append(dict(a=a,e=e-1,lens=l,margin=margin.tolist()))
sc.frame_set(1)
(F/'lens.json').write_text(json.dumps(dict(ranges=dirty,shots=log),indent=2))
b.ops.wm.save_as_mainfile(filepath=str(F/'Study.blend'),compress=True)

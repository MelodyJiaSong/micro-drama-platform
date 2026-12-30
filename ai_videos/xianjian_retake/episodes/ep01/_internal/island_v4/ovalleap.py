import bpy as b, numpy as np,json
from pathlib import Path
F=Path(__file__).parent/'oval6/open42';sc=b.context.scene;cam=sc.camera
b.context.preferences.filepaths.save_version=0
obs=[o for o in b.data.objects if o.parent and o.parent.name=='Thorn crown'and o.type=='MESH']
assert len(obs)>15
pts=[]
for j in range(764,827):
 sc.frame_set(j);dg=b.context.evaluated_depsgraph_get()
 for ob in obs:
  q=ob.evaluated_get(dg)
  vs=np.array([v.co[:] for v in q.data.vertices])
  matr=np.array(cam.matrix_world.normalized().inverted()@q.matrix_world)
  v=vs@matr[:3,:3].T+matr[:3,3]
  pts.append((v[:,:2]*(-cam.data.lens/v[:,2:3])/cam.data.sensor_width)*1280)
v=np.vstack(pts);print(v.min(axis=0),v.max(axis=0))
pad=max(0,float(v[:,1].max())-310)
assert pad<100
if pad>0:
 for j,x in [(763,0),(764,pad/1280),(826,pad/1280),(827,0)]:
  cam.data.shift_y=x;cam.data.keyframe_insert('shift_y',frame=j)
 sc.frame_set(1);b.ops.wm.save_as_mainfile(filepath=str(F/'Study.blend'),compress=True)
(F/'leap.json').write_text(json.dumps(dict(shift_pixels=pad,top_margin=360+pad-float(v[:,1].max()),bottom_margin=min(187,360+float(v[:,1].min()))-pad)))

from pathlib import Path
import bpy,numpy as np,json
w=Path(__file__).parent
scene=bpy.context.scene
assert scene.render.fps==24 and scene.frame_end==827
names=json.loads((w/'keys.json').read_text('utf8'))
cam=np.load(w/'geometry.npz')['cam'];pose=np.load(w/'mats.npy',mmap_mode='r')
rows=[]
for f in (1,60,229,350,468,469,521,699,704,721,757,826):
 scene.frame_set(f)
 assert abs(scene.camera.data.lens-cam[f-1,6])<1e-4
 assert max(abs(np.array(scene.camera.location)-cam[f-1,:3]))<1e-4
 for name in ['01_Jian/BLADE','02_Xiao/boot1','02_Xiao/boot-1']+(['03_Matron/mantle'] if 105<f<437 else []):
  ob=bpy.data.collections[name.split('/')[0]].objects[name.split('/')[1]]
  err=np.abs(np.array(ob.matrix_world)[:3,:4]-pose[f-1,names.index(name)]).max()
  assert err<1e-3,(f,name,err)
 rows.append(f)
print('OK frames', rows, len(scene.objects))
(w/'blend_audit.json').write_text(json.dumps(dict(fps=24,tested=rows,objects=len(scene.objects),markers=[(x.name,x.frame)for x in scene.timeline_markers])))


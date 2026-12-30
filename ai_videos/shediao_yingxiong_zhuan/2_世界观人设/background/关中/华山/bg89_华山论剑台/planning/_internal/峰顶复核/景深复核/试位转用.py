import bpy,math,json,sys,hashlib,numpy as np,base64
from pathlib import Path
from mathutils import Vector,Matrix
root=Path(__file__).resolve().parent
w=next(a for a in root.parents if (a/'_internal/skills.json').is_file())
clip=next(w.glob('characters/c37_*/skills/k029_*/*.blend'))
scene=root/'新稿/bg89.blend'
a=json.loads((root/'迎掌定位.json').read_text('utf8'))
r=json.loads((w/'_internal/手部核验.json').read_text('utf8'))['k029']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(scene)==a['source'] and sha(clip)==r['hash']==a['action']
bpy.ops.wm.open_mainfile(filepath=str(scene),load_ui=False)
s=bpy.context.scene;bpy.context.preferences.filepaths.save_version=0
c=bpy.data.collections.new('11  静场试位 · 中性人偶');s.collection.children.link(c)
with bpy.data.libraries.load(str(clip),link=False)as (fr,to):to.objects=['动作骨架']+r['visible']
for o in to.objects:c.objects.link(o)
rig=to.objects[0];x,y,z=a['base'];z+=max(a['shift'])
rig.location=(x,y,z);rig.rotation_euler=(0,0,math.pi/2)
s.frame_start=1;s.frame_end=r['frames'];s.render.fps=24
s.camera=next(ob for ob in s.objects if ob.name.startswith('B ·'))
s['用途']='第40回 L13964 · 只验单人入画。中性人偶保留独立动作，非成片。'
s.name='华山 · 中性人偶单人试位'
s.render.filepath='//试位检查/迎掌_'
for name,at in r['markers']:s.timeline_markers.new(name,frame=at)
for sc in list(bpy.data.scenes):
 if sc!=s:bpy.data.scenes.remove(sc)
s.frame_set(25)
for screen in bpy.data.screens:
 for ar in screen.areas:
  if ar.type=='VIEW_3D':
   ar.spaces.active.region_3d.view_perspective='CAMERA'
   ar.spaces.active.overlay.show_overlays=False
out=root/'华山迎掌试位.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(out),load_ui=False)
s=bpy.context.scene
assert len(bpy.data.libraries)==0 and s.camera.name.startswith('B ')and s.frame_end==59
data=json.loads((w/'_internal/接触复排/读回/k029.js').read_text('utf8')[9:-1])
mats=np.frombuffer(base64.b64decode(data['poses']),dtype='<f4').reshape(s.frame_end,-1,3,4)
R=np.array([[0,-1,0],[1,0,0],[0,0,1]])
targets=R@mats;targets[:,:,:,3]+=np.array([x,y,z])
objs=[s.objects[n]for n,_,_ in data['parts']]
errors=[]
for i in range(s.frame_end):
 s.frame_set(i+1)
 p=np.array([ob.matrix_world for ob in objs])[:,:3,:]
 errors.append(float(np.abs(p-targets[i]).max()))
print(max(errors),len(errors))
assert max(errors)<.00001
(root/'试位转用.json').write_text(json.dumps(dict(action=sha(clip),scene=sha(scene),test=sha(out),frames=len(errors),peak=max(errors),xyz=[x,y,z],rotation_z=90),indent=2),encoding='utf8')

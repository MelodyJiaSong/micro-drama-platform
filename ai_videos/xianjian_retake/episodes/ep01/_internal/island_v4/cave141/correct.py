import bpy,math
from mathutils import Vector as V
from pathlib import Path
w=Path(__file__).resolve().parent
s=bpy.context.scene;cam=s.camera;D=V((1,1,0)).normalized();N=V((1,-1,0)).normalized();Z=V((0,0,1))
stone=V(((304-1056)*.018,(760-824)*.036,0))+D*1.35+N*.12
for f in range(62,110):
 s.frame_set(f)
 cam.location=stone-D*(2.6-.13*(f-62)/48)+N*2.46+Z*1.58
 aim=stone-D*.285+Z*.831
 cam.rotation_quaternion=(aim-cam.location).to_track_quat('-Z','Y')
 cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f)
for f,c in [(1,.15),(61,.15),(62,.15),(109,.15),(110,.15)]:
 cam.data.clip_start=c;cam.data.keyframe_insert('clip_start',frame=f)
actors=[o for o in s.objects if not o.parent and (o.name in ['重心','胸廓','眼神','发束'] or o.name.startswith(('1大腿','-1大腿','1靴筒','-1靴筒','1鞋','-1鞋','1袖','-1袖','1护腕','-1护腕','1掌','-1掌')))]
assert len(actors)==16
for f in range(169,209):
 s.frame_set(f)
 e=(f-169)/39
 move=N*(-1.1*math.sin(math.pi*e)**2)
 for o in actors:
  o.location+=move;o.keyframe_insert('location',frame=f)
 pos=s.objects['重心'].location
 cam.location=pos+-N*4.71+D*.90+Z*.37
 cam.rotation_quaternion=(pos+Z*.25+D*.17-cam.location).to_track_quat('-Z','Y')
 cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f)
for f in [85,201,208]:
 s.frame_set(f);s.render.filepath=str(w/f'fix{f}.jpg');bpy.ops.render.render(write_still=True)
s.frame_set(1);s.render.filepath='//frames/f'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(w/'Peach141.blend'),compress=True)


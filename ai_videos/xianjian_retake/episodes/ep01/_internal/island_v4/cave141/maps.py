import bpy
from mathutils import Vector as V
from pathlib import Path
w=Path(__file__).resolve().parent
s=bpy.context.scene;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='BW';s.render.resolution_x=960;s.render.resolution_y=540
s.display.shading.color_type='SINGLE';s.display.shading.single_color=(.62,.62,.62);s.display.shading.show_shadows=True
cam=s.camera
for key,frame in [(2,20),(4,85),(5,145)]:
 s.frame_set(frame)
 a=cam.location.copy()
 goal=V((-12.62,-1.45,1.04))
 shift=V((0,0,.51 if key!=4 else .24))
 cam.location=a+shift
 cam.rotation_quaternion=(goal-cam.location).to_track_quat('-Z','Y')
 cam.data.lens=35 if key!=4 else 38
 # Retain spatial relationships, omit lettering and colour.
 for o in list(s.objects):
  if o.type=='FONT' or o.name.startswith('风中花瓣'):o.hide_render=True
 s.render.filepath=str(w/f'layout{key}.png');bpy.ops.render.render(write_still=True)


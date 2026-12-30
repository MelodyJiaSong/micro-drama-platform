import bpy
from pathlib import Path
from mathutils import Vector as V
w=Path(__file__).resolve().parent;s=bpy.context.scene
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='BW';s.render.resolution_x=1152;s.render.resolution_y=648
s.display.shading.color_type='MATERIAL'
for m in bpy.data.materials:
 if m.name=='922c22':m.diffuse_color=(.015,.015,.015,1)
 elif m.name=='a8ab9d':m.diffuse_color=(.8,.8,.8,1)
 else:m.diffuse_color=(.45,.45,.45,1)
for o in list(s.objects):
 if o.name.startswith('风中花瓣'):o.hide_render=True
for key,frame in [(2,13),(4,86)]:
 s.frame_set(frame)
 if key==2:
  s.camera.location+=V((.65,.65,.52))
  s.camera.rotation_quaternion=(V((-12.68,-1.82,1.0))-s.camera.location).to_track_quat('-Z','Y')
  s.camera.data.lens=40
 else:
  s.camera.data.lens=43
 s.render.filepath=str(w/f'letter{key}.png');bpy.ops.render.render(write_still=True)


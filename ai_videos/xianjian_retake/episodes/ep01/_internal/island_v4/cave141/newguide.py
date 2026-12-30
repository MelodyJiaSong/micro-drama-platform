import bpy
from pathlib import Path
from mathutils import Vector as V
w=Path(__file__).resolve().parent;s=bpy.context.scene
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='BW';s.render.resolution_x=1152;s.render.resolution_y=648
s.display.shading.color_type='MATERIAL'
for m in bpy.data.materials:m.diffuse_color=(.016,.016,.016,1) if m.name=='922c22' else (.48,.48,.48,1)
s.frame_set(13);cam=s.camera;cam.animation_data_clear()
cam.location+=V((.45,.45,1.42));cam.rotation_quaternion=(V((-12.69,-1.91,.94))-cam.location).to_track_quat('-Z','Y')
cam.data.lens=40
s.render.filepath=str(w/'bridge.png');bpy.ops.render.render(write_still=True)

import bpy,math
from mathutils import Vector as V
from pathlib import Path
w=Path(__file__).resolve().parent;s=bpy.context.scene
s.frame_set(931)
for o in s.objects:
 root=o
 while root.parent:root=root.parent
 if root.name.startswith(('重心','胸廓','眼神','发束','1大腿','-1大腿','1靴筒','-1靴筒','1鞋','-1鞋','1袖','-1袖','1护腕','-1护腕','1掌','-1掌','风中花瓣','采集','屏障')):o.hide_render=True
s.render.engine='BLENDER_WORKBENCH';s.display.shading.light='STUDIO';s.display.shading.color_type='MATERIAL'
s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
cam=s.camera;cam.animation_data_clear();cam.data.animation_data_clear();cam.data.clip_start=.05
for label,eye,aim in [('top',(0,-23,42),(0,-23,0)),('reverse',(2.8,-26.8,1.65),(1.1,-24.45,.86)),('side',(4.5,-23.2,1.45),(0,-24,.85)),('wide',(-8,-29,9),(-2,-18,0))]:
 cam.location=eye;cam.rotation_quaternion=(V(aim)-V(eye)).to_track_quat('-Z','Y');cam.data.lens=30
 cam.data.type='ORTHO' if label=='top' else 'PERSP';cam.data.ortho_scale=37
 s.render.filepath=str(w/(label+'.png'));bpy.ops.render.render(write_still=True)



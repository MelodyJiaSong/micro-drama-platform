import bpy,json
from pathlib import Path
w=Path(__file__).resolve().parent
s=bpy.context.scene
s.render.engine='BLENDER_WORKBENCH'
sh=s.display.shading
sh.light='FLAT';sh.color_type='MATERIAL';sh.show_shadows=False;sh.show_cavity=False
s.render.resolution_x=960;s.render.resolution_y=540;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='BW'
s.view_settings.view_transform='Standard'
for o in s.objects:
 r=o
 while r.parent:r=r.parent
 if r.name.startswith(('重心','胸廓','眼神','发束','1大腿','-1大腿','1靴筒','-1靴筒','1鞋','-1鞋','1袖','-1袖','1护腕','-1护腕','1掌','-1掌','风中花瓣','石刻')) or o.type=='FONT':o.hide_render=True
for m in bpy.data.materials:
 v=min(.89,.135+sum(m.diffuse_color[:3])*.27);m.diffuse_color=(v,v,v,1)
def marker(r,v):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=14)
 a=bpy.context.object;a.scale=r
 m=bpy.data.materials.new('marker');m.diffuse_color=(v,v,v,1);a.data.materials.append(m);return a
head=marker((.16,.16,.18),.022);body=marker((.26,.26,.7),.045)
for k,f in enumerate([187,218,343,385,483,517,930,993,1056,1100,1143,1499,1551],4):
 s.frame_set(f)
 head.location=s.objects['眼神'].matrix_world.translation
 body.location=s.objects['重心'].matrix_world.translation
 body.location.z=head.location.z-.82
 if k in (9,12,15):
  anchor=body.location.copy();anchor.z=.12
  body.location=(head.location+anchor)/2;body.scale.z=(head.location-anchor).length*.49;body.rotation_euler=(head.location-anchor).to_track_quat('Z','Y').to_euler()
 else:body.scale.z=.7;body.rotation_euler=(0,0,0)
 if k==16:head.hide_render=True
 s.render.filepath=str(w/f'{k:02}.png');bpy.ops.render.render(write_still=True)


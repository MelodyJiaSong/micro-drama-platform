import bpy,time
from pathlib import Path
a=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(a.parents[2]/'_internal/preview/bg2/机位联动.blend'))
s=bpy.context.scene
s.render.engine="BLENDER_WORKBENCH"
s.render.resolution_percentage=100
s.display.shading.color_type='MATERIAL'
s.display.shading.light='STUDIO'
s.display.render_aa='FXAA'
s.render.image_settings.file_format='JPEG'
s.render.filepath=str(a/'test')+'/';s.frame_start=12;s.frame_end=40
t=time.time();bpy.ops.render.render(animation=True);print(time.time()-t)
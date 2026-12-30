"""不保存工程的镜头试位。"""
from pathlib import Path
import sys,bpy,json
from mathutils import Vector as V
v,kind,which=sys.argv[sys.argv.index('--')+1:]
d=Path(__file__).parent/v
items=json.loads((d/(which+'.json')).read_bytes());w=d/'inspection'/which;w.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(d/(kind+'.blend')))
scene=bpy.context.scene;scene.cycles.device='CPU';scene.render.threads_mode='FIXED';scene.render.threads=11;scene.cycles.samples=5;scene.cycles.max_bounces=3
scene.render.resolution_x=716;scene.render.resolution_y=403;scene.render.resolution_percentage=100;scene.render.use_persistent_data=True
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=93
for n,(eye,target,lens,clip)in items.items():
 cam=scene.camera;cam.location=eye;cam.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.clip_start=clip
 scene.render.filepath=str(w/(n+'.jpg'));bpy.context.view_layer.update()
 bpy.ops.render.render(write_still=True)
 print(n,flush=True)


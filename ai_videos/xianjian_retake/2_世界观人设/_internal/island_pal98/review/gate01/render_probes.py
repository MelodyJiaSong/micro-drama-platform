import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
d=Path(__file__).resolve().parent
s=bpy.context.scene
s.render.resolution_x=880
s.render.resolution_y=495
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.use_persistent_data=True
s.cycles.samples=10
s.cycles.use_denoising=True
s.cycles.max_bounces=4
s.cycles.device='CPU'
try:
    pref=bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type='OPTIX'
    pref.refresh_devices()
    for dev in pref.devices:dev.use=dev.type=='OPTIX'
    if any(dev.use for dev in pref.devices):s.cycles.device='GPU'
except Exception as e:print(e)
print('DEVICE',s.cycles.device,flush=True)
def shoot(name):
    out=d/f'{name}.png'
    if out.is_file():return
    print('start',name,flush=True)
    s.render.filepath=str(out)
    bpy.ops.render.render(write_still=True)
    print('saved',out.name,flush=True)
for eye,target,lens,name in [
    ((-3.66,-5.03,1.59),(.2,.03,1.77),26,'diag'),
    ((.11,2.69,1.54),(.7,-8.6,1.21),31,'back'),
    ((-.25,-2.45,1.57),(.06,5.83,1.37),32,'entry'),
    ((2.85,-12.73,1.66),(.17,-1.25,1.6),29,'path')]:
    camera=s.objects['stonegate_front'].copy()
    camera.data=camera.data.copy()
    s.collection.objects.link(camera)
    camera.location=eye
    camera.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    camera.data.lens=lens
    camera.data.sensor_width=36
    camera.data.sensor_fit='HORIZONTAL'
    s.camera=camera
    shoot('probe_'+name)
for k in ['front','reverse','side','wide','plan']:
    s.camera=s.objects['stonegate_'+k]
    shoot('camera_'+k)

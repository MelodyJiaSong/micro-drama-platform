import bpy
p=bpy.context.preferences.addons['cycles'].preferences
for mode in ['OPTIX','CUDA']:
 try:
  p.compute_device_type=mode;p.get_devices();print(mode,[(x.name,x.type,x.use)for x in p.devices])
 except Exception as e:print(e)
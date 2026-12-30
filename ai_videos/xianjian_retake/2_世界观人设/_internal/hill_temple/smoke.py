import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from finish import *
bpy.ops.wm.read_factory_settings(use_empty=True)
palette('temple')
print(len(MAT))
Geo().box((0,0,1),(.1,1,2)).item('测试','原木','A',bevel=.01)
prep()
print('UV',len(bpy.data.meshes[0].uv_layers))
print('View',bpy.context.scene.view_settings.view_transform)
p=bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type='OPTIX';p.refresh_devices()
print('DEVICES',[(q.name,q.type)for q in p.devices])

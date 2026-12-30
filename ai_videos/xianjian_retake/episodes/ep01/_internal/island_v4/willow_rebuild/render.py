import bpy as b,sys
from pathlib import Path
D=Path(b.data.filepath).parent
S=b.context.scene
S.timeline_markers.clear()
p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
opts=sys.argv[sys.argv.index('--')+1:]
S.render.resolution_percentage=int(opts[0]);S.cycles.samples=int(opts[1]);S.cycles.device='GPU'
for name in opts[2:]:
 S.camera=S.objects['willow_'+name];S.render.filepath=str(D/('willow_'+name+'.png'))
 b.ops.render.render(write_still=True)
 print('DONE',name,flush=True)


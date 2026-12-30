from pathlib import Path
p=Path(__file__).parent
s=(p/'surfaces2.py').read_text('utf8')
s=s.replace('surface.blend','studio.blend').replace('blender.png','cycles.png').replace('inspection.png','oblique.png')
s=s.replace("sc.cycles.samples=1;sc.cycles.max_bounces=1;sc.cycles.use_denoising=False","""sc.cycles.samples=12;sc.cycles.max_bounces=1;sc.cycles.use_denoising=True
 prefs=bpy.context.preferences.addons['cycles'].preferences
 prefs.compute_device_type='OPTIX';prefs.refresh_devices()
 assert any(d.type=='OPTIX' for d in prefs.devices)
 for dev in prefs.devices:dev.use=dev.type=='OPTIX'
 sc.cycles.device='GPU'""")
s=s.replace("sc.cycles.samples=1;sc.render","sc.cycles.samples=3;sc.render")
s=s.replace("for row in rows:build(row)","for row in rows:build(row)")
(p/'studio.py').write_text(s,'utf8')


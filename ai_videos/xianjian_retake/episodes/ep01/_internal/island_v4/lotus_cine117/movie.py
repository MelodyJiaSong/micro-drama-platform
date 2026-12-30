from pathlib import Path
import bpy,sys,time
H=Path(__file__).resolve().parent
s=bpy.context.scene
a=sys.argv[sys.argv.index('--')+1:];t=a[0]
cine=next(g for g in s.collection.children if '电影预演' in g.name)
ref=next(g for g in s.collection.children if '位置参考' in g.name)
if 'geo' in t:
 s.render.engine='BLENDER_WORKBENCH'
 sh=s.display.shading;sh.light='FLAT';sh.color_type='OBJECT';sh.show_cavity=False;sh.show_shadows=False;sh.show_specular_highlight=False
 s.display.render_aa='FXAA'
 s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0;s.world.color=(.66,.758,.81)
 ref.hide_render=False;ref.hide_viewport=False;cine.hide_render=True;cine.hide_viewport=True
else:
 pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX';pref.refresh_devices()
 for dev in pref.devices:dev.use=dev.type=='OPTIX'
 s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
 exec((H/'opt.py').read_text('utf8'))
s.render.use_persistent_data=True
s.render.filepath=str(H/t/'f####');s.render.use_overwrite=False
s.render.image_settings.compression=8
if len(a)>1:s.frame_start=int(a[1]);s.frame_end=int(a[2])
# Remove the off-camera particles outside this range only from this render process.
inactive=[]
for o in list(cine.objects):
 if o.animation_data and o.name.startswith(('飞沫','回波','落英')):
  a1,a2=o.animation_data.action.frame_range
  if a1>s.frame_end or a2<s.frame_start:inactive.append(o)
bpy.data.batch_remove(ids=inactive)
print('STARTED',time.time(),s.frame_end,len(bpy.data.objects),flush=True)
bpy.ops.render.render(animation=True)
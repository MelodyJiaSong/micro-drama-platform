from pathlib import Path
import sys,json,hashlib,bpy,time
from mathutils import Vector as V
D=Path(__file__).resolve().parent
folder,key,width,spp,*names=sys.argv[sys.argv.index('--')+1:]
w=int(width);p=D/folder
def folder_for(test):
 d=p/(test+'_'+key+'_'+width)
 d.mkdir(exist_ok=True)
 return d
out=folder_for('renders')
file=p/(key+'.blend')
sig=hashlib.sha256(file.read_bytes()).hexdigest()
assert sig==json.loads((p/(key+'_scout.json')).read_bytes())['project']
bpy.ops.wm.open_mainfile(filepath=str(file))
s=bpy.context.scene
cp=bpy.context.preferences.addons['cycles'].preferences
cp.compute_device_type='OPTIX';cp.refresh_devices()
for dev in cp.devices:dev.use=dev.type=='OPTIX'
s.render.engine='CYCLES';s.cycles.device='GPU' if any(i.use for i in cp.devices) else 'CPU'
s.render.resolution_percentage=100;s.cycles.samples=int(spp);s.cycles.use_denoising=True
if s.cycles.device=='GPU':
 s.cycles.denoiser='OPTIX';s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
s.render.use_persistent_data=True;s.cycles.max_bounces=4;s.cycles.diffuse_bounces=3
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
print('开始',key,w,s.cycles.device,flush=True)
current='clean'
def actors(mode):
 global out,current
 if current==mode:return
 holder=next(c for c in bpy.data.collections if c.name.startswith('18 · 人体'))
 holder.hide_render=holder.hide_viewport=mode in ('clean','fallen')
 down=next((c for c in bpy.data.collections if c.name.startswith('28 · 遇袭')),None)
 if mode=='fallen':assert down
 if down:down.hide_render=down.hide_viewport=mode!='fallen'
 for c in holder.children:
  if c.name.startswith('recline'):c.hide_render=c.hide_viewport=mode!='bed'
  elif c.name.startswith('vow'):c.hide_render=c.hide_viewport=mode=='bed'
 out=folder_for('renders'if mode=='clean'else 'recline' if mode=='bed'else 'restage'if mode=='fallen'else 'practice')
 current=mode
 bpy.context.view_layer.update()
for token in names:
 if token in ('cast','clean','bed','fallen'):
  actors(token)
  continue
 for name in ([token[:-1]+side for side in ('front','reverse','side','wide','plan')] if token.endswith('*') else [token]):
  if (p/('pause_'+key+'_'+width)).exists():print('用户级暂停',flush=True);sys.exit(0)
  f=out/(name+'.jpg')
  if f.exists() and f.with_suffix('.json').exists():
   prev=json.loads(f.with_suffix('.json').read_bytes())
   assert prev['project']==sig and hashlib.sha256(f.read_bytes()).hexdigest()==prev['image']
   continue
  if name not in s.objects:print('缺机位',name,flush=True);continue
  c=s.camera=s.objects[name]
  s.render.resolution_x=w;s.render.resolution_y=round(w*.5625);s.render.filepath=str(f)
  bpy.context.view_layer.update()
  bpy.ops.render.render(write_still=True)
  f.with_suffix('.json').write_text(json.dumps(dict(project=sig,mode=current,camera=name,lens=c.data.lens,eye=list(c.location),direction=list(c.rotation_euler.to_quaternion()@V((0,0,-1))),image=hashlib.sha256(f.read_bytes()).hexdigest(),samples=int(spp)),indent=1))
  print('完成',name,flush=True)
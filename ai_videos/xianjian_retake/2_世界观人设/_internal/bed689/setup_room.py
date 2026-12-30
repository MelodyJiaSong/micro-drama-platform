from roomlib import *
from shell_room import architecture,hatch
from courtyard import exterior
from furniture import bedroom,west,scrolls
from study import reading
MODULE='卧房 · 逍遥 / G001'
def construct():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene;s.name="逍遥卧房 · 局部构件"
 R=Room(s,MODULE);C=color_set()
 for work in [architecture,bedroom,west,scrolls,reading,exterior]:
  work(R,C);print(work.__name__,len(bpy.data.objects),flush=True)
 bpy.context.view_layer.update()
 return R
def hatch_in(s):
 # local articulated component. Pivot along back edge of the top surface, not centre of mass
 R=Room(s,'卧房 · 可动暗板')
 R.group('hatch','17 暗板 · 绕 X 开合')
 def woodbank(m):return bpy.data.materials.get(m.name) or m
 x1,y1,x2,y2=hatch
 O=coords((2.75,y2-.005,0))
 parts=[]
 for i in range(5):
  parts.append(R.box('暗板带纹',2.75,5.30+.2*i,-.024,.891,.199 if 0<i<4 else .192,.048,'地'+'BCABD'[i],.0015))
 for j in [-1,1]:
  parts.append(R.box('暗板短枋',2.75+.293*j,5.702,-.071,.066,.845,.046,'旧',.003))
  parts.append(R.box('暗轴铜页',2.75+.298*j,6.133,-.049,.067,.12,.008,mat('铜页','71492C',.43,.57),.0005))
 # join components into one local mesh without boolean interiors at opening
 for o in list(bpy.context.selected_objects):o.select_set(False)
 bpy.context.view_layer.update()
 for o in parts:o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0]
 bpy.ops.object.join()
 o=parts[0];o.data.transform(Matrix.Translation(o.location-O));o.location=O
 o.name='暗板 · 提起（X 轴 −88°）';o.lock_location=(True,True,True);o.lock_scale=(True,True,True);o.lock_rotation=(False,True,True)
 o['用途']='沿 X 轴转 -88° 打开，回到 0° 合平。拍摄时先核验下层。'
 mod=o.constraints.new('LIMIT_ROTATION');mod.owner_space='LOCAL';mod.use_limit_x=True;mod.min_x=radians(-89);mod.max_x=0;mod.use_transform_limit=True
 # Built-in constraints move the concealed wooden tab inward as the plate is lifted.
 # No scripted drivers or external dependencies. The crossbar below retreats into the joist.
 def follower(tag,x,z,size,woodtone,move):
  m=R.box(tag,x,5.524,z,*size,woodtone,.002)
  t=m.constraints.new('TRANSFORM');t.target=o;t.target_space='WORLD';t.owner_space='WORLD'
  t.map_from='ROTATION';t.map_to='LOCATION';t.map_to_x_from='X'
  t.from_min_x_rot=radians(-3.0);t.from_max_x_rot=0
  t.to_min_x=move;t.to_max_x=0;t.mix_mode='ADD';t.use_motion_extrapolate=False
  t.name='暗板联动 · 木舌复位'
  return R.pin(tag,m)
 follower('床脚内藏木舌',2.077,.235,(.127,.083,.035),'暖',.022)
 follower('暗口内销',2.264,-.090,(.202,.039,.026),'柜',-.078)
 R.box('机关回榫',2.157,5.524,.239,.035,.042,.046,'旧',.002)
 R.box('回榫压簧',2.153,5.524,.269,.013,.066,.023,'暖',.001)
 R.pin('暗板',o)
 return R,o
cameras={
'front':((2.527,1.333,1.319),(2.892,6.07,1.048),17.83),
'reverse':((3.601,6.215,1.333),(3.564,.16,1.099),14.62),
'side':((5.027,3.93,1.312),(.128,3.091,1.080),19.56),
'wide':((1.58,2.398,1.787),(4.12,5.495,1.226),13.45),
'plan':((3.75,3.25,2.715),(3.75,3.25,0),26,12.484),
'film':((2.338,2.91,1.259),(1.953,5.553,1.019),25.91),
'desk':((3.105,3.684,1.47),(5.91,5.631,1.106),28.7),
'route':((6.816,3.831,1.727),(4.986,1.50,.98),19.7),
'aisle':((5.25,4.096,2.368),(5.25,.716,.914),19.88),
'window':((3.052,3.316,1.354),(BEDROOM_WINDOWS[0]+.819,6.471,1.532),36.84),
'hinge':((3.998,4.301,1.346),(2.63,5.563,.304),27.7),
'door':((2.756,-1.115,1.48),(2.58,4.21,1.157),18.7),
'west':((2.869,1.57,1.347),(.427,3.4,1.1),27.3),
'threshold':((.237,-.853,1.509),(2.893,.021,1.163),16.2),
'latch':((1.622,5.72,.101),(2.091,5.526,.216),39.8),
'under':((2.686,5.101,-1.318),(2.747,5.676,.123),25)
}
def view(s,key,name,folder):
 a,b,l,*span=cameras[key]
 obj=s.objects.get(name)
 if not obj:
  obj=bpy.data.objects.new(name,bpy.data.cameras.new(name));folder.objects.link(obj)
 else:obj.data=obj.data.copy()
 obj.location=coords(a);obj.rotation_euler=(V(b)-V(a)).to_track_quat('-Z','Y').to_euler()
 obj.data.lens=l;obj.data.shift_x=obj.data.shift_y=0
 obj.data.sensor_width=36;obj.data.sensor_fit='HORIZONTAL';obj.data.clip_start=.026;obj.data.clip_end=500
 obj.data.show_passepartout=True;obj.data.passepartout_alpha=1
 obj.data.type='ORTHO' if span else 'PERSP'
 if span:
  obj.data.ortho_scale=span[0]
  if name.endswith('_plan'):
   if str(Path.cwd()) not in sys.path:sys.path.insert(0,str(Path.cwd()))
   from tools.open_environment import set_inn_plan
   set_inn_plan(obj,name.removeprefix('after_')[:-5])
   span=[round(obj.data.ortho_scale,5)]
 obj.data.dof.use_dof=False
 obj.hide_render=False;obj.hide_viewport=False
 return dict(camera=name,eye=list(coords(a)),target=list(coords(b)),lens=l,span=span[0] if span else None)
def setup_views(s,after=False):
 c=bpy.data.collections.new('卧房 · 巡看机位');s.collection.children.link(c)
 prefix='after_bed' if after else 'bed'
 out={n:view(s,n,prefix+'_'+n,c)for n in cameras if not n.startswith('warehouse_')}
 view(s,'front',prefix,c)
 return out
def config(s):
 s.render.engine='CYCLES';s.render.resolution_x=1672;s.render.resolution_y=940;s.render.resolution_percentage=100;s.render.film_transparent=False
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
 s.cycles.max_bounces=7;s.cycles.diffuse_bounces=4;s.cycles.glossy_bounces=3;s.cycles.samples=48;s.cycles.use_denoising=True;s.cycles.preview_samples=32;s.cycles.use_preview_denoising=True
 s.cycles.sample_clamp_indirect=9
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
def gpu(s):
 cp=bpy.context.preferences.addons['cycles'].preferences
 try:
  cp.compute_device_type='OPTIX';cp.refresh_devices()
  for dev in cp.devices:dev.use=dev.type=='OPTIX'
  s.cycles.device='GPU' if any(d.use for d in cp.devices)else 'CPU'
 except Exception as e:print(e,flush=True);s.cycles.device='CPU'
 print('device',s.cycles.device,flush=True)
def render(s,cam,folder,views,scale,spp,*,hatch_degrees=None):
 # Preserve the existing cameras and bodies. Inspect narrow contacts at native resolution.
 if scale<1216 and Path(folder).resolve().parent.name=='inspection' and Path(folder).resolve().parent.parent.name in ('m36','m37','m38','m39','m40','m41','m42') and folder.name=='house_yuhang':
  scale,spp=1440,max(24,spp)
 folder.mkdir(exist_ok=True,parents=True)
 if '--scout-cpu' in sys.argv:
  s.cycles.device='CPU';s.render.threads_mode='FIXED';s.render.threads=10
 else:gpu(s)
 s.render.resolution_percentage=100;s.cycles.samples=spp;s.cycles.use_denoising=True;s.render.use_persistent_data=True
 for k in views:
  # A proof may be rendered out of queue order for an independent session.
  # A complete receipt is required to avoid replacing a frame in that session.
  precalc=folder/(k+'.precheck.json')
  def signature():
   import hashlib
   def sha(f):
    with Path(f).open('rb')as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
   return dict(project=sha(bpy.data.filepath),frame=sha(folder/(k+'.jpg')),camera=cam[k]['camera'],scale=scale,samples=spp)
  if precalc.exists():
   assert json.loads(precalc.read_bytes())==signature()
   print('RENDERED',k,'verified earlier inspection',flush=True);continue
  s.camera=s.objects[cam[k.replace('_open','').replace('_ajar','')]['camera']]
  s.render.resolution_x=scale;s.render.resolution_y=round(scale*(.866666667 if k=='plan' else .5625))
  if k=='plan':
   if str(Path.cwd()) not in sys.path:sys.path.insert(0,str(Path.cwd()))
   from tools.open_environment import set_inn_plan
   set_inn_plan(s.camera,s.camera.name.removeprefix('after_')[:-5],s)
  if s.objects.get("卧 · 开窗 · 床尾 · 西扇"):
   from sash import pose
   pose(s,"床尾 · 东扇" if k.endswith("_ajar") else None)
  o=s.objects.get('暗板 · 提起（X 轴 −88°）')
  if o:
   degrees=hatch_degrees if hatch_degrees is not None else (88 if k.endswith('_open') else 0)
   assert 0<=degrees<=88
   o.rotation_euler.x=radians(-degrees)
  s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95;s.render.image_settings.color_mode='RGB';s.render.filepath=str(folder/(k+'.jpg'))
  bpy.context.view_layer.update()
  bpy.ops.render.render(write_still=True)
  if '--scout-cpu' in sys.argv:precalc.write_text(json.dumps(signature(),ensure_ascii=False),'utf8')
  print('RENDERED',k,flush=True)


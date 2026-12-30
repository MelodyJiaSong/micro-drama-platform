"""第一集三剪 · 后续帧从已保存的彩色动画工程继续。检查版本和覆盖范围，仅允许写入缺失的帧。"""
import os,json,hashlib,sys,time,re
from pathlib import Path
import bpy
base=Path(__file__).resolve().parent
exec(compile((base/'mergeH.py').read_text('utf8'),'mergeH.py','exec'))
def sha(f):
 with f.open('rb')as h:
  m=hashlib.sha256()
  for b in iter(lambda:h.read(1048576),b''):m.update(b)
  return m.hexdigest()
def load(p):return json.loads(p.read_text('utf8'))
def save(p,d):
 tmp=p.with_name(p.name+'.writing')
 tmp.write_text(json.dumps(d,ensure_ascii=False,indent=1),'utf8');tmp.replace(p)
def add(n,obj=None,P=None,xyz=(0,0,0)):
 o=bpy.data.objects.new(n,obj);s.collection.objects.link(o);o.parent=P;o.location=xyz
 return o
def use_render_device():
 prefs=bpy.context.preferences.addons['cycles'].preferences
 prefs.compute_device_type='OPTIX';prefs.get_devices()
 assert any(x.type=='OPTIX'for x in prefs.devices)
 for d in prefs.devices:d.use=d.type=='OPTIX'
def play(pl,kind):
 global s
 d=base/'sets'/pl/'cinema';b=load(d/'scene_binding.json');sig=load(d/'batch.json');doc=load(d.parent/'scene.json')
 assert b['binding']['model']==sig['model']==doc['model']and b['binding']['sequence']==sig['sequence']==doc['sequence']
 assert b['binding']['source_script']in sig['hashes'].values()and all(sha(base/name)==h for name,h in sig['hashes'].items())
 assert sig['mode']=='film'and sig['batch']=='1' and not sig['blur']and sig['resolution']==[1920,1080]
 assert sig['spp']==b['binding']['spp']and b['binding']['fps']==24
 scene=d/b['file'];assert b['digest']==sha(scene)
 assert sig['frames']==doc['cuts'][-1]['end']
 bpy.ops.wm.open_mainfile(filepath=str(scene),load_ui=False)
 s=bpy.context.scene
 assert s.get('source_model')==sig['model']and s.get('cuts')==sig['sequence']
 use_render_device()
 r=s.render
 assert s.cycles.samples==sig['spp'] and r.fps==24 and r.fps_base==1
 assert s.frame_start==1 and s.frame_end==sig['frames']
 assert r.engine=='CYCLES' and s.cycles.device=='GPU' and s.cycles.use_denoising and s.cycles.denoiser=='OPTIX'
 assert not s.cycles.use_animated_seed and not r.use_motion_blur and r.resolution_percentage==100
 assert r.image_settings.file_format=='JPEG'and r.image_settings.quality==96 and [r.resolution_x,r.resolution_y]==sig['resolution']
 assert not any(image.source=='FILE' and image.users>0 and not image.packed_file and image.filepath and not Path(bpy.path.abspath(image.filepath)).is_file()for image in bpy.data.images)
 s.frame_set(1);batch_mesh(s)
 r.use_persistent_data=True
 print('开拍',pl,kind,b['digest'],sig['spp'],s.frame_end,flush=True)
 if kind=='test':
  dr=d/'recheck';dr.mkdir(exist_ok=True)
  r.use_overwrite=True
  for i in [1,2]:
   s.frame_set(i);r.filepath=str(dr/('%04d.jpg'%i))
   bpy.ops.render.render(write_still=True)
   print('样帧',i,sha(Path(r.filepath)),flush=True)
  return
 assert kind=='resume'
 done=[]
 for p in sorted(d.glob('*.jpg')):
  assert re.match(r'^\d{4}\.jpg$',p.name)and p.stat().st_size>18000,p
  with p.open('rb')as source:
   assert source.read(2)==b'\xff\xd8'
   source.seek(-2,2);assert source.read(2)==b'\xff\xd9'
  done.append(int(p.stem))
 assert done==list(range(1,len(done)+1))
 if len(done)==s.frame_end:print('已渲染完毕',pl,len(done));return
 a=s.frame_start=len(done)+1
 record=dict(source=b['digest'],batch=sha(d/'batch.json'),spp=sig['spp'],opening=a,last=s.frame_end,driver=sha(Path(__file__)),blender=bpy.app.version_string,merge=sha(base/'mergeH.py'),started=time.time())
 receipt=d/('resume_%04d.json'%a);save(receipt,record)
 r.use_overwrite=False;r.filepath=str(d)+'/'
 t=time.time();bpy.ops.render.render(animation=True)
 duration=time.time()-t
 assert len(list(d.glob('*.jpg')))==s.frame_end
 save(receipt,record|dict(seconds=duration,completed=time.time()))
 print('TIME',pl,'film',duration,flush=True)
mode,*places=sys.argv[sys.argv.index('--')+1:]
for p0 in places:play(p0,mode)

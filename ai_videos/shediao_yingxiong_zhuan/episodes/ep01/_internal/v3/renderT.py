import bpy,sys,math,json,time,hashlib,os
from pathlib import Path
from mathutils import Vector
base=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
mode=args[0];places=args[1:]or list(json.loads((base/'places.json').read_text(encoding='utf8')))
tl=json.loads((base/'timeline.json').read_text(encoding='utf8'))
exec(compile((base/'stage_toolkit.py').read_text('utf8'),'stage_toolkit.py','exec'))
def add(n,obj=None,P=None,xyz=(0,0,0)):
 o=bpy.data.objects.new(n,obj);s.collection.objects.link(o);o.parent=P;o.location=xyz
 return o
def gpu():
 dev=bpy.context.preferences.addons['cycles'].preferences
 dev.compute_device_type='OPTIX';dev.get_devices()
 assert any(x.type=='OPTIX'for x in dev.devices)
 for d in dev.devices:d.use=d.type=='OPTIX'
 s.render.engine='CYCLES';s.cycles.device='GPU';s.cycles.use_denoising=True;s.cycles.denoiser='OPTIX';s.cycles.samples=int(os.environ.get('SPP','8'));s.cycles.max_bounces=3;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=1;s.cycles.transmission_bounces=1;s.cycles.sample_clamp_indirect=3
 s.cycles.use_adaptive_sampling=False;s.cycles.use_animated_seed=False
 s.render.use_persistent_data=True
 s.render.resolution_x=int(os.environ.get('PX','1280'));s.render.resolution_y=s.render.resolution_x*9//16;s.render.resolution_percentage=100
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.43
 s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96;s.render.fps=24
 s.camera.data.dof.use_dof=True;s.camera.data.dof.aperture_blades=9;s.camera.data.dof.aperture_fstop=3.4
 s.render.use_motion_blur=mode in ('film','benchcine') and os.environ.get('BLUR','0')=='1'
 s.render.motion_blur_shutter=.38
 if hasattr(s.cycles,'motion_blur_position'):s.cycles.motion_blur_position='START'
def lights(pl,meta):
 indoor=pl in ('inn','home','shed','bed','guo','deal','stop','last')
 w=bpy.data.worlds.new('天幕');s.world=w;w.use_nodes=True
 nt=w.node_tree;bg=nt.nodes.get('Background')
 tex=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(tex.outputs['Normal'],sep.inputs[0])
 convert=nt.nodes.new('ShaderNodeMapRange');convert.inputs[1].default_value=-.04;convert.inputs[2].default_value=.75;nt.links.new(sep.outputs[2],convert.inputs[0])
 ramp=nt.nodes.new('ShaderNodeValToRGB');nt.links.new(convert.outputs[0],ramp.inputs[0]);nt.links.new(ramp.outputs[0],bg.inputs[0])
 daylight=pl in ('bank','yard','journey','market','shut','snow','inn','guo','bed','last')
 snow=pl in ('snow','shut')
 warm=pl in ('bank','yard','inn','last')
 ramp.color_ramp.elements[0].color=(.34,.57,.86,1)if not warm else (1,.7,.4,1);ramp.color_ramp.elements[1].color=(.065,.157,.317,1)
 bg.inputs[1].default_value=.95 if warm else .7 if daylight else .18
 center=Vector((-1.71 if pl in ('inn','home')else 0,-1.95 if pl in ('snow','raid','shut','yard')else 1.25 if pl in ('home','inn')else 0,1.16))
 if not indoor:
  sun=lamp('斜阳',(-9,10,5.3),3.5,(1,.57,.29)if warm else(.8,.91,1),3,center,'SUN');sun.data.angle=.132
  lamp('远天',center+Vector((2,-2,8)),680 if daylight else 130,(.63,.8,1),8,center)
  if pl=='raid':
   for a in [-1,1]:
    fire=lamp('火场',(3.1*a,-1.22,2.468),427,(1,.246,.046),1.8,center)
    ignite=next(c['start']for c in meta['cuts']if c['sid']=='d13')
    for frame in [1,ignite+5,*range(ignite+10,s.frame_end,5)]:
     fire.data.energy=11 if frame<=ignite+5 else (330+78*math.sin(frame*.53+a)+35*math.sin(frame*.155))*min(1,(frame-ignite)/47)
     fire.data.keyframe_insert('energy',frame=frame)
 else:
  sun=None
  lamp('格窗',center+Vector((1.8,.853,1.13)),97 if daylight else 69,(.68,.79,1),1.48,center)
  lamp('顶返',center+Vector((0,0,1.86)),24 if daylight else 17,(.642,.768,1),2.5,center)
 key=lamp('窗光',(-2,-1,2.7),130,(1,.7,.5),1.387)
 edge=lamp('轮廓',(1,2,2.7),121,(.67,.8,1),1.74)
 fill=lamp('反光板',(2,-2,1.7),31,(.65,.82,1),2.15)
 for cut in meta['cuts']:
  r=tl[cut['n']-1];sid=cut['sid'];e=Vector(r['eye']);at=Vector(r['at']);d=e-at;d.z=0
  if d.length<.1:d=Vector((0,-1,0))
  d.normalize();side=Vector((d.y,-d.x,0))
  evening=pl in ('grove','pine','shed','raid','deal') or sid in ('e23','e24','f05','f06','a41') or pl=='home'and not sid.startswith('c4') or pl=='snow'and sid.startswith('c')
  morning=pl in ('road','turn')
  lightcold=pl in ('grove','pine','snow','turn','road','shut')or sid=='a41'
  ker=-1 if pl in ('bed','home','turn','bank')else 1
  k=at+1.046*d+side*1.99*ker+Vector((0,0,1.07))
  d2=at-1.37*d-side*ker+Vector((0,0,1.17))
  f=at+1.67*d-side*1.37*ker+Vector((0,0,.553))
  kelvin=(.674,.797,1)if lightcold else (1,.548,.29)if evening else (1,.775,.566)
  for t in (cut['start'],cut['end']):
   for obj,pt,energy,col in [(key,k,92 if evening else 125 if indoor else 178,kelvin),(edge,d2,128 if evening else 102 if indoor else 299,(1,.546,.248)if warm or pl=='raid'else (.48,.707,1)),(fill,f,9 if evening else 13 if indoor else 33,(.6,.736,1))]:
    obj.location=pt;obj.rotation_euler=(at-obj.location).to_track_quat('-Z','Y').to_euler()
    obj.keyframe_insert('location',frame=t);obj.keyframe_insert('rotation_euler',frame=t)
    obj.data.energy=energy;obj.data.color=col;obj.data.keyframe_insert('energy',frame=t);obj.data.keyframe_insert('color',frame=t)
   if sun:
    sun.data.energy=.24 if evening else .66 if morning else 3.25 if warm else 1.67
    sun.data.color=(.44,.68,1)if evening else (1,.58,.26)if warm else (.785,.84,1)
    sun.data.keyframe_insert('energy',frame=t);sun.data.keyframe_insert('color',frame=t)
   bg.inputs[1].default_value=.111 if evening else .36 if morning else .9 if daylight else .52
   bg.inputs[1].keyframe_insert('default_value',frame=t)
   fstop=3.07 if r['focal']<57 else 4.1
   s.camera.data.dof.aperture_fstop=fstop;s.camera.data.dof.keyframe_insert('aperture_fstop',frame=t)
exec(compile((base/'mergeH.py').read_text('utf8'),'mergeH.py','exec'))
exec(compile((base/'morphN.py').read_text('utf8'),'morphN.py','exec'))
def render(pl):
 global s
 root=base/'sets'/pl;model=root/(pl+'.blend');meta=json.loads((root/'scene.json').read_text('utf8'))
 assert meta['model']==hashlib.sha256(model.read_bytes()).hexdigest()
 assert meta['sequence']==hashlib.sha256(json.dumps([q for q in tl if q['place']==pl],ensure_ascii=False,sort_keys=True).encode()).hexdigest(),(pl,'镜位已变')
 bpy.ops.wm.open_mainfile(filepath=str(model),load_ui=False)
 s=bpy.context.scene
 refine(s,pl)
 exec(compile((base/'transferS.py').read_text('utf8'),'transferS.py','exec'),globals())
 transfers(s,pl);emotion(s,pl);reshoot(s,pl)
 for fn in ('touchU.py','exteriorsT.py'):exec(compile((base/fn).read_text('utf8'),fn,'exec'),globals())
 outside(s,pl)

 if mode=='film':
  gpu();lights(pl,meta);ambience(s,pl,meta)
  d=root/os.environ.get('TARGET',mode)
  d.mkdir(exist_ok=True)
  cp=d/(pl+'_彩色.blend');cert=d/'scene_binding.json'
  binding={'model':meta['model'],'sequence':meta['sequence'],'source_script':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'spp':s.cycles.samples,'fps':s.render.fps}
  if cp.exists():
   prev=json.loads(cert.read_text('utf8'))
   assert binding==prev['binding'] and prev['digest']==hashlib.sha256(cp.read_bytes()).hexdigest()
  else:
   s.frame_set(1);s.render.filepath='//彩色序列/'
   s['source_model']=meta['model'];s['cuts']=meta['sequence'];s['镜位']='第一集第三版，演员和表演层可单独编辑，序列渲染时仅为加速合并同刚体的网格。'
   bpy.context.preferences.filepaths.save_version=0
   bpy.ops.wm.save_as_mainfile(filepath=str(cp),copy=True,compress=True,relative_remap=True)
   cert.write_text(json.dumps({'binding':binding,'file':cp.name,'digest':hashlib.sha256(cp.read_bytes()).hexdigest(),'meshes':sum(o.type=='MESH'for o in s.objects)},indent=1,ensure_ascii=False),'utf8')
  if os.environ.get('BATCH','0')=='1':batch_mesh(s)
 elif mode not in ('bench','white','geo'):
  if os.environ.get('BATCH','0')=='1'and mode!='sky':batch_mesh(s)
  gpu();lights(pl,meta);ambience(s,pl,meta)
 else:
  s.display.shading.show_cavity=False;s.display.shading.color_type='OBJECT';s.render.resolution_x=1920;s.render.resolution_y=1080;s.display.shading.light='STUDIO'
  s.render.image_settings.quality=93
 d=root/os.environ.get('TARGET',mode);d.mkdir(exist_ok=True)
 if mode in ('still','sky','approval','variation'):
  s.render.use_persistent_data=True
  if mode=='sky':
   objects=set(meta['anchors'])
   for ob in s.objects:
    if ob.type in ('MESH','CURVE'):ob.hide_render=ob.name not in objects
    if ob.type=='LIGHT' and ob.parent:ob.hide_render=True
   s.camera.data.dof.use_dof=False
  todo=set(os.environ.get('SID','').split())
  for cut in meta['cuts']:
   if todo and cut['sid']not in todo:continue
   samples=(0,.25,.5,.75,1) if mode=='variation' else (.5,)
   for t in samples:
    s.frame_set(int(cut['start']+(cut['end']-cut['start'])*t))
    s.render.filepath=str(d/('%03d%s.jpg'%(cut['n'],('_%03d'%round(t*100))if mode=='variation'else '')))
    bpy.ops.render.render(write_still=True)
  (d/'binding.json').write_text(json.dumps({'model':meta['model'],'sequence':meta['sequence'],'selection':sorted(todo),'mode':mode,'dof':s.camera.data.dof.use_dof,'px':s.render.resolution_x,'spp':s.cycles.samples},ensure_ascii=False),encoding='utf8')
  return
 if mode=='geo':
  for ob in s.objects:
   if ob.type in ('MESH','CURVE'):ob.hide_render=ob.name not in set(meta['anchors'])
 if mode in ('bench','benchcine'):
  s.frame_start=int(os.environ.get('START','1'));s.frame_end=s.frame_start+int(os.environ.get('LENGTH','24'))-1
 if mode in ('film','white'):
  signature={'model':meta['model'],'hashes':{nf:hashlib.sha256((base/nf).read_bytes()).hexdigest() for nf in ('renderT.py','exteriorsT.py','touchU.py','transferS.py','mergeH.py','stage_toolkit.py','source/GEO-head_animation_realistic.npy','morphN.py')},'batch':os.environ.get('BATCH','0'),'resolution':[s.render.resolution_x,s.render.resolution_y],'spp':s.cycles.samples if mode=='film' else 0,'blur':s.render.use_motion_blur,'sequence':meta['sequence'],'mode':mode,'frames':s.frame_end,'place':pl}
  receipt=d/'batch.json'
  if receipt.exists():assert json.loads(receipt.read_text('utf8'))==signature,(pl,mode,'版本不符')
  else:
   assert not any(d.glob('*.jpg')),(pl,mode,'已有未标记图像')
   receipt.write_text(json.dumps(signature,indent=1),encoding='utf8')
  if os.getenv('SPAN'):
   s.frame_start,s.frame_end=map(int,os.getenv('SPAN').split('-'))
 s.render.filepath=str(d)+'/'
 s.render.use_overwrite=False
 t=time.time();bpy.ops.render.render(animation=True);print('TIME',pl,mode,time.time()-t,flush=True)
for pl in places:render(pl)

"""第一集 · 从彩色动画的可编辑副本重取白模、对应空景和机位。原预演保留。"""
from pathlib import Path
import sys,os,shutil
rootV=Path(__file__).resolve().parent
code=rootV/'render3.py'
exec(compile(code.read_text('utf8').split('for pl in places:render(pl)')[0],str(code),'exec'))
helpers=dict(__file__=str(rootV/'measure.py'))
exec(compile((rootV/'measure.py').read_text('utf8').split('for pl in sys.argv')[0].replace("path=base/'sets'/pl;fp", "path=base/'sets'/pl/'spatial';fp"),'measure.py','exec'),helpers)
exec(compile('poses='+(rootV/'wides_fix.py').read_text('utf8').split('poses=',1)[1].split('def wide(pl):')[0],'wides_fix.py','exec'))
def sha(a):return hashlib.sha256(a.read_bytes()).hexdigest()
def rd(a):return json.loads(a.read_text(encoding='utf8'))
def wr(a,d):a.write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf8')
def read_master(pl):
 global s
 orig=base/'sets'/pl;d=orig/'spatial';d.mkdir(exist_ok=True)
 stamp=rd(orig/'cinema/scene_binding.json');sig=rd(orig/'cinema/batch.json')
 raw=rd(orig/'scene.json')
 assert raw['model']==stamp['binding']['model']==sig['model'] and raw['sequence']==sig['sequence']
 assert all(sha(base/k)==h for k,h in sig['hashes'].items())
 source=orig/'cinema'/stamp['file'];fp=d/(pl+'.blend')
 assert stamp['digest']==sha(source)
 if not fp.is_file():shutil.copyfile(source,fp)
 assert sha(fp)==sha(source)
 meta=raw|dict(parent=raw['model'],model=sha(fp),bound='cinema/'+stamp['file'],render=stamp['binding']['source_script'])
 if pl=='shed'and '高足灯座'not in meta['anchors']:meta['anchors'].append('高足灯座')
 bpy.ops.wm.open_mainfile(filepath=str(fp),load_ui=False)
 extras=[o.name for o in bpy.context.scene.objects if o.get('location_asset',False)]
 if pl in ('market','journey'):assert len(extras)>25,(pl,len(extras))
 meta['anchors']=sorted(set(meta['anchors']+extras))
 meta['extras']=sorted(extras)
 wr(d/'scene.json',meta)
 helpers['job'](pl)
 bpy.ops.wm.open_mainfile(filepath=str(fp),load_ui=False)
 s=bpy.context.scene;s.frame_set(1)
 assert s.render.fps==24 and s.frame_end==meta['cuts'][-1]['end']
 assert all(ob in s.objects for ob in meta['anchors'])
 s.render.image_settings.file_format='JPEG'
 s.render.resolution_percentage=100;s.render.use_motion_blur=False
 return d,meta
def stage(pl):
 d,meta=read_master(pl);out=d/'white';out.mkdir(exist_ok=True)
 s.camera.data.dof.use_dof=False;s.render.engine='BLENDER_WORKBENCH'
 s.render.resolution_x=1920;s.render.resolution_y=1080
 s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0.
 s.display.shading.show_cavity=False;s.display.shading.color_type='OBJECT';s.display.shading.light='STUDIO'
 s.render.image_settings.quality=94;s.render.use_overwrite=False;s.render.filepath=str(out)+'/'
 for ob in s.objects:
  if ob.type not in ('MESH','CURVE','FONT'):continue
  if ob.name in meta['anchors']:ob.color=(.48,.5,.52,1)
  else:
   p=ob
   while p.parent:p=p.parent
   ob.color=(.83,.87,.89,1)if p.name.startswith(('演员','接触掌','陶碗'))else(.58,.61,.63,1)
 binding=dict(model=meta['model'],hashes={k:sha(base/k)for k in ('matchX.py','measure.py','render3.py','wides_fix.py')},batch='0',resolution=[1920,1080],spp=0,blur=False,sequence=meta['sequence'],mode='white',frames=s.frame_end,place=pl)
 if (out/'batch.json').is_file():assert binding==rd(out/'batch.json')
 else:
  assert not any(out.glob('*.jpg'))
  wr(out/'batch.json',binding)
 if os.environ.get('SPAN'):s.frame_start,s.frame_end=map(int,os.environ['SPAN'].split('-'))
 t=time.time();bpy.ops.render.render(animation=True);print('TIME',pl,'WHITE',time.time()-t,flush=True)
def backgrounds(pl):
 global s
 d,meta=read_master(pl);out=d/'master';out.mkdir(exist_ok=True)
 os.environ['PX']='2560';os.environ['SPP']='16';gpu()
 s.camera.data.dof.use_dof=False;s.render.use_persistent_data=True
 anchors=set(meta['anchors'])
 for ob in s.objects:
  if ob.type in ('MESH','CURVE','FONT'):ob.hide_render=ob.name not in anchors
  if ob.type=='LIGHT'and ob.parent:ob.hide_render=True
 cert={'model':meta['model'],'sequence':meta['sequence'],'selection':[],'mode':'sky','dof':False,'px':2560,'spp':16,'renderer':sha(Path(__file__))}
 if (out/'binding.json').is_file():assert rd(out/'binding.json')==cert
 else:assert not any(out.glob('*.jpg'))
 wr(out/'binding.json',cert)
 for cp in meta['cuts']:
  photo=out/('%03d.jpg'%cp['n'])
  if photo.is_file():continue
  s.frame_set((cp['start']+cp['end'])//2);s.render.filepath=str(photo)
  bpy.ops.render.render(write_still=True)
 loc,aim,mm,sid=poses[pl]
 frame=next(t for t in meta['cuts']if t['sid']==sid);f=(frame['start']+frame['end'])//2
 s.frame_set(f);cam=bpy.data.cameras.new('广角总览');q=add('场地总览',cam,None,loc);s.camera=q;cam.sensor_width=36.;cam.lens=mm
 q.rotation_euler=(Vector(aim)-q.location).to_track_quat('-Z','Y').to_euler()
 os.environ['PX']='3200';os.environ['SPP']='24';gpu();cam.dof.use_dof=False
 bpy.context.view_layer.update()
 p=d/'wide.jpg';s.render.filepath=str(p);s.render.image_settings.quality=97
 bpy.ops.render.render(write_still=True)
 key=dict(model=meta['model'],eye=list(loc),at=list(aim),mm=mm,mode='atlas',size=3200,spp=24,lighting=meta['render'])
 key['from']=sid
 wr(d/'wide.json',dict(binding=key,source=pl+'.blend',frame=f,key=frame['key'],fov=math.degrees(cam.angle),matrix=[list(c)for c in q.matrix_world],renderer=s.render.engine,dimensions=[s.render.resolution_x,s.render.resolution_y],image=sha(p),script=sha(Path(__file__)),anchors=sorted(anchors)))
 print('MATCH',pl,len(meta['cuts']),flush=True)
for pl in places:
 if mode=='model':read_master(pl)
 elif mode=='white':stage(pl)
 elif mode=='back':backgrounds(pl)
 else:raise ValueError(mode)

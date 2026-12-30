"""试映近景修饰。保存可再编辑的人物场景，用空间母版相机逐帧核对后，另起目录渲彩色镜头。"""
from pathlib import Path
import bpy,sys,os,math,time,numpy as np
V=Path(__file__).resolve().parent
sys.path.insert(0,str(V))
from sitprobe import root,opening,read,save,dig
rev=Path(__file__)
out=V/'portraiture'
def build(pl,art,edition,players,samples):
 d=root(pl);t=out/pl/edition
 f=t/(pl+'_近景.blend');manifest=t/'project.json'
 code=V/(art+'.py')
 o={'__file__':str(code),'__name__':'dress'}
 exec(compile(code.read_text('utf8'),str(code),'exec'),o)
 sig=read(d/'cinema/batch.json')
 assert all(dig(V/n)==h for n,h in sig['hashes'].items())
 b=read(d/'cinema/scene_binding.json')
 moving=d/'cinema/raster/motion.npz'
 source=read(d/'cinema/raster/source.json')
 assert source['sha256']==dig(moving) and b['digest']==source['model']==dig(d/'spatial'/(pl+'.blend'))
 hashes={k:dig(V/k) for k in (rev.name,code.name,'sitprobe.py','articulate.py','retake/diction.json','mergeH.py','timeline.json','dialogue.ass')}
 assert edition.isalnum()
 binding={'parent':b['digest'],'camera':source['sha256'],'scene':dig(d/'spatial/scene.json'),'fps':24,'duration':sig['frames'],'samples':samples,'actors':players,'maker':hashes,'name':f.name,'place':pl,'revision':edition,'source':b['file']}
 if manifest.exists():
  old=read(manifest);assert old['binding']==binding and dig(f)==old['model']
  print('复核',manifest,old['model'],flush=True);return old
 assert not f.exists(),f
 s,_,p,a=opening(pl);s.frame_set(1);o['s']=s;o['device']()
 assert a['cuts'][-1]['end']==s.frame_end==sig['frames']
 cast=set()
 for ob in list(s.objects):
  k=int(ob.get('portrait',0))
  if k in players:
   o['makeup'](ob,k)
   cast.add(k)
 assert cast==set(players),(cast,players)
 voices=o['animateSpeech'](s,a,players)
 if 'stage_hero'in o:o['stage_hero'](s,pl)
 elif 'special'in o:o['special'](s,pl)
 assert set(voices)==cast
 s.render.resolution_percentage=100;s.cycles.samples=samples
 s.render.filepath='//'
 s['近景试装']=art;s['公用摄影机校验']=source['sha256']
 s['录音状态']='依据字幕试口型。尚无对白实录。'
 s.frame_set(1);bpy.context.view_layer.update()
 t.mkdir(parents=True,exist_ok=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(f),compress=True)
 assert f.stat().st_size>100000
 record=dict(model=dig(f),binding=binding,geometry=sum(q.type=='MESH'for q in s.objects),shapes=len(bpy.data.shape_keys),blender=bpy.app.version_string)
 save(manifest,record)
 print('新妆',pl,edition,record['model'],record['geometry'],record['shapes'],flush=True)
 return record
def validate(pl,edition,subset=None):
 p=out/pl/edition;manifest=p/'project.json';a=read(manifest);b=a['binding']
 d=root(pl);src=p/b['name']
 assert dig(src)==a['model']
 assert all(dig(V/path)==n for path,n in b['maker'].items())
 assert b['place']==pl and b['revision']==edition
 assert b['parent']==dig(d/'cinema'/b['source'])
 assert b['scene']==dig(d/'spatial/scene.json')
 meta=read(d/'spatial/scene.json')
 assert b['parent']==meta['model']
 scripts=[row for row in meta['cuts'] if subset==None or row['sid'] in subset]
 if subset:assert len(scripts)==len(subset),(subset,scripts)
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False)
 s=bpy.context.scene
 r=s.render
 assert r.fps==24 and r.fps_base==1 and [r.resolution_x,r.resolution_y,r.resolution_percentage]==[1920,1080,100]
 assert r.engine=='CYCLES' and s.cycles.device=='GPU' and s.cycles.use_denoising and s.cycles.denoiser=='OPTIX'
 assert s.cycles.samples==b['samples']and r.image_settings.file_format=='JPEG'and r.image_settings.quality==96
 assert s.frame_start==1 and s.frame_end==b['duration']
 assert not s.cycles.use_animated_seed and not r.use_motion_blur
 assert not any(image.source=='FILE' and image.users>0 and not image.packed_file and image.filepath and not Path(bpy.path.abspath(image.filepath)).is_file() for image in bpy.data.images)
 assert s.get('cuts')==meta['sequence']
 return p,a,s,scripts
def lenses(pl,edition):
 p,a,s,cuts=validate(pl,edition)
 b=a['binding'];probe=p/'verification.json'
 source=root(pl)/'cinema/raster/motion.npz'
 assert dig(source)==b['camera']
 if probe.exists():
  info=read(probe);assert info['origin']==dig(p/'project.json')and info['frames']==s.frame_end
  return
 with np.load(source)as f:V0=f['view'];L0=f['lens']
 assert len(L0)==len(V0)==s.frame_end
 f0=time.perf_counter()
 errors=[]
 for frame in range(1,s.frame_end+1):
  s.frame_set(frame)
  c=s.camera
  u=np.asarray(c.matrix_world.inverted())
  l=np.asarray([c.data.lens/c.data.sensor_width,c.data.dof.focus_distance])
  errors.append([np.abs(u-V0[frame-1]).max(),np.abs(l-L0[frame-1]).max()])
  if frame%256==0:print(pl,'核查',frame,np.round(np.max(errors,axis=0),8),flush=True)
 err=np.asarray(errors)
 assert np.isfinite(err).all() and np.max(err)<.0002,(err.max(),np.argmax(err))
 q=dict(origin=dig(p/'project.json'),frames=s.frame_end,model=a['model'],camera=b['camera'],maxCamera=float(err[:,0].max()),maxLens=float(err[:,1].max()),seconds=round(time.perf_counter()-f0,3))
 save(probe,q);print(pl,edition,q,flush=True)
def render(pl,edition,selection):
 p,a,s,cuts=validate(pl,edition,selection)
 b=a['binding'];bind=p/'verification.json'
 chk=read(bind)
 assert chk['origin']==dig(p/'project.json')and chk['model']==a['model']and chk['frames']==s.frame_end
 cfg=bpy.context.preferences.addons['cycles'].preferences
 cfg.compute_device_type='OPTIX';cfg.get_devices()
 assert any(d.type=='OPTIX'for d in cfg.devices)
 for dev in cfg.devices:dev.use=dev.type=='OPTIX'
 ns={'s':s,'bpy':bpy}
 exec(compile((V/'mergeH.py').read_text('utf8'),'mergeH.py','exec'),ns)
 def add(n,obj=None,P=None,xyz=(0,0,0)):
  ob=bpy.data.objects.new(n,obj);s.collection.objects.link(ob);ob.parent=P;ob.location=xyz
  return ob
 ns['add']=add
 s.frame_set(1);ns['batch_mesh'](s)
 r=s.render;r.use_persistent_data=True;r.use_overwrite=False
 for row in cuts:
  sid=row['sid'];d=p/'takes'/sid;seal=d/'reel.json';d.mkdir(exist_ok=True,parents=True)
  stamp=dict(shot=row,look=a['model'],verification=dig(bind),renderer=dig(rev),spp=b['samples'],fps=r.fps,resolution=[r.resolution_x,r.resolution_y],blender=bpy.app.version_string)
  def digest(file):
   data=file.read_bytes()
   assert data[:2]==b'\xff\xd8'and data[-2:]==b'\xff\xd9'and len(data)>18000,file
   return dig(file)
  start,end=row['start'],row['end'];files=[d/('%04d.jpg'%f)for f in range(start,end+1)]
  if seal.exists():
   v=read(seal);assert v['stamp']==stamp and v['frames']==[digest(f)for f in files];continue
  note=d/'opening.json'
  if note.exists():assert read(note)==stamp
  else:assert not list(d.glob('*.jpg'));save(note,stamp)
  done=sorted(d.glob('*.jpg'))
  assert done==files[:len(done)]
  for f in done:digest(f)
  start+=len(done)
  t=time.time()
  if start<=end:
   # Set the end first when switching shots. All poses are evaluated on their original frame.
   s.frame_end=max(end,s.frame_end)
   s.frame_start=start;s.frame_end=end;r.filepath=str(d)+'/'
   print('近景',pl,sid,start,end,flush=True)
   bpy.ops.render.render(animation=True)
  assert sorted(d.glob('*.jpg'))==files
  hashes=[digest(f)for f in files]
  assert len(set(hashes))>1
  save(seal,dict(stamp=stamp,frames=hashes))
  print('底片',pl,sid,len(files),len(set(hashes)),round(time.time()-t,2),flush=True)
if __name__=='__main__':
 op,*places=sys.argv[sys.argv.index('--')+1:]
 for item in places:
  params=item.split('@');pl,edition=params[:2]
  if op in ('build','prepare'):
   build(pl,params[2],edition,list(map(int,params[3].split(','))),int(params[4]))
  if op in ('prepare','test'):lenses(pl,edition)
  if op=='render':render(pl,edition,None if len(params)==2 else set(params[2].split(',')))

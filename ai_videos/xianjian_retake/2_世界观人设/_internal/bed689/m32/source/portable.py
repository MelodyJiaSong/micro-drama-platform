"""Open a standalone downloaded .blend with no sibling file in a clean path."""
from pathlib import Path
import bpy,math,sys,json,tempfile,shutil,hashlib
from mathutils import Vector
base=Path.cwd();d=base/'ai_videos/xianjian_retake'
sys.path.insert(0,str(base))
from tools.open_environment import resolve,open_on_camera
reg=json.loads((d/'_internal/asset_registry.json').read_bytes())
tab={q['id']:q for q in reg['assets']}
R=Path(__file__).resolve().parent
Rver=R/sys.argv[-1]
staged=tab[reg['buildings']['yuhang']['blender']['id']]['sha256'] != hashlib.sha256((Rver/'yuhang_689.blend').read_bytes()).hexdigest()
summary={}
for k in ('yuhang','yuhang_after'):
 b=reg['buildings'][k];layout=json.loads(Path(tab[b['layout']['id']]['path']).read_bytes())
 spec=resolve(base,d.name,k,next(iter(b['cameras'])),'default')
 if staged:
  spec=(Rver/(k+'_689.blend'),)
  layout=json.loads((Rver/(k+'_layout.json')).read_bytes())
  b={**b,'blender':dict(sha256=hashlib.sha256(spec[0].read_bytes()).hexdigest())}
 with tempfile.TemporaryDirectory(prefix='check_inn_') as tmp:
  target=Path(tmp)/'独立下载测试.blend'
  shutil.copyfile(spec[0],target)
  assert list(Path(tmp).iterdir())==[target]
  bpy.ops.wm.open_mainfile(filepath=str(target))
  s=bpy.context.scene
  assert len(bpy.data.scenes)==1 and s.name==b['scene']
  libraries=[]
  for library in bpy.data.libraries:
   if not library.packed_file:raise RuntimeError(library.name)
   libraries.append(hashlib.sha256(library.packed_file.data).hexdigest())
  assert sorted(libraries)==sorted(hashlib.sha256((Rver/(c+'_module689.blend')).read_bytes()).hexdigest() if staged else tab[c+'_module690']['sha256']for c in ('bed','store'))
  missing=[q.name for q in s.objects if q.is_missing]
  external=[q.name for q in bpy.data.images if q.users and q.source=='FILE' and not q.packed_file]
  views=set();errors=[];positions=0;maxerror=0
  for c,cam in b['cameras'].items():
   for angle in ['default',*layout[c]['views']]:
    camera=(cam if angle=='default' else layout[c]['views'][angle]['camera']) if staged else resolve(base,d.name,k,c,angle)[-1]
    assert camera in s.objects and s.objects[camera].type=='CAMERA'
    views.add(camera)
   for label,(name,*xyz) in layout[c]['anchors'].items():
    ob=s.objects.get(name)
    if not ob:errors.append([c,label,name]);continue
    delta=(ob.location-Vector(xyz)).length
    maxerror=max(delta,maxerror)
    positions+=1
    if delta>.002:errors.append([c,label,name,delta])
  summary[k]=dict(project=b['blender']['sha256'],objects=len(s.objects),libraries=libraries,
   cameras=len(views),anchors=positions,maxerror=maxerror,external=external,missing=missing,errors=errors)
  print(k,len(s.objects),len(views),positions,maxerror,external[:3],missing[:3],errors[:5],flush=True)
  bpy.ops.wm.read_factory_settings(use_empty=True)
(R/sys.argv[-1]/'portable.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),'utf8')
assert all(not (v['missing'] or v['errors'] or v['external'])for v in summary.values())
if staged:print('CANDIDATE FILES VERIFIED. NOT PUBLISHED.');sys.exit(0)
for card,angle,action in [('bed','story','open'),('bed','story','closed'),('bed','cut','open'),('bed','cut','closed'),('bed','front','closed'),('bed','hinge','open'),('store','foot','closed'),('store','dark','open'),('bed','window','ajar'),('bed','window','closed'),('bed','aisle','closed'),('store','ground','closed'),('store','steps','closed')]:
 open_on_camera(base,d.name,'yuhang',card,angle,action)
 s=bpy.context.scene;h=s.objects['暗板 · 提起（X 轴 −88°）']
 assert bool(abs(h.rotation_euler.x)>1)==(action=='open')
 assert abs(s.objects['卧 · 开窗 · 床尾 · 东扇'].rotation_euler.z-(math.radians(-78) if action=='ajar' else 0))<.0005
 if angle in ('story','cut'):
  assert s.camera.name=='接戏 · '+angle and s.render.resolution_x==1456
  target=json.loads((Rver/'inspection/insert_yuhang/rays.json').read_bytes())['framing'][angle]
  assert (s.camera.location-Vector(target['eye'])).length<.00001 and abs(target['lens']-s.camera.data.lens)<.00001
 assert not bpy.context.preferences.use_preferences_save
 print('VIEW',card,angle,s.camera.name,action,flush=True)
print('STANDALONE VERIFIED',flush=True)

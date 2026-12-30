"""逐台确认真实工程内主视图、正交切片、检查视图和快捷开关。只以 Blender 后台打开，不另存。"""
from pathlib import Path
import sys,math,hashlib,json,bpy
from mathutils import Vector
root=Path.cwd()
sys.path.insert(0,str(root))
from tools import open_environment as oe
read=lambda q:json.loads(q.read_bytes())
def sha(p):
 with p.open('rb')as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def check():
 ver,key,*other=sys.argv[sys.argv.index('--')+1:]
 temp=root/'.audit/inn698lab'/ver
 lab=root if key=='active'else temp
 data=read(temp/(key+'.json'));drama='xianjian_retake'
 names=Path(__file__).resolve().parent/ver
 faults=[];report={}
 def ensure(value,*description):
  if not value:print('ERROR',*description,flush=True);faults.append(description)
 for k,st in data.items():
  target=lab/names.relative_to(root)/(k+'_689.blend')
  assert sha(target)==st['project']
  oe.open_on_camera(lab,drama,k,'hall','floor')
  s=bpy.context.scene
  assert s.name==st['scene'] and s.camera.name==st['cards']['hall']['floor']['camera']
  assert Path(bpy.data.filepath).resolve()==target.resolve()
  unmapped=[p for p in bpy.utils.blend_paths(absolute=True,packed=False)if p and not Path(p).exists()]
  # Blender lists old append provenance along with runtime paths. Check every
  # weak origin against the independent ID inventory before classifying it.
  from collections import Counter
  depsfile=temp/(key+'_dependencies.json')
  deps=read(depsfile)[k]
  ensure(deps['project']==st['project'] and deps['program']==sha(Path(__file__).with_name('dependencyLab698.py')),k,'dependency inventory')
  ensure(not any(deps[q] for q in ('unexplained','linked','unpacked','missing')),k,'external dependency')
  weak=Counter(str(Path(bpy.path.abspath(o.library_weak_reference.filepath)).resolve()) for o in bpy.data.all_ids if o.library_weak_reference and not o.library and not o.is_missing)
  ensure(weak==deps['weak']==deps['raw']==Counter(str(Path(n).resolve())for n in unmapped),k,'weak origins')
  ensure(len(bpy.data.libraries)==2 and all(ll.packed_file for ll in bpy.data.libraries),k,'library packing')
  externals=[img.name for img in bpy.data.images if img.source in ['FILE','SEQUENCE','MOVIE','TILED'] and not img.packed_file]
  ensure(not externals,k,'external images',str(externals[:8]))
  images=[img for img in bpy.data.images if img.packed_file]
  print('CAMERAS',k,'packed',len(images),'materials',len(bpy.data.materials),'objects',len(s.objects),flush=True)
  rec=report[k]=dict(views={},project=sha(target),objects=len(s.objects),images=len(images),materials=len(bpy.data.materials),weakHistory=unmapped,dependencies=sha(depsfile),missing=deps['missing'],external=externals,actions=[])
  for c,items in st['cards'].items():
   for a,desc in items.items():
    name=desc['camera']
    if name not in s.objects:ensure(False,k,name,'missing');continue
    o=s.objects[name]
    ensure(o.type=='CAMERA'and not o.hide_render,k,name,'unavailable camera')
    p=o.matrix_world.translation
    d=o.matrix_world.to_quaternion()@Vector((0,0,-1))
    s.camera=o
    if a=='plan':
     oe.set_inn_plan(o,c,s)
     ensure(abs(s.render.resolution_y/s.render.resolution_x-oe.inn_plan_frame(c)[1])<.001,k,name,'ratio')
    if 'eye'in desc:
     offset=(p-Vector(desc['eye'])).length
     facing=d.dot((Vector(desc['target'])-p).normalized())
     ensure(offset<.002 and facing>.999998,k,name,'transform',offset,facing)
     if desc['span']is not None:
      span=oe.inn_plan_frame(c)[0] if a=='plan'else desc['span']
      ensure(o.data.type=='ORTHO' and abs(o.data.ortho_scale-span)<.001,k,name,'span')
     else:ensure(o.data.type=='PERSP' and abs(o.data.lens-desc['lens'])<.002,k,name,'lens',o.data.lens,desc['lens'])
    ensure(o.data.clip_start>0 and o.data.clip_end>o.data.clip_start,k,name,'clip')
    rec['views'][name]={'position':list(p),'direction':list(d),'lens':o.data.lens,'near':o.data.clip_start,'ortho':o.data.ortho_scale if o.data.type=='ORTHO'else None}
  print('RESOLVED',k,len(rec['views']),flush=True)
  tests=[('loft','three','closed'),('hall','plan','closed')]
  if k=='yuhang':tests += [('bed','plan','closed'),('bed','hinge','open'),('bed','window','ajar'),('store','dark','open'),('bed','story','closed'),('bed','cut','closed')]
  for c,a,act in tests:
   oe.open_on_camera(lab,drama,k,c,a,act)
   s=bpy.context.scene
   if act=='open':assert abs(math.degrees(s.objects['暗板 · 提起（X 轴 −88°）'].rotation_euler.x)+88)<.001
   if act=='ajar':
    obj=s.objects['卧 · 开窗 · 床尾 · 东扇']
    assert abs(math.degrees(obj.rotation_euler.z)-obj['外推角'])<.001 and abs(obj['外推角'])>10
   if a not in ('story','cut'):assert s.camera.name==st['cards'][c][a]['camera']
   else:assert s.camera.type=='CAMERA' and s.camera.name!=st['cards'][c]['hinge']['camera']
   assert all(area.spaces.active.camera==s.camera and area.spaces.active.region_3d.view_perspective=='CAMERA' for screen in bpy.data.screens for area in screen.areas if area.type=='VIEW_3D')
   rec['actions'].append([c,a,act,s.camera.name])
   assert sha(target)==st['project']
  print('ACTIONS',k,len(tests),flush=True)
 (temp/(key+'_cameras.json')).write_text(json.dumps(dict(views=report,faults=faults,code=sha(Path(__file__)),launcher=sha(root/'tools/open_environment.py')),ensure_ascii=False,indent=2),'utf8')
 assert not faults,len(faults)
 print('CAMERA PASS',sum(len(c['views'])for c in report.values()),sum(len(c['actions'])for c in report.values()),flush=True)
check()


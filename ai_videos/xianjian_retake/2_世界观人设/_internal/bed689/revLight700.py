"""将通过试光的参数写入两套独立工程。以已复核的两层空间为起点，保留所有物件和镜头、原始尺寸与控制器。"""
import bpy,sys,shutil,hashlib,json,math
from pathlib import Path
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R))
import morning700
from mathutils import Vector as V
def save(p,obj):
 assert not p.exists(),p
 p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n','utf8')
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def fingerprint(s):
 rows=sorted((o.name,o.type,[round(z,5)for row in o.matrix_world for z in row],len(o.data.vertices)if o.type=='MESH'else 0,o.parent.name if o.parent else '') for o in s.objects if o.type!='LIGHT')
 return hashlib.sha256(json.dumps(rows,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def build(v,setting):
 src=R/'m37';folder=R/v
 assert v in ('m38','m39','m40') and not folder.exists()
 folder.mkdir()
 for file in ['pins.json','store_pins.json','selection.json','variants.json','bed_module689.blend','store_module689.blend','continuous_grain.json']:
  shutil.copyfile(src/file,folder/file)
 for k in ['yuhang','yuhang_after']:
  path=src/(k+'_689.blend')
  before=sha(path);target=folder/path.name
  assert not target.exists()
  bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False)
  s=bpy.context.scene
  bpy.context.view_layer.update();layout=fingerprint(s)
  print('READ',k,before,layout,flush=True)
  assert s.name==k and len(bpy.data.libraries)==2
  for asset in bpy.data.libraries:
   name=Path(bpy.path.abspath(asset.filepath)).name
   assert name in ('bed_module689.blend','store_module689.blend')
   assert asset.packed_file and hashlib.sha256(asset.packed_file.data).hexdigest()==sha(folder/name)
   asset.filepath='//'+name
  morning700.daylight(s,setting)
  s['大娘卧房']='一层，地铺暖灰旧砖。沿东墙纵放帐床，棕绛锦被、米色纱帐。北窗真实格扇向室内投下窗影。'
  s['实机']='PAL98 原作实机取材。尺寸按步幅、门宽与器物校正，非地图逐格等比。'
  s['场内操作']='用相机切入机位。卧房的四扇窗、南门双扇、暗板与三屉柜使用独立控制物体。请在副本中调整。'
  s['前院布置']='门石为中心，面向主楼西侧设井，东侧设盆桶。井和对街的门屋按本片定装移位。'
  bpy.context.view_layer.update();assert fingerprint(s)==layout
  bpy.context.preferences.filepaths.save_version=0
  bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
  bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False)
  s=bpy.context.scene;bpy.context.view_layer.update()
  assert fingerprint(s)==layout and s.name==k
  assert len(bpy.data.libraries)==2
  for lib in bpy.data.libraries:
   assert lib.packed_file and hashlib.sha256(lib.packed_file.data).hexdigest()==sha(folder/Path(bpy.path.abspath(lib.filepath)).name)
  for q in src.glob(k+'_*.json'):
   if k=='yuhang' and q.name.startswith('yuhang_after_'):continue
   if q.name.endswith('views.json')or q.name in (k+'_layout.json',k+'_delta.json'):
    shutil.copyfile(q,folder/q.name)
  for r in json.loads((folder/(k+'_layout.json')).read_bytes()).values():
   for name,*pos in r['anchors'].values():
    assert (s.objects[name].location-V(pos)).length<.002
   for q in r['views'].values():assert s.objects.get(q['camera'])
  assert sha(path)==before
  save(folder/(k+'_daylight.json'),dict(original=before,project=sha(target),objects=len(s.objects),geometry=layout,profile=setting,program=sha(Path(__file__)),settings=sha(R/'morning700.py'),desk=sha(folder/(k+'_layout.json'))))
  print('OK',target,sha(target),flush=True)
if __name__=='__main__':build(*sys.argv[sys.argv.index('--')+1:])


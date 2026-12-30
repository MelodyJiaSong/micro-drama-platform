"""为已打包工程接续更换同名柴房库。只在独立的工作副本上拆包、再绑定、试载、复验。"""
from pathlib import Path
import bpy,sys,json,shutil,hashlib
from mathutils import Vector as V
B=Path(__file__).resolve().parent
def sha(f):
 with f.open('rb')as h:return hashlib.file_digest(h,'sha256').hexdigest()
def read(f):return json.loads(f.read_bytes())
def packs():
 return {Path(bpy.path.abspath(q.filepath)).name:hashlib.sha256(q.packed_file.data).hexdigest()if q.packed_file else None for q in bpy.data.libraries}
def stage(root,v,k):
 assert k in ('yuhang','yuhang_after') and v in ('m51','m52')
 tmp=Path(root).resolve()
 assert tmp==Path('.audit/adhoc_agents/2026-12-30/xianjian_yi-20261230-095713').resolve()
 folder=tmp/'unpacked'/v/k
 src=B/'m50';dst=B/v
 info=read(src/(k+'_daylight.json'))
 prev=src/(k+'_689.blend')
 assert sha(prev)==info['project']
 name='store_module689.blend';store=dst/name
 new=read(dst/'timber.json')
 assert new['module']==sha(store) and new['source']==info['packs'][name]
 assert sha(B/'kindling741.py')==new['program']
 expect={**info['packs'],name:new['module']}
 path=folder/prev.name;staged=folder/'changed.blend';receipt=folder/'input.json'
 if receipt.exists():
  row=read(receipt)
  assert row['from']==sha(prev)and row['packs']==expect and sha(staged)==row['staged']
  return
 folder.mkdir(parents=True,exist_ok=True)
 print('UNPACK',k,folder,flush=True)
 if not path.exists():shutil.copyfile(prev,path)
 assert sha(path)==info['project']and not path.is_symlink()
 bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False)
 assert Path(bpy.data.filepath).resolve()==path.resolve()and packs()==info['packs']
 assert all(q.filepath.startswith('//') and Path(bpy.path.abspath(q.filepath)).resolve().parent==folder for q in bpy.data.libraries)
 s=bpy.context.scene
 names={q.name:(q.type,list(q.location)) for q in s.objects}
 for lib,old in info['packs'].items():
  f=folder/lib
  if f.exists():
   assert f.resolve().parent==folder and not f.is_symlink()and sha(f)in (old,expect[lib])
 bpy.context.preferences.filepaths.save_version=0
 if not (folder/'unpacked.blend').exists():
  assert 'FINISHED'in bpy.ops.file.unpack_libraries()
  assert all(not l.packed_file for l in bpy.data.libraries)
  assert all(sha(folder/lib)==digest for lib,digest in info['packs'].items())
  bpy.ops.wm.save_as_mainfile(filepath=str(folder/'unpacked.blend'),compress=True,relative_remap=False)
 assert (folder/name).resolve().parent==folder and sha(folder/name)in (info['packs'][name],new['module'])
 shutil.copyfile(store,folder/name)
 assert all(sha(folder/lib)==digest for lib,digest in expect.items())
 bpy.ops.wm.open_mainfile(filepath=str(folder/'unpacked.blend'),use_scripts=False)
 bpy.context.view_layer.update();s=bpy.context.scene
 assert {q.name:(q.type,list(q.location))for q in s.objects}==names
 assert len(bpy.data.libraries)==2 and all(not q.packed_file for q in bpy.data.libraries)
 for q,record in new['changes'].items():
  ob=s.objects[q];assert len(ob.data.vertices)==record['vertices']and ob.library and '树心'in ob.data.attributes
 s['柴房模块']=new['module']
 bpy.ops.file.pack_libraries()
 assert packs()==expect
 bpy.ops.wm.save_as_mainfile(filepath=str(staged),compress=True,relative_remap=False)
 bpy.ops.wm.open_mainfile(filepath=str(staged),use_scripts=False)
 s=bpy.context.scene;bpy.context.view_layer.update()
 assert packs()==expect and {q.name:(q.type,list(q.location))for q in s.objects}==names
 assert sha(prev)==info['project']
 row={'from':info['project'],'staged':sha(staged),'packs':expect,'program':sha(Path(__file__)),'objects':len(s.objects),'updates':sha(dst/'timber.json')}
 receipt.write_text(json.dumps(row,indent=2,ensure_ascii=False),'utf8')
 print('RELINKED',k,row['staged'],flush=True)
if __name__=='__main__':stage(*sys.argv[sys.argv.index('--')+1:])

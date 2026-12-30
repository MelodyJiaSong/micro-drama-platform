"""在上一批拆包的只读副本上校对两个链接模块。新包从另一空目录打开。"""
import bpy,sys,json,hashlib,shutil
from pathlib import Path
B=Path(__file__).resolve().parent;sys.path.insert(0,str(B))
from refreshLib741 import read,sha,packs
from revLight700 import save
def stage(root,version,k):
 assert version=='m51' and k in ('yuhang','yuhang_after')
 temp=Path(root).resolve()
 assert temp==Path('.audit/adhoc_agents/2026-12-30/xianjian_yi-20261230-095713').resolve()
 src=B/'m50';folder=B/version
 day=read(src/(k+'_daylight.json'));assert day['project']==sha(src/(k+'_689.blend'))
 raw=temp/'unpacked'/version/k;last=read(raw/'input.json')
 assert last['staged']==sha(raw/'changed.blend') and last['from']==day['project']
 assert last['program']==sha(B/'refreshLib741.py') and last['updates']==sha(folder/'timber.json')
 data=read(folder/'roomtone.json');assert data['program']==sha(B/'roomtone741.py')
 staging=temp/'tones'/version/k
 staging.mkdir(parents=True,exist_ok=True)
 dest=staging/'changed.blend';receipt=staging/'input.json'
 assert not receipt.exists()
 packed={}
 for room in ('bed','store'):
  name=room+'_module689.blend';tag=data['changes'][room]
  assert tag['source']==last['packs'][name] and tag['module']==sha(folder/name)
  shutil.copyfile(folder/name,staging/name);packed[name]=sha(staging/name)
 bpy.ops.wm.open_mainfile(filepath=str(raw/'changed.blend'),use_scripts=False)
 s=bpy.context.scene;assert s.name==k and packs()==last['packs']
 def detail(s):
  return {o.name:[o.type,list(o.location),list(o.scale),list(o.rotation_euler),len(o.data.vertices)if o.type=='MESH'else 0]for o in s.objects}
 prev=detail(s)
 bpy.context.preferences.filepaths.save_version=0
 shutil.copyfile(raw/'unpacked.blend',staging/'unpacked.blend')
 bpy.ops.wm.open_mainfile(filepath=str(staging/'unpacked.blend'),use_scripts=False)
 s=bpy.context.scene;bpy.context.view_layer.update()
 assert s.name==k and prev==detail(s) and len(bpy.data.libraries)==2 and not any(q.packed_file for q in bpy.data.libraries)
 s['柴房模块']=packed['store_module689.blend'];s['房间模块']=packed['bed_module689.blend']
 bpy.ops.file.pack_libraries();assert packs()==packed
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
 bpy.ops.wm.open_mainfile(filepath=str(dest),use_scripts=False)
 s=bpy.context.scene;bpy.context.view_layer.update()
 assert s.name==k and prev==detail(s) and packs()==packed
 for room,tab in data['changes'].items():
  for name,p in tab['lights'].items():assert s.objects[name].data.energy==p[1],name
 row={'from':day['project'],'staged':sha(dest),'packs':packed,'program':sha(Path(__file__)),'objects':len(s.objects),'updates':sha(folder/'roomtone.json'),'preceding':last}
 save(receipt,row)
 print('LIBREADY',k,row['staged'],flush=True)
if __name__=='__main__':stage(*sys.argv[sys.argv.index('--')+1:])

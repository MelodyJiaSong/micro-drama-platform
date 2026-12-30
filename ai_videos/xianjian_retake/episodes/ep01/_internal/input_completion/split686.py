from pathlib import Path
import bpy,json,hashlib
root=Path.cwd();owner=root/'ai_videos/xianjian_retake'
reg=json.loads((owner/'_internal/asset_registry.json').read_bytes())
tab={i['id']:i for i in reg['assets']}
def path(link):
 p=root/tab[link['id']]['path']
 with p.open("rb") as f:assert hashlib.file_digest(f,'sha256').hexdigest()==link['sha256']
 return p
for key,b in reg['buildings'].items():
 if b['site'] not in ('shuiyue','yuhang'):continue
 bpy.ops.wm.open_mainfile(filepath=str(path(b['blender'])))
 s=bpy.data.scenes[b['scene']];bpy.context.window.scene=s
 count=len(s.objects)
 for other in list(bpy.data.scenes):
  if other!=s:bpy.data.scenes.remove(other,do_unlink=True)
 bpy.data.orphans_purge(do_recursive=True)
 assert not bpy.data.libraries
 for o in s.objects:
  if 'old114' in o:del o['old114']
 bpy.ops.file.pack_all()
 f=owner/'2_世界观人设/_internal/instances'/key/(key+'.blend')
 f.parent.mkdir(exist_ok=True,parents=True)
 bpy.context.preferences.filepaths.save_version=0
 s['instance']=key;s['site']=b['site']
 bpy.ops.wm.save_as_mainfile(filepath=str(f),compress=True)
 bpy.ops.wm.open_mainfile(filepath=str(f))
 assert len(bpy.data.scenes)==1 and bpy.context.scene.name==b['scene'] and len(bpy.context.scene.objects)==count
 print('SPLIT',key,count,flush=True)


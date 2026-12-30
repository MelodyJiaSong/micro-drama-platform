from pathlib import Path
import bpy,json,hashlib
from mathutils import Vector
owner=Path.cwd()/'ai_videos/xianjian_retake'
reg=json.loads((owner/'_internal/asset_registry.json').read_bytes())
tab={i['id']:i for i in reg['assets']}
def path(link):
 p=Path(tab[link['id']]['path']).resolve()
 with p.open("rb") as f:assert hashlib.file_digest(f,'sha256').hexdigest()==link['sha256']
 return p
for key,b in reg['buildings'].items():
 if b['site']!='yuhang': continue
 bpy.ops.wm.open_mainfile(filepath=str(path(b['blender'])))
 s=bpy.context.scene;layout=json.loads(path(b['layout']).read_bytes());bad=[]
 if len(bpy.data.scenes)!=1 or s.name!=b['scene']:bad.append(('scene',s.name,b['scene']))
 for card,cam in b['cameras'].items():
  for n in [cam]+[v['camera'] for v in layout[card]['views'].values()]:
   if not s.objects.get(n) or s.objects[n].type!='CAMERA':bad.append((card,n))
  for n,*pos in layout[card]['anchors'].values():
   if not s.objects.get(n) or (s.objects[n].location-Vector(pos)).length>.002:bad.append((card,n))
 for i in bpy.data.images:
  if i.users and i.source=='FILE' and not i.packed_file and not Path(bpy.path.abspath(i.filepath)).is_file():bad.append(('image',i.name))
 print('CHECK',key,len(s.objects),len(bad),bad[:3],flush=True)



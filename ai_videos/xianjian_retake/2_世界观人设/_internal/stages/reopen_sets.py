import sys,bpy,json
from pathlib import Path
root=Path.cwd()
reg=json.loads((root/'ai_videos/xianjian_retake/_internal/asset_registry.json').read_bytes())
tab={a['id']:a for a in reg['assets']}
for key,b in reg['buildings'].items():
 bpy.ops.wm.open_mainfile(filepath=str(root/tab[b['blender']['id']]['path']))
 scene=bpy.context.scene
 count=sum(1 for o in scene.objects if o.type=='MESH')
 assert count>=8 and scene.unit_settings.scale_length==1,(key,count)
 data=json.loads((root/tab[b['layout']['id']]['path']).read_bytes())
 for card,camera in b['cameras'].items():
  assert scene.objects[camera].type=='CAMERA'
  for label,(n,*pos) in data[card]['anchors'].items():
   assert all(abs(a-b)<.001 for a,b in zip(scene.objects[n].location,pos)),(key,n)
  if b['site'] not in ('yuhang','shuiyue'):
   for view in data[card]['views'].values():assert scene.objects[view['camera']].type=='CAMERA'
 print("CHECKED",key,count,flush=True)

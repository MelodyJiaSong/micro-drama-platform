import bpy,json
from pathlib import Path
d=Path.cwd()/'ai_videos/xianjian_retake'
r=json.loads((d/'_internal/asset_registry.json').read_bytes())
for k in ['yuhang','yuhang_after']:
 b=r['buildings'][k]
 bpy.ops.wm.open_mainfile(filepath=str(Path(next(a['path'] for a in r['assets'] if a['id']==b['blender']['id'])).resolve()))
 print('COLL',k,[(c.name,len(c.objects)) for c in bpy.context.scene.collection.children_recursive if c.name.startswith('房间')])


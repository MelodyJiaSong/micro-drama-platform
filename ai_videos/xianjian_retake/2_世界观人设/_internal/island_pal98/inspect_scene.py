import bpy,sys,json
from pathlib import Path
root=Path(__file__).resolve().parent
root_repo=Path.cwd()
reg=json.loads((root.parents[2]/'_internal/asset_registry.json').read_bytes())
assets={v['id']:v for v in reg['assets']}
for k in sys.argv[sys.argv.index('--')+1:]:
 f=root.parent/'bed689/l08/shuiyue.blend' if k=='l08' else root_repo/assets[reg['buildings'][k]['blender']['id']]['path']
 bpy.ops.wm.open_mainfile(filepath=str(f))
 s=bpy.context.scene
 items={o.name:[o.type,o.users_collection[0].name if o.users_collection else '',list(o.matrix_world.translation),list(o.dimensions),o.get('part',''),list(o.rotation_euler)]for o in s.objects}
 (root/(k+'_objects.json')).write_text(json.dumps(items,ensure_ascii=False),'utf8')
 print(k,len(items),s.name,flush=True)
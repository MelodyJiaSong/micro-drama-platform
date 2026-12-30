import bpy,json,sys,runpy
from pathlib import Path
base=Path(__file__).resolve().parent
root=base.parents[2]
skills=json.loads((base.parent/'skills.json').read_text('utf8'))
bpy.ops.wm.open_mainfile(filepath=str(root/skills[0]['model']),load_ui=False)
runpy.run_path(str(base/'转用.py'))
s=bpy.context.scene
assert s.frame_end==172 and s.frame_start==1 and s.render.fps==24 and bpy.data.objects['动作骨架'].animation_data.action.name.startswith('k076')
for i in [1,26,44,74,132,153,172]:s.frame_set(i)
assert bpy.data.objects['枪'].hide_render and not bpy.data.objects['受术者·背部'].hide_render
print('ok',s.name,s.frame_end,flush=True)
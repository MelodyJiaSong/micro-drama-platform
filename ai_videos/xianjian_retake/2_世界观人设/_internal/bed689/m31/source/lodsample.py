import bpy,sys,collections,json
from mathutils import Vector as V
from pathlib import Path
p=Path(__file__).parent/'m8'
bpy.ops.wm.open_mainfile(filepath=str(p/'yuhang_689.blend'))
s=bpy.context.scene
g=collections.defaultdict(list)
for obj in s.objects:
 if obj.type not in ('MESH','CURVE'):continue
 vs=[obj.matrix_world@V(v)for v in obj.bound_box]
 lo=[round(min(v[i]for v in vs),3)for i in range(3)];hi=[round(max(v[i]for v in vs),3)for i in range(3)]
 g[obj.users_collection[0].name].append((obj.name,lo,hi,len(obj.data.polygons)if obj.type=='MESH' else -1,obj.hide_render,obj.active_material.name if obj.active_material else ''))
(p/'bounds.json').write_text(json.dumps(g,ensure_ascii=False),'utf8')
for k,grp in g.items():
 print(k,len(grp),[min(o[1][i] for o in grp)for i in range(3)],[max(o[2][i] for o in grp)for i in range(3)])

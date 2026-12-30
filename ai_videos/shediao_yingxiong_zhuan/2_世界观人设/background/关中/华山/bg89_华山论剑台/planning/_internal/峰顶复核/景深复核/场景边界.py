import bpy,hashlib,json
from mathutils import Vector
from pathlib import Path
base=Path(__file__).parent
rep=[]
for file in [base.parent/'新稿/bg89.blend',base/'新稿/bg89.blend']:
 bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False)
 s=bpy.context.scene
 ms=[o for o in s.objects if o.type=='MESH']
 q={'key':'bg89','model':hashlib.sha256(file.read_bytes()).hexdigest(),'camera':list(s.camera.location),'rotation':list(s.camera.rotation_euler),'mm':s.camera.data.lens,'cameras':sum(o.type=='CAMERA'for o in s.objects),'objects':len(ms),'vertices':sum(len(o.data.vertices) for o in ms),'materials':len({m.name for o in ms for m in o.data.materials}),'bounds':[],'scenes':list(bpy.data.scenes.keys()),'libraries':len(bpy.data.libraries),'output':s.render.filepath}
 if '华山论剑台 · 亭旗备选' in bpy.data.scenes:
  bpy.context.window.scene=bpy.data.scenes['华山论剑台 · 亭旗备选']
  bpy.context.view_layer.update()
 for o in ms:
  assert len(o.data.vertices) and len(o.data.polygons) and len(o.data.materials)
  coords=[o.matrix_world@Vector(v)for v in o.bound_box]
  q['bounds'].append([o.name]+[round(fn(row),4)for fn in (min,max)for row in zip(*coords)])
 rep.append(q)
(base/'几何.json').write_text(json.dumps(rep,ensure_ascii=False,indent=2),encoding='utf8')

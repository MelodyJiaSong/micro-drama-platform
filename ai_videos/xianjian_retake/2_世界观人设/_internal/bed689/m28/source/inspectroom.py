import bpy,sys,re,json,collections
from pathlib import Path
from mathutils import Vector as V
w=Path(__file__).resolve().parent
for k in ('yuhang','yuhang_after'):
 bpy.ops.wm.open_mainfile(filepath=str(w.parent/'instances'/k/(k+'_688.blend')))
 s=bpy.context.scene
 rows=[]
 for o in s.objects:
  if o.type in ('MESH','CURVE'):
   a=[o.matrix_world@V(x) for x in o.bound_box]
   if max(p.x for p in a)<4.88 or max(p.y for p in a)<-2.0 or max(p.z for p in a)<3.37 or o.library:continue
   box=[round(f(p[i] for p in a),3) for f in (min,max) for i in range(3)]
  elif o.type=='LIGHT':
   box=[round(v,3) for v in o.location]+[o.data.type,round(o.data.energy),round(o.data.size,3) if o.data.type=='AREA'else 0]
  elif o.type=='CAMERA' and ('bed' in o.name or 'loft' in o.name):box=[round(v,2) for v in o.location]
  else:continue
  rows.append([o.name,o.users_collection[0].name,box,o.hide_render,o.hide_viewport,o.hide_get(),o.visible_get()])
 (w/(k+'_old.json')).write_text(json.dumps(rows,ensure_ascii=False,indent=1),'utf8')
 print(s.name,s.camera.name,[(o.name,len(o.objects))for o in s.collection.children],s.world.name,s.render.engine,s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure)
 print(collections.Counter((re.sub(r'\.\d+$','',r[0]))for r in rows).most_common()[:50])
 print('secret', [a for a in rows if any(s in a[0] for s in ['山墙','楼板','二层细作','屋顶','屋面','屋瓦'])][:14])


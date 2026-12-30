import bpy,json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
p=Path(__file__).resolve().parent
s=bpy.context.scene
rows={}
for o in list(bpy.data.objects):
 if o.name.startswith('s3_'):
  print('removed from diagnostic view',o.name)
  bpy.data.objects.remove(o,do_unlink=True)
for key in ['D1','D2','P1','P2','T1','Ring1','Ring2']:
 o=bpy.data.objects[key]
 print(key,list(o.location),list(o.dimensions))
for n,k in enumerate(['s3_st5','s3_st8','anchor'],1):
 s.frame_set(min(n,2));cam=bpy.data.objects['CAM.'+k];s.camera=cam
 for o in list(bpy.data.objects):
  if o.name.startswith('s3_'):o.hide_render=True
 bpy.context.view_layer.update()
 def bounds(key):
  ob=bpy.data.objects[key]
  pts=[world_to_camera_view(s,cam,ob.matrix_world@v.co) for v in ob.data.vertices]
  return [round(fn(pt[0]*960 for pt in pts),1) for fn in [min,max]]
 rows[k]={key:bounds(key) for key in ('P1','D1','D2','Ring1','Ring2')}
 print(k,rows[k])
 if k!='anchor':
  s.render.filepath=str(p/(k+'.png'));bpy.ops.render.render(write_still=True)
(p/'measurement.json').write_text(json.dumps(rows,indent=2))

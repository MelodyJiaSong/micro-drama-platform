import bpy,sys,json
from mathutils import Vector as V
from pathlib import Path
w=Path(__file__).resolve().parent
for k in ['yuhang','yuhang_after']:
 bpy.ops.wm.open_mainfile(filepath=str(w/'m3'/(k+'_689.blend')))
 s=bpy.context.scene;rows=[]
 for o in list(s.objects):
  if o.library:continue
  if o.type in ['MESH','CURVE']:
   pts=[o.matrix_world@V(p)for p in o.bound_box];bounds=[round(fn(v[j]for v in pts),4) for fn in [min,max] for j in range(3)]
   x,y,z,a,b,c=bounds
   if z>3.59 or c<=0.018:continue
   if not(a>4.84 and b>-2.15 or x< -4.832 and y<-1.849):continue
  elif o.type=='LIGHT':bounds=[round(v,3)for v in o.location]
  elif 'lower'in o.name:bounds=[round(v,3)for v in o.location]
  else:continue
  rows.append((o.name,o.users_collection[0].name,bounds))
 (w/(k+'_down.json')).write_text(json.dumps(rows,ensure_ascii=False,indent=1),'utf8')
 print(k,len(rows),flush=True)


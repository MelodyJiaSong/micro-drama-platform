import bpy,sys,json,collections
from mathutils import Vector as V
from pathlib import Path
R=Path(__file__).resolve().parent
s=bpy.context.scene
def bbox(o):
 pts=[o.matrix_world@V(b) for b in o.bound_box]
 return [[round(fn(b[i]for b in pts),3)for i in range(3)]for fn in (min,max)]
rows=[]
for o in s.objects:
 if o.type in ('MESH','CURVE','SURFACE','LIGHT')and not o.hide_render:
  a,b=bbox(o)
  if o.type=='LIGHT' or (a[1]<-12 and b[1]>-34 and a[2]<6):
   rows.append([o.name,o.users_collection[0].name,a,b,list(o.location),o.data.energy if o.type=='LIGHT' else None,o.parent.name if o.parent else ''])
(R/'729/scan.json').write_text(json.dumps(rows,ensure_ascii=False),'utf8')
for g,count in collections.Counter(o[1] for o in rows).most_common():
 print(g,count,flush=True)
print('CUSTOM',list(s.keys()),flush=True)

import bpy, sys, json, collections
from pathlib import Path
from mathutils import Vector
folder=Path(__file__).resolve().parent / sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.open_mainfile(filepath=str(folder/'yuhang_689.blend'))
s=bpy.context.scene
record=[]
for o in s.objects:
 if o.type not in ('MESH','CURVE','SURFACE','LIGHT'):continue
 pts=[o.matrix_world@Vector(x)for x in o.bound_box]
 x,y,z,a,b,c=box=[round(f(p[i]for p in pts),3) for f in(min,max)for i in range(3)]
 if (y < -13.32 or b>6.24 or x< -14.76 or a>12.81 or c>9.4 or (a-x)>24 or o.type=='LIGHT'):
  record.append((o.name,[g.name for g in o.users_collection],o.type,box,[x.name if x else ''for x in o.data.materials]if o.type!='LIGHT'else[o.data.energy],o.hide_render,o.visible_camera,bool(o.library)))
print('outer',len(record));print(collections.Counter(d[1][0] for d in record))
(folder/'exterior_probe.json').write_text(json.dumps(record,ensure_ascii=False,indent=1),'utf8')


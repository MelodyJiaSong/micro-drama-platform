import sys
sys.dont_write_bytecode=True
import bpy,math,json
from pathlib import Path
from mathutils import Vector
src=Path(bpy.data.filepath); out=Path(sys.argv[-1])
r=json.loads((out/'blender.json').read_bytes())
s=bpy.context.scene
def bnd(o):
 from mathutils import Matrix
 assert o.parent is None,o.name
 M=Matrix.LocRotScale(o.location,o.rotation_quaternion if o.rotation_mode=='QUATERNION' else o.rotation_euler,o.scale)
 p=[M@Vector(b) for b in o.bound_box]
 return [[round(f(c),5) for c in zip(*p)] for f in [min,max]]
def summary(o):return [o.type,bnd(o),o.data.materials.keys() if hasattr(o.data,'materials') else [],[round(j,4) for j in o.location],[round(j,4) for j in o.matrix_world.translation]]
dummy=bpy.data.collections.get('clearwell · 跨水阶、池侧转身')
q={'mode':'world bounds by local TRS, parentless mesh','scene':s.name,'sha':r['sha'],'cast':{},'gates':{},'prop':{},'light':[]}
if dummy:
 for o in dummy.objects:q['cast'][o.name]=summary(o)
for k,v in r['gates'].items():
 objs=[bpy.data.objects.get(x[0]) for x in v[0]]
 left,right,beam=[bnd(o) for o in objs]
 center=tuple((left[1][i]+right[0][i])/2 for i in range(2))+(0,)
 floor=r['stand']['(5.6, 21.28, 0)' if k.startswith('东') else '(1.68, 26.32, 0)'][0][1][2]
 q['gates'][k]={'width':round(right[0][0]-left[1][0],5),'height':round(beam[0][2]-floor,5),'floor':floor,'beam':beam,'left':left,'right':right}
for o in s.objects:
 x,y,z=o.matrix_world.translation
 if o.type=='LIGHT' and -1<x<10 and 22<y<34:q['light'].append([o.name,[round(i,4) for i in (x,y,z)],o.data.type,o.data.energy])
 if 0<=x<=10 and 30.92<y<32.6 and .4<z<2.05 and o.type in ('MESH','CURVE','EMPTY') and o.parent is None:q['prop'][o.name]=summary(o)
(out/'cast.json').write_text(json.dumps(q,ensure_ascii=False,indent=1),encoding='utf8')
print('INSPECTED',s.name,len(q['cast']),len(q['prop']),list(q['cast'].items())[:2])


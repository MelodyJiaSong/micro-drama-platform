"""Inspect the actual skin and objects visible above the eaves with their world transforms."""
from pathlib import Path
import bpy,sys,math,collections
from mathutils import Vector as V
work=Path(__file__).resolve().parent;k='yuhang'
version=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.open_mainfile(filepath=str(work/version/(k+'_689.blend')))
s=bpy.context.scene;graph=bpy.context.evaluated_depsgraph_get()
for o in s.objects:
 if o.type not in ('MESH','CURVE') or o.hide_render:continue
 if o.name.startswith(('筒瓦','檐瓦面','排山'))and o.name.split('.')[-1]in ('筒瓦','排山','檐瓦面','001','126'):
  print('tile',o.name,o.location,[round(i,3) for i in o.data.polygons[0].normal] if o.type=='MESH' else o.data.bevel_depth,[mo.offset for mo in o.modifiers if mo.type=='SOLIDIFY'],flush=True)
boxes=collections.defaultdict(list)
def skin(x,y):
 a=(x+14.794)/28.088;b=abs(y+3.25)/10.16
 return 7.183+2.751*(1-b)**1.625+((2*a-1)**20)*.57*b*b
for orig in s.objects:
 if orig.type not in ('MESH','CURVE') or orig.hide_render:continue
 o=orig.evaluated_get(graph);name=o.name.split('.')[0]
 if name in ('筒瓦','板瓦','排山','檐瓦面','清水正脊','勾头'):continue
 vs=[o.matrix_world@V(t) for t in o.bound_box]
 if max(v.z for v in vs)<7.12:continue
 if o.type!='MESH': continue
 high=[]
 for q in o.data.vertices:
  x,y,z=o.matrix_world@q.co
  if not (-14.79<x<13.29 and -13.41<y<6.91):continue
  h=z-skin(x,y)
  if h>0:high.append((round(h,3),*[round(i,2)for i in (x,y,z)]))
 if high:boxes[name].append(max(high))
print({k:(len(v),max(v))for k,v in boxes.items()},flush=True)
for x in [-12.715,-8.45,-5.68,-3.20,.52,8.11]:
 print('TRACE',x,[(y,s.ray_cast(graph,V((x,y,15)),V((0,0,-1)))[4].name)for y in (-10,-7,-6,-5,-4,-1,2,4)])


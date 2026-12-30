from pathlib import Path
import sys
work=Path(__file__).resolve().parent;sys.path.insert(0,str(work))
from roomlib import *
for k in ['yuhang','yuhang_after']:
 bpy.ops.wm.open_mainfile(filepath=str(w/'m9'/(k+'_689.blend')))
 s=bpy.context.scene
 import collections
 q=collections.defaultdict(list)
 for o in s.objects:
  if o.type!='MESH':continue
  vs=[o.matrix_world@V(v) for v in o.bound_box]
  x,y,z,r,b,t=[round(h(v[i]for v in vs),3) for h in (min,max) for i in range(3)]
  if r>8.59 and x<10.66 and y<-1.81 and b>-6 and t>-.2 and z<3.0:
   q[o.name.split('.')[0]].append((x,y,z,r,b,t))
 for name,v in q.items():print('corridor',k,name,len(v),[fn(a[j%3+(j//3)*3] for a in v)for j,fn in enumerate([min]*3+[max]*3)],v[:2])

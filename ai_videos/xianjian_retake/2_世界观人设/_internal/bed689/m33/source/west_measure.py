from pathlib import Path
import sys,collections
work=Path(__file__).resolve().parent;sys.path.insert(0,str(work))
from setup_room import *
folder=w/sys.argv[sys.argv.index('--')+1]
for k in ['yuhang','yuhang_after']:
 bpy.ops.wm.open_mainfile(filepath=str(folder/(k+'_689.blend')))
 s=bpy.context.scene;hits=[];matrix=[];boundsAll=[];units=set()
 for o in s.objects:
  if o.library or o.type!='MESH':continue
  pts=[o.matrix_world@V(p)for p in o.bound_box]
  a,b,h,c,d,z=[round(f(p[i] for p in pts),4)for f in (min,max)for i in range(3)]
  row=[o.name,[a,b,h,c,d,z],o.users_collection[0].name,list(o.scale),o.data.materials[0].name if o.data.materials else '']
  if a<-2.4 and c>-5.5 and b<-3.01 and d>-5 and h<1.845 and z>.06:hits.append(row)
  if h<.03 and z>-.26 and abs(a-c)>.3 and abs(b-d)>.3:boundsAll.append(row)
  if o.name.split('.')[0]not in units:matrix.append(row);units.add(o.name.split('.')[0])
 save(folder/(k+'_where.json'),{'matches':hits,'ground':boundsAll,'types':matrix})
 print(k,len(hits),len(boundsAll),flush=True)


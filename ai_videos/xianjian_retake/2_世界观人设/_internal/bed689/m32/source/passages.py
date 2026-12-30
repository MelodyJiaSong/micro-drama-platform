from pathlib import Path
import sys,collections
work=Path(__file__).resolve().parent;sys.path.insert(0,str(work))
from setup_room import *
folder=w/sys.argv[sys.argv.index('--')+1]
k='yuhang';bpy.ops.wm.open_mainfile(filepath=str(folder/(k+'_689.blend')))
s=bpy.context.scene
for o in s.objects:
 if o.library or o.type!='MESH' or not o.name.startswith('大堂 · 账册门灯'):continue
 bm=bmesh.new();bm.from_mesh(o.data)
 pool=set(bm.verts);a=[]
 while pool:
  start=pool.pop();workset=[start];chunk=[start]
  while workset:
   v=workset.pop()
   for e in v.link_edges:
    u=e.other_vert(v)
    if u in pool:pool.remove(u);workset.append(u);chunk.append(u)
  pts=[o.matrix_world@v.co for v in chunk]
  xyz=sum(pts,V((0,0,0)))/len(pts)
  if xyz.z<1.715 and abs(xyz.x)>3.82 and abs(xyz.x)<4.92:
   a.append([tuple(round(v,3)for v in xyz),tuple(round(max(v[i] for v in pts)-min(v[i]for v in pts),2) for i in range(3)),len(pts)])
 if a:print(o.name,len(a),a[:12],flush=True)
 bm.free()


from pathlib import Path
import sys,math
V=Path(__file__).resolve().parent;sys.path.insert(0,str(V))
from sitprobe import *
import bmesh
for pl in sys.argv[sys.argv.index('--')+1:]:
 s,base,file,record=opening(pl)
 result={}
 for name in record['anchors']:
  ob=s.objects[name];mw=ob.matrix_world
  if ob.type!='MESH':continue
  me=bmesh.new();me.from_mesh(ob.data);allc=set(me.verts);connected=[]
  while len(allc):
   v=allc.pop();stack=[v];points=[v]
   while stack:
    v=stack.pop()
    for e in v.link_edges:
     q=e.other_vert(v)
     if q in allc:points.append(q);allc.remove(q);stack.append(q)
   pts=np.array([mw@v.co for v in points])
   connected.append([len(points),*np.round(.5*(pts.min(0)+pts.max(0)),3).tolist(),*np.round(pts.max(0)-pts.min(0),3).tolist()])
  me.free()
  result[name]=[ob.location[:],ob.scale[:],ob.rotation_euler[:],len(connected),connected]
 save(V/'retake'/(pl+'_parts.json'),result)
 print(pl,'anchors',len(result))

from pathlib import Path
import sys,json,hashlib
sys.dont_write_bytecode=True
import bpy,math
from mathutils.bvhtree import BVHTree
from mathutils import Vector
d=Path(sys.argv[-1])
o=json.loads((d/'blender.json').read_bytes())
S=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
verts=[]; faces=[]; names=[]
for k,v in o['objectsLocal'].items():
 lo,hi=v[0]
 if lo[1]>33 or hi[1]<29.9 or hi[0]<.45 or lo[0]>7.9 or lo[2]>2.5 or hi[2]<-.06:continue
 ob=S.objects[k]
 if not ob.visible_get() or ob.hide_render or '替身' in str(v):continue
 eo=ob.evaluated_get(dg);base=len(verts)
 verts.extend(eo.matrix_world@q.co for q in eo.data.vertices)
 faces.extend([base+h for h in f.vertices]for f in eo.data.polygons)
 names.extend([k]*len(eo.data.polygons))
b=BVHTree.FromPolygons(verts,faces)
def hit(x,y,z,dx,dy,dz):
 t=Vector((dx,dy,dz)); h=b.ray_cast(Vector((x,y,z)),t.normalized(),t.length)
 return (names[h[2]],[round(q,6) for q in h[0]]) if h[0] is not None else None
def static(x,y,r):
 f=hit(x,y,.39,0,0,-.6); z=f[1][2]
 contacts=[]
 for dh in [.24,.65,.95,1.12,1.15,1.24,1.34,1.55,1.65,1.74]:
  for i in range(32):
   a=i*math.pi/16
   q=hit(x,y,z+dh,r*math.cos(a),r*math.sin(a),0)
   if q:contacts.append(q[0])
 return [f[0],z,sorted(set(contacts))]
result={'sha':o['sha'],'standing':{},'approach':{},'traverse':{},'cams':[]}
for x,y in [(4.844,31.646),(4.844,31.69),(4.844,31.705),(4.284,31.871),(4.284,31.75),(6.599,31.79),(1.680,31.79),(4.276,31.241)]:
 result['standing'][str((x,y))]=static(x,y,.32)
for y in [31.86,31.865,31.87,31.885,31.90]:
 tt=[]; pts=[]
 for i in range(122):
  x=1.68+i*.041
  st=static(x,y,.237)
  if st[-1]:tt.append([x,st[-1]])
  pts.append(st[1])
 result['traverse'][str(y)]=[len(pts),min(pts),max(pts),len(tt),tt[:3],max(abs(a-b)for a,b in zip(pts,pts[1:]))]
if o['scene']=='shuiyue_cut':
 for x,y,h in [(4.844,31.69,1.411),(4.844,31.69,1.427),(4.844,31.69,1.925)]:
  result['approach'][str((x,y,h))]=hit(x,y,h,0,.65,0)
 for y in [32.104,31.88]:
  result['cams'].append([y,hit(4.284,y,1.773,0,.32,0),hit(4.284,y,1.773,-.53,-5.504,-.668)])
(d/'passage.json').write_text(json.dumps(result,ensure_ascii=False,indent=1),encoding='utf-8')
print(result)


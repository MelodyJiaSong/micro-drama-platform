"""按各控制器父子关系核验开合扫掠，保留实际接触对。"""
import bpy,sys,json,math,hashlib
from pathlib import Path
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parent
ver,k=sys.argv[sys.argv.index('--')+1:]
m=R/ver
def sha(f):
 with f.open('rb')as h:return hashlib.file_digest(h,'sha256').hexdigest()
file=m/(k+'_689.blend')
bpy.ops.wm.open_mainfile(filepath=str(file),use_scripts=False)
s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
if ver=='m41' and not (m/(k+'_daylight.json')).exists():
 profile=dict(project=sha(file),controls=json.loads((R/'m39'/(k+'_rooms.json')).read_bytes())[1])
else:
 profile=json.loads((m/(k+'_daylight.json')).read_bytes());assert profile['project']==sha(file)
controls={n:r for room in profile['controls'].values() for n,r in room.items()}
for name in ('西舍 · 南扇','西舍 · 北扇'):
 o=s.objects[name];controls[name]=[list(o.location),2,o['极限']]
def meshes():
 for o in s.objects:
  if o.type not in ('MESH','CURVE','SURFACE') or o.hide_render or o.hide_viewport:continue
  obj=o.evaluated_get(dg);mx=obj.matrix_world
  pts=[mx@V(p)for p in obj.bound_box]
  lo=[min(p[i]for p in pts)for i in range(3)];hi=[max(p[i]for p in pts)for i in range(3)]
  if hi[0]<-15 or lo[0]>-1.55 or lo[2]>2.67 or hi[2]<0 or hi[1]<-20.5 or lo[1]>6.51 or (hi[1]<-3.2 and lo[1]>-16.2):continue
  mesh=obj.to_mesh()
  try:
   yield o.name,(o.parent.name if o.parent else ''),lo,hi,[mx@p.co for p in mesh.vertices],[tuple(f.vertices)for f in mesh.loop_triangles]
  finally:obj.to_mesh_clear()
items=list(meshes())
out=dict(project=profile['project'],program=sha(Path(__file__)),units='m, radians',components={},scope='相邻固定网格与单件活动网格表面三角形逐姿求交。其他机构保持默认位，不涵盖同时开启和软体接触响应。')
for ctrl,(orig,axis,end) in controls.items():
 o=s.objects[ctrl];moving=[q for q in items if q[1]==ctrl]
 assert moving,ctrl
 if axis==2:
  start=o.rotation_euler.z
  target=0 if abs(start)>.01 else end
  transforms=[Matrix.Translation(V(orig))@Matrix.Rotation((target-start)*i/48,4,'Z')@Matrix.Translation(-V(orig)) for i in range(49)]
 else:
  start=0;target=end
  transforms=[Matrix.Translation(V((1 if axis==0 else 0,1 if axis==1 else 0,0))*(end*i/36))for i in range(37)]
 verts=[];faces=[];names=[]
 for name,_,_,_,points,tris in moving:
  n=len(verts);verts.extend(points);faces.extend(tuple(i+n for i in t)for t in tris);names.extend([name]*len(tris))
 pts=[t@p for t in transforms for p in [V((x,y,z))for x in (min(v.x for v in verts),max(v.x for v in verts))for y in (min(v.y for v in verts),max(v.y for v in verts))for z in (min(v.z for v in verts),max(v.z for v in verts))]]
 low=[min(p[i]for p in pts)-.015 for i in range(3)];high=[max(p[i]for p in pts)+.015 for i in range(3)]
 fixed=[];tri=[];tags=[]
 for n,parent,lo,hi,p,fs in items:
  if parent==ctrl or any(a>b or x>y for a,b,x,y in zip(lo,high,low,hi)):continue
  offset=len(fixed);fixed.extend(p);tri.extend(tuple(i+offset for i in t)for t in fs);tags.extend([n]*len(fs))
 tree=BVHTree.FromPolygons(fixed,tri,all_triangles=True)
 hits={}
 for i,t in enumerate(transforms):
  mesh=BVHTree.FromPolygons([t@v for v in verts],faces,all_triangles=True)
  pairs={names[j]+' × '+tags[l]for j,l in mesh.overlap(tree)}
  for name in sorted(pairs):hits.setdefault(name,[]).append(i)
 row=dict(origin=orig,axis=axis,start=start,end=target,moving=len(moving),static=len(set(tags)),samples=len(transforms),hits=hits)
 print(ctrl,len(moving),len(hits),list(hits)[:4],flush=True)
 out['components'][ctrl]=row
(m/(k+'_sweep729.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2),'utf8')

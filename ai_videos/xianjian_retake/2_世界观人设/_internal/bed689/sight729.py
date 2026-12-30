"""院落的镜头选择。只读取同一场景三角网，用射线测量实际遮挡。"""
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import sys,bpy,json,math,hashlib
R=Path(__file__).resolve().parent
v=sys.argv[sys.argv.index('--')+1]
d=R/v;file=d/'yuhang_689.blend'
bpy.ops.wm.open_mainfile(filepath=str(file),use_scripts=False)
s=bpy.context.scene;bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
verts=[];faces=[];names=[]
for o in s.objects:
 if o.type not in ('MESH','CURVE','SURFACE')or o.hide_render:continue
 ob=o.evaluated_get(dg);mx=ob.matrix_world
 pts=[mx@V(pt)for pt in ob.bound_box]
 if any(min(q[i]for q in pts)>hi or max(q[i]for q in pts)<lo for i,(lo,hi)in enumerate([(-10,16),(-35,-12.71),(.02,16)])):continue
 mesh=ob.to_mesh()
 try:
  a=len(verts);verts.extend(mx@u.co for u in mesh.vertices)
  for face in mesh.loop_triangles:faces.append(tuple(a+i for i in face.vertices));names.append(o.name)
 finally:ob.to_mesh_clear()
print('BVH',len(names),s.objects['inn_wide'].data.sensor_width,flush=True)
t=BVHTree.FromPolygons(verts,faces,all_triangles=True)
del verts,faces
def test(p,tag):
 q=targets[tag];direction=q-p
 loc,n,i,dist=t.ray_cast(p,direction.normalized(),direction.length-.115)
 return names[i] if loc is not None else ''
targets={k:V(xyz)for k,xyz in dict(plaque=(3.4,-13.08,3.1),door=(3.4,-13.14,1.35),sill=(3.4,-13.21,.13),well=(7.52,-20.73,1.03),handle=(7.80,-20.09,1.43),blue=(6.12,-21.631,.52),ochre=(9.1,-19.751,.52),shed=(-8.16,-18.238,1.56),eave=(-7.66,-18.24,3.27),corner=(-8.115,-21.01,1.7),left=(-5.4,-13.45,6.76),right=(10.942,-13.46,6.81),lane=(-2.4,-26.61,1.25),far=(3.4,-26.49,1.718),cloth=(1.2,-24.91,1.512)).items()}
def lens(eye,names,aims,start,end):
 aspect=16/9;best=None
 for a in aims:
  p=V(a);matrix=(p-eye).to_track_quat('-Z','Y').inverted()
  pts=[matrix@(targets[k]-eye)for k in names]
  if max(q.z for q in pts)>-.3:continue
  mx=max(abs(q.x/q.z)for q in pts)
  my=max(abs(q.y/q.z)for q in pts)*aspect
  f=min(end,16.4/max(mx,my))
  if f<start:continue
  if best is None or f>best[1]:best=[a,f]
 return best
rows=[]
for x in [5.3,6.4,7.4,8.3,9.4,10.3,11.4,12.5,13.6,14.7]:
 for y in [-23.3,-24.1,-25.4,-26.6,-27.5,-28.25,-29.5,-30.25,-32.3,-34.4]:
  for z in [5.47,6.73,7.87,9.24,10.56,12.18,14.32,16.5,18.68,20.2]:
   p=V((x,y,z))
   occ={k:test(p,k)for k in list(targets)[:12]}
   if any(occ[k] for k in ['well','door','plaque','blue']):continue
   good=len(occ)-sum(bool(q)for q in occ.values())
   n=lens(p,occ,((a,b,c) for a in (-1.3,-.5,.4,1.2,2,3.1,4.3)for b in (-19.8,-18.8,-17.5,-16.32,-15.5)for c in (1.5,2.22,3.33,4.44)),14,28)
   if not n:continue
   score=good-.76*bool(occ['shed'])-.52*bool(occ['ochre'])-.2*abs((x-3.4)/(-y-12.5)-.55)+.041*n[1]-.06*abs(z-10)
   rows.append(dict(score=round(score,3),eye=(x,y,z),aim=n[0],lens=round(n[1],3),occluded={k:z for k,z in occ.items()if z}))
rows.sort(key=lambda r:-r['score'])
print(len(rows),rows[:5],flush=True)
dest=d/'diagnostics/scene_sight.json';dest.parent.mkdir(exist_ok=True)
dest.write_text(json.dumps(dict(source=hashlib.sha256(file.read_bytes()).hexdigest(),program=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),points={k:list(v)for k,v in targets.items()},rows=rows),ensure_ascii=False,indent=2),'utf8')

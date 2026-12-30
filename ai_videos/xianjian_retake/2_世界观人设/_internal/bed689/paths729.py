"""按新井位、西舍门、厨房侧廊和梯后过道补跑静姿。"""
import sys,math,json
from pathlib import Path
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R))
import actors692 as actors,entryTurn701 as link
from through import *
base=actors.scenarios
def scenarios():
 data=base()
 data['inn']=[q for q in data['inn'] if q[0] in ('从正门直向对街','院中穿过巷口')]
 def sample(label,points):
  for p,q in zip(points,points[1:]):
   a=math.atan2(q[1]-p[1],q[0]-p[0]);n=math.ceil(math.dist(p,q)/.056)
   for j in range(n+1):
    v=[x+(y-x)*j/n for x,y in zip(p,q)]
    data['inn'].append((label,'走位',*v,0,a,.647*math.sin(j*.681)if 0<j<n else 0))
   for j in range(36):data['inn'].append((label,'回身',*q,0,a+j*math.pi/18,0))
 sample('门石至西舍',[(3.4,-13.65),(1.36,-16.486),(-.46,-18.978),(-3.57,-18.92),(-7.22,-18.238)])
 sample('西舍经井至东墙',[(-7.22,-18.238),(-4.53,-18.92),(3.8,-18.05),(7.03,-18.601),(9.525,-18.668),(10.321,-17.42)])
 sample('门前至井两侧',[(3.40,-14),(4.85,-20.911),(5.067,-22.408),(7.52,-22.408),(9.898,-22.408),(9.95,-20.16)])
 sample('从井东经晾衣架回门',[(9.95,-20.16),(9.934,-23.47),(3.4,-23.47),(1.24,-23.713),(3.4,-20.12),(3.4,-13.66)])
 data.update(link.generate())
 return data
def local(s,exterior=False):
 dg=bpy.context.evaluated_depsgraph_get();verts=[];faces=[];names=[]
 for o in s.objects:
  if o.type not in ('MESH','CURVE','SURFACE')or o.hide_render or o.hide_viewport:continue
  ob=o.evaluated_get(dg);mx=ob.matrix_world
  pts=[mx@V(pt)for pt in ob.bound_box]
  if any(min(q[i]for q in pts)>hi or max(q[i]for q in pts)<lo for i,(lo,hi)in enumerate([(-18,14),(-68,7),(-.5,6.36)])):continue
  mesh=ob.to_mesh()
  try:
   a=len(verts);verts.extend(mx@v.co for v in mesh.vertices)
   for face in mesh.loop_triangles:faces.append(tuple(a+i for i in face.vertices));names.append(o.name)
  finally:ob.to_mesh_clear()
 print('BVH',len(names),flush=True)
 return BVHTree.FromPolygons(verts,faces,all_triangles=True),names
if __name__=='__main__':
 ver,k,*cards=sys.argv[sys.argv.index('--')+1:]
 actors.world=local;actors.scenarios=scenarios
 dest=R/ver
 def record(path,values):
  values['routes729']=digest(Path(__file__))
  if path.exists()and json.loads(path.read_bytes())!=values:
   backup=dest/'traces';backup.mkdir(exist_ok=True)
   archive=backup/(path.stem+'_'+digest(path)[:12]+'.json')
   if not archive.exists():archive.write_bytes(path.read_bytes())
  path.write_text(json.dumps(values,ensure_ascii=False,indent=2),'utf8')
 actors.save=record
 actors.evaluate(ver,k,cards or ['inn','linklower','linkannex','lower','annex','hall','loft','kitchen','west','middle','bed','store','branch'])

"""Geometric fit check through the shaft. Staged standing, hold, rotation and egress envelopes.
No load, friction, dynamics or hand choreography is inferred from these geometric samples.
"""
from pathlib import Path
import sys
work=Path(__file__).resolve().parent;sys.path.insert(0,str(work))
from setup_room import *
from mathutils.bvhtree import BVHTree
from math import ceil
version=sys.argv[sys.argv.index('--')+1];folder=w/version
def cage(s):
 eg=bpy.context.evaluated_depsgraph_get();v=[];faces=[];names=[]
 for orig in s.objects:
  if orig.type not in ('MESH','CURVE','SURFACE')or orig.hide_render or orig.hide_viewport:continue
  o=orig.evaluated_get(eg);mat=o.matrix_world
  box=[mat@V(p)-BASE for p in o.bound_box]
  if any(max(pt[j] for pt in box)<lo or min(pt[j] for pt in box)>hi for j,(lo,hi) in enumerate(((1.84,3.76),(4.016,6.69),(-2.62,2.22)))):continue
  m=o.to_mesh()
  try:
   base=len(v);v.extend(mat@u.co-BASE for u in m.vertices)
   for tri in m.loop_triangles:faces.append(tuple(base+i for i in tri.vertices));names.append(orig.name)
  finally:o.to_mesh_clear()
 return BVHTree.FromPolygons(v,faces,all_triangles=True),names
def assess(k):
 file=folder/(k+'_689.blend')
 bpy.ops.wm.open_mainfile(filepath=str(file))
 s=bpy.context.scene;h=s.objects['暗板 · 提起（X 轴 −88°）']
 h.rotation_euler.x=radians(-88);bpy.context.view_layer.update()
 tree,names=cage(s)
 n=0;bad=[];closest={};by={};phases={}
 # median-size adult staging envelope. Thick sleeves included. Numerical tolerances in metres.
 def sample(stage,key,at,r):
  nonlocal n
  n+=1;by[key]=by.get(key,0)+1;phases[stage]=phases.get(stage,0)+1
  q,normal,idx,d=tree.find_nearest(at)
  margin=round(d-r,5)
  if key not in closest or margin<closest[key][0]:
   closest[key]=[margin,names[idx],stage,[round(v,4)for v in at]]
  if margin<-.0015:bad.append([margin,names[idx],stage,key,list(at)])
 def sweep(stage,key,a,b,r):
  a,b=V(a),V(b);N=max(1,ceil((a-b).length/.015))
  for i in range(N+1):sample(stage,key,a.lerp(b,i/N),r)
 def upper(stage,p,theta,lean=(0,0,0)):
  lean=V(lean);front=V((cos(theta),sin(theta),0));side=V((front.y,-front.x,0))
  hip=p;chest=hip+V((0,0,.311))+lean*.56
  shoulder=hip+V((0,0,.500))+lean
  head=shoulder+V((0,0,.211))+front*.033+lean*.21
  sweep(stage,'骨盆',hip-side*.088,hip+side*.088,.123)
  sweep(stage,'躯干',hip,chest,.147)
  sweep(stage,'胸背',chest,shoulder,.155)
  sweep(stage,'着衣肩宽',shoulder-side*.18,shoulder+side*.18,.097)
  sweep(stage,'颈部',shoulder,head,.085);sample(stage,'头部',head,.128)
  # bent arms remain close to the body during turning
  for hand in (-1,1):
   elbow=chest+side*.209*hand+front*.087
   sweep(stage,'袖管',shoulder+side*.18*hand,elbow,.075)
  return shoulder,side
 support=V((2.555,5.414,-2.2725))
 route=[('柴垛站稳',V((2.588,5.46,-1.343)),2.04,V((0,0,0))),
        ('靠近竖杆',V((2.705,5.621,-1.139)),2.236,V((-.052,.04,-.016))),
        ('竖向净空',V((2.742,5.651,-.61)),2.356,V((-.031,.034,-.013))),
        ('上身通过',V((2.755,5.654,-.18)),2.356,V((-.043,.049,-.014))),
        ('收肘转身',V((2.763,5.645,.14)),3.303,V((0,-.05,-.022))),
        ('面向床前',V((2.758,5.549,.284)),4.712,V((0,-.175,-.059))),
        ('跨南边沿',V((2.752,5.213,.434)),4.712,V((0,-.233,-.082))),
        ('上层落脚',V((2.779,4.847,.642)),4.712,V((0,-.153,-.065))),
        ('站直',V((2.779,4.749,.929)),4.712,V((0,0,0)))]
 poses=0
 for ii in range(len(route)-1):
  name,p0,ang0,ln0=route[ii];tag,p1,ang1,ln1=route[ii+1]
  N=max(2,ceil(max((p1-p0).length/.019,abs(ang1-ang0)/radians(2))))
  for i in range(N+1):
   poses+=1
   t=i/N;theta=ang0+(ang1-ang0)*t
   top,side=upper(tag,p0.lerp(p1,t),theta,ln0.lerp(ln1,t))
 # Separate foot and knee paths: the thickness at the lip is explicitly checked.
 for sign in (-1,1):
  x=2.752+sign*.107
  ft=[(2.559+.032*sign,5.412+sign*.118,-2.19),(2.597+sign*.084,5.68,-2.017),
      (2.667+sign*.106,5.706,-1.04),(x,5.65,-.32),(x,5.503,.114),
      (x,5.202,.157),(x,4.814,.087)]
  for a,b in zip(ft,ft[1:]):sweep('腿部过口','靴筒',a,b,.079)
  knee=[(2.644+.116*sign,5.554,-1.704),(2.652+.11*sign,5.705,-.718),(x,5.631,-.306),(x,5.495,.24),(x,5.064,.317),(x,4.702,.519)]
  for a,b in zip(knee,knee[1:]):sweep('腿部过口','屈膝',a,b,.107)
 # floor at the start and at the exit. Distinct samples beneath toe and heel.
 soles=[]
 for point in [support,V((2.779,4.749,0))]:
  for dx in (-.089,.089):
   for dy in (-.113,.113):
    pos=point+V((dx,dy,.16));hit,normal,idx,dist=tree.ray_cast(pos,V((0,0,-1)),.4)
    ok=dist is not None and abs(dist-.16)<.023
    soles.append([names[idx]if idx is not None else None,dist,ok])
    if not ok:bad.append([0,'没有承托',list(pos)])
 # Check a feasible reach to the near side of the pole and the lid, not grip strength.
 pole=s.objects['卧 · 独杆'];anchor=pole.matrix_world.translation-BASE
 targets=[V((anchor.x+.05,anchor.y-.019,z))for z in(-.89,-.633,-.436,-.213)]
 shoulder=V((2.679,5.657,-.644))
 reach=[round((u-shoulder).length,5)for u in targets+[V((2.614,5.455,-.056))]]
 if max(reach)>.708:bad.append([max(reach),'臂展'])
 report=dict(version='shaft-envelope/v1',instance=k,project=digest(file),shoulderWidth=.554,totalHeight=1.768,poses=poses,samples=n,by=by,phases=phases,nearest=closest,landing=soles,reach=reach,contactErrors=len(bad),examples=bad[:8],limits='姿势和肢段分别做空间包络抽检，未验证连续人体动力、抓握、摩擦、木杆强度或现场表演。')
 save(folder/(k+'_clearance.json'),report)
 print('过口净空',k,poses,n,len(bad),bad[:2],flush=True)
 return not bad
results=[assess(k)for k in ('yuhang','yuhang_after')]
assert all(results)


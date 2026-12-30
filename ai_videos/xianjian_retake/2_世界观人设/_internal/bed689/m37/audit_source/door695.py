"""Check both usable faces of the bedroom door. Reopen the serialized project, no resave."""
from pathlib import Path
import sys, hashlib, math, json, bpy
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
work=Path(__file__).parent
sys.path.insert(0,str(work))
from roomlib import digest,save
v,k=sys.argv[sys.argv.index('--')+1:]
d=work/v; project=d/(k+'_689.blend')
bpy.ops.wm.open_mainfile(filepath=str(project))
scene=bpy.context.scene
axis=[scene.objects['卧 · 开门 · '+side+'扇'] for side in '西东']
assert all(abs(o.rotation_euler.z-math.radians(o['门开角']))<1e-5 for o in axis)
hinges=[list(o.location)for o in axis];groups=[[],[],[]];caps=[]
def geometry(o):
 a=o.matrix_world
 return ([a@p.co for p in o.data.vertices],[tuple(face.vertices) for face in o.data.polygons],o.name)
for o in scene.objects:
 if o.type!='MESH' or o.hide_render or o.hide_viewport:continue
 box=[o.matrix_world@V(p) for p in o.bound_box]
 if any(max(p[j] for p in box)<lo or min(p[j] for p in box)>hi for j,(lo,hi) in enumerate(((6.025,9.496),(-2.07,-.045),(3.599,5.997)))):continue
 if o.parent in axis:
  if o.name.startswith('卧 · 铜门耳'):continue
  groups[axis.index(o.parent)+1].append(geometry(o))
 elif not o.name.startswith(('卧 · 门合页','卧 · 轴钉')):
  groups[0].append(geometry(o))
def mesh(items):
 pts=[];faces=[];names=[]
 for a,b,n in items:
  off=len(pts);pts.extend(a);faces.extend(tuple(off+t for t in q) for q in b);names.extend(n if isinstance(n,list) else [n]*len(b))
 return pts,faces,names
def tree(pts,faces):
 return BVHTree.FromPolygons(pts,faces)
sets=[mesh(q)for q in groups]
fixed=tree(*sets[0][:2])
counts=[len(q)for q in groups]
def pose(j,a):
 p=V(hinges[j])
 m=Matrix.Translation(p)@Matrix.Rotation(math.radians((a-172)*(-1 if j==0 else 1)),4,'Z')@Matrix.Translation(-p)
 pts,faces,names=sets[j+1]
 return [m@pt for pt in pts],faces,names
traces=[];crashes=[]
for angle in range(173):
 current=[pose(j,angle)for j in (0,1)];leaves=[tree(*u[:2])for u in current]
 count=[0,0,0]
 for i,t in enumerate(leaves+[leaves[0]]):
  hits=t.overlap(fixed if i!=2 else leaves[1]);count[i]=len(hits)
  if hits and len(crashes)<6:
   crashes.append((angle,i,sorted(set((current[i%2][2][li],sets[2 if i==2 else 0][2][ri]) for li,ri in hits))[:5]))
 traces.append([angle,*count])
# Rays between the inside edge of the guardrail and the nearest obstacle on the north side.
# Account for the protruding handles as well as posts and the handrail cap.
def widths(deg):
 objects=groups[0]+[pose(i,deg)for i in (0,1)]
 all_geo=mesh(objects);T=tree(*all_geo[:2]);items=[]
 for i in range(297):
  x=6.27+i*.01
  pos=V((x,-1.335,4.465))
  def limit(j):
   rows=[]
   for z in (.17,.347,.642,.86,.88,.944,.963,1.041,1.117,1.283,1.452,1.742):
    pos.z=3.6+z
    a,_,idx,dist=T.ray_cast(pos,V((0,j,0)),1.25)
    if a and idx is not None:rows.append((dist,a.y,all_geo[2][idx]))
   return min(rows) if rows else (1.25,-1.335+j*1.25,'')
  s=limit(-1);n=limit(1)
  items.append([round(x,5),round(s[1],5),round(n[1],5),round(n[1]-s[1],5),s[2],n[2]])
 return items
strip=widths(172); mid=widths(90)
angles=[o['门开角']for o in axis]
data=dict(project=digest(project),layout=digest(d/(k+'_layout.json')),program=digest(Path(__file__)),instance=k,axes=hinges,angles=angles,groups=counts,sweep=traces,contacts=crashes,aisle=strip,swing=mid,
 scope='接触按木扇及门扣的未倒角网格，排除铰链本体。北廊横向取 297 条剖面，每条按 12 种高度量取门扇、门枋与扶手之间的最小净宽。通行只使用全开状态。')
save(d/(k+'_leaves.json'),data)
print('DOOR',counts,angles,'MIN',min(strip,key=lambda a:a[3]),'AT90',min(mid,key=lambda a:a[3]),'CONTACT',crashes,flush=True)
assert min(counts)>12 and not crashes and min(a[3]for a in strip)>.89


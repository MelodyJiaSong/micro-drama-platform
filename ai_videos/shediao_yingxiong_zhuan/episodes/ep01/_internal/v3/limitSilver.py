"""从保存的行贿戏工程中重取四只手的实际变形网格，检查交接。距离为米，未计入运动模糊。"""
from pathlib import Path
import bpy, sys, numpy as np,hashlib,json
from mathutils.bvhtree import BVHTree
from mathutils import Vector
V=Path(__file__).resolve().parent
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
art=sys.argv[-1]
p=V/'portraiture/deal'/art
src=p/'deal_近景.blend'
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False)
s=bpy.context.scene;O=s.objects
hands=[O['接触掌_%02d_silver_%d'%(k,j)]for k in (8,9) for j in (0,1)]
def hand(o):return next(c for c in o.children if c.name.startswith('掌骨与皮肤'))
def points(o,D):
 v=o.evaluated_get(D);vs=v.data.vertices
 q=np.empty((len(vs),3),'f');vs.foreach_get('co',q.ravel())
 M=np.array(v.matrix_world)
 return q@M[:3,:3].T+M[:3,3]
tray=O['私银 · 交接盘']
s.frame_set(1);dg=bpy.context.evaluated_depsgraph_get()
p0=Vector(tray.matrix_world.translation)
win=[o for o in O if o.name.startswith(('银宝','银戳'))]
def shape(rows):
 verts=[];faces=[]
 for o in rows:
  i=o.evaluated_get(dg);q=points(o,dg)
  faces.extend([tuple(k+len(verts)for k in poly.vertices) for poly in i.data.polygons]);verts.extend((q-np.array(p0)).tolist())
 return BVHTree.FromPolygons(verts,faces)
silver=shape(win)
def calc(h):
 d=1;cnt=0
 for i in h[(np.abs(h[:,0])<.108)&(np.abs(h[:,1])<.085)&(h[:,2]<.079)]:
  loc,n,idx,g=silver.find_nearest(i)
  if loc is not None:
   if n.dot(Vector(i)-loc)<0:g=-g
   d=min(d,g)
 return d
def overlaps(n,d):
 ev=hand(hands[n]).evaluated_get(dg)
 poly=[p.vertices[:]for p in ev.data.polygons]
 actor=BVHTree.FromPolygons(d.tolist(),poly)
 return len(silver.overlap(actor))
def edge(h):
 x,y,z=h.T
 sides=[]
 for a,b in ((abs(x)-.118,abs(y)-.088),(abs(y)-.089,abs(x)-.122)):
  da=np.abs(a)-.004
  for half,at in [(.013,.021),(.0011,.035)]:
   c=np.stack((da,b,np.abs(z-at)-half))
   sides.append(np.linalg.norm(c.clip(min=0),axis=0)+np.minimum(c.max(axis=0),0))
 return min(np.min(v)for v in sides)

solutions=[]
for i in range(139,153):
 s.frame_set(i)
 d=points(hand(hands[2]),dg)-np.array(tray.matrix_world.translation)
 a=-.001;b=.018
 if not overlaps(2,d):continue
 for _ in range(19):
  mid=(a+b)*.5
  test=d+np.array([0.,0.,mid])
  if overlaps(2,test):a=mid
  else:b=mid
 solutions.append([i,round(b,8)])
 print(i,b,'maxZ',d[:,2].max(),flush=True)
print(solutions)
(V/'retake/limitSilver.json').write_text(json.dumps(solutions))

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
records=[];hits=[]
for i in range(1,s.frame_end+1):
 s.frame_set(i)
 t=np.array(tray.matrix_world.translation)
 r=[]
 for n,h in enumerate(hands):
  q=points(hand(h),dg);x,y,z=q.T
  d=q-t
  surface=np.min(np.where((abs(x)<.36)&(abs(y-.06)<.588),z-.7275,1))
  paper=np.min(np.where((abs(x-.004)<.1155)&(abs(y+.103)<.1605),z-.73279,1))
  dot=q[z.argmin()]
  flag=bool(np.any((np.abs(d[:,0])<.11)&(np.abs(d[:,1])<.081)&(d[:,2]<.079)))
  sil=calc(d)if flag else 1.
  if flag:
   over=overlaps(n,d)
   if over:hits.append((i,n,over))
  r.append([surface,paper,edge(d),sil,*dot,*t,*np.array(h.matrix_world.translation)])
 records.append(r)
m=np.array(records);m*=1e3
dest=V/'qc/compares/deal';dest.mkdir(exist_ok=True,parents=True)
np.save(dest/('contact-'+art+'.npy'),m)
def rng(i,a,b,c):return [round(v,4)for v in map(float,(m[a-1:b,i,c].min(),m[a-1:b,i,c].max()))]
for i in range(4):
 print(i,'desk paper edge cash',np.round(m[:,i,:4].min(0),5),m[:,i,:4].argmin(0)+1,'edge',rng(i,3 if i<2 else 442,29 if i<2 else 458,2))
print('BVH交叠',len(hits),hits[:8]);print('cash',[round(float(x),4)for x in m[141:148,2,3]],'finger',np.round(m[[112,115,124,125],2,4:7],4))
v=dict(digest=sha(src),tracking=sha(dest/('contact-'+art+'.npy')),frames=len(m),nHands=4,meshIntersection=hits,description='按毫米测量细分后每帧四掌。桌纸为上平面，盘沿为未倒角木胎与铜口盒。抽样点至银锭三角网的有向距离受法线方向影响。未覆盖全部衣袖及自相交。',desk_min=float(m[:,:,0].min()),paper_min=float(m[:,:,1].min()),pushed=[rng(i,3,29,2)for i in (0,1)],pulled=[rng(i,442,458,2)for i in (2,3)],silver=[float(x)for x in m[143:147,2,3]],tap=m[[113,125],2,4:7].tolist())
(dest/('交银网格-'+art+'.json')).write_text(json.dumps(v,ensure_ascii=False,indent=2),'utf8')

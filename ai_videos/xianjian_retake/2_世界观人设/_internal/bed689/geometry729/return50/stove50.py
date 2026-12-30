"""Independent high detail static stove / wall / passage examination. Does not save the project or render."""
from pathlib import Path
import sys,json,hashlib,math,bpy
from mathutils import Vector as V,Matrix
from mathutils.bvhtree import BVHTree
from math import sin,cos,pi
W=Path(__file__).resolve().parent; B=W.parent.parent; T=B/'m50'
sys.dont_write_bytecode=True
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p):return json.loads(p.read_bytes())
def vec(v):return [round(x,6)for x in v]
def key(n,i):return n+('.%03d'%i if i else '')
fname=T/'yuhang_689.blend'
report=dict(project=sha(fname),layout=sha(T/'yuhang_layout.json'),program=sha(Path(__file__)),prototype=sha(B/'body691.py'),pots={},counterexamples={},matrix={},route={},tree={},checks={})
assert report['project']==load(W/'m50_yuhang_base.json')['project']
bpy.ops.wm.open_mainfile(filepath=str(fname),use_scripts=False,load_ui=False)
sc=bpy.context.scene;bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get()
print('OPEN',sc.name,len(sc.objects),flush=True)
old=load(W/'m50_yuhang_mesh.json')
def mesh(n):
 ob=sc.objects[n].evaluated_get(dep);mx=ob.matrix_world;tmp=ob.to_mesh()
 try:return [mx@v.co for v in tmp.vertices],[tuple(t.vertices) for t in tmp.loop_triangles]
 finally:ob.to_mesh_clear()
def box(t):return [[fn(v[i]for v in t)for i in range(3)]for fn in (min,max)]
def touches(b,b2):return all(lo<=hi and la<=ha for lo,hi,la,ha in zip(b[0],b2[1],b2[0],b[1]))
def assemble(objs):
 vs=[];fs=[];names=[]
 for n in objs:
  a,t=mesh(n)
  off=len(vs);vs.extend(a)
  fs.extend(tuple(off+i for i in f)for f in t)
  names.extend([n]*len(t))
 return vs,fs,names
region=((-12.6,-8.94,-.22),(-6.72,-.911,3.42))
relevant=[n for n,v in old.items() if touches(v,region)and n not in ('街后深浅叶团','树后密篁')]
assert len(relevant)>100
a,t,names=assemble(relevant)
tree=BVHTree.FromPolygons(a,t,all_triangles=True)
report['region']=region;report['selected']={n:old[n][4]for n in relevant}
print('VOLUME',len(relevant),len(a),len(t),flush=True)
del a,t
def ray(p,v,l=2):
 h,n,i,d=tree.ray_cast(V(p),V(v).normalized(),l)
 return [names[i],round(d,6),vec(h)] if i is not None else None
def hits(vs,fs,parts):
 shape=BVHTree.FromPolygons(vs,fs)
 return sorted(set((parts[i],names[j])for i,j in shape.overlap(tree)))
def floor(vs):
 return [ray(v+V((0,0,.099)),(0,0,-1),.25)for v in vs if v.z<.005]
proto='def mannequin('+(B/'body691.py').read_text('utf-8-sig').split('def mannequin(')[1].split('def put(')[0]
hook="""  if load=='stove' and side!=arm:
   elbow=shoulder+V((-.152,.055*side,-.253))
   wrist=elbow+V((-.13,-.029*side,-.214))
   tip=wrist+V((.008,.006*side,-.143))
  if load=='stove' and side==arm:
   tip=rot.inverted()@(target-loc)
   axis=(tip-shoulder).normalized();dist=(tip-shoulder).length
   l1,l2,l3=.301,.254,.138
   if not .33<dist<l1+l2+l3-.001:return None
   normal=V((0,0,1))-axis*axis.z;normal.normalize()
   reach=(l1*l1-(l2+l3)**2+dist**2)/(2*dist)
   elbow=shoulder+axis*reach+normal*math.sqrt(l1*l1-reach*reach)
   wrist=tip+(elbow-tip).normalized()*l3
   pose.update(shoulder=vec(rot@shoulder+loc),elbow=vec(rot@elbow+loc),wrist=vec(rot@wrist+loc),tip=vec(target),distance=round(dist,6),lengths=[l1,l2,l3])
"""
proto=proto.replace("  joint(k+'肘'",hook+"  joint(k+'肘'")
exec(compile(proto,str(B/'body691.py'),'exec'))
def testing(x,y,yaw,lean=0,mode=None):
 global pose
 pose={}
 v=mannequin(x,y,.0027,yaw,lean=lean,load=mode)
 if v is None:return
 vs,fs,parts,_=v
 f=floor(vs)
 contact=hits(vs,fs,parts)
 return dict(at=[x,y,.0027,yaw],lean=lean,shoulder=pose,contact=contact,support=len([g for g in f if g and abs(g[-1][-1])<.006]),rays=len(f),ground=sorted(set(g[0]for g in f if g)))
def ok(q):return q and not q['contact']and q['support']>=22 and q['rays']==24
def walk(line):
 tests=[]
 for p,q in zip(line,line[1:]):
  az=math.atan2(q[1]-p[1],q[0]-p[0]);n=math.ceil(math.dist(p,q)/.056)
  for i in range(n+1):
   x,y=[a+(b-a)*i/n for a,b in zip(p,q)]
   tests.extend(testing(x,y,az+u)for u in (0,pi))
 return tests
report['route']['parallel']=walk([(-10.501,-7.16),(-10.501,-3.067),(-8.067,-3.067),(-7.315,-3.067)])
report['route']['turn']=[testing(x,-3.067,i*pi/18)for x in (-10.501,-8.067)for i in range(36)]
report['route']['opposition']=[testing(x,y,pi/2)for x,y in [(-10.42,-2.719),(-8.03,-2.719),(-10.229,-3.067),(-8.013,-3.067)]]
for idx in range(4):
 knob=key('锅钮',idx);lid=key('锅盖',idx);pot=sc.objects[lid]['对应锅']
 nodes=[lid,knob,key('锅盖铆头',idx*2),key('锅盖铆头',idx*2+1)]
 vs,fs,pieces=assemble(nodes)
 kbox=box(mesh(knob)[0]);lbox=box(mesh(lid)[0]);potbox=box(mesh(pot)[0])
 top=max(mesh(knob)[0],key=lambda q:q.z)
 handle=V(((kbox[0][0]+kbox[1][0])*.5,(kbox[0][1]+kbox[1][1])*.5,kbox[1][2]))
 actual=ray(handle+V((0,0,.20)),(0,0,-1),.26)
 assert actual and actual[0]==knob
 target=V(actual[-1])+V((0,0,.035))
 lifts=[]
 for amount in [0,.003,.006,.012,.02,.04,.06,.08,.1,.12,.145,.175,.225,.27,.33,.4,.45]:
  lift=[v+V((0,0,amount))for v in vs]
  contact=[t for t in hits(lift,fs,pieces)if t[1]not in nodes]
  lifts.append([amount,contact])
 found=[]
 for arm in ([1,-1] if idx%2 else [-1,1]):
  for shift in [0,.04,-.04]:
   for yy in [-2.681,-2.696,-2.72,-2.66,-2.672,-2.737,-2.766]:
    x=target.x+arm*.191+shift
    for lean in [1.05,1.10,1.15,1.2,1.25,1.3,1.36]:
     q=testing(x,yy,pi/2,lean,'stove')
     if not ok(q):continue
     upright=testing(x,yy,pi/2)
     if not ok(upright):continue
     found.append((q,arm));break
 if found:
  q,arm=min(found,key=lambda z:(z[0]['lean'],-abs(z[0]['at'][1])))
  x,y=q['at'][:2]
  approach=walk([(x,-3.067),(x,y)])
  still=dict(arm=arm,pose=q,approach=approach,approachHits=[i for i,a in enumerate(approach)if not ok(a)])
 else:still=None
 report['pots'][lid]=dict(pot=pot,parts=nodes,kbox=kbox,lid=lbox,base=potbox,handle=actual,lifts=lifts,candidates=len(found),pose=still)
 print('LID',idx,kbox,actual,[(i,c[:2])for i,c in lifts if c],len(found),still and (still['pose']['at'],still['pose']['lean'],still['pose']['shoulder']['distance'],still['approachHits']),flush=True)
for n in ['厨窗边护墙','厨窗边护墙.001','厨窗下墙','灶背砖缝','移窗腰枋','厨窗夹梃','窗棂.041','窗棂.044','砖砌炉灶','砖砌炉灶.001','木门槛.005']:
 report['matrix'][n]=box(mesh(n)[0])
for n,poses in report['route'].items():
 print('ROUTE',n,len(poses),sum(not ok(q)for q in poses),[q for q in poses if not ok(q)][:1],flush=True)
assert report['project']==sha(fname)
(W/'stoveDetail50.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')


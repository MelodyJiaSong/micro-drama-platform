"""横街南侧借景绕行复测。初次失败走线、全部静态碰撞和测量原件归档，不移动树木。"""
import sys,json,math,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R))
import actors692 as actors
from through import bpy,V,BVHTree,digest
v,k=sys.argv[sys.argv.index('--')+1:]
assert v=='m51' and k in ('yuhang','yuhang_after')
m=R/v
folder=m/'traces'/'branch741'
folder.mkdir(parents=True,exist_ok=True)
path=m/(k+'_actor_branch.json')
base=actors.scenarios
avenue=[(-2.547,-36.465),(-2.544,-39.631),(-2.94,-42.256),(-3.27,-43.4),(-4.426,-44.9),(-5.23,-50.554),(-6.671,-61.329)]
def scenarios():
 old=base()['branch']
 seq=[]
 for label,points in [('横街南支沿樟树东侧至远院',avenue),('远院沿樟树东侧返向客栈',list(reversed(avenue)))]:
  prev=None
  for p,q in zip(points,points[1:]):
   theta=math.atan2(q[1]-p[1],q[0]-p[0])
   if prev is not None:
    angle=math.atan2(math.sin(theta-prev),math.cos(theta-prev))
    n=math.ceil(abs(angle)/(.05*math.pi))
    for i in range(1,n):seq.append((label,'转角',*p,0,prev+i*angle/n,0))
   prev=theta
   n=math.ceil(math.dist(p,q)/.045)
   for i in range(n+1):
    x,y=(a+(b-a)*i/n for a,b in zip(p,q))
    seq.append((label,'走位',x,y,0,theta,.719*math.sin(i*.681) if i and i<n else 0))
  for i in range(36):seq.append((label,'回身',*points[-1],0,prev+i*math.pi/18,0))
 seq.extend(q for q in old if q[0] in ['横街西行','过岔口向东'])
 assert len({q[0]for q in seq})==4
 assert all(-17<x<7 and -64<y<-34 for _,_,x,y,*_ in seq)
 return {'branch':seq}
def world(s,exterior=False):
 dg=bpy.context.evaluated_depsgraph_get();verts=[];faces=[];names=[]
 for o in s.objects:
  if o.type not in ('MESH','CURVE','SURFACE') or o.hide_render or o.hide_viewport: continue
  ob=o.evaluated_get(dg);mx=ob.matrix_world
  pts=[mx@V(pt)for pt in ob.bound_box]
  if any(min(q[i]for q in pts)>hi or max(q[i]for q in pts)<lo for i,(lo,hi)in enumerate([(-19,9),(-67,-32),(-1,5)])):continue
  mesh=ob.to_mesh()
  try:
   a=len(verts);verts.extend(mx@p.co for p in mesh.vertices)
   for f in mesh.loop_triangles:faces.append(tuple(a+i for i in f.vertices));names.append(o.name)
  finally:ob.to_mesh_clear()
 assert '街后香樟.013' in names
 print('BVH',len(names),flush=True)
 return BVHTree.FromPolygons(verts,faces,all_triangles=True),names
def record(out,obj):
 assert out==path
 prev=folder/(path.stem+'_direct.json')
 if not prev.exists():prev.write_bytes(path.read_bytes())
 old=json.loads(prev.read_bytes())
 assert old['project']==obj['project'] and old['layout']==obj['layout']
 assert old['intersections'] and old['ground'] and any('街后香樟.013' in str(x) for x in old['intersections'])
 obj.update(routes729=digest(Path(__file__)),previous=dict(file=prev.relative_to(m).as_posix(),sha256=digest(prev)),detour=avenue,scope='实机外影视补景南支，绕樟树东侧。旧轨迹穿树，原件在 previous。端点、横街东西通行和转身都实测。')
 raw=json.dumps(obj,ensure_ascii=False,indent=2).encode('utf8')
 dest=folder/(out.stem+'_'+digest(Path(__file__))[:12]+'.json')
 if not dest.exists():dest.write_bytes(raw)
 assert dest.read_bytes()==raw
 assert not obj['intersections'] and not obj['ground'],dest
 print('clear',obj['poses'],obj['distances'],flush=True)
 if out.read_bytes()!=raw:
  assert out.read_bytes()==prev.read_bytes()
  temp=out.with_suffix('.part')
  temp.write_bytes(raw)
  assert out.read_bytes()==prev.read_bytes()
  temp.replace(out)
actors.world=world
actors.save=record
actors.scenarios=scenarios
actors.evaluate(v,k,['branch'])

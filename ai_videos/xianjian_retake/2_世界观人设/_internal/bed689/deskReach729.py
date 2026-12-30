"""同一柜后位置的两次静态探手。区分不可站的瓮位与可接近账页、算盘的偏侧位置。"""
from pathlib import Path
import sys,math,json,hashlib
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R))
from through import bpy,V,BVHTree,digest
from mathutils import Matrix
import body691 as body
from math import sin,cos,radians,pi
read=lambda p:json.loads(p.read_bytes())
v,k,*mode=sys.argv[sys.argv.index('--')+1:]
m=R/v;f=m/(k+'_689.blend');id=digest(f);act=m/(k+'_actor_hall.json');x0,y0,t0=-3.599,-10.66,pi/2
a=read(act)
assert a['project']==id and not a['ground']and not a['intersections']
assert all(abs(a['trace'][605][i]-p)<1e-5 for i,p in [(2,x0),(3,y0),(5,t0)])
bpy.ops.wm.open_mainfile(filepath=str(f),use_scripts=False)
s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
verts=[];faces=[];names=[]
box=[(-5.4,-1.63),(-12.06,-8.96),(-.32,2.32)]
for ob in s.objects:
 if ob.type not in ('MESH','SURFACE','CURVE')or ob.hide_render or ob.hide_viewport:continue
 o=ob.evaluated_get(dg);mx=o.matrix_world;pts=[mx@V(p)for p in o.bound_box]
 if any(min(q[i]for q in pts)>b or max(q[i]for q in pts)<a for i,(a,b) in enumerate(box)):continue
 ge=o.to_mesh()
 try:
  off=len(verts);verts.extend(mx@p.co for p in ge.vertices)
  for face in ge.loop_triangles:faces.append(tuple(off+n for n in face.vertices));names.append(o.name)
 finally:o.to_mesh_clear()
world=BVHTree.FromPolygons(verts,faces,all_triangles=True)
print('TRIS',len(faces),flush=True)
def man(x,y,t,lean):
 points,fa,parts,cols=body.mannequin(x,y,0,t,lean,0,load='book')
 supports=[]
 for left in ['左靴','右靴']:
  index={i for face,n in zip(fa,parts) if n==left for i in face if points[i].z<.0001}
  assert len(index)==12
  heights=[]
  for i in index:
   p=points[i];hits=[]
   for dx,dy in [(0,0),(-.004,0),(.004,0),(0,.004),(0,-.004)]:
    hit,_,idx,_=world.ray_cast(p+V((dx,dy,.155)),V((0,0,-1)),.328)
    if idx is not None:hits.append(hit.z)
   if hits:heights.append(max(hits))
  supports.append(heights)
 levels=sum(supports,[])
 z=(max(levels) if levels else 0)+.0005
 for p in points:p.z+=z
 # Spatial shoulder articulation. Swing the idle arm clear of the worktop. One rigid rotation preserves all arm, sleeve and wrist dimensions.
 u=.004*cos(.592*lean)+.468*sin(.592*lean);w=.468*cos(.592*lean)-.004*sin(.592*lean)
 hinge=V((x-.052*lean*cos(t)+u*cos(t)-.191*sin(t),y-.052*lean*sin(t)+u*sin(t)+.191*cos(t),z+.914-.073*lean+w))
 mix=min(1.,lean/.73) if t<radians(84) else 0.
 arm={'左手','左上臂','左袍袖','左肘'}
 ids={i for face,n in zip(fa,parts) if n in arm for i in face}
 frames=Matrix.Rotation(t,3,'Z')
 turn=frames@Matrix.Rotation(radians(17.5)*mix,3,'X')@Matrix.Rotation(radians(26)*mix,3,'Y')@frames.transposed()
 for i in ids:points[i]=hinge+turn@(points[i]-hinge)
 hits=BVHTree.FromPolygons(points,fa).overlap(world)
 blocked=sorted(set(parts[i]+'×'+names[j]for i,j in hits))
 if not blocked and mix:
  af=[face for face,n in zip(fa,parts)if n in ('左手','左袍袖','左肘')]
  bf=[face for face,n in zip(fa,parts)if n not in arm|{'左肩'}]
  if BVHTree.FromPolygons(points,af).overlap(BVHTree.FromPolygons(points,bf)):blocked.append('左袖与躯干')
 if len(levels)!=24 or max(levels)-min(levels)>.045 or abs(z)>.048:blocked.append('地面不合')
 right={i for face,n in zip(fa,parts)if n=='右手'for i in face}
 tip=[points[i]for i in right]
 shoulder=V((x-.052*lean*cos(t),y-.052*lean*sin(t),z+.914-.073*lean))
 u=.004*cos(.592*lean)+.468*sin(.592*lean);w=.468*cos(.592*lean)-.004*sin(.592*lean)
 shoulder+=V((u*cos(t)+.191*sin(t),u*sin(t)-.191*cos(t),w))
 seen=[]
 for pt in tip:
  hit,no,i,h=world.ray_cast(pt,V((0,0,-1)),.56)
  if i is not None:seen.append([names[i],h,list(pt),list(hit),math.dist(shoulder,hit)])
 return dict(origin=[x,y,z],yaw=t,lean=lean,obstacle=blocked,sole=supports,freeArmPivot=list(hinge),backDegrees=26*mix,outDegrees=17.5*mix,shoulder=list(shoulder)),seen
def select(key,x,y,deg,lean):
 t=radians(deg)
 pose,hits=man(x,y,t,lean)
 match=[q for q in hits if q[0].split('.')[0]in ({'旧册','书线'}if key=='账册'else {'珠','算盘档','木算盘'})]
 nearest=min(match,key=lambda q:(q[0].startswith('木算盘')or q[0].startswith('算盘档'),q[1]),default=None)
 return pose,nearest
def reach(key):
 choices=[];fail={};rejected=[]
 for deg in ([90,86,94] if key=='账册' else [70,71,69,72,68,73,67,74,66,75]):
  for x in ([-3.646,-3.604,-3.556]if key=='账册' else [-3.524,-3.543,-3.565,-3.506]):
   for y in [-10.528,-10.541,-10.517,-10.551]:
    for lean in ([.903,.887,.86,.797,.752] if key=='账册'else [.785,.77,.76,.742,.72,.70]):
     pose,hit=select(key,x,y,deg,lean)
     if pose['obstacle'] or not hit:
      for o in pose['obstacle'] or ['未达']:fail[o]=fail.get(o,0)+1
     else:choices.append([hit[1]+(.055 if hit[0].startswith(('木算盘','算盘档'))else 0),[x,y,deg,lean],hit])
 print('GRID',key,len(choices),sorted(choices)[:1],sorted(fail.items(),key=lambda p:-p[1])[:9],flush=True)
 for score,(x,y,deg,lean),hit in sorted(choices):
  if hit[1]>.052:continue
  points=[]
  for n in range(37):
   q=n/36
   p,trace=man(x0+q*(x-x0),y0+q*(y-y0),t0+q*(radians(deg)-t0),lean*q)
   points.append(p)
   if p['obstacle']:break
  if any(p['obstacle']for p in points):
   rejected.append([x,y,deg,lean,n,points[-1]['obstacle']]);continue
  print('REACH',key,x,y,deg,lean,hit,flush=True)
  return dict(target=key,nearest=hit,poses=points,gridRejects=fail,endpointOptions=len(choices),discards=rejected)
 return dict(target=key,examples=sorted(choices)[:5],gridRejects=fail,discards=rejected)
control,seen=man(-2.88,-10.612,t0,0)
print('CONTROL',control['obstacle'][:6],flush=True)
results=[reach(q)for q in ('账册','算盘')]
record=dict(project=id,script=digest(Path(__file__)),prototype=digest(R/'body691.py'),source=digest(act),entry=605,limits=box,triangles=len(faces),avoid=control,reach=results,scope='算盘侧身时左肩依前倾量沿局部 Y 轴向后旋转至 26°，外展至 17.5°，整条左手臂、肘、袖及手保持原尺寸随动，补查左肘至手与身体的穿碰。柜台偏西一侧，沿 605 号姿态接两组独立静态探手。每足十二点。记录手部表面向下投射到道具的距离及肩至落点直线距离，不等同于抓握、拨珠、关节动力学、同时端盘或步态认证。')
assert digest(f)==id
ok=all('poses'in q for q in results)
file=m/(k+('_desk729.json' if ok else '_desk729_pending_'+record['script'][:8]+'.json'))
if file.exists():assert read(file)==json.loads(json.dumps(record))
else:file.write_text(json.dumps(record,ensure_ascii=False,indent=2),'utf8')
assert ok


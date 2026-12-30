"""两条出处加入原片场的静态进出实测，保留所有原有样本。"""
from pathlib import Path
import sys,math,json
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R))
from paths729 import actors,scenarios,link,digest
from through import *
def extended():
 data=scenarios()
 for tag,waypoints in [
 ('门石向东南穿篱到横街',[(3.4,-13.65),(3.8,-18.05),(7.03,-18.601),(9.525,-18.668),(9.978,-18.668),(9.95,-20.16),(9.934,-23.47),(10.95,-24.421),(10.95,-26.58),(10.95,-29.852),(10.95,-34.531),(10.95,-37.716),(10.95,-39.471),(6.41,-39.471)]),
 ('门石向东穿街口',[(3.4,-13.65),(5.42,-15.489),(9.235,-15.774),(11.22,-16.03),(13.69,-16.03),(16.09,-16.03),(18.348,-16.03)])]:
  for a,b in zip(waypoints,waypoints[1:]):
   n=math.ceil(math.dist(a,b)/.047)
   phi=math.atan2(b[1]-a[1],b[0]-a[0])
   for i in range(n+1):
    x,y=(p+(q-p)*i/n for p,q in zip(a,b))
    data['inn'].append((tag,'走位',x,y,0,phi,.647*math.sin(i*.681)if 0<i<n else 0))
   for i in range(36):data['inn'].append((tag,'回身',*b,0,phi+i*math.pi/18,0))
 return data
def interior(s,exterior=False):
 # 不取客栈二楼和室内，沿院落所有原始姿态外扩 1.38 m。范围覆盖衣摆与足底全部射线。
 seq=extended()['inn']
 envelope=[(min(a[j]for a in seq)-1.38,max(a[j]for a in seq)+1.38)for j in (2,3)]+[(-.67,2.97)]
 print('ENVELOPE',envelope,flush=True)
 dg=bpy.context.evaluated_depsgraph_get();verts=[];faces=[];names=[]
 for o in s.objects:
  if o.type not in ('MESH','CURVE','SURFACE')or o.hide_render or o.hide_viewport:continue
  ob=o.evaluated_get(dg);mx=ob.matrix_world
  pts=[mx@V(pt)for pt in ob.bound_box]
  if any(min(q[i]for q in pts)>hi or max(q[i]for q in pts)<lo for i,(lo,hi)in enumerate(envelope)):continue
  mesh=ob.to_mesh()
  try:
   a=len(verts);verts.extend(mx@v.co for v in mesh.vertices)
   for face in mesh.loop_triangles:faces.append(tuple(a+i for i in face.vertices));names.append(o.name)
  finally:ob.to_mesh_clear()
 print('BVH',len(names),flush=True)
 return BVHTree.FromPolygons(verts,faces,all_triangles=True),names
if __name__=='__main__':
 ver,k,*cards=sys.argv[sys.argv.index('--')+1:]
 actors.world=interior;actors.scenarios=extended
 dest=R/ver
 def record(path,values):
  values['routes729']=digest(Path(__file__))
  values['baseRoutes']=digest(R/'paths729.py')
  assert path.name==k+'_actor_inn.json'
  original=path.read_bytes();old=json.loads(original)
  dest=path.parent/'traces729';dest.mkdir(exist_ok=True)
  if old==values:return
  assert old['project']==values['project'] and old['layout']==values['layout'] and old['intersections']
  out=dest/(k+'_'+digest(path)[:10]+'.json')
  if not out.exists():out.write_bytes(original)
  assert out.read_bytes()==original
  temp=dest/(k+'_route'+digest(Path(__file__))[:10]+'.json')
  if not temp.exists():temp.write_text(json.dumps(values,ensure_ascii=False,indent=2),'utf8')
  assert json.loads(temp.read_bytes())==values
  assert not values['intersections']and not values['ground']
  assert [q for q in old['trace'] if q[0]!='门石向东南穿篱到横街']==[q for q in values['trace'] if q[0]!='门石向东南穿篱到横街']
  assert path.read_bytes()==original
  swap=dest/(k+'_write.part');swap.write_bytes(temp.read_bytes());swap.replace(path)
 actors.save=record
 assert cards==['inn']
 actors.evaluate(ver,k,cards)

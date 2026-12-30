"""复测卧房及柴房。合批叶片各按独立三角面取包围盒，保留原整批包围盒的阳性结果。"""
from pathlib import Path
import json,sys,hashlib,datetime
import numpy as np
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B))
import measure
v=sys.argv[sys.argv.index('--')+1]
assert v=='m50'
m=B/v
backup=m/'traces/leaf741'
backup.mkdir(exist_ok=True,parents=True)
read=lambda p:json.loads(p.read_bytes())
def sha(p):
 with p.open('rb')as s:return hashlib.file_digest(s,'sha256').hexdigest()
initial=measure.sample_rect
def exact(scene,dg):
 items=initial(scene,dg)
 # 每次开闭重新读取求值网格。只细分跨越多个街区的批量树冠。
 out=[]
 for rec in items:
  x,y,z,a,b,c,name,group=rec
  if not (a-x>30 and b-y>30):
   out.append(rec);continue
  o=scene.objects[name].evaluated_get(dg)
  geo=o.to_mesh()
  try:
   assert o.type=='MESH' and len(geo.vertices)>0 and len(geo.loop_triangles)>0
   coords=np.empty((len(geo.vertices),3),dtype=np.float32)
   geo.vertices.foreach_get('co',coords.reshape(-1))
   mx=np.asarray(o.matrix_world,dtype=np.float64)
   xyz=coords.astype(np.float64)@mx[:3,:3].T + mx[:3,3] - np.asarray(measure.BASE)
   tri=np.empty((len(geo.loop_triangles),3),dtype=np.int32)
   geo.loop_triangles.foreach_get('vertices',tri.reshape(-1))
   assert tri.min()>=0 and tri.max()<len(xyz) and np.isfinite(xyz).all()
   assert np.all(xyz.min(axis=0)>=np.asarray(rec[:3])-.001)and np.all(xyz.max(axis=0)<=np.asarray(rec[3:6])+.001)
   low=xyz[tri].min(axis=1);high=xyz[tri].max(axis=1)
   # 与 measure.sample_rect 一致，在三轴上都保留 0.1 mm 的额外余量。
   lo=np.array([-.9,-1.88,-3.63]);hi=np.array([7.8,6.65,2.5])
   gap=np.maximum(0.,np.maximum(lo-high,low-hi))
   idx=np.where((gap<=.0001).all(axis=1))[0]
   for i in idx:out.append((*map(float,low[i]),*map(float,high[i]),name,group))
   test=dict(name=name,vertices=len(xyz),triangles=len(tri),tested=int(len(gap)),overlap=int(len(idx)),box=rec[:6],localMin=lo.tolist(),localMax=hi.tolist(),meshMin=xyz.min(axis=0).tolist(),meshMax=xyz.max(axis=0).tolist(),distanceLowerBound=float(np.linalg.norm(gap,axis=1).min()),xyz=hashlib.sha256(xyz.tobytes()).hexdigest(),indices=hashlib.sha256(tri.tobytes()).hexdigest())
   print('TRIANGLES',scene.name,test,flush=True)
   probes.append(test)
  finally:o.to_mesh_clear()
 return out
measure.sample_rect=exact
for k in ('yuhang','yuhang_after'):
 target=m/(k+'_measure.json')
 old=backup/(k+'_combined.json')
 if not old.exists():
  assert target.exists() and read(target)['issues'] and '街后深浅叶团' in str(read(target)['hits'])
  old.write_bytes(target.read_bytes())
 assert read(old)['project']==sha(m/(k+'_689.blend')) and read(old)['layout']==sha(m/(k+'_layout.json'))
 if target.exists() and not read(target)['issues'] and read(target).get('componentTest',{}).get('script')==sha(Path(__file__)):
  print('verified existing',k,flush=True);continue
 if target.exists() and sha(target)!=sha(old):
  saved=backup/(k+'_'+sha(target)[:16]+'.json')
  if not saved.exists():saved.write_bytes(target.read_bytes())
  assert saved.read_bytes()==target.read_bytes()
 probes=[]
 actual=measure.inspect(m,k)
 assert len([q for q in probes if q['name']=='街后深浅叶团'])==2
 actual['componentTest']=dict(program='measure741.py',script=sha(Path(__file__)),sources={f:sha(B/f)for f in ('measure.py','mechanism.py','store_test.py','setup_room.py')},raw=old.relative_to(m).as_posix(),rawSha256=sha(old),closedThenOpen=probes)
 measure.save(target,actual)
 assert actual['project']==sha(m/(k+'_689.blend'))
 assert not any(actual[x] for x in ('issues','narrow','hits','missed','floor_issues'))
 assert not any(actual['store'][x] for x in ('missed','hits','gaps','narrow','obstructions'))
 print('verified',k,actual['standing'],actual['neighbours'],actual['min_distance'],actual['store']['minimum'],flush=True)


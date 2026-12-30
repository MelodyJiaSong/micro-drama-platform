from pathlib import Path
import bpy,hashlib,json,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
W=Path(__file__).resolve().parent; B=W.parents[1]
def load(p):return json.loads(p.read_text('utf8'))
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
p=B/'m50/yuhang_689.blend'; hh=sha(p)
raw=load(W/'m50_yuhang.json')
assert hh==raw['sha256']
print('OPEN',p,hh,flush=True)
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
s=bpy.context.scene
deps=bpy.context.evaluated_depsgraph_get()
def hit(ob,origin,axis):
 mx=ob.matrix_world; inv=mx.inverted()
 yes,xyz,n,i=ob.ray_cast(inv@origin,(inv.to_3x3()@axis).normalized(),distance=200,depsgraph=deps)
 return (mx@xyz).z if yes else None
def collision(ob):
 mesh=ob.data
 return BVHTree.FromPolygons([ob.matrix_world@v.co for v in mesh.vertices],[q.vertices[:]for q in mesh.polygons])
output=dict(project=hh,pails={},wall={},cue={})
for k,pv in load(W/'measurements.json')['m50']['yuhang']['footprintAABB'].items():
 o=s.objects[k];base=o.matrix_world.translation; extent=min(o.dimensions.xy)*.32
 up=Vector((0,0,1));values=[]
 for i in range(24):
  ang=math.pi*i/12; co=base+extent*Vector((math.cos(ang),math.sin(ang),0))
  top=[(height,n) for n in pv if (height:=hit(s.objects[n],co+up*.045,-up))is not None]
  under=hit(o,co-up*.045,up)
  if top and under is not None:
   z,name=max(top);values.append((i,name,round((under-z)*1000,3)))
 assert values,k
 output['pails'][k]=values
 print('clearance mm',k,len(values),min(v[2]for v in values),max(v[2]for v in values),flush=True)
wall=collision(s.objects['街口侧厢.001'])
for n in ('巷尾乔木6','根须.072','根须.073','根须.079'):
 pairs=wall.overlap(collision(s.objects[n]))
 output['wall'][n]=pairs
 print('wall pairs',n,len(pairs),flush=True)
for view,pts in [('well',[(530,585),(667,744),(767,776),(896,750),(805,726),(956,706),(822,760)]),('apron',[(565,392),(603,407),(670,406),(687,397),(723,398),(878,362),(954,371),(1212,263)])]:
 r=load(B/f'm50/inspection/court_yuhang/{view}.json')
 assert r['project']==hh
 start=Vector(r['eye']);axis=(Vector(r['aim'])-start).normalized()
 right=axis.cross(Vector((0,0,1))).normalized();up=right.cross(axis).normalized()
 group={}
 for x,y in pts:
  for i in (-4,0,4):
   for j in (-4,0,4):
    h=x+i;v=y+j
    direction=(axis+((h+.5-720)*right+(405-v-.5)*up)*(36/1440/r['lens'])).normalized()
    ok,pt,normal,idx,ob,m=s.ray_cast(deps,start,direction,distance=40)
    if ok:group[f'{h},{v}']=[ob.name,[round(a,5)for a in pt],idx]
 output['cue'][view]=group
 from collections import Counter
 print(view,Counter(z[0]for z in group.values()),flush=True)
assert sha(p)==hh
(W/'contact.json').write_text(json.dumps(output,ensure_ascii=False,indent=1),'utf8')

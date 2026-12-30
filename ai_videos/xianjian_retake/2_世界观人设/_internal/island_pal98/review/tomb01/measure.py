import bpy,json,sys
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from math import cos,sin,pi
from collections import Counter
def v(q):return [round(x,6)for x in q]
def bounds(o):
 pts=[o.matrix_world@Vector(p)for p in o.bound_box]
 return [v(map(min,zip(*pts))),v(map(max,zip(*pts)))]
scene=bpy.context.scene
f=Path(bpy.data.filepath)
out=Path(sys.argv[-1])
shadow=bpy.data.collections['tomb · 墓道交接与祭奠']
def reveal(lc):
 if lc.collection==shadow or any(reveal(c)for c in lc.children):
  lc.exclude=False;lc.hide_viewport=False;lc.collection.hide_viewport=False
  return True
 return False
reveal(bpy.context.view_layer.layer_collection)
for o in shadow.objects:o.hide_viewport=False
bpy.context.view_layer.update()
areas=json.loads(f.with_name(f.stem+'_map.json').read_bytes())['tomb']
report={'scene':scene.name,'cast':{},'stone':{},'camera':{},'floor':{},'block':{}}
for o in shadow.objects:
 report['cast'][o.name]=dict(center=v(o.matrix_world.translation),box=bounds(o),material=o.active_material.name if o.active_material else None,local=v(o.location))
for o in bpy.data.collections['恩师灵月之墓'].objects:
 a,b=bounds(o)
 if a[1]<37.23:report['stone'][o.name]=[a,b,o.active_material.name if o.active_material else None]
print('cast',[(k,q['center'])for k,q in report['cast'].items()if '头部'in k],flush=True)
heads={k:p['center']for k,p in report['cast'].items()if '头部' in k or '眉心'in k}
for n,view in areas['views'].items():
 camera=bpy.data.objects[view['camera']]
 report['camera'][n]={k:v(world_to_camera_view(scene,camera,Vector(p))) for k,p in heads.items()}
objs=[o for o in scene.objects if o.type=='MESH' and o.name not in shadow.objects and not o.hide_render]
limits={}
for o in objs:
 a,b=bounds(o)
 if b[1]<32 or a[1]>37.3 or b[2]<-.10 or a[2]>1.92 or b[0]<-15 or a[0]>15:continue
 limits[o.name]=(a,b)
samples={}
for k,x in [('east',14.05),('west',-14.05)]:
 samples[k]=[(x+q,32.25+i*.125)for i in range(25)for q in (-.275,0,.275)]
 samples[k+'Across']=[(x+(1.0-x)*i/150,35.25+q)for i in range(151)for q in(-.275,0,.275)]
samples['turn']=[(2.21+q*cos(i*pi/36),35.916+q*sin(i*pi/36)) for i in range(72)for q in(.0,.2,.45)]
samples['kneel']=[(.897+i*.025,36.153+j*.025) for i in range(-8,9)for j in range(-10,11)]
samples['approach']=[(1+i*.025,35.25+j*.025)for i in range(-11,12)for j in range(65)]
terrain={'墓园草地','墓道碎石','东回转草径','西回转草径'}
boxes={n:(bpy.data.objects[n],bpy.data.objects[n].matrix_world.inverted())for n in limits if n.split('.')[0]in terrain}
for k,pts in samples.items():
 supports=[];hits=Counter();gaps=0
 for x,y in pts:
  obstacles=[n for n,(a,b)in limits.items()if a[0]<=x<=b[0] and a[1]<=y<=b[1]and b[2]>=.115 and a[2]<1.80]
  for n in obstacles:
   o=bpy.data.objects[n]; inv=o.matrix_world.inverted_safe()
   ok,p,_,_=o.ray_cast(inv@Vector((x,y,1.8)),inv.to_3x3()@Vector((0,0,-1)))
   if ok and (o.matrix_world@p).z>.115:hits[n]+=1
  z=[]
  for n,(o,inv) in boxes.items():
   ok,p,_,_=o.ray_cast(inv@Vector((x,y,.12)),inv.to_3x3()@Vector((0,0,-1)))
   if ok:z.append((o.matrix_world@p).z)
  if not z:gaps+=1
  else:supports.append(max(z))
 report['floor'][k]=[len(pts),gaps,min(supports)if supports else None,max(supports)if supports else None]
 report['block'][k]=dict(hits)
report['obstacles']=len(limits)
report['supports']=list(boxes)
(out/'geometry.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding='utf8')
print(report['floor'],report['block'],flush=True)

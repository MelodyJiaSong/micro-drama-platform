from pathlib import Path
import sys,json,hashlib,bpy,math
from mathutils import Vector as V
p=Path(__file__).parent/sys.argv[sys.argv.index('--')+1]
def envelope(obs):
 pts=[o.matrix_world@V(b) for o in obs for b in o.bound_box]
 return [[round(fn(b[i]for b in pts),4)for i in range(3)]for fn in (min,max)]
for k in ('yuhang','yuhang_after'):
 file=p/(k+'_689.blend')
 bpy.ops.wm.open_mainfile(filepath=str(file))
 s=bpy.context.scene;obs=list(s.objects)
 scenery=set();court=set()
 labels={}
 for coll in s.collection.children_recursive:
  for ob in coll.objects:labels.setdefault(ob.as_pointer(),[]).append(coll.name)
  if coll.name.startswith('逍 · 15'):scenery.update(coll.objects[:])
  if coll.name.startswith(('05 ·','事件86 ·','事件87 ·')):court.update(coll.objects[:])
 allowed=[o for o in obs if o.type in ('MESH','CURVE')and not o.hide_render and o not in scenery]
 # 门额、瓦檐与屋脊计入本体，院树与向南延伸的巷道属于地点外接范围。
 groups={}
 def group(o):
  tags=labels.get(o.as_pointer(),[])
  label=tags[0]if len(tags)==1 else o.users_collection[0].name
  return label.split('.00')[0]
 for o in allowed:
  g=group(o);groups.setdefault(g,[]).append(o)
  if g.startswith('inn · ')and not g.startswith(('inn · . 构架','inn · 双坡灰瓦','inn · 门额')):court.add(o)
 main=[o for o in allowed if o not in court]
 assert all(o in court for o in allowed if o.name.split('.')[0] in ('青石街砖','西舍檐柱','洗衣盆','汲水桶','洗衣布'))
 assert len([o for o in court if o.name.split('.')[0]=='洗衣盆'])==3
 assert all(o in main for o in allowed if o.name.split('.')[0]=='花架托板')
 data=[dict(name=g,extent=envelope(obs),count=len(obs),scope='yard' if all(v in court for v in obs)else 'core') for g,obs in groups.items()]
 (p/(k+'_envelopes.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
 print('BOUNDS',k,envelope(main),envelope(allowed),flush=True)
 def mask(t):return [o for o in allowed if o.name.split('.')[0]==t]
 def western(t):return [o for o in mask(t) if o.matrix_world.translation.x<9.654]
 a=envelope(mask('卧 · 床榻'));b=envelope(western('卧 · 窗扇边框'));g=envelope(western('卧 · 透光窗纱'))if western('卧 · 透光窗纱')else None
 gap=round(b[0][0]-a[1][0],4)
 ratio=max(0.,-gap)/(a[1][0]-a[0][0])
 east=envelope([o for o in mask('卧 · 窗扇边框') if o.matrix_world.translation.x>9.654])
 assert east[0][0]-b[1][0]>.565 and east[1][0]<12.1
 threshold=sorted([o for o in mask('前柱')if abs(o.location.x-3.4)<2.0 and o.location.y<-5],key=lambda x:x.location.x)
 jamb=[envelope([o])for o in threshold]
 assert len(jamb)==2
 center=(jamb[0][1][0]+jamb[1][0][0])/2
 assert abs(center-3.4)<.001
 assert .24<gap<.39 and ratio==0 and 1.651<b[1][0]-b[0][0]<1.82
 opening=[round(center,6),-12.5,0.]
 stats=dict(site=k,blender=hashlib.sha256(file.read_bytes()).hexdigest(),main=envelope(main),yard=envelope(allowed),jamb=jamb,threshold=opening,frame=b,bed=a,overlap=round(ratio,4),windowGap=gap,deskWindow=east)
 print(str(stats),flush=True)
 (p/(k+'_fabric.json')).write_text(json.dumps(stats,indent=2),'utf8')

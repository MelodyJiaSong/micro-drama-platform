from pathlib import Path
import sys
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p))
from measure import *
from cellar import xy
m=p/sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.open_mainfile(filepath=str(m/'yuhang_689.blend'))
obs=sample_rect(bpy.context.scene,bpy.context.evaluated_depsgraph_get())
floor=json.loads((p/'game/grid_lower.json').read_bytes())
keep=[v for v in obs if v[2]<-1.782 and v[5]>-3.537]
pts=set(tuple(x)for x in floor['seen'])
edges=[(a,(a[0]+x,a[1]+y)) for a in pts for x,y in [(0,0),(1,0),(0,1)] if (a[0]+x,a[1]+y)in pts]
route=[(-.59,.41),(.89,.41),(.89,-1.039),(4.628,-1.039),(4.628,.827)]
records={}
for a,b in [(xy(*a),xy(*b))for a,b in edges]+list(zip(route,route[1:])):
 for o in keep:
  q=rect_dist(a,b,o)
  if q<.212:
   name=o[6].split('.')[0]
   if name not in records or q<records[name][0]:records[name]=[round(q,5),a,b,o[6],tuple(round(i,3)for i in o[:6])]
for n,v in records.items():print(n,v)
save(m/'lower_clearance.json',records)

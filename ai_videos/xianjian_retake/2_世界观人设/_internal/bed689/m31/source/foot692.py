from pathlib import Path
import sys
work=Path(__file__).resolve().parent
sys.path.insert(0,str(work))
from through import *
import body691 as man
v=sys.argv[sys.argv.index('--')+1];d=work/v
bpy.ops.wm.open_mainfile(filepath=str(d/'yuhang_689.blend'))
s=bpy.context.scene;graph=bpy.context.evaluated_depsgraph_get()
for obj in s.objects:
 if obj.name in ['门上杉板.004','椅背.007','木门槛.002','卧 · 门槛','卧 · 门槛木','木门槛.001']:
  print(obj.name,list(obj.location),list(obj.dimensions))
for k,i in [('bed',8),('loft',257),('loft',520),('middle',6),('west',9),('hall',443)]:
 label,kind,x,y,h,t,stride=json.loads((d/('yuhang_actor_'+k+'.json')).read_bytes())['trace'][i]
 z=3.6 if h>2 else 0
 vs,*_=man.mannequin(x,y,z,t,0,stride)
 feet=[q for q in vs if q.z<=z+.074]
 heights=[]
 for q in feet:
  hit,a,no,idx,part,_=s.ray_cast(graph,V((q.x,q.y,z+.179)),V((0,0,-1)))
  heights.append((round(a.z-z,5),part.name,round(q.x,5),round(q.y,6),round(q.z-z,4)))
 print(k,i,'span',min(heights),max(heights),'names',sorted(set(a[1]for a in heights)),flush=True)


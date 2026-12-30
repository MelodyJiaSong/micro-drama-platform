from pathlib import Path
import sys,math
V=Path(__file__).resolve().parent
sys.path.insert(0,str(V))
from sitprobe import *
for pl in sys.argv[sys.argv.index('--')+1:]:
 s,d,p,m=opening(pl)
 def v(a):return [round(q,5) for q in a]
 def desc(x):return [x.name,v(x.location),v(x.rotation_euler),v(x.delta_location),v(x.delta_rotation_euler),v(x.scale),v(x.matrix_world.translation),v(x.dimensions)]
 heads={int(obj.get('portrait','0')):obj.parent for obj in list(s.objects)if obj.get('portrait','')}
 table={}
 for t in m['cuts']:
  ff=[t['start'],(t['start']+t['end'])//2,t['end']]
  tmp={}
  for f in ff:
   s.frame_set(f)
   items={}
   for k,h in heads.items():
    a=h.parent.parent
    if a.scale.x<.001:continue
    parts=[a,h.parent,h]+[o for o in a.children_recursive if o.type=='EMPTY'and simple(o)in ('目光','肩','肘','掌根','膝上','胫','握持位')]
    items[k]=[desc(x) for x in parts]+[desc(o)for o in a.children_recursive if simple(o)in('鞋','指掌','白花','陶碗','粥碗','瓷碗','袍缘','斗篷')]
   tmp[f]=items
  table[t['sid']]=tmp
 save(V/'retake'/('act_'+pl+'.json'),table)

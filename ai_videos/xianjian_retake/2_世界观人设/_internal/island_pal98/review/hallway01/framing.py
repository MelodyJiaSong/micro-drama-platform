import math,json,sys,hashlib
from pathlib import Path
from itertools import product
d=Path(__file__).resolve().parent
read=lambda n:json.loads((d/n).read_bytes())
r=read('retest.json');fixed={n:v[0] for n,v in read('corridor-objects.json').items() if '岸林' not in n and '林岸远景' not in n}
s=read('schema.json')
def corners(pair):return list(product(*zip(*pair)))
def occludes(a,b,box):
 l=0;u=1
 for i,(p,q) in enumerate(zip(a,b)):
  delta=q-p
  if abs(delta)<1e-8:
   if not box[0][i]<=p<=box[1][i]:return False
  else:
   al,au=sorted(((box[0][i]-p)/delta,(box[1][i]-p)/delta))
   l=max(l,al);u=min(u,au)
   if l>u:return False
 return True
results={}
for name,colour,eye,axis,focal,units in [('中景','水蓝',(.435,3.65,1.28),1,46,['胯部','双肩','头部']),('近景反向','赭黄',(-.423,6.95,1.548),-1,50,['双肩','头部'])]:
 target=next(b for t,b in r['actors'].items() if t.endswith(colour))
 other={n:p for t,b in r['actors'].items() if '替身' in t and '眉心' not in t and not t.endswith(colour) for n,p in b.items()}
 pts=[p for n,b in target.items() if n.split('.')[0] in units for p in corners(b)]
 uv=[(.5+(x-eye[0])*focal/36/(y-eye[1]),.5+(z-eye[2])*focal/(y-eye[1])/axis/20.25) for x,y,z in pts]
 bad={n:sum(occludes(eye,p,b) for p in pts) for n,b in {**fixed,**other}.items()}
 near=min((math.sqrt(sum(max(lo-e,0,e-hi)**2 for e,lo,hi in zip(eye,b[0],b[1]))),n) for n,b in {**fixed,**other,**target}.items())
 results[name]={'actor':colour,'lens':focal,'sensor_mm':[36,20.25],'eye':eye,'look_axis_y':axis,'rays':len(pts),'box_count':len(fixed)+len(other),'station_to_closest_AABB':near,'hits':{n:x for n,x in bad.items() if x},'frame_uv':[[round(f(q),5) for q in zip(*uv)] for f in (min,max)]}
res={'instance':s['card']['instance'],'sha256':r['hash'],'methods':'取原件实测世界包围盒，测试静态机位到指定替身头肩或胯肩头各盒角。林岸远景和岸林为覆盖整片区域的室外合并网格，排除其横跨室内的外包框。与周围布景、另一替身包围盒做线段相交，计算 36×20.25 mm 画幅归一化投影。','results':results}
print(res)
(d/'framing.json').write_text(json.dumps(res,ensure_ascii=False,indent=1),encoding='utf-8')

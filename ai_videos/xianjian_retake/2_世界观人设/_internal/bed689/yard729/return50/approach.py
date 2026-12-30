from pathlib import Path
from collections import defaultdict
import json,math
W=Path(__file__).resolve().parent
B=W.parents[1]
def load(p): return json.loads(p.read_text('utf-8-sig'))
def length(p,z):
 a,b=z[:2]
 return math.hypot(*[max(0,a[j]-p[j],p[j]-b[j]) for j in (0,1)])
def props(t):
 data=load(W/f'm50_{t}.json');o=data['objects']
 samples={
 '蓝盆南':(6.12,-22.57),'蓝盆西':(5.25,-21.63),'赭盆东':(10.01,-19.75),'赭盆北':(9.1,-18.84),'洗衣桶西':(5.17,-20.06),'洗衣桶北':(5.87,-19.32),'井口北':(7.804,-19.36),'井口南':(7.52,-22.13),'浅盆南':(11.23,-18.30),'院东桶西':(11.95,-18.61),'门前':(3.4,-13.62),'西舍':(-7.45,-18.21),'东向':(13.69,-16.03),'东南':(10.95,-26.58),'晾衣':(.45,-24.13)}
 obs={k:r for k,r in o.items() if r[0][2]<1.77 and r[1][2]>.08 and not r[6] and r[9] in ('MESH','CURVE','FONT','SURFACE') and r[0][1]<-12 and r[1][1]>-28}
 foliage={'巷边草和井缝草','砖隙春草','街后深浅叶团','树后密篁'}
 tests={'foliage_boxes':{n:obs[n][:2]for n in foliage if n in obs}}
 for k,p in samples.items():
  dd=sorted((round(length(p,z)-.275,4),n)for n,z in obs.items())
  tests[k]=dict(xy=p,nearest=[z for z in dd if z[1] not in foliage][:5],overlap=[z for z in dd if z[0]<0])
  if t=='yuhang': print(k,tests[k]['nearest'][:2])
 for en in ['事件86','事件87']:
  part={k:q for k,q in o.items() if any(c.startswith(en) for c in q[8])}
  tests[en]=dict(items=len(part),min=[min(q[0][j] for q in part.values())for j in range(3)],max=[max(q[1][j] for q in part.values())for j in range(3)])
 return dict(project=data['sha256'],tests=tests)
out={}
for tag in ['yuhang','yuhang_after']:
 if (W/f'm50_{tag}.json').exists(): out[tag]=props(tag)
if len(out)==2: print('same',out['yuhang']['tests']==out['yuhang_after']['tests'])
(W/'approach.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')

from pathlib import Path
import json,re,collections,math
import numpy as np
W=Path(__file__).resolve().parent; B=W.parents[1]
def read(p):return json.loads(p.read_text('utf8'))
d=read(W/'m50_yuhang.json')
f=read(B/'m50/inspection/streets_yuhang/south.json')
y=f['eye'];z=f['aim'];axis=np.subtract(z,y);axis=axis/np.linalg.norm(axis)
items=[];mats=set()
for k,v in d['objects'].items():
 if not any(re.search(r'叶|枝|梢|篁|树|庭外樟|春柳|绿荫',n)for n in v[4]):continue
 if v[0][0]>14.5 or v[1][0]<7.2 or v[0][1]>-23 or v[1][1]<-31:continue
 if v[6]:continue
 items.append((k,v)); mats.update(v[4])
out=dict(eye=y,aim=z,items=dict(items),materials={})
for m in sorted(mats):
 tree=d['materials'].get(m)
 if not tree: continue
 a=[z[1] for z in tree.values() if z[0]=='BSDF_PRINCIPLED']
 out['materials'][m]=dict(types=dict(collections.Counter(z[0]for z in tree.values())),surface=[{k:q for k,q in j.items()if k in ['Base Color','Normal','Roughness','Alpha','Subsurface Weight','Transmission Weight']}for j in a])
print('count',len(items),collections.Counter(k.split('.')[0]for k,v in items).most_common(20))
for k,v in items:
 if '.' not in k: print(k,v[:2],v[4][:3],v[10][:2])
for k,v in out['materials'].items():
 if k.endswith(('0','1')) or '樟叶' in k: print(k,v)
(W/'foliage.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')

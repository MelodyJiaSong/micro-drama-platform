import sys,json,collections,os
from pathlib import Path
d=Path(__file__).resolve().parent
a=json.loads((d/'bounds.json').read_text('utf8'))
objs=a['objects']
print({k:a[k] if k!="missing" else [i for i in a[k] if not Path(i).exists()][:5] for k in a if k!="objects"})
a={k:v for k,v in objs.items() if 'bounds' in v}
print(collections.Counter((o["collection"]or[""])[0] for o in a.values()))
names=collections.Counter(k.split('.')[0] for k,v in a.items())
for n in names:
 v=a.get(n) or next(q for k,q in a.items() if k.startswith(n+'.'))
 print(n,names[n],v['bounds'],v['material'][:1])

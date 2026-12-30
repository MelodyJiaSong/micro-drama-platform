"""只读上一轮锁定的布景，读取平面坐标，排除任何表演和画面材质。"""
from pathlib import Path
import json,bpy,hashlib
from math import isclose
output=Path(__file__).resolve().parent
def xy(ob):
 return [round(x,3) for x in ob.location[:2]]
def size(o,x,y,z):
 return all(isclose(u,v,abs_tol=.001) for u,v in zip(o.scale,(x,y,z)))
def centers(group,x,y,z):
 return [xy(o) for o in group.objects if o.type=='MESH' and size(o,x,y,z)]
fixed={k:xy(bpy.data.objects[k]) for k in ['P1','P2','D1','D2','W1','T1 · threshold']}
shots={}
for group in sorted(bpy.data.collections,key=lambda g:g.name):
 if ' · s' not in group.name:continue
 key=group.name.split(' · ')[1]
 people=sorted(centers(group,.18,.18,.155))
 pot=centers(group,.106,.106,.119)
 assert len(people)==(1 if key in ('s2_st21','s6_st9','s6_st10') else 2)
 shots[key]=dict(young=people[0] if key!='s2_st21' else None,elder=people[-1] if key not in ('s6_st9','s6_st10') else None,pot=pot[0] if pot else None)
assert len(shots)==28
path=Path(bpy.data.filepath)
(output/'coordinates.json').write_bytes((json.dumps(dict(layout=hashlib.sha256(path.read_bytes()).hexdigest(),fixed=fixed,shots=shots),ensure_ascii=False,indent=2)+'\n').encode())
print(fixed,shots['s5_st6'])

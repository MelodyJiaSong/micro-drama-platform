"""查验桥南双像、远岸在母版中是否可见。"""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from embankment import *
import collections
src,k=sys.argv[sys.argv.index('--')+1:]
_,m,s=load(src,k)
by=collections.defaultdict(list)
for o in s.objects:
    if o.type!='MESH':continue
    p=o.get('part','?')
    by[p].append(o)
    if p=='lotus.landing' and not any(name in o.name for name in ('苔','石缝','纹','中衣','鬓')) and not o.name[-2:].isdigit():print(o.name,o.hide_render)
def box(ob):
    pts=[o.matrix_world@V(b) for o in ob for b in o.bound_box]
    return [[round(op(c),2)for c in zip(*pts)]for op in (min,max)]
for k,l in by.items():
    if 'lotus' in k or 'outside' in k or 'forest' in k:print(k,len(l),[sum(1 for o in l if o.hide_render),sum(1 for o in l if o.visible_camera)],box(l),flush=True)
for o in by['outside.mount']:
    print('m',o.name,box([o]))
for k in m['造像细节']:
    o=s.objects[k]
    print('lotus',o.name,o.visible_get(),o.visible_camera,o.hide_render,box([o]),[c.name for c in o.users_collection])
print([str((c.name,c.hide_render))for c in s.collection.children])

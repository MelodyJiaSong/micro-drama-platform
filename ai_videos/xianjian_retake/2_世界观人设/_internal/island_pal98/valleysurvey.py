"""按实际打包工程核对背景、台面与植被交界。"""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from embankment import *
import collections
src,k=sys.argv[sys.argv.index('--')+1:]
_,m,s=load(src,k)
by=collections.defaultdict(lambda:collections.defaultdict(list))
for o in s.objects:
    if o.type!='MESH':continue
    p=o.get('part','?')
    by[p][title(o)].append(o)
def box(ob):
    pts=[o.matrix_world@V(b) for o in ob for b in o.bound_box]
    return [[round(op(c),2)for c in zip(*pts)]for op in (min,max)]
for k,l in by.items():
    if k.startswith(('forest.','island.','outside.','path.','landing.','willow.','spark.','maze.neck','maze.walk')):
        for n,ls in l.items():
            if not ls:continue
            o=ls[0];print(k,n,len(ls),box(ls),[m.material.name if m.material else '-' for m in o.material_slots][:2],flush=True)
for o in s.objects:
    if o.type=='LIGHT'and o.location.y<0: print('光',o.name,o.data.type,list(o.location),o.data.energy)
print('光',s.view_settings.view_transform,s.view_settings.exposure)
print('水面',s.world.name)
for key,v in m['cameras'].items():
    if key.startswith(('path','forest','willow','landing','spark')):
        print('cam',key,*[tuple(round(x,3)for x in v[i])for i in ('eye','target')],v['lens'])

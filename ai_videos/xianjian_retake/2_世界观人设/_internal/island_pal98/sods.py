"""后园旧版植被层次排查。"""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from embankment import *
import collections
src,k=sys.argv[sys.argv.index('--')+1:]
_,m,s=load(src,k)
for ob in s.objects:
    g=ob.get('part','')
    if g.startswith('tomb.') and ob.type=='MESH':
        corners=[ob.matrix_world@V(c)for c in ob.bound_box]
        a,b=[list(map(lambda x:round(op(x),3),zip(*corners)))for op in (min,max)]
        if a[0]<1.6 and b[0]>.4 and a[1]<38.7 and b[1]>37.2 and b[2]>.036 and not g.startswith('tomb.edge'):
            print(g,ob.name,a,b,len(ob.data.vertices),str([x.name for x in ob.data.materials if x])[:51],flush=True)
    if ob.type=='LIGHT'and ob.location.y>27:print('光',ob.name,ob.data.energy)

"""核对入阵路与山口标高。只读，不改原件。"""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from shoals import *
for v,k in [('shoal02','maze'),('shoal02','maze_open'),('cove05','island')]:
    _,m,s=load(v,k);p={}
    for o in s.objects:
        if o.type!='MESH' or o.hide_render:continue
        z=list(zip(*world(o)));lo=[round(min(x),4) for x in z];hi=[round(max(x),4)for x in z]
        part=o.get('part','')
        hit=hi[1]>-141 and lo[1]<-109.5 and hi[0]>-47 and lo[0]<-21
        if ('匣' in o.name or '箱' in o.name or '宝物' in o.name or hit) and not part.startswith(('outside.ferns','blocking.')):
            p[o.name]=[part,lo,hi,o.get('layout_ref',''),len(o.data.vertices)]
    save(D/'reconciliation'/('bounds_'+k+'.json'),p)
    print(k,len(p),flush=True)

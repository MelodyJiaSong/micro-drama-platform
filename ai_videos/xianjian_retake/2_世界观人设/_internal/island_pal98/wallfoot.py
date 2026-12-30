"""按米制测量北墙脚与后园草地。"""
import os,sys,json,collections
sys.path.insert(0,os.path.dirname(__file__))
from levels import load, D, save
import bpy
from mathutils import Vector as V
def bounds(o):
    points=[o.matrix_world@V(v)for v in o.bound_box]
    return [round(f(p[i] for p in points),5)for i in range(3)for f in (min,max)]
def probe(s):
    result={}
    for o in s.objects:
        if o.type not in ('MESH','CURVE','LIGHT','FONT') or o.hide_render:continue
        w=o.matrix_world
        if o.type=='LIGHT':
            if o.location.y>18 or o.data.type=='SUN':result[o.name]=['LIGHT',list(o.location),o.data.energy]
            continue
        a,b,c,d,e,f=bounds(o)
        if a>15 or b<-17 or c>43 or d<26 or f<-.7 or e>4.8:continue
        result[o.name]=[o.get('part',''),[a,b,c,d,e,f],[v.name for v in o.data.materials if v]]
    return result
if __name__=='__main__':
    for spec in sys.argv[sys.argv.index('--')+1:]:
        ver,k=spec.split('/')
        _,m,s=load(ver,k)
        r=probe(s)
        save(D/'reconciliation'/(ver+'_'+k+'_walls.json'),r)
        print(ver,k,len(r),collections.Counter(o[0]for o in r.values()).most_common(12),flush=True)

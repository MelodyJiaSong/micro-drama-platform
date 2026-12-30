"""只读量测顶棚与反弹灯物理交界、阴影、漏光，不存工程。"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from timber import rise
from spatial import *
import bpy
from mathutils import Vector as V
from collections import Counter
def measure():
    s=bpy.context.scene
    g=bpy.context.evaluated_depsgraph_get()
    areas={}
    for ob in s.objects:
        if ob.type!='LIGHT'or ob.data.type!='AREA':continue
        data=ob.data
        sizex=data.size;sizey=data.size_y if data.shape=='RECTANGLE'else data.size
        normal=ob.matrix_world.to_quaternion()@V((0,0,-1))
        over=[];out=[];under=[];h=[]
        for u in range(-20,21):
            for v in range(-20,21):
                q=ob.matrix_world@V((u*sizex/40,v*sizey/40,0))
                x,y,z=q
                if abs(x)>5.58 or y<0 or y>11.54:out.append(q);continue
                dz=z-rise(x,y);h.append(dz)
                if dz>-.104: over.append(q)
                if z<0: under.append(q)
        area={'name':ob.name,'span':[sizex,sizey],'axis':list(normal),'outside':len(out),'over':len(over),'under':len(under),'maxZminusRoof':max(h) if h else None,'crossingSites':[list(q)for q in over[::10]],'dots':[]}
        for x,y in [(-2,8.52),(0,8.33),(-2,9.49),(2,7.41)]:
            n=V((x,y,rise(x,y)+.054))
            area['dots'].append(round((n-ob.location).dot(normal),5))
        print(ob.name,str({k:v for k,v in area.items()if k!='crossingSites'}),flush=True)
        areas[ob.name]=area
    occ=Counter()
    for ix in range(-19,20):
        for iy in range(66,110,2):
            x,y=ix*.225,iy*.1
            p=V((x,y,rise(x,y)+.172))
            sun=next(x for x in s.objects if x.name=='晨光')
            direct=sun.matrix_world.to_quaternion()@V((0,0,1))
            ok,loc,n,face,obj,m=s.ray_cast(g,p,direct.normalized(),distance=160.)
            occ[obj.name if ok else '通光']+=1
    print(occ.most_common(8),flush=True)
    return {'area':areas,'towardSun':dict(occ)}
if __name__=='__main__':
    ver=sys.argv[sys.argv.index('--')+1]
    bpy.ops.wm.open_mainfile(filepath=str(HERE/ver/'temple.blend'))
    dump(HERE/ver/'spill.json',measure())

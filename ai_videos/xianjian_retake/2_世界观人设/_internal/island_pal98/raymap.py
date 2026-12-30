"""按实渲像素反求第一处相交，判断地景接缝和材质归属。"""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from levels import load,save,D
import bpy
from mathutils import Vector as V
if __name__=='__main__':
    ver,key,tag,*views=sys.argv[sys.argv.index('--')+1:]
    _,m,s=load(ver,key)
    dg=bpy.context.evaluated_depsgraph_get()
    report={}
    for spec in views:
        cam,*marks=spec.split(':')
        c=s.objects[cam];a,b,d,e=c.data.view_frame(scene=s)
        eye=c.matrix_world.translation
        shots=[]
        for xy in marks:
            x,y=(int(t)for t in xy.split(','))
            r=d.lerp(b,x/1152).lerp(e.lerp(a,x/1152),1-y/648)
            direction=(c.matrix_world@r-eye).normalized()
            ok,p,n,i,o,_=s.ray_cast(dg,eye,direction,distance=615)
            if not ok:shots.append([xy,None]);continue
            mt=o.active_material
            if i>=0 and i<len(o.data.polygons)and len(o.material_slots):mt=o.material_slots[o.data.polygons[i].material_index].material
            shots.append([xy,o.name,o.get('part',''),mt.name if mt else '',[round(z,3)for z in p]])
        report[cam]=shots
        print(cam,shots,flush=True)
    save(D/'reconciliation'/(tag+'.json'),report)

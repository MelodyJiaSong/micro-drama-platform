"""宫门与庭院实测落足。贴地时以实体石面为准，叶片和低草为软质细物，禁止将它们当作承重面。"""
import sys,os,json
sys.path.insert(0,os.path.dirname(__file__))
from levels import D,load,persist
import bpy, numpy as np
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
from supports import surface,cast_visible
from footfall import mesh,box
from pathlib import Path

def legs(person,o,objects,adjust):
    name=o.name.split('.')[0];side=name[0]
    foot=V(person['joints'][name])
    knee=V(person['joints'][side+'膝'])
    shaft=min([x for x in objects if x.name.split('.')[0]==side+'小腿'],key=lambda x:(x.matrix_world.translation-knee).length)
    assert (shaft.matrix_world.translation-knee).length<.009,(o.name,shaft.name,knee,shaft.matrix_world.translation)
    old=shaft.matrix_world.copy()
    ends=[v.co.z for v in shaft.data.vertices]
    loc=old@V((0,0,min(ends)));far=old@V((0,0,max(ends)))
    assert (loc-knee).length<.012 and (far-foot).length<.107,(o.name,knee,loc,foot,far)
    d=V((0,0,adjust))
    # 自膝向踝重新定轴，保留原截面、踝偏移、躯干、手与捧盒的方位。
    new=far+d-loc;original=far-loc
    rotate=original.rotation_difference(new).to_matrix()
    axis=original.normalized()
    scale=Matrix.Identity(3)+Matrix([[axis[i]*axis[j]*(new.length/original.length-1) for i in range(3)] for j in range(3)])
    change=Matrix.Translation(loc)@(rotate@scale).to_4x4()@Matrix.Translation(-loc)
    if shaft.data.users>1:shaft.data=shaft.data.copy()
    shaft.data.transform(old.inverted()@change@old);shaft.data.update()
    o.matrix_world=Matrix.Translation(d)@o.matrix_world
    person['joints'][name]=list(foot+d)
    return dict(小腿=shaft.name,腿长米=[original.length,new.length],膝=list(loc),踝=list(far+d),踝与足心距离=(far-foot).length)

def sole_place(cast,person,side,dg,hard):
    n=side+'足'
    mark=V(person['joints'][n])
    o=min([x for x in cast if x.name.split('.')[0]==n],key=lambda x:(x.matrix_world.translation-mark).length)
    assert (o.matrix_world.translation-mark).length<.001,(o.name,o.matrix_world.translation,mark)
    points,tri=mesh(o,dg)
    def model(shift):
        return BVHTree.FromPolygons([p+V((0,0,shift))for p in points],tri,all_triangles=True)
    def probe(pts):
        res=[]
        for p in pts:
            if p.z>min(x.z for x in pts)+.055:continue
            hit=hard.ray_cast(V((p.x,p.y,p.z+.167)),(0,0,-1),.347)[0]
            if hit is not None:res.append((p.z-hit.z,list(p),list(hit)))
        assert len(res)>12
        return min(res),len(res)
    before,ns=probe(points)
    # 岩角也可能穿过脚底三角形内部。按真实三角面相交解最初接触的高度。
    hi=.093;lo=-.066
    assert not hard.overlap(model(hi))
    for j in range(22):
        mid=.5*(hi+lo)
        if hard.overlap(model(mid)) or before[0]+mid<0:lo=mid
        else:hi=mid
    original_cross=len(hard.overlap(model(0)))
    if abs(hi)<.00072 and not original_cross:shift=0.
    else:shift=hi+.000085
    assert abs(shift)<.056,(o.name,hi)
    chain=legs(person,o,cast,shift) if shift else {}
    bpy.context.view_layer.update()
    measured,idx=mesh(o,bpy.context.evaluated_depsgraph_get())
    actual=BVHTree.FromPolygons(measured,idx,all_triangles=True)
    after,nt=probe(measured)
    hits=hard.overlap(actual)
    lift=shift-hi
    count=len(hard.overlap(model(hi-.000032)))
    assert not hits and after[0]>=-.000012 and lift<.00075,(o.name,shift,after,len(hits))
    assert count or abs(after[0])<.00072,(o.name,after,count)
    return dict(足部=o.name,站姿=person['action'],位移米=shift,原最低点差米=before[0],原相交对数=original_cross,
      现最低顶点差米=after[0],微降后相交对数=count,相交对数=len(hits),净空米=lift,采样=nt,脚底=after[1],承托面=after[2],骨架=chain)

def fit(s,m,areas):
    log={}
    with cast_visible(s):
        hard=[o for o in s.objects if o.type=='MESH' and o.name.split('.')[0]in ['圆砾散铺','石径褐土','草甸与野径','整铺砂岩','桥身续石','石地衬层','接埠长桥承层','鹅卵石','石砖'] and not o.hide_render]
        assert len(hard)>5
        print('石路',len(hard),flush=True)
        terrain=surface(hard)
        for area in areas:
            cast=[o for o in s.objects if o.get('part')=='blocking.'+area and o.type=='MESH']
            items=log[area]=[]
            for person in m['rehearsal']:
                if person['area']!=area:continue
                for side in ['左','右']:
                    rec=sole_place(cast,person,side,bpy.context.evaluated_depsgraph_get(),terrain)
                    print(area,rec['足部'],rec['位移米'],rec['现最低顶点差米'],rec['相交对数'],rec['微降后相交对数'],flush=True)
                    items.append(rec)
            assert len(items)=={'courtyard':6,'lotuslake':4,'stonegate':4}[area]
    m['步位地面复测']=dict(说明='替身脚底逐顶点向下量测并与石材、土路和碎石逐三角面核对。低草不承重。取垂向刚接触的高度，保留人体手势、头部、膝盖及手中物。单位为米。',接触=log)
    bpy.context.view_layer.update()
    return log

if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k)
        fit(s,m,['courtyard','lotuslake']if k=='lotus'else ['stonegate'])
        persist(folder,k,s,m)

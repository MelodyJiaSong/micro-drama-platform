"""按真实网格测量静态排演的接触点。角度用弧度，距离用米。"""
from mathutils import Matrix,Vector as V
from mathutils.bvhtree import BVHTree
from contextlib import contextmanager
import bpy,math

@contextmanager
def cast_visible(scene):
    hidden=[c for c in bpy.data.collections if c.hide_viewport and (c.name.startswith(('18 ·','28 ·','recline','vow','接驳点'))or any(o.get('part','').startswith('blocking.')for o in c.objects))]
    for c in hidden:c.hide_viewport=False
    bpy.context.view_layer.update()
    try:yield
    finally:
        for c in hidden:c.hide_viewport=True
        bpy.context.view_layer.update()

def surface(objects):
    dg=bpy.context.evaluated_depsgraph_get();v=[];f=[]
    for o in objects:
        a=o.evaluated_get(dg);m=a.to_mesh()
        n=len(v)
        v.extend(a.matrix_world@p.co for p in m.vertices)
        m.calc_loop_triangles()
        f.extend(tuple(i+n for i in face.vertices) for face in m.loop_triangles)
        a.to_mesh_clear()
    assert f
    return BVHTree.FromPolygons(v,f,all_triangles=True)

def gap(o,bvh):
    points=[o.matrix_world@p.co for p in o.data.vertices]
    center=sum(points,V())/len(points);samples=[]
    for p in points:
        if p.z>center.z+.0001:continue
        a=bvh.ray_cast((p.x,p.y,.63),(0,0,-1),1)[0]
        if a is not None:samples.append((p.z-a.z,list(p),list(a)))
    if not samples:raise ValueError(o.name+' 没有承托')
    distance,point,face=min(samples)
    return dict(object=o.name,tested=len(samples),distance=distance,point=point,support=face)

def touch(scene,m,area,adjust=True):
    floors={'tomb':('墓园草地','墓道碎石'),'palace':('跪垫','绒面微鼓','手缝滚边','绒毯','整铺砂岩'),'hallway':('金边长毯','甬道整石','长廊地面','整铺砂岩')}
    if area=='mercy':
        floor=surface([o for o in scene.objects if o.type=='MESH' and o.get('part')=='maze.mercy'and o.name.startswith(('台心','八边包石','八角台身'))])
    else:
        floor=surface([o for o in scene.objects if o.type=='MESH' and o.get('part','').startswith(area+'.')and o.name.startswith(floors[area])])
    records=[];used=set()
    with cast_visible(scene):
        models=[o for o in scene.objects if o.get('part')=='blocking.'+area and o.type=='MESH']
        for a in m['rehearsal']:
            if a['area']!=area:continue
            if a['action']!='跪' and area=='palace':continue
            j=a['joints'];refs={k:V(v) for k,v in j.items()}
            def pick(name,point):
                which=[o for o in models if o.name.split('.')[0]==name and o not in used]
                obj=min(which,key=lambda o:(o.matrix_world.translation-point).length)
                assert (obj.matrix_world.translation-point).length<.11,(obj.name,point,list(obj.matrix_world.translation))
                used.add(obj)
                return obj
            for side in ['左','右']:
                shift={}
                for stem in (['足','膝']if a['action']=='跪' else ['足']):
                    name=side+stem
                    obj=pick(name,refs[name])
                    probe=gap(obj,floor)
                    fix=.00018-probe['distance'] if adjust else 0
                    if adjust:
                        assert abs(fix)<.105,(area,name,probe,fix)
                        obj.location.z+=fix
                        j[name][2]+=fix
                        bpy.context.view_layer.update()
                    result=gap(obj,floor)
                    records.append(dict(area=area,action=a['action'],colour=a['colour'],before=probe,after=result))
                    shift[stem]=V((0,0,fix))
                    assert abs(result['distance'])<.001,(area,obj.name,result)
                if adjust:
                    # 原小腿连的是踝而非足心；保持脚与踝的初始相对关系。
                    for stem,ds,de in [('大腿',V(),shift.get('膝',V())),('小腿',shift.get('膝',V()),shift['足'])]:
                        if (ds-de).length<1.e-6:continue
                        knee=refs[side+'膝']
                        if stem=='大腿':
                            hip=refs['胯部'];base=V((knee.x,knee.y,hip.z))
                            local=Matrix.Rotation(math.radians(a['degrees']),3,'Z').transposed()@(knee-hip)
                            base=hip+Matrix.Rotation(math.radians(a['degrees']),3,'Z')@V((local.x,0,0))
                        else:base=knee
                        rod=pick(side+stem,base)
                        pts=[p.co.z for p in rod.data.vertices]
                        old=rod.matrix_world.copy()
                        low,high=min(pts),max(pts)
                        start=old@V((0,0,low));end=old@V((0,0,high))
                        assert abs(start.z-base.z)<.008,(rod.name,start,base)
                        zaxis=(end+de-start-ds)
                        rod.location=start+ds
                        rod.rotation_euler=zaxis.to_track_quat('Z','Y').to_euler()
                        if rod.data.users>1:rod.data=rod.data.copy()
                        for point in rod.data.vertices:point.co.z=(point.co.z-low)*zaxis.length/(high-low)
                        rod.data.update()
        bpy.context.view_layer.update()
    print('承托复核',area,len(records),max(abs(r['after']['distance'])for r in records),flush=True)
    return records

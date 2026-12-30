"""Wind-shaped canopies and layered cliff edges. Small foliage stays in the .blend."""
from math import sin, cos, pi, tau, sqrt
from random import Random

import bmesh
from mathutils import Vector
from blocks import loop, sides
from settlement import Kit


def striations(s,titles,rough=.029):
    # Give exposed rock several facets per original block. Do not modify floors or openings.
    rng=Random(821)
    for obj in list(s.scene.objects):
        if obj.type!='MESH' or obj.name.split('.')[0] not in titles:continue
        mesh=obj.data
        if mesh.users!=1 or len(mesh.vertices)>330:continue
        bm=bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=3,use_grid_fill=True)
        bm.normal_update()
        rad=[max(abs(v.co[i]) for v in bm.verts) for i in range(3)]
        size=min(rad)
        for v in bm.verts:
            t=obj.location+v.co
            broken=sin(1.381*t.z+.312*t.x+.24*sin(t.y))
            k=(rng.uniform(-.93,1.04)+broken*.816)*min(.261,size*rough)
            v.co+=v.normal*k
            v.co.z+=rng.uniform(-.46,.46)*abs(k)
        bm.normal_update()
        for e in bm.edges:
            e.smooth=e.is_manifold and e.calc_face_angle(0)<.581
        for f in bm.faces:f.smooth=True
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()


def crowns(s,labels=('树冠',),ratio=1.,seed=894):
    """Replace non-rendering crown envelopes with fine forked sprays; keep them for lightweight GLB."""
    rng=Random(seed)
    r=rng.uniform
    for ob in tuple(s.scene.objects):
        if ob.type!='MESH' or ob.name.split('.')[0] not in labels:continue
        ob.visible_camera=False
        ob.visible_shadow=False
        ob.visible_glossy=False
        ob.visible_diffuse=False
        ob.visible_transmission=False
        ob['植被包络']='轻量预览'
        target=ob.users_collection[0]
        centre=Vector(ob.location)
        rad=Vector([max(abs(v.co[i]) for v in ob.data.vertices) for i in range(3)])
        tone=ob.active_material.get('类别')
        k=Kit(s,'枝梢与叶簇')
        for i in range(12):
            a=i*2.39996
            w=r(.42,.98)
            v=r(-.67,.74)
            tip=centre+Vector((cos(a)*w*rad.x,sin(a)*w*rad.y,v*rad.z))
            start=centre+Vector((0,0,-.46*rad.z))
            mid=start.lerp(tip,.64)+Vector((0,0,r(.071,.327)))
            k.rod(start,mid,.047,'bark',6,.021)
            k.rod(mid,tip,.026,'bark',6,.011)
            tip2=tip+Vector((.491*sin(a),-.491*cos(a),.42))
            k.rod(mid,tip2,.021,'bark',5,.008)
            for t in [tip,tip2]:
                spread=max(.36,min(1.54,rad.x*.48))
                # At a distance tight, broken clusters catch the light through gaps.
                for j in range(max(12,int(20*ratio))):
                    theta=r(0,tau)
                    delta=r(.04,1.22)*spread
                    v=Vector((delta*cos(theta),delta*sin(theta),r(-.64,.523)*spread))
                    leaf=t+v
                    u=(theta+r(-.836,.923))
                    length=r(.121,.342)*spread
                    a1=Vector((cos(u),sin(u),r(-.64,.59)))*length
                    b1=Vector((-sin(u),cos(u),r(-.29,.263)))*length*r(.37,.79)
                    midrib=leaf+a1*.502
                    k.poly(tone if j%7 else 'autumn',[leaf,midrib-b1,midrib+Vector((0,0,.056)),midrib+b1,leaf+a1],
                        [(0,1,2),(0,2,3),(1,4,2),(2,4,3)])
                radius=spread*.504
                pts=[]
                for j,(size,h) in enumerate([(.319,-.673),(.891,-.257),(.93,.109),(.688,.38),(.222,.57)]):
                    for ang in loop(9):
                        u=r(.587,1.438)*size*radius
                        pts.append(t+Vector((cos(ang)*u,sin(ang)*u,(h+r(-.218,.21))*radius)))
                k.poly(tone,pts,sides(9,5))
        for art in k.finish(small=True):
            if art.users_collection[0]!=target:
                art.users_collection[0].objects.unlink(art)
                target.objects.link(art)

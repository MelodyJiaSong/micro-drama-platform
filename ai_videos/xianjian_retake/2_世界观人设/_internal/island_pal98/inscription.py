"""六字刻石。取现有字模的前盖边界作为真实开槽轮廓，独立复测槽深和嵌层。"""
import bpy,bmesh,math,json
from mathutils import Matrix,Vector as V
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
from pathlib import Path
from collections import Counter

def solid(name,pts,faces,mat,strict=True):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(pts,[],faces)
    mesh.update()
    bm=bmesh.new()
    bm.from_mesh(mesh)
    wrong=sum(not e.is_manifold for e in bm.edges)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    volume=bm.calc_volume(signed=True)
    if volume<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    bm.to_mesh(mesh);bm.free()
    if strict:assert not wrong,(name,wrong)
    mesh.materials.append(mat)
    return mesh

def tessellate(text,panel):
    # X,Z 是正面书写平面。字体已经是独立网格，提取朝外三角面，绝不投射位图。
    source=text.data
    source.calc_loop_triangles()
    matrix=panel.matrix_world.inverted()@text.matrix_world
    points=[matrix@v.co for v in source.vertices]
    ymin=min(p.y for p in points)
    cap=[tuple(t.vertices) for t in source.loop_triangles if all(abs(points[j].y-ymin)<.00001 for j in t.vertices)]
    assert len(cap)>20,len(cap)
    fwd=[V((p.x*1000,p.z*1000)) for p in points]
    # Merge common triangle vertices and provide the full stone rectangle as the convex hull.
    vx=[V(x)for x in ((-171,-207),(171,-207),(171,207),(-171,207))]
    ids={};faces=[]
    for triangle in cap:
        row=[]
        for k in triangle:
            p=fwd[k];key=tuple(round(s,5)for s in p)
            if key not in ids:ids[key]=len(vx);vx.append(p)
            row.append(ids[key])
        if len(set(row))==3:faces.append(row)
    print('楷书前盖',len(vx),len(faces),flush=True)
    vr,_,fs,__,___,regions=delaunay_2d_cdt(vx,[],faces,0,.00025,True)
    print('刻面网格',len(vr),len(fs),sum(bool(v) for v in regions),flush=True)
    assert 900<sum(bool(v) for v in regions)<len(fs)
    # Record complete, oriented triangles before making vertical faces.
    tris=[];seen={}
    for row,mask in zip(fs,regions):
        i,j,k=row
        if (vr[j]-vr[i]).cross(vr[k]-vr[i])<0:j,k=k,j
        a=(i,j,k)
        for r,s in zip(a,a[1:]+a[:1]):
            assert (r,s)not in seen
            seen[r,s]=bool(mask)
        tris.append((a,bool(mask)))
    return vr,tris,seen

def engrave(panel,text,slate,dye):
    vr,tris,edges=tessellate(text,panel)
    front=-.0055;bed=-.0013;ink=-.00156
    # The colour is confined to the bottom 0.26 mm. The remaining 3.94 mm are visible relief.
    p=[];q=[];faces=[];inlay=[]
    ip={};iq={}
    def stone(a,y,step=0):
        key=a,y,step
        if key not in ip:
            x,z=vr[a]*.001
            ip[key]=len(p)
            p.append((x+math.copysign(step,x),y,z+math.copysign(step,z)))
        return ip[key]
    def paint(a,y):
        key=a,y
        if key not in iq:
            x,z=vr[a]*.001
            iq[key]=len(q)
            q.append((x,y,z))
        return iq[key]
    for tri,on in tris:
        faces.append([stone(i,bed if on else front)for i in tri])
        if on:
            inlay.append([paint(i,ink)for i in tri])
            inlay.append([paint(i,bed)for i in tri[::-1]])
    rim=[]
    for (u,v),on in edges.items():
        if (v,u)not in edges:
            assert not on
            rim.append((u,v))
            profile=[(front,0),(-.00518,.00205),(-.00425,.0035),(-.00212,.0045),(.0055,.0045)]
            for (a,da),(b,db)in zip(profile,profile[1:]):
                faces.append([stone(v,a,da),stone(u,a,da),stone(u,b,db),stone(v,b,db)])
        elif on and not edges[v,u]:
            faces.append([stone(v,bed),stone(u,bed),stone(u,front),stone(v,front)])
            inlay.append([paint(v,ink),paint(u,ink),paint(u,bed),paint(v,bed)])
    order=[rim[0][0]];d=dict(rim)
    while d[order[-1]]!=order[0]:
        order.append(d[order[-1]])
        assert len(order)<=len(rim)
    assert len(order)==len(rim)==4
    faces.append([stone(i,.0055,.0045)for i in reversed(order)])
    panel.modifiers.clear()
    panel.data=solid('石面 · 六字真刻',p,faces,slate)
    glyph=solid('墨迹 · 随刻槽入石',q,inlay,dye)
    text.data=glyph
    text.matrix_world=panel.matrix_world.copy()
    text['题字']='恩師靈月之墓'
    text['槽深毫米']=4.2
    text['墨层厚毫米']=.26
    text['材质说明']='刻痕底浅层沉积，和槽底共面接触。'
    bpy.context.view_layer.update()
    return verify(panel,text)

def verify(panel,text):
    def tree(o):
        mesh=o.data
        verts=[(panel.matrix_world.inverted()@o.matrix_world)@v.co for v in mesh.vertices]
        return BVHTree.FromPolygons(verts,[p.vertices[:] for p in mesh.polygons])
    surf=tree(panel);letter=tree(text)
    front=surf.ray_cast((.122,-.05,0),(0,1,0),1)[0].y
    direct=[];gaps=[];dyes=[];groups=Counter()
    t=panel.matrix_world.inverted()@text.matrix_world
    for poly in text.data.polygons:
        if len(poly.vertices)!=3 or poly.normal.y>-.98 or poly.area<.00000005:continue
        pt=t@poly.center
        orig=(pt.x,-.05,pt.z)
        hyp=surf.ray_cast(orig,(0,1,0),1)[0]
        top=letter.ray_cast(orig,(0,1,0),1)[0]
        floor=letter.ray_cast((pt.x,.02,pt.z),(0,-1,0),1)[0]
        if not all(v is not None for v in (hyp,top,floor)):continue
        direct.append(round((hyp.y-front)*1000,4))
        dyes.append(round((top.y-front)*1000,4))
        gaps.append(round(abs(hyp.y-floor.y)*1000,5))
        groups[round((.15-pt.z)/.058)]+=1
    print('笔画断面',len(direct),min(direct),max(direct),min(dyes),max(dyes),max(gaps),groups,flush=True)
    assert len(direct)>150 and min(direct)>4.16 and min(dyes)>3.9 and max(gaps)<.01
    return dict(points=len(direct),cut_mm=[min(direct),max(direct)],recess_mm=[min(dyes),max(dyes)],bondGapMax_mm=max(gaps),glyphSamples=groups)

def test():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    face=bpy.data.objects.new('碑心',bpy.data.meshes.new('面'))
    s.collection.objects.link(face)
    face.location=(1,37.216,.242)
    f=bpy.data.curves.new('碑铭','FONT');f.font=bpy.data.fonts.load('C:/Windows/Fonts/simkai.ttf')
    f.body='恩\n師\n靈\n月\n之\n墓';f.align_x='CENTER';f.align_y='CENTER';f.size=.058;f.extrude=.001
    o=bpy.data.objects.new('碑铭',f);s.collection.objects.link(o);o.location=(1,37.208,.247);o.rotation_euler.x=math.pi/2
    bpy.context.view_layer.update()
    mesh=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    tag=bpy.data.objects.new('墓碑阴文',mesh);s.collection.objects.link(tag);tag.matrix_world=o.matrix_world.copy()
    bpy.context.view_layer.update()
    print(engrave(face,tag,bpy.data.materials.new('石'),bpy.data.materials.new('墨')))
if __name__=='__main__':test()

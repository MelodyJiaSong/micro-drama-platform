"""南埠木舟。以两块横座共同支承桨身，肋间实木脚支承横座。以网格验证而非包围盒。"""
import sys,os,math,json
sys.path.insert(0,os.path.dirname(__file__))
import bpy,numpy as np
from mathutils import Vector as V,Matrix as M
from mathutils.bvhtree import BVHTree
from levels import D,load,persist
from littoral import contact,title,getcol
from niche import Work,objects
from sacred_stone import positions
from fenlight import field

def body(o):
    ob=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh=ob.to_mesh()
    try:
        verts=[ob.matrix_world@v.co for v in mesh.vertices]
        mesh.calc_loop_triangles()
        tris=[list(p.vertices) for p in mesh.loop_triangles]
        return np.array(verts),BVHTree.FromPolygons(verts,tris,all_triangles=True)
    finally:ob.to_mesh_clear()

def centre(o):return V(np.mean(positions(o),axis=0))

def geometry(s,m):
    parts=objects(s,'island.boat')
    seats=sorted([o for o in parts if title(o)=='横座'],key=lambda o:centre(o).y)
    assert len(seats)==2
    deck=[o for o in parts if title(o)=='舱板'];assert len(deck)==15
    seat_surfaces=[body(o)for o in seats]
    levels=[a[:,2].max()for a,b in seat_surfaces];assert abs(levels[0]-levels[1])<.00001
    W=Work(getcol(s,'island.boat'),'island.boat')
    prop=[];pairs=[]
    for seat,(a,b) in zip(seats,seat_surfaces):
        low=float(a[:,2].min())
        pt=centre(seat)
        plank=min(deck,key=lambda o:abs(centre(o).y-pt.y))
        square,plane=body(plank)
        y=min(pt.y+.054,max(pt.y-.054,centre(plank).y))
        top=float(square[:,2].max())
        legsize=low-top
        assert .024<legsize<.23
        for side in [-1,1]:
            x=pt.x+.36*side
            for edge in [-1,1]:
                for dy in [-1,1]:
                    p=V((x+edge*.042,y+dy*.052,top+.015))
                    q=plane.ray_cast(p,V((0,0,-1)),.028)[0]
                    assert q is not None and abs(q.z-top)<.00004,(plank.name,pt,y,q,top)
            o=W.box('船座 · 舱脚',(x,y,(low+top)*.5),(.096,.117,legsize),seat.active_material,.004)
            prop.append(o);pairs.append((o,seat,plank))
    bpy.context.view_layer.update()
    oar=s.objects['木桨'];blade=s.objects['桨叶']
    a=positions(oar)
    pivot=a.mean(axis=0)
    line=np.linalg.svd(a-pivot,full_matrices=False)[2][0]
    if line[1]<0:line=-line
    x=V(line);dest=V((x.x,x.y,0)).normalized()
    R=x.rotation_difference(dest).to_matrix().to_4x4()
    rotate=M.Translation(V(pivot))@R@M.Translation(-V(pivot))
    original={o.name:o.matrix_world.copy() for o in (oar,blade)}
    oar.matrix_world=rotate@original[oar.name];bpy.context.view_layer.update()
    v,tree=body(oar)
    dz=float(levels[0]-v[:,2].min()+.000003)
    results={}
    rails={p.name:body(p)[1]for p in parts if p not in (oar,blade)and p not in seats}
    for deg,dx,dy in [(10,-.03,.125),(13,.011,.133),(15,.017,.161),(17,-.062,.123),(21,.006,.085),(20,.059,.158),(12,-.028,.013),(8,-.058,.197),(9,.001,.204)]:
        turn=M.Translation(V(pivot))@M.Rotation(math.radians(deg),4,'Z')@M.Translation(-V(pivot))
        transform=M.Translation((dx,dy,dz))@turn@rotate
        for o in [oar,blade]:o.matrix_world=transform@original[o.name]
        bpy.context.view_layer.update()
        a,shaft=body(oar);b,fin=body(blade)
        # 桨托于两张座板，柄和叶作为榫口连接。除榫位外与舷肋无相交。
        overlaps={}
        for p in parts:
            if p in (oar,blade) or p in seats:continue
            tr=rails[p.name]
            cnt=len(shaft.overlap(tr))+len(fin.overlap(tr))
            if cnt:overlaps[p.name]=cnt
        print('横移',deg,dx,dy,overlaps,flush=True)
        if overlaps:continue
        assert len(shaft.overlap(fin))>0
        contactline=[]
        linepts=a[np.abs(a[:,2]-a[:,2].min())<.000018]
        bot=V(linepts[np.argmin(linepts[:,1])]);end=V(linepts[np.argmax(linepts[:,1])])
        assert end.y-bot.y>2.45
        for seat,(vert,mesh) in zip(seats,seat_surfaces):
            pos=centre(seat)
            errors=[]
            for off in [-.082,-.058,-.026,0,.019,.055,.083]:
                fraction=(pos.y+off-bot.y)/(end.y-bot.y)
                if not 0<fraction<1:continue
                u=bot.lerp(end,fraction)
                hit=mesh.ray_cast(u+V((0,0,.008)),(0,0,-1),.009)[0]
                if hit:
                    val=shaft.find_nearest(hit,.00012)[0]
                    if val:errors.append((val-hit).length)
            assert len(errors)>=3 and max(errors)<.00003,(seat.name,errors,bot,end)
            contactline.append(dict(横座=seat.name,木桨底缘间距=errors,相交三角形=len(shaft.overlap(mesh))))
        results=dict(桨叶侧移=dx,顺船前移=dy,绕竖轴度=deg,桨柄高差=float(a[:,2].max()-a[:,2].min()),净移高=dz,桨座接触=contactline,其他相交=overlaps,榫接=len(shaft.overlap(fin)))
        break
    assert results
    results['支承']=[]
    for o,seat,plank in pairs:
        vv,tr=body(o)
        delta0=abs(vv[:,2].min()-body(plank)[0][:,2].max());delta1=abs(vv[:,2].max()-body(seat)[0][:,2].min())
        assert max(delta0,delta1)<.000015
        results['支承'].append(dict(舱脚=o.name,横座=seat.name,舱板=plank.name,舱脚上下隙=[float(delta1),float(delta0)]))
    print(results,flush=True)
    m['泊位']['木桨横座']=results
    assert not contact(s,m)
    assert m['水阵远景']['指纹']==field(s)['指纹']
    bpy.context.view_layer.update()
    return results

if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k)
        geometry(s,m)
        persist(folder,k,s,m)

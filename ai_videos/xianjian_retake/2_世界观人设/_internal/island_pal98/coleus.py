"""宫门外石墙受光、双金毯边、山茶花实形及风雨后落物贴地。"""
import sys,os,math,random,collections
sys.path.insert(0,os.path.dirname(__file__))
import bpy
from mathutils import Vector as V,Matrix
from math import sin,cos,pi,tau
from retinue import actual
from wallfoot import bounds
from monsoon import area
from stonefinish import finish
from levels import persist,load,D

def objects(s,tag,stem=''):
    return [o for o in s.objects if o.type=='MESH'and o.get('part')==tag and o.name.startswith(stem)]

def rug(s):
    strips=[o for o in objects(s,'hallway.carpet')if '捻金'in o.active_material.name]
    mid=[o for o in strips if .0029<min(o.dimensions)<.0031 or .0029<min(o.dimensions.x,o.dimensions.y)<.0031]
    assert len(mid)==4
    for o in mid:bpy.data.objects.remove(o,do_unlink=True)
def checkbands(s):
    strips=[o for o in objects(s,'hallway.carpet')if '捻金'in o.active_material.name]
    assert len(strips)==8
    _,bv,labels=actual(strips)
    result={}
    for pos in [1.4,4.4,8.1]:
        out=[]
        for side in (-1,1):
            names=set()
            for j in range(251):
                x=side*(.845+j*.000337)
                _,_,i,_=bv.ray_cast((x,pos,.08),(0,0,-1),.11)
                if i is not None:names.add(labels[i])
            assert len(names)==2,(pos,side,names)
            out.append(sorted(names))
        result[str(pos)]=out
    for x in [-.713,0,.713]:
        names=set()
        for y0 in (.532,8.178):
            for j in range(371):
                _,_,i,_=bv.ray_cast((x,y0+j*.00034,.08),(0,0,-1),.11)
                if i is not None:names.add(labels[i])
        assert len(names)==4,(x,names)
        result['端'+str(x)]=sorted(names)
    return result

def replace(o,vs,fs,mats,ids):
    mesh=bpy.data.meshes.new(o.name+' · 筋脉')
    mesh.from_pydata(vs,[],fs);mesh.update()
    for mat in mats:mesh.materials.append(mat)
    mesh.polygons.foreach_set('material_index',ids)
    mesh.polygons.foreach_set('use_smooth',[True]*len(fs))
    o.data=mesh

def sprout(s):
    # 维持原丛各枝的落点。复叶轮廓为椭圆披针形，带主脉与叶缘扭转。每簇七瓣另叠六瓣与花丝。
    stam=finish('淡金花丝',['B26617','BD851C','DCAB37','F6CF61'],21,213,.0003,(.353,.621))
    sepal=finish('茶萼',['162715','223D1B','3D5221','5D6A30'],26,212,.0003,(.38,.68))
    rng=random.Random(55120);u=rng.uniform
    count=collections.Counter()
    for o in sorted(objects(s,'stonegate.bush','叶丛')+objects(s,'stonegate.bush','山花'),key=lambda o:o.name):
        g=o.data;flower=o.name.startswith('山花')
        assert len(g.vertices)%5==0
        ps=[p.co.copy()for p in g.vertices];first=o.active_material
        vs=[];fs=[];ids=[]
        def face(verts,slot):
            fs.append(verts);ids.append(slot)
        def within(rows,cols,fn,slot):
            start=len(vs)
            for i in range(rows+1):
                r=i/rows
                for j in range(cols+1):
                    vs.append(tuple(fn(r,2*j/cols-1)))
                    if i and j:
                        a=len(vs)-1
                        face((a-cols-2,a-1,a,a-cols-1),slot)
        def twig(a,b,r,slot,sides=4):
            q=(b-a).normalized()
            ref=q.orthogonal().normalized()*r
            side=q.cross(ref)
            first=len(vs)
            for centre,width in [(a,1.),(b,.72)]:
                for j in range(sides):
                    f=tau*j/sides
                    vs.append(tuple(centre+(ref*cos(f)+side*sin(f))*width))
            for j in range(sides):
                x=first+j;y=first+(j+1)%sides
                face((x,y,y+sides,x+sides),slot)
            face(tuple(range(first+sides,first+2*sides)),slot)
        if not flower:
            for i in range(0,len(ps),5):
                a,l,m,r,b=ps[i:i+5];d=b-a
                side=(r-l)*.5;plane=d.cross(side).normalized()
                if plane.z<0:plane.negate()
                rise=(m-(a+b)*.5)*u(.74,1.08)
                w=u(.65,1.014);phase=u(-3,3);sag=u(-.013,.008)
                def blade(t,h):
                    shape=max(0,sin(t*pi))
                    arc=.004+shape**.792*(.927+t*.131)
                    skew=1+.076*sin(4*t+phase)*h+.028*sin(t*21*pi+phase)*h*h
                    lift=(-.0031*abs(h)+.00112*cos(8*h)*arc+sag*h*t*t+.0012*sin(5*t+phase)*h)*shape
                    return a+d*t+rise*shape+side*(w*arc*h*skew)+plane*lift
                within(9,4,blade,0)
                if i%15==0:
                    twig(a-V((0,0,u(.021,.062))),a,.00121,2)
                count['叶']+=1
        else:
            assert len(ps)%35==0
            for i in range(0,len(ps),35):
                center=ps[i];az=u(0,tau);tilt=u(.13,1.16)
                normal=V((sin(tilt)*cos(az),sin(tilt)*sin(az),cos(tilt)))
                ex=V((-sin(az),cos(az),0));ey=normal.cross(ex)
                scale=u(.633,1.019)
                twig(center-V((0,0,.085)),center+normal*.005,.00278,2,6)
                for n,radius,height,width,slot in [(7,.068,.026,.031,0),(6,.04,.039,.022,0),(5,.029,-.011,.011,2)]:
                    for j in range(n):
                        ang=az*.768+tau*(j+.32*(n%2)+u(-.063,.063))/n
                        d=ex*cos(ang)+ey*sin(ang);sv=normal.cross(d)
                        reach=radius*scale*u(.896,1.053)
                        broad=width*scale*u(.932,1.054);z=height*u(.766,1.17)*scale;tw=u(-.006,.006)
                        def petal(t,h):
                            rr=max(0,sin(t**1.33*pi))
                            edge=rr**.505
                            off=tw*h*edge+.006*h*h*edge+.0017*sin(11*h+ang)*t**4
                            return center+d*(reach*t)+sv*(h*broad*(.011+edge))+normal*(z*t**1.46+off-.003*sin(t*pi))
                        within(7,5,petal,slot)
                        count['花瓣' if not slot else '花萼']+=1
                for j in range(13):
                    ang=j*2.3999
                    d=(ex*cos(ang)+ey*sin(ang))*u(.0017,.011)
                    h=center+normal*u(.015,.026)+d
                    twig(center,h,.000667,1)
                    twig(h-normal*.0006,h+normal*.00254,.00159,1,5)
                count['花']+=1
        replace(o,vs,fs,[first,stam,sepal],ids)
        if flower:
            o['原七瓣花心数']=len(ps)//35
        o['重绘叶形']=True
    return dict(count)

def fall(s,adjust=False):
    # 每件以真实石径、卵石及台阶为承托。取完整三角面的首次接触，防止只按叶心或最低点贴地。
    objs=objects(s,'stonegate.aftermath')
    if not objs:return {}
    if adjust:
        sticks=sorted([o for o in objs if o.name.startswith('枯枝')],key=lambda o:o.name)
        assert len(sticks)==2
        for o,(x,y) in zip(sticks,[(.577,-.70),(-.331,-1.08)]):
            o.matrix_world=Matrix.Translation((x,y,.036))@V((.14,.069,0)).to_track_quat('Z','Y').to_matrix().to_4x4()
        bpy.context.view_layer.update()
    ground=objects(s,'stonegate.ground')+objects(s,'hallway.carpet')+objects(s,'hallway.floor')+objects(s,'stonegate.doors')
    ground+=[o for o in objects(s,'stonegate.bridge')if min(bounds(o)[4:])<.3 and bounds(o)[5]<.39]
    _,tree,owners=actual(ground)
    out={}
    for ob in sorted(objs,key=lambda o:o.name):
        coords,bv,_=actual([ob])
        h=min(p.z for p in coords)
        heights=[];hits=[]
        for q in coords:
            hit,_,idx,dist=tree.ray_cast((q.x,q.y,max(.26,h+.078)),(0,0,-1),1)
            if hit is not None:
                heights.append((q.z-hit.z,owners[idx]))
        if not heights:raise ValueError((ob.name,bounds(ob)))
        g,label=min(heights)
        if adjust:
            # 先将叶背移到量得的石面上，再检查叶片中段的石尖。
            dg=bpy.context.evaluated_depsgraph_get()
            tmp=ob.evaluated_get(dg);mesh=tmp.to_mesh();mesh.calc_loop_triangles()
            fs=[tuple(t.vertices)for t in mesh.loop_triangles];tmp.to_mesh_clear()
            from mathutils.bvhtree import BVHTree
            def overlap(dz):
                t=BVHTree.FromPolygons([(p.x,p.y,p.z+dz)for p in coords],fs,all_triangles=True)
                return bool(t.overlap(tree))
            lo=-g-.00009;hi=lo+.000268
            while overlap(hi):
                hi+=.00054
                assert hi-lo<.097,(ob.name,g)
            if overlap(lo):
                for _ in range(13):
                    m=(lo+hi)*.5
                    if overlap(m):lo=m
                    else:hi=m
            trans=ob.matrix_world.copy()
            trans.translation.z+=hi+.000083
            ob.matrix_world=trans
            if ob.name.startswith(('枯枝','落叶.061')):print('调高',ob.name,ob.hide_render,g,hi,list(ob.location),flush=True)
            continue
        # 以反向平移的整张片体检验，不以单点阈值掩饰离地。
        assert not tree.overlap(bv),(ob.name,g,'穿面',list(ob.location),ob.hide_render,bounds(ob))
        if g>.00052:
            from mathutils.bvhtree import BVHTree
            tmp=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
            mesh=tmp.to_mesh();mesh.calc_loop_triangles();fs=[tuple(t.vertices)for t in mesh.loop_triangles];tmp.to_mesh_clear()
            for z in [.00011,.00023,.00039,.00051]:
                t=BVHTree.FromPolygons([(p.x,p.y,p.z-z)for p in coords],fs,all_triangles=True)
                hits=t.overlap(tree)
                if hits:g=z;label=owners[hits[0][1]];break
        assert -.00005<=g<=.00052,(ob.name,g,'架空')
        out[ob.name]=dict(gapUpper=g,support=label)
    if adjust:
        bpy.context.view_layer.update()
        return fall(s)
    assert len(out)==65
    return out

def daylight(s,k):
    # 两侧分别独立布置墙外天光反射，只照屋角，不改全局曝光。
    c=s.objects['门前东壁'].users_collection[0]
    wet=k=='shuiyue_after'
    for side in [-1,1]:
        ob=area(s,c,'东侧折光'if side>0 else'西侧折光',(9.19*side,.887,2.887),(6.436*side,1.77,1.62),(4.43,3.108),648 if wet else 752,(.833,.91,1.)if wet else(.951,.969,1.))

def revise(s,m,k):
    rug(s);daylight(s,k)
    m['宫门山茶']=sprout(s)
    bpy.context.view_layer.update()
    m['甬道两道金线']=checkbands(s)
    m['宫门风物落点']=fall(s,True)
    print('宫门',k,m['宫门山茶'],len(m['宫门风物落点']),flush=True)
def verify(s,m,k):
    foliage=[o for o in objects(s,'stonegate.bush')if o.get('重绘叶形')]
    counts=m['宫门山茶']
    assert len(foliage)==154 and sum(o.get('原七瓣花心数',0)for o in foliage)==counts['花']
    # 枯枝在改编备选中，默认关闭。重开工程须先让依赖图求出它的摆放矩阵，再实测。保留原镜头可见性。
    hidden={co for ob in objects(s,'stonegate.aftermath') for co in ob.users_collection if co.hide_viewport}
    for co in hidden:co.hide_viewport=False
    bpy.context.view_layer.update()
    try:
        sticks=objects(s,'stonegate.aftermath','枯枝')
        assert all((o.matrix_world.translation-o.location).length<.0001 for o in sticks)
        return dict(花叶=counts,双线=checkbands(s),风物=fall(s),改编备选关层=sorted(c.name for c in hidden))
    finally:
        for co in hidden:co.hide_viewport=True
        bpy.context.view_layer.update()
if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k)
        revise(s,m,k)
        persist(folder,k,s,m)

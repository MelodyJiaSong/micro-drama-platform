"""重建两处药草。以 m07 留存的七株根、折点和顶点为准，校验三角面接触及真实着地点。"""
import sys,shutil,hashlib,datetime
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from atelier import *
from mathutils.bvhtree import BVHTree
def hashfile(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def parts(name):
    return {o.name.split(' · ')[-1]:o for o in bpy.data.objects if o.name.startswith(name+' · ') and o.type=='MESH' and not o.hide_render}
def measure(name,objects):
    # 首先按共顶点分簇，再按真实三角面相交合并，射线验证每个合并簇穿过地面。
    verts=[];triangles=[];tags=[]
    for material,o in objects.items():
        base=len(verts)
        verts.extend([o.matrix_world@v.co for v in o.data.vertices])
        o.data.calc_loop_triangles()
        for t in o.data.loop_triangles:
            triangles.append(tuple(i+base for i in t.vertices));tags.append(material)
    parent=list(range(len(verts)))
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]];i=parent[i]
        return i
    def union(i,j):
        a,b=root(i),root(j)
        if a!=b:parent[b]=a
    for a,b,c in triangles:union(a,b);union(b,c)
    ids=[root(t[0])for t in triangles]
    before=len(set(ids))
    tree=BVHTree.FromPolygons(verts,triangles,all_triangles=True,epsilon=0.)
    crossings=set()
    for a,b in tree.overlap(tree):
        if ids[a]!=ids[b]:
            crossings.add(tuple(sorted([ids[a],ids[b]])))
            union(ids[a],ids[b])
    groups={}
    for i,v in enumerate(verts):groups.setdefault(root(i),[]).append(i)
    floor=bpy.data.objects['主地表']
    inv=floor.matrix_world.inverted()
    details=[];bad=[]
    for idx,values in groups.items():
        low=min((verts[i] for i in values),key=lambda p:p.z)
        hit,pos,n,face=floor.ray_cast(inv@(low+V((0,0,.8))),inv.to_3x3()@V((0,0,-1)),distance=1.8)
        assert hit
        level=(floor.matrix_world@pos).z
        top=max(verts[i].z for i in values)
        gap=round((low.z-level)*1000,3)
        mats=sorted({s for s,p in zip(tags,ids)if root(p)==idx})
        q=dict(low=list(low),baseGapMm=gap,apexHeightMm=round((top-level)*1000,3),vertices=len(values),parts=mats)
        if gap>=0 or top<=level:bad.append(q)
        details.append(q)
    stamp(name,'网格组件',before,'接触后',len(groups),'未接地',len(bad))
    return dict(objects={o.name:len(o.data.vertices)for o in objects.values()},triangles=len(triangles),islands=before,
          intersections=len(crossings),units=len(groups),detached=len(bad),groups=details)
def stalks(name,obs):
    red=name=='止血草'
    src=obs['新枝'].data
    stride=21 if red else 81
    assert len(src.vertices)==stride*(4 if red else 3),len(src.vertices)
    for first in range(0,len(src.vertices),stride):
        yield [sum((src.vertices[i].co for i in range(j,j+7)),V())/7 for j in range(first,first+21,7)]
def build(name,obs):
    red=name=='止血草'
    assert all(o.matrix_world==obs['新枝'].matrix_world and o.get('功能')=='soft' and o.data.users==1 for o in obs.values())
    stem='新枝';rib='新禾';petal='朱叶'if red else'药紫'
    geo={n:Geo()for n in obs}
    r=random.Random(9341 if red else 6338)
    centers=list(stalks(name,obs))
    def ray(a):return V((cos(a),sin(a),0))
    up=V((0,0,1))
    def petalblade(mat,q,axis,w,h,side,curve):
        # 两列渐收的边和中央细脊。根部从花萼内部伸出。
        coords=[];faces=[]
        for i in range(9):
            t=i/8
            radius=(.04+sin(pi*t)**.76)*w*(.67+.61*t)
            p=q+axis*t+up*(h*sin(pi*t))+side*(curve*t*t)
            for j in (-1,0,1):coords.append(tuple(p+side*(radius*j)+up*(abs(j)*radius*.31)))
            k=i*3
            if i:faces.extend([(k-3,k,k+1,k-2),(k-2,k+1,k+2,k-1)])
        geo[mat].add(coords,faces)
    def corolla(q,size,a):
        s=size
        geo['蕊黄'].ball(q,(s*.0037,s*.0037,s*.0028),n=9,m=5,flutter=.04)
        for j in range(5):
            b=a+j*tau/5+r.uniform(-.1,.1)
            vec=ray(b)*r.uniform(.0125,.0165)*s+up*r.uniform(.0006,.0067)*s
            petalblade(petal,q,vec,.005*s,.0018*s,ray(b+pi/2),.001*s)
    for m,(base,bend,tip)in enumerate(centers):
        geo[stem].branch([base,bend,tip],[.0067,.0049,.0028],10)
        a0=2.39*m+.27
        def attach(t):
            return base.lerp(bend,t/.34) if t<.34 else bend.lerp(tip,(t-.34)/.66)
        for j in range(8):
            angle=j*2.4+a0+r.uniform(-.28,.28)
            a=attach(.185+j*.077+r.uniform(-.014,.014))
            d=ray(angle);across=ray(angle+pi/2)
            # 叶柄、叶轴与叶面按同一条曲线取样。
            foot=a+d*.028+up*.016
            vec=d*r.uniform(.078,.147)+up*r.uniform(-.035,.057)
            width=r.uniform(.019,.035)*(.8 if red else 1.13)
            lift=r.uniform(.016,.038)
            roll=r.uniform(-.44,.44);side=across*cos(roll)+up*sin(roll)
            path=[];points=[];faces=[]
            for n in range(11):
                t=n/10;w=width*(.01+sin(pi*t)**.92)*(1.1-.35*t)
                q=foot+vec*t+up*(lift*sin(pi*t))+across*(.008*t*t)
                path.append(q)
                for b in (-1,0,1):
                    margin=side*(w*b)-up*(w*abs(b)*(.19+.09*cos(n*.8)))
                    points.append(tuple(q+margin))
                k=n*3
                if n:faces.extend([(k-3,k,k+1,k-2),(k-2,k+1,k+2,k-1)])
            material=['青冈叶','黄绿叶'][int((m+j)%3==0)]
            geo[material].add(points,faces)
            geo[rib].branch([a,*path],[.0019]+[.00125-.00098*t/10 for t in range(11)],6)
            for i in (2,4,6):
                for b in (-1,1):
                    outer=V(points[3*(i+2)+1+b])
                    geo[rib].pole(path[i],path[i+2].lerp(outer,.89),.00042,.00012,5)
        for j in range(10 if red else 6):
            a=2.431*j+m*.48
            if red:
                start=attach(1-.021*j)
                delta=ray(a)*(.025+.013*j/9)+up*r.uniform(.046,.064)
                q=start+delta
                # 茎上伸出花梗，末端穿入花心，红苞从茎内起，不留虚接。
                geo[stem].branch([start,start+delta*.48+up*.006,q],[.0017,.0012,.00092],7)
                petalblade(petal,start,delta,.0138,.006,ray(a+pi/2),0.)
                corolla(q,.58,a)
            else:
                q=tip+ray(a)*r.uniform(.03,.052)+up*r.uniform(.019,.067)
                geo[stem].branch([tip,tip.lerp(q,.48)+up*.008,q],[.00152,.00121,.00094],7)
                corolla(q,r.uniform(1.4,1.64),a)
    for n,o in obs.items():
        g=geo[n]
        assert g.v and g.f,(name,n)
        model=o.data
        model.clear_geometry()
        model.from_pydata(g.v,[],g.f)
        model.update()
        assert not model.validate()
        model.polygons.foreach_set('use_smooth',np.ones(len(model.polygons),dtype=bool))
    return [[list(p)for p in triple]for triple in centers]
def process():
    old=HERE/'m07';dest=WORK/'botanical730'
    dest.mkdir(exist_ok=True,parents=True)
    before=old/'hill.blend';after=dest/'hill.blend'
    assert not after.exists()
    assert hashfile(before)=='c3c0d26f5a04f743940473cb7319bd2866a8ea91310a1fc2a21e89c808d107b2'
    bpy.ops.wm.open_mainfile(filepath=str(before),use_scripts=False,load_ui=True)
    scene=bpy.context.scene
    assert scene.frame_current==1 and scene.unit_settings.scale_length==1.
    log=dict(source=hashfile(before),script=hashfile(Path(__file__)),time=datetime.datetime.now().astimezone().isoformat(),
       method='按共顶点分岛，BVH 三角面实体相交合并。每簇最低顶点与同 XY 主地表射线交点之差应为负，最高点应高于交点。',plants={})
    for name in ['止血草','龙涎草']:
        objects=parts(name)
        stamp(name,'待修',list(objects))
        rec=log['plants'][name]=dict(before=measure(name,objects))
        rec['localStems']=build(name,objects)
        bpy.context.view_layer.update()
        rec['after']=measure(name,objects)
    dump(dest/'plants.json',log)
    assert not any(z['after']['detached'] for z in log['plants'].values())
    assert all(im.packed_file for im in bpy.data.images if im.source=='FILE'and im.users)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(after),compress=True,relative_remap=False)
    log['project']=hashfile(after)
    dump(dest/'plants.json',log)
    stamp(after,log['project'])
if __name__=='__main__':process()

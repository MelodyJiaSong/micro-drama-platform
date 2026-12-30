"""坳口与潮间地。保留路肩、潮线、岛上站位和船身，物理压低谷口外灌丛、细化野岸石与藤叶。"""
import sys,os,math,random,hashlib,collections,json
sys.path.insert(0,os.path.dirname(__file__))
from math import pi,tau,sin,cos
import bpy,numpy as np
from mathutils import Vector as V
from levels import D,load,persist
from fenlight import field,included,merge,caress
from sacred_stone import positions,place_data
from littoral import title,getcol,unpack,contact,number
from niche import Work,objects
from stonefinish import finish,put
from monsoonwoods import scan
from supports import surface
from memorial import camera
from monsoon import area
from habitat import Earth
from ecology import place

def curve(x):
    x=np.clip(x,0,1)
    return x*x*(3.-2.*x)

def update(o,g):
    inv=np.asarray(o.matrix_world.inverted())
    local=g@inv[:3,:3].T+inv[:3,3]
    assert np.isfinite(local).all()
    if o.data.users>1:o.data=o.data.copy()
    o.data.vertices.foreach_set('co',np.ascontiguousarray(local,dtype=np.float32).ravel())
    o.data.update()

def floorprint(s,m):
    """使长焦与广角看向同一条自然山谷，透视机位不穿灌丛。"""
    for k in ['path','landing','forest','spark']:
        name=k+'_plan'
        q=m['cameras'].get(name)
        if not q:continue
        eye=q['eye'][:2]+[16.2 if k in ('forest','spark') else 13.8]
        camera(s,m,name,eye,q['target'],q['lens'],q['span'])
    for name,x,y in [
        ('landing_front',(-33.84,-217.247,1.955),(-32.892,-209.661,.196)),
        ('landing_side',(-23.377,-211.604,1.599),(-32.25,-210.97,-.029)),
        ('landing_wide',(-39.103,-217.69,2.895),(-32.671,-209.004,.244)),
        ('path_front',(-33.848,-163.104,1.627),(-31.624,-154.06,1.363)),
        ('path_reverse',(-33.457,-152.581,1.655),(-31.841,-161.194,1.315)),
        ('path_wide',(-33.872,-165.237,2.244),(-30.752,-154.731,1.314)),
        ('path_side',(-32.168,-160.752,1.404),(-33.563,-156.553,1.162))]:
        if name not in m['cameras']:continue
        lens={'landing_front':28.55,'landing_side':34.7,'landing_wide':23.8}.get(name,m['cameras'][name]['lens'])
        camera(s,m,name,x,y,lens)
    bpy.context.view_layer.update()

def rockset():
    # 大面的青灰砂岩沿顺层理走，凹坑有点状湿苔。改用石面本身的实尺纹理。
    lut=[
        ('181F20','31383B','5D6054','9B937F','4E581D'),
        ('1C1D1D','343937','595954','8A8B7D','465222'),
        ('211E19','403836','635E53','958B7E','344B20'),
        ('151D1C','2E3938','5C6153','857E70','596526')]
    sets=[]
    for group in (0,1):
        out=[]
        for idx,(*col,green)in enumerate(lut):
            mt=finish(('谷侧节理' if group else '潮池玄石')+str(idx),col,1.16+.117*idx,144+idx*23,
                    .00484,(.41,.815) if group else (.281,.732),
                    (.94,.96,2.45 if group else 1.689),0,.039 if group else .077,green,True)
            scan(mt,'rocky_terrain',.525,.647,.376,.01246,(.412,.452,.412))
            bs=caress(mt,(.73,.783,.731)if group else(.669,.751,.697))
            bs.inputs['Specular IOR Level'].default_value=.278
            bs.inputs['Coat Roughness'].default_value=.375
            out.append(mt)
        sets.append(out)
    return sets

def fitted_coast(s,m,stone):
    cnt=collections.Counter()
    for o in objects(s,'island.pebble')+objects(s,'island.landing'):
        name=title(o)
        if name in ('潮石','海脚潮石','岸边碎石 · 登埠','浅滩 · 泥砂'):
            i=number(o)%4;put(o,stone[i])
            if name!='潮石':continue
            a=positions(o)
            assert len(a)%154==0,len(a)
            b=a.reshape((-1,154,3))
            centre=b.mean(axis=1,keepdims=True)
            r=np.max(np.abs(b-centre),axis=1,keepdims=True)
            rng=np.random.default_rng(364485+i)
            u=lambda l,h:rng.uniform(l,h,(len(b),1,1))
            # 舟身外侧的礁石。岸石沉到水线下，间隙中保留可窥见的潮沟。
            active=(centre[:,:,[0]]<-35.33)|(centre[:,:,[0]]>-29.532)
            x,y,z=np.moveaxis((b-centre)/np.maximum(.0003,r),2,0)
            fold=np.minimum(np.maximum(.834+.12*x+.186*y,z*0+.542),z)
            tmp=b.copy();rr=r[:,:,2]
            tmp[:,:,2]=centre[:,:,2]+rr*fold
            tmp[:,:,0]+=(rr*(np.sin(5.141*z+2.43*y)*.048+.085*fold))
            tmp[:,:,1]+=(rr*(np.sin(5.621*z+2.05*x)*.043-.101*fold))
            w=u(.58,1.0);tmp[:,:,:2]=centre[:,:,:2]+(tmp[:,:,:2]-centre[:,:,:2])*w
            asc=u(-.446,.221)
            tmp[:,:,2:]=centre[:,:,2:]+(tmp[:,:,2:]-centre[:,:,2:])*u(.664,1.456)+r[:,:,2:]*(asc+.21*np.sin(centre[:,:,0:1]*1.728))
            tmp[:,:,2:]=np.minimum(tmp[:,:,2:],b[:,:,2:]+.317)
            b[:]=np.where(active,tmp,b)
            update(o,a);cnt['潮石']+=len(b)
        elif name=='浅滩草地':
            for slot in o.material_slots:
                mt=slot.material.copy();slot.link='OBJECT';slot.material=mt
                caress(mt,(.465,.567,.351) if '苇苔'in mt.name else(.487,.421,.346))
    for o in objects(s,'island.jetty')+objects(s,'island.boat'):
        if title(o) not in ('登岛原木','横座','舱板','实木舷'):continue
        mt=o.active_material
        if not mt or mt.get('浸水落光'):continue
        bs=caress(mt,(.887,.762,.552))
        nt=mt.node_tree
        bs.inputs['Coat Roughness'].default_value=.314
        bs.inputs['Specular IOR Level'].default_value=.167
        for n in nt.nodes:
            if n.label=='渗水反光层':
                for j,value in enumerate((.464,.582,.012,.256),1):n.inputs[j].default_value=value
            if n.label=='水分边界':n.inputs['Scale'].default_value=2.42
        mt['浸水落光']=True;cnt['木材']+=1
    bpy.context.view_layer.update()
    assert not contact(s,m)
    return dict(cnt)

def fold_material(g,mat,pts):
    """自然折页。细叶从真实藤根长出，叶端和叶脊都随叶向弯折。"""
    v,f=g.bins[mat]
    o,d,b=pts
    delta=V((0,0,min(.022,.164*d.length)))
    z=len(v)
    v.append(o)
    for i in range(1,6):
        t=i/6;a=sin(pi*t)
        mid=o+d*t+delta*a
        half=b*a**.811*(1.193-.47*t)
        v.extend((mid-half,mid+delta*(.245*a),mid+half))
        k=z+3*i-2
        if i==1:f.extend(((z,k,k+1),(z,k+1,k+2)))
        else:f.extend(((k-3,k,k+1,k-2),(k-2,k+1,k+2,k-1)))
    v.append(o+d)
    f.extend(((z+13,z+16,z+14),(z+14,z+16,z+15)))

def fronds(s,m,wall,ys,ll,rr):
    from monsoonwoods import foliage
    from littoral import unpack
    g=foliage('石蕨');r=random.Random(91623)
    u=r.uniform
    roots=[];leaves=0
    for j in range(227):
        y=u(-171,-140.7)
        west=j%5!=0
        e=np.interp(y,ys,rr if not west else ll)
        dx=1 if west else -1
        z=u(.046,.962 if west else .325)
        if j%6==0:z+=u(.057,2.714)
        hit,normal,*_=wall.ray_cast((e+dx*1.13,y,z),(-dx,0,0),2.39)
        if hit is None or dx*(hit.x-e)>-.048:continue
        if not west and hit.x<e+.25:continue
        ground=hit-V((dx*.021,0,.011))
        roots.append(list(ground))
        for _ in range(r.randint(3,7)):
            phi=u(-1.27,1.27)
            axis=V((dx*cos(phi),sin(phi),0))
            cross=V((-axis.y,axis.x,0))
            size=u(.131,.471);span=u(.121,.335)
            if not west:size*=.667
            a=ground
            tone=r.choice(g.tree)
            for step in range(1,13):
                t=step/12
                p=ground+size*axis*t+V((0,0,span*(2.437*t-2.071*t*t)))
                g.geo.rod(g.wood[0],a,p,.0022*(1-.493*t),.0021*(1-.493*t),5)
                a=p
                if step==1:continue
                for j1 in [-1,1]:
                    lng=size*u(.218,.319)*sin(pi*(t*.916))**.595
                    d=(cross*j1+axis*(.372+t*.338)+V((0,0,u(-.314,.378))))*lng
                    b=V((-d.y,d.x,0)).normalized()*min(.0167,lng*.244)
                    fold_material(g.leaves,tone,(p,d,b));leaves+=1
    col=getcol(s,'island.ravine')
    unpack(g.geo,col,'island.ravine','山蕨 · 叶轴')
    unpack(g.leaves,col,'island.ravine','叶片 · 山蕨')
    return dict(根数=len(roots),羽片=leaves)

def close_leaf(o,a,edge):
    # 几何实测面为一张四边片和两张三角面。近崖叶片重建连续叶脊，远处保留原有轮廓。
    from habitat import Earth
    src=o.data
    polys=np.empty(len(src.polygons),np.int32);src.polygons.foreach_get('loop_total',polys)
    tri=np.flatnonzero((polys[:-2]==4)&(polys[1:-1]==3)&(polys[2:]==3))
    if not len(tri):return 0
    ind=np.empty(len(src.loops),np.int32);src.loops.foreach_get('vertex_index',ind)
    start=np.empty(len(src.polygons),np.int32);src.polygons.foreach_get('loop_start',start)
    ids=ind[start[tri]]
    ok=np.all(ind[start[tri,None]+np.arange(10)]==ids[:,None]+np.array([0,1,2,3,1,4,2,2,4,3]),axis=1)
    ids=ids[ok];tri=tri[ok]
    if not len(ids):return 0
    x,y,z=a[ids].T
    zone=((x<edge(y,False)+.36)&(x>edge(y,False)-1.23)) | ((x>edge(y,True)-.22)&(x<edge(y,True)+1.74))
    sel=zone&(y>-166.43)&(y<-147.72)&(z<3.481)&(z>-.02)
    ids=ids[sel];tri=tri[sel]
    if not len(ids):return 0
    # 保留未改面和原点。索引压紧，避免悬孤点。
    keep=np.ones(len(src.polygons),bool)
    keep[(tri[:,None]+np.arange(3)).ravel()]=False
    valid=np.ones(len(a),bool)
    valid[(ids[:,None]+np.arange(5)).ravel()]=False
    remap=np.cumsum(valid,dtype=np.int32)-1
    verts=[tuple(p) for p in a[valid]]
    indices=remap[ind]
    faces=[indices[j:j+k].tolist()for j,k in zip(start[keep],polys[keep])]
    mt=o.active_material;g=Earth(None)
    for j in ids:
        origin=V(a[j])
        fold_material(g,mt,(origin,V(a[j+4])-origin,(V(a[j+3])-V(a[j+1]))*.5))
    ev,ef=g.bins[mt];count=len(verts)
    faces.extend(tuple(y+count for y in h)for h in ef);verts.extend(ev)
    mesh=bpy.data.meshes.new('卷叶遮阴 · '+str(number(o)))
    local=o.matrix_world.inverted()
    mesh.from_pydata(verts,[],faces)
    mesh.transform(local);mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),bool))
    mesh.update();place_data(o,mesh)
    return len(ids)

def escarpment(s,m,stone):
    ys,ll,rr=map(np.asarray,zip(*m['山坳实测边线']))
    def edge(y,east):return np.interp(y,ys,rr if east else ll)
    def notch(y):
        return curve((y+175.7)/9.45)*curve((-y-130.2)/13.81)
    counts=collections.Counter();walls=[]
    for o in list(objects(s,'island.ravine')):
        name=title(o)
        if o.type!='MESH' or name not in ('峡谷壁与林木','峡谷壁与林木 · 临溪侧','溪石与岩层','蕨叶 · 湿崖','山口深坡 · 藤木','坳底','叶片 · 林梢细枝','野草 · 护岸短莎'):continue
        a=positions(o);x,y,z=a.T
        inset=x-edge(y,True)
        t=notch(y);step=curve((inset-.706)/1.116)*t
        bg=curve((inset-1.214)/4.682)*t
        assert np.all(step[inset<.7]==0)
        if name in ('溪石与岩层','峡谷壁与林木','峡谷壁与林木 · 临溪侧')or('潮蚀'in o.active_material.name):
            put(o,stone[(number(o)+1)%4])
            walls.append(o)
            if name=='溪石与岩层':
                # 崖面纹理沿层理错开。只向山内收，路肩净空不减。
                cut=(x<edge(y,False)-.089)
                slip=(.464+.315*np.sin(2.727*z+.679*y)+.178*np.cos(10.032*(z+.08*np.sin(y))))
                x-=cut*(.019+.084*slip)*t*curve((z-.028)/.664)
                counts['蚀面顶点']+=int(cut.sum())
        elif name=='坳底':
            mt=finish('坳底湿土',['251C14','503C2B','725339','9A875E'],1.373,228,.00182,(.434,.793),(.71,.93,1),0,.037,'41411A',True)
            scan(mt,'rocky_terrain',.451,.767,.613,.00537,(.755,.569,.438));put(o,mt)
        # 陡坡最低处接入水面。保持枝梢与根部同时变换，不用平面遮挡。
        z-=.673*step*np.maximum(z+.026,0)
        z-=step*.085+bg*.597
        counts['谷侧顶点']+=int((step>0).sum())
        update(o,a)
        if name=='叶片 · 林梢细枝':
            counts['细化藤叶']+=close_leaf(o,a,edge)
    bpy.context.view_layer.update()
    assert len(walls)>=6
    counts.update(fronds(s,m,surface(walls),ys,ll,rr))
    c=getcol(s,'island.ravine')
    area(s,c,'湿崖 · 天口',(-31.8,-159.6,5.8),(-34.828,-155.9,.416),(5.881,8.328),347,(.957,.935,.836))
    area(s,c,'湿崖 · 隙照',(-30.316,-152.34,6.61),(-34.611,-153.86,.856),(6.385,4.583),442,(1.,.843,.706))
    return dict(counts)

def gradients(s,m):
    """材质自带的空气衰减在过长焦距下会形成苍白背景。对临谷以东的远林统一随视距层次。"""
    targets={}
    for o in s.objects:
        if not included(o) or o['part']!='outside.mount':continue
        for slot in o.material_slots:
            mt=slot.material
            if mt and mt.use_nodes:targets[mt.name]=mt
    for mt in targets.values():
        if mt.get('谷口远林'):continue
        tree=mt.node_tree;nodes=tree.nodes
        output=next((n for n in nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output),None)
        if not output or not output.inputs['Surface'].is_linked:continue
        def new(typ,x,y):
            v=nodes.new('ShaderNode'+typ);v.location=(output.location.x+x,output.location.y+y);return v
        link=tree.links.new
        # 仅谷方向的中远景。真实世界空间位置参与，而非相机蒙版。
        pt=new('NewGeometry',-1500,-1672)
        sep=new('SeparateXYZ',-1290,-1672);link(pt.outputs['Position'],sep.inputs[0])
        def fade(sig,lo,hi,k):
            nd=new('MapRange',-1081,-1415-281*k);nd.clamp=True;nd.interpolation_type='SMOOTHSTEP'
            link(sig,nd.inputs[0]);nd.inputs[1].default_value=lo;nd.inputs[2].default_value=hi
            return nd.outputs[0]
        x=fade(sep.outputs[0],-27.,-19.6,0)
        y=fade(sep.outputs[1],-209.,-178.68,1)
        z=fade(sep.outputs[1],-107.,-131.25,2)
        cam=new('CameraData',-1489,-2234)
        dist=fade(cam.outputs['View Distance'],4.51,34.,3)
        accum=x
        for j,f in enumerate([y,z,dist,.488]):
            mul=new('Math',-867+174*j,-1557-144*j);mul.operation='MULTIPLY';link(accum,mul.inputs[0])
            if isinstance(f,float):mul.inputs[1].default_value=f
            else:link(f,mul.inputs[1])
            accum=mul.outputs[0]
        air=new('Emission',-177,-1012);air.inputs[0].default_value=(.267,.36,.408,1.);air.inputs[1].default_value=.634
        mix=new('MixShader',-137,-633)
        link(accum,mix.inputs[0]);link(output.inputs[0].links[0].from_socket,mix.inputs[1]);link(air.outputs[0],mix.inputs[2]);link(mix.outputs[0],output.inputs[0])
        mt['谷口远林']=True
    return len(targets)

def install(s,m,k,source,srcmeta,names,shared):
    merge(s,m,source,srcmeta['project'],names,shared)
    assert field(s)==srcmeta['水陆共景']
    fg,stone=rockset()
    bank=fitted_coast(s,m,fg)
    print('海石',bank,flush=True)
    esc=escarpment(s,m,stone)
    print('山径',esc,flush=True)
    air=gradients(s,m)
    floorprint(s,m)
    assert field(s)==shared
    m['溪谷与港湾']=dict(礁滩=bank,谷口=esc,远景材质=air,谷侧处理='保护实走东缘外七十厘米及原入口，浅坡顺树身下沉。左壁岩缝生蕨。')
    bpy.context.view_layer.update()
    return m['溪谷与港湾']

if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    source=D/'shoal09/maze.blend'
    _,srcm,scene=load('shoal09','maze')
    shared=field(scene);assert shared==srcm['水陆共景']
    names=[o.name for o in scene.objects if included(o)or(o.type=='LIGHT' and o.name in ('莲台 · 西北天光','莲台 · 东面石色'))]
    for k in keys:
        _,m,s=load(src,k)
        what=install(s,m,k,source,srcm,names,shared)
        print('装配',k,what,flush=True)
        persist(folder,k,s,m)

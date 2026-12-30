"""水阵和观音台共享同一片湖。保持所有实走格不变，使远山林线、岸石和薄雾连贯。"""
import sys,os,math,random
sys.path.insert(0,os.path.dirname(__file__))
from tidaline import *
from monsoonwoods import foliage,scan
from ecology import Nature as Wild
from mathutils import Vector as V,noise
from gorge import air
import bmesh
def airlight(mt,start,stop,amount):
    air(mt,start,stop,amount)
    # 全部山体用同一种空气色，足够近时仍保留林地的漫反射。远方比天际略暗。
    for n in mt.node_tree.nodes:
        if n.type=='EMISSION':
            n.inputs[0].default_value=(.363,.452,.49,1)
            n.inputs[1].default_value=.636
        if n.type=='MAP_RANGE' and n.inputs[2].default_value>20:
            for i,v in enumerate((start,stop,0.,amount),1):n.inputs[i].default_value=v
    mt['空气色']=(start,stop,amount)
def sky(s):
    s.world=s.world.copy()
    t=s.world.node_tree
    out=next(n for n in t.nodes if n.type=='OUTPUT_WORLD' and n.is_active_output)
    raw=out.inputs['Surface'].links[0].from_socket
    def new(ty,x,y):
        n=t.nodes.new('ShaderNode'+ty)
        n.location=(x,y)
        return n
    def link(a,b):t.links.new(a,b)
    a=new('TexCoord',-1520,-750)
    sep=new('SeparateXYZ',-1210,-690)
    link(a.outputs['Generated'],sep.inputs[0])
    # 程序云，世界方向统一，湖面反射和抬头观察同一片云。
    geo=new('VectorMath',-1310,-854);geo.operation='MULTIPLY'
    geo.inputs[1].default_value=(.94,1.21,3.05)
    link(a.outputs['Generated'],geo.inputs[0])
    pat=new('TexNoise',-1103,-877)
    pat.inputs['Scale'].default_value=4.34;pat.inputs['Detail'].default_value=8.62
    pat.inputs['Roughness'].default_value=.612;pat.inputs['Distortion'].default_value=.36
    link(geo.outputs[0],pat.inputs[0])
    ramp=new('ValToRGB',-882,-952);cr=ramp.color_ramp;cr.interpolation='EASE'
    cr.elements[0].position=.305;cr.elements[0].color=(.265,.337,.404,1)
    cr.elements[1].position=.698;cr.elements[1].color=(.943,.964,.977,1)
    e=cr.elements.new(.533);e.color=(.608,.691,.741,1)
    link(pat.outputs['Fac'],ramp.inputs[0])
    f=new('Math',-920,-524);f.operation='ABSOLUTE';link(sep.outputs['Z'],f.inputs[0])
    horizon=new('MapRange',-741,-525);horizon.interpolation_type='SMOOTHERSTEP'
    for i,v in enumerate((.024,.346,.21,.916),1):horizon.inputs[i].default_value=v
    link(f.outputs[0],horizon.inputs[0])
    tint=new('MixRGB',-408,-773);tint.inputs[1].default_value=(.683,.767,.823,1)
    link(horizon.outputs[0],tint.inputs[0]);link(ramp.outputs[0],tint.inputs[2])
    bg=new('Background',-198,-620);bg.inputs[1].default_value=.932
    link(tint.outputs[0],bg.inputs[0])
    ray=new('LightPath',-334,-1089)
    mx=new('Math',-26,-803);mx.operation='MAXIMUM'
    link(ray.outputs['Is Camera Ray'],mx.inputs[0]);link(ray.outputs['Is Glossy Ray'],mx.inputs[1])
    alt=new('MixShader',278,-601)
    link(mx.outputs[0],alt.inputs[0]);link(raw,alt.inputs[1]);link(bg.outputs[0],alt.inputs[2])
    link(alt.outputs[0],out.inputs['Surface'])
    for o in s.objects:
        if o.type=='LIGHT' and o.data.type=='SUN':
            o.data.energy=.483;o.data.angle=.35;o.data.color=(1.,.963,.884)
    s.view_settings.exposure+=.086
def upland(s,foliate=Wild.woodlot,skyline=False):
    # 材质与原有林地一致，替换过亮的远山并在山脊高处收圆。
    mats=[finish('远岸烟岚'+str(i),t,.82,17.2,.116,(.624,.91),(.86,1.27,1.04)) for i,t in enumerate([
        ['172522','334437','495342','696E4B'],['182222','2D3724','40573C','5F6E4A'],['111F23','213228','384739','485635']])]
    for mt in mats:
        scan(mt,'aerial_grass_rock',.669,.682,.652,.081,(.563,.743,.594))
        airlight(mt,28.1,154,.789)
    near=[]
    for o in objects(s,'outside.mount'):
        if o.type!='MESH':continue
        if o.name.startswith('远岫'):
            if o.data.users>1:o.data=o.data.copy()
            o.data.materials.clear()
            o.data.materials.append(mats[int(o.name.split(' · ')[-1].split('.')[0])%3])
            for p in o.data.polygons:p.material_index=0;p.use_smooth=True
            bm=bmesh.new();bm.from_mesh(o.data)
            vs=[v for v in bm.verts if (o.matrix_world@v.co).z>-.046]
            for j in range(23):bmesh.ops.smooth_vert(bm,verts=vs,factor=.819,use_axis_x=False,use_axis_y=False,use_axis_z=True)
            bm.to_mesh(o.data);bm.free();o.data.update()
        if o.name.startswith(('水天 · 远岸层林','林岸 · 山色','海雾后山 · 层峰')):
            near.append(o)
            airlight(o.active_material,23,122,.667)
        if o.name.startswith(('远林干','叶片 · 远林')):
            for mt in o.data.materials:airlight(mt,22,108,.614)
    bpy.context.view_layer.update()
    col=getcol(s,'outside.mount')
    shore=surface(near)
    forest=foliage('榉木远坡')
    for mt in forest.wood+forest.tree:airlight(mt,22,111,.698)
    for mt in forest.wood:
        scan(mt,'bark_brown_02',.621,1.635,.67,.011)
    shorestone=[finish('岸石入水'+str(i),t,3.1,61,.019,(.672,.823),(.832,.877,1.215))for i,t in enumerate([
        ['18211F','27301F','384433','6F6750'],['141918','30382C','464634','626647']])]
    for mt in shorestone:
        scan(mt,'mossy_rock',.736,.713,.579,.026,(.687,.738,.579));airlight(mt,24,102,.556)
    rng=random.Random(5123837);u=rng.uniform;count=rocks=0
    for j,(x,y,a,b,n,h)in enumerate([
        (-65,-34.2,13.7,17.1,348,2.384),(-93,-63,13.25,32,395,3.347),(-98,-112,16.9,45,332,3.86),
        (-66,-6,22,17.9,198,3.31),(-66,-146,22,19,250,3.003),(-17,-144.1,13.84,21.2,173,3.03),
        (36,-88,10.24,38,196,3.712),(15,-132.6,10,19.7,143,3.81),(-19,-168,12,13.2,92,2.76)]+([
        (-53,-188,12,20,157,2.814),(-75,-223,19,37,244,3.81),(-21,-259,29.1,14,209,2.893),(4,-231,17,29,245,3.53),
        (-3,-286,31.,16.,247,3.346),(-68,-294.,22.,12.,138,3.126)]if skyline else [])):
        for k in range(n*4):
            u1=u(-1.,1.);v1=u(-1.,1.)
            if u1*u1+v1*v1>1.026:continue
            xx=x+a*u1;yy=y+b*v1
            if -49.<xx<1.34 and -126.34<yy<-54.1:continue
            pt,nr,*_=shore.ray_cast((xx,yy,48),(0,0,-1),48.55)
            if pt is None or nr is None or nr.z<.19:continue
            if pt.z<.19:
                if -.323<pt.z and rng.random()<.869:
                    r=u(.238,.72)
                    forest.geo.rock(rng.choice(shorestone),tuple(pt),(r*u(.71,1.24),r*u(.75,1.36),r*u(.74,1.12)),9,5,.296)
                    rocks+=1
                continue
            if k>=n*1.18:continue
            s0=noise.fractal(V((xx*.314,yy*.289,63.991)),.681,2.17,4)
            if s0<-.45:continue
            foliate(forest,xx,yy,pt.z-.052,h*(u(.403,.934)+.184*s0),False,True)
            count+=1
            if count%186==0:unpack(forest.geo,col,'outside.mount','远林干 · 湿岸树冠')
        unpack(forest.geo,col,'outside.mount','远林干 · 湿岸树冠')
    print('新增林岸',count,rocks,flush=True)
    return dict(wood=count,stone=rocks)
def pads(s):
    # 非行走的伴生小叶由 15 组独立的三角和四边形组成。沿水面展开，严禁更改任一实机叶格。
    water=surface([next(o for o in objects(s,'outside.ocean') if title(o)=='外海及莲湖')])
    cx=-65.085;cy=-74.059
    planted=[];gaps=[]
    for o in objects(s,'maze.flora'):
        if not o.name.startswith('根茎及纹脉 · 花与小浮叶') or o.type!='MESH':continue
        if '贴水睡莲'not in o.active_material.name:continue
        if o.data.users>1:o.data=o.data.copy()
        vs=o.data.vertices;world=o.matrix_world;back=world.inverted()
        assert len(vs)%105==0,(o.name,len(vs))
        for j in range(0,len(vs),105):
            c=world@vs[j].co
            assert all(((world@vs[j+i*7].co)-c).length<.0002 for i in range(15)),(o.name,j)
            x,y=c.x,c.y
            if math.hypot(x-cx,y-cy)<1.853:
                i=len(planted);th=-2.11-.304*i
                x=cx+math.cos(th)*(1.873+.22*(i%2));y=cy+math.sin(th)*(1.873+.22*(i%2))
                planted.append([list(c),[x,y]])
            q=water.ray_cast((x,y,1.),(0,0,-1),1.72)[0]
            assert q is not None
            for h in range(j,j+105):
                v=world@vs[h].co
                v.x+=x-c.x;v.y+=y-c.y;v.z=q.z-.0021+.697*(v.z-c.z)
                vs[h].co=back@v
            gaps.append(round(q.z-(world@vs[j].co).z,6))
        o.data.update()
    print('小叶',len(gaps),planted,flush=True)
    return dict(decorative=len(gaps),transplants=planted,contactMin=min(gaps),contactMax=max(gaps))
def revise(s,m,k):
    random.seed(5913383)
    sky(s)
    m['湿岸林色']=upland(s)
    m['伴生叶落水']=pads(s)
    bpy.context.view_layer.update()
    m['水面格心']=waterline(s,m)
    print('复核',k,examine_ford(s,m,k)['pads'],flush=True)
if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k)
        revise(s,m,k)
        persist(folder,k,s,m)

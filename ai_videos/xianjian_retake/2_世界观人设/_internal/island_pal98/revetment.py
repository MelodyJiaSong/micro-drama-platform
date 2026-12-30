"""水阵的嵌卵石实尺材质。南堤仍是四十二段承石，沿原中心收缝。另设齐平的灰浆、碎石湿面和暗绿苔痕。"""
import sys,os,math,hashlib,json,random
sys.path.insert(0,os.path.dirname(__file__))
import bpy, numpy as np
from mathutils import Vector as V,Matrix
from levels import load,persist,D
from niche import objects,centre
from fenlight import field
from littoral import title
from stonefinish import finish,put,rgb
from supports import surface
from sacred_stone import positions

def gravel(dock):
    # 位置输入使用世界米制坐标，十三座平台、首尾石带、跨拼缝的各片材质相位一致。
    tag='石堤嵌砾' if dock else '阵台嵌砾'
    mt=finish(tag,['181C1B','393835','7A7767','B2AA90'],1.938,168,.00157,(.342,.659),(1.,1.144,1.066),moss='4B5923',damp=True)
    if mt.get('密嵌石'):return mt
    nt=mt.node_tree;ns=nt.nodes;link=nt.links.new
    base=next(n for n in ns if n.type=='BSDF_PRINCIPLED')
    pt=next(n for n in ns if n.type=='NEW_GEOMETRY').outputs['Position']
    def node(typ,x,y,label):
        ob=ns.new('ShaderNode'+typ);ob.location=(x,y);ob.label=label;return ob
    def feed(s,v):
        if isinstance(v,(tuple,list,float,int)):s.default_value=v
        else:link(v,s)
    def op(kind,a,b,x,y,lbl):
        o=node('Math',x,y,lbl);o.operation=kind;feed(o.inputs[0],a);feed(o.inputs[1],b);return o.outputs[0]
    def vec(kind,a,b,x,y,lbl):
        o=node('VectorMath',x,y,lbl);o.operation=kind;feed(o.inputs[0],a);feed(o.inputs[1],b);return o.outputs[0]
    def mix(kind,t,a,b,x,y,lbl):
        o=node('MixRGB',x,y,lbl);o.blend_type=kind
        feed(o.inputs[0],t);feed(o.inputs[1],a);feed(o.inputs[2],b);return o.outputs[0]
    def ramp(src,values,x,y,lbl):
        o=node('ValToRGB',x,y,lbl);link(src,o.inputs[0]);r=o.color_ramp;r.interpolation='EASE'
        def col(v):return rgb(v) if isinstance(v,str)else(v,v,v,1)
        for i,w in enumerate([values[0],values[-1]]):r.elements[i].position=w[0];r.elements[i].color=col(w[1])
        for p,c in values[1:-1]:r.elements.new(p).color=col(c)
        return o.outputs[0]
    def noise(scale,x,y,lbl):
        o=node('TexNoise',x,y,lbl);link(pt,o.inputs['Vector']);o.inputs['Scale'].default_value=scale
        o.inputs['Detail'].default_value=3.118;o.inputs['Roughness'].default_value=.625
        return o
    warp=noise(18.44,-2940,2666,'不规则卵石边缘')
    q=vec('MULTIPLY',warp.outputs['Color'],(.013,.017,.004),-2683,2503,'毫米级扰动')
    uv=vec('ADD',pt,q,-2477,2596,'世界坐标')
    uv=vec('MULTIPLY',uv,(1.073,.916,.97)if dock else(.893,1.098,1.),-2273,2518,'石粒纵横比')
    def cells(kind,y):
        c=node('TexVoronoi',-1992,y,'天然石子分区');c.voronoi_dimensions='2D';c.feature=kind
        c.inputs['Scale'].default_value=17.544 if dock else 13.31
        c.inputs['Randomness'].default_value=.986
        link(uv,c.inputs['Vector']);return c
    a=cells('F1',2449);b=cells('DISTANCE_TO_EDGE',1948)
    edge=ramp(b.outputs['Distance'],[(.009,.0),(.029,.13),(.072,.88),(.193,1.)],-1630,2014,'潮缝')
    roundness=ramp(a.outputs['Distance'],[(.055,1.),(.319,.963),(.484,.761),(.62,.088),(.737,0)],-1589,2361,'卵石圆角')
    height=op('MULTIPLY',edge,roundness,-1254,1967,'石面与填隙')
    mask=ramp(height,[(.039,0.),(.41,.968),(.884,1.)],-984,2052,'透水灰缝')
    split=node('SeparateColor',-1572,2857,'砾料分色');link(a.outputs['Color'],split.inputs[0])
    tone=ramp(split.outputs[0],[(0.,'272820'),(.163,'57554C'),(.293,'7B7E77'),(.547,'908B7D'),(.605,'544A39'),(.686,'756550'),(.888,'8A8574'),(1.,'CECABA')],-1271,2763,'青石、河卵石、石英')
    substrate=base.inputs['Base Color'].links[0].from_socket
    # 一条沿实际场地起伏的苔带跨越所有踏砖，转弯时不会重起纹样。
    rock=mix('OVERLAY',.409,tone,substrate,-725,2646,'清润颗粒')
    pat=noise(3.793,-1685,1504,'受潮连斑')
    green=ramp(pat.outputs['Fac'],[(.336,'171C16'),(.534,'362F22'),(.582,'535828'),(.693,'7D833A')],-1238,1355,'苔与砂')
    final=mix('MIX',mask,green,rock,-386,2256,'长年浸润的砂浆')
    link(final,base.inputs['Base Color'])
    bump=node('Bump',-531,1611,'卧砾高差')
    bump.inputs['Strength'].default_value=.716;bump.inputs['Distance'].default_value=.00461
    link(height,bump.inputs['Height']);link(base.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    link(bump.outputs[0],base.inputs['Normal'])
    spec=base.inputs['Roughness']
    w=op('MULTIPLY',mask,-.254,-734,1249,'磨亮的石心')
    r=op('ADD',spec.links[0].from_socket,.148,-543,1127,'石缝散射')
    r=op('ADD',w,r,-218,1276,'潮湿')
    link(r,spec)
    base.inputs['Coat Weight'].default_value=.054;base.inputs['Coat Roughness'].default_value=.337
    base.inputs['Specular IOR Level'].default_value=.261
    mt['密嵌石']=True;mt['粒距_米']=1/a.inputs['Scale'].default_value
    return mt

def plate(s,m,k):
    platform=gravel(False);rampart=gravel(True)
    interiors=[o for o in objects(s,'maze.platforms')if title(o)=='石阵心']
    assert len(interiors)==13,len(interiors)
    for obj in interiors:put(obj,platform)
    slabs=sorted([o for o in objects(s,'maze.neck')if title(o)=='烟青铺板' and centre(o).y<-108],key=lambda ob:centre(ob).y)
    assert len(slabs)==42 or k.startswith('island')and not slabs,(k,len(slabs))
    record=dict(台面=len(interiors),阵台粒距米=platform['粒距_米'],石堤粒距米=rampart['粒距_米'],堤面段数=len(slabs),结构='承石与沿边压条各自保留，铺面为同相位连续嵌卵石。接缝、颗粒及填沙按摄影尺度推断。')
    if slabs:
        ys=[centre(o).y for o in slabs]
        lo=np.median(np.diff(ys))
        assert .214<lo<.219,lo
        top=[];joints=[]
        for idx,o in enumerate(slabs):
            pts=positions(o);y0,y1=pts[:,1].min(),pts[:,1].max()
            cy=(y0+y1)*.5
            w=min(ys[idx+1]-ys[idx]if idx<41 else lo,ys[idx]-ys[idx-1]if idx else lo)-.000015
            assert 1<w/(y1-y0)<1.09
            T=Matrix.Translation((0,cy,0))
            transform=T@Matrix.Diagonal((1,w/(y1-y0),1,1))@T.inverted()
            if o.data.users>1:o.data=o.data.copy()
            o.data.transform(o.matrix_world.inverted()@transform@o.matrix_world)
            o.data.update()
            for mod in o.modifiers:
                if mod.type=='BEVEL':mod.width=.000064
            put(o,rampart)
            top.append(float(pts[:,2].max()))
        bpy.context.view_layer.update()
        data=[positions(o)for o in slabs]
        assert all(abs(x[:,2].max()-z)<.000002 for x,z in zip(data,top))
        for i,p in enumerate(data[:-1]):
            joints.append(float(data[i+1][:,1].min()-p[:,1].max()))
        assert min(joints)>=-.000022 and max(joints)<.000721,(min(joints),max(joints))
        record.update(原踏面标高米=top[0],分带最大缝米=max(joints),分带最小缝米=min(joints))
    sig=field(s)
    assert sig['指纹']==(m.get('水陆共景')or m['水阵远景'])['指纹']
    m['堤岸砾面']=record
    print(k,record,sig['指纹'],flush=True)
    return record

def construct(src,ver,k):
    _,m,s=load(src,k)
    plate(s,m,k)
    if k.startswith('island'):
        model=json.loads((D/'shoal10/maze_scout.json').read_bytes())
        assert m['水阵远景']['指纹']==model['水陆共景']['指纹']
        m['水阵远景']['工程']=model['project']
    folder=D/ver;folder.mkdir(exist_ok=True)
    persist(folder,k,s,m)

if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    for k in keys:construct(src,ver,k)

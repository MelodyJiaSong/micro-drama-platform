"""林岸舟、外湖与洞天同一组实景。保留引桥原石承，接到已经排定的水阵。
林下由实地面生草而非覆一张图，逆光领路，木与桃树不重排。"""
import os,sys,random,hashlib,collections
sys.path.insert(0,os.path.dirname(__file__))
from afterrain import *
from banklight import sky
from monsoon import area as lantern
from mathutils import Vector as V,noise
from math import sin,cos,tau
from littoral import title,unpack,getcol
from levels import persist,load
from supports import surface
import numpy as np
def included(o):
    part=o.get('part','')
    return o.type=='MESH' and (part in ['outside.mount','outside.ocean'] or (part.startswith('maze.')and part!='maze.neck'))
def field(s):
    """按坐标及网格顶点逐个核对共用远景，排除不属共用区域的短桥。"""
    items=[];counts=collections.Counter()
    for o in s.objects:
        if not included(o):continue
        part=o['part']
        counts[part]+=1
        a=np.zeros(len(o.data.vertices)*3,dtype='f')
        o.data.vertices.foreach_get('co',a)
        h=hashlib.sha256(a.tobytes())
        h.update(np.asarray(o.matrix_world,dtype='f').tobytes())
        items.append((part,len(o.data.polygons),h.hexdigest()))
    return dict(网格=dict(counts),指纹=hashlib.sha256(repr(sorted(items)).encode()).hexdigest())
def merge(s,m,source,digest0,names,expected):
    old=[o for o in s.objects if included(o)]
    slots={o['part']:o.users_collection[0]for o in old}
    assert len(old)>3500 and 'maze.green'in slots and 'outside.mount'in slots
    bpy.data.batch_remove(ids=old)
    bpy.data.orphans_purge(do_recursive=True)
    with bpy.data.libraries.load(str(source),link=False)as(a,b):
        assert set(names)<=set(a.objects)
        b.objects=names.copy()
    for o in b.objects:
        assert o is not None
        slots.get(o['part'],slots['maze.green']).objects.link(o)
    bpy.context.view_layer.update()
    actual=field(s)
    print('共用湖阵接合',expected,actual,flush=True)
    assert actual==expected and s.objects.get('外海及莲湖')
    m['水阵远景']=dict(工程=digest0,方位='18图初态。17图引桥栏石只取本岛的一套。',**actual)
    return actual
def caress(m,tint):
    t=m.node_tree;bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    base=bs.inputs['Base Color']
    n=t.nodes.new('ShaderNodeMixRGB');n.blend_type='MULTIPLY';n.inputs[0].default_value=1.
    n.label='雨后叶色与落光';n.location=(bs.location.x-281,bs.location.y-72)
    if base.is_linked:t.links.new(base.links[0].from_socket,n.inputs[1])
    else:n.inputs[1].default_value=base.default_value
    n.inputs[2].default_value=(*tint,1)
    t.links.new(n.outputs[0],base)
    return bs
def damp(s):
    for mt in bpy.data.materials:
        if mt.name.startswith('海雾 · 潮木'):
            bs=caress(mt,(.608,.662,.612))
            bs.inputs['Coat Roughness'].default_value=.263
            bs.inputs['Specular IOR Level'].default_value=.214
            for nd in mt.node_tree.nodes:
                if nd.type=='MAP_RANGE'and nd.label=='渗水反光层':
                    for i,v in enumerate([.316,.577,.034,.278],1):nd.inputs[i].default_value=v
        if mt.name.startswith('海雾 · 砂土 · 潮沟'):
            caress(mt,(.539,.49,.372))
        if mt.name.startswith('海雾 · 薄草 · 湿土'):
            caress(mt,(.921,1.347,.84))
        if mt.name.startswith('逍 · 云霞'):
            caress(mt,(1.37,1.521,1.548))
    sky(s)
    s.view_settings.exposure+=.356
    ls=[
    ('桃溪斜照',(-7.17,-59.461,8.4),(1.86,-67.402,.912),(6.127,4.35),1273,(1.,.843,.639)),
    ('林下返光',(4.88,-72.479,3.6),(-1.236,-64.043,1.18),(6.1,4.8),518,(.853,.929,1.)),
    ('叶底天光',(-.06,-64.51,4.3),(-1.25,-65.844,.31),(5.61,4.9),344,(1.,.952,.851)),
    ('水边反照',(8.163,-66.62,4.24),(4.13,-69.229,.43),(4.832,2.252),561,(1.,.881,.714)),
    ('花影',(-38.,-55.48,7.25),(-34.292,-56.812,.84),(7.37,4.72),981,(1.,.906,.732)),
    ('引桥天水',(-29.584,-62.98,4.28),(-34.636,-59.336,1.),(7.82,3.57),552,(.786,.892,1.)),
    ('船侧开云',(-39.58,-207.701,6.265),(-32.315,-210.,.624),(8.669,5.162),524,(1.,.857,.663)),
    ('林隙散射',(-34.107,-201.393,7.869),(-33.501,-195.479,1.014),(6.834,6.043),842,(1.,.936,.792))]
    for r in ls:lantern(s,getcol(s,'forest.garden')if r[1][1]>-100 else getcol(s,'island.jetty'),*r)
def carpet(s,m):
    """沿测到的草坡采点，矮叶弯折成束；火苗、走道、桥板、桩根留空。"""
    rng=random.Random(813183);u=rng.uniform;pick=rng.choice
    g=foliage('泉边细芒')
    for mt in g.tree:caress(mt,(1.42,1.652,1.106))
    for mt in g.peach:caress(mt,(1.22,1.15,1.24))
    result={}
    for dock in (False,True):
        tag='island.landing'if dock else'forest.ponds'
        earth=surface([o for o in objects(s,tag)if title(o)==('浅滩草地'if dock else '池岸地面')])
        out='island.groves'if dock else'forest.garden'
        col=getcol(s,out)
        counts=[0,0,0]
        zones=[(-38.652,-29.5,-208.89,-204.27,9428),(-39.38,-27.27,-205.13,-182.31,12672)]if dock else[
            (-8.772,12.08,-76.225,-58.11,28934),(-3.863,5.453,-69.98,-63.18,11883),(1.6,8.41,-72.3,-65.81,8673),(-40.693,-28.495,-57.41,-48.108,16844)]
        for x1,x2,y1,y2,n in zones:
            for i in range(n):
                x,y=u(x1,x2),u(y1,y2)
                if dock:
                    if abs(x+33.68)<1.06+u(-.103,.183)or y<-207.559:continue
                elif (min((x-a)**2+(y-b)**2 for a,b in ((3.54,-67.559),(-.73,-64.959),(1.1,-64.959),(4.205,-69.6025)))<.222 or
                      (-35.839<x<-33.211 and y<-55.24)):continue
                p,nrm,*_=earth.ray_cast((x,y,.284),(0,0,-1),.464)
                if p is None or nrm.z<.3:continue
                f=noise.fractal(V((x*1.042,y*.923,21.852)),.644,2.111,4)
                if f<-.236 and rng.random()<.735:continue
                h=u(.032,.093)*max(.42,1+f*.87)
                if dock:h*=1.85
                tint=pick(g.tree)
                phi=u(0,tau)
                counts[0]+=1
                for j in range(rng.randint(4,7)):
                    a=phi+j*2.396+u(-.24,.24)
                    t=h*u(.64,1.09);w=t*u(.038,.094);reach=t*u(.577,1.153)
                    ax,ay=cos(a),sin(a)
                    b=p+V((ax*.007,ay*.007,-.005))
                    q=b+V((ax*reach*.346,ay*reach*.346,t*.687))
                    k=b+V((ax*reach+.006,ay*reach+.008,t*u(.638,1.04)))
                    l=V((-ay*w,ax*w,0));r=l*.78
                    verts,faces=g.leaves.bins[tint if j%3 else pick(g.tree)];z=len(verts)
                    verts.extend((b-l,b+l,q-r,q+r,k));faces.extend(((z,z+1,z+3,z+2),(z+2,z+3,z+4)))
                    counts[1]+=1
                if not dock and i%6==0:
                    a=phi;size=u(.017,.043)
                    q=p+V((0,0,.0027))
                    ax=V((cos(a),sin(a),0))*size
                    v=V((-ax.y,ax.x,.00063))*.501
                    mt=pick(g.peach)
                    g.leaves.face(mt,q-.947*ax,q-v,q+V((0,0,.0038)),q+v)
                    g.leaves.face(mt,q+1.091*ax,q+v,q+V((0,0,.0038)),q-v)
                    counts[2]+=1
            unpack(g.leaves,col,out,'叶片 · 雨露细芒与桃英')
        print(tag,counts,flush=True)
        result[tag]=counts
    return result
if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    _,srcm,srcs=load('shoal07','maze')
    shared=field(srcs)
    names=[o.name for o in srcs.objects if included(o)]
    for key in keys:
        _,m,s=load(src,key)
        merge(s,m,D/'shoal07/maze.blend',srcm['project'],names,shared)
        damp(s)
        m['岸上实草']=carpet(s,m)
        bpy.context.view_layer.update()
        persist(folder,key,s,m)

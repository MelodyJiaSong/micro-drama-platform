"""长桥水面实测。整枝随各处池面起伏，露珠与原脉纹不分离。"""
import sys,os,math
sys.path.insert(0,os.path.dirname(__file__))
from bywater import *
from wicker import willow
from mathutils.kdtree import KDTree
from niche import centre
def core(o):
    return o.name.split('.')[0]
def shorewater(s,adjust=False):
    sea=s.objects['外海及莲湖']
    water=actual([sea])[1]
    leaves=[];veins=[];drops=[];small=[]
    for o in objects(s,'lotus.nymphaea')+objects(s,'stonegate.bridge'):
        if o.type!='MESH':continue
        if core(o) in ('浮叶','荷叶'):leaves.append(o)
        if core(o)=='贴水睡莲 · 主脉':veins.append(o)
        if core(o)=='气泡 · 珠露':drops.append(o)
        if o.name.startswith('贴水睡莲 · 近处')and '贴水嫩莲'in o.active_material.name:small.append(o)
    assert (len(leaves),len(veins),len(drops),len(small))==(818,376,343,5)
    def level(p):
        hit=water.ray_cast((p.x,p.y,.04),(0,0,-1),1.472)[0]
        assert hit is not None
        return hit.z
    if adjust:
        tree=KDTree(sum(len(o.data.vertices)for o in leaves))
        hubs=KDTree(len(leaves))
        for i,o in enumerate(leaves):
            hubs.insert(o.matrix_world.translation,i)
            for p in o.data.vertices:tree.insert(o.matrix_world@p.co,i)
        hubs.balance();tree.balance()
        spacing=[];moved=0
        def warp(o,ref):
            if o.data.users>1:o.data=o.data.copy()
            mw=o.matrix_world.copy();back=mw.inverted()
            for v in o.data.vertices:
                p=mw@v.co
                p.z=level(p)+.00075+(p.z-ref)*.85
                v.co=back@p
            o.data.update()
        heights=[o.matrix_world.translation.z for o in leaves]
        for o in veins:
            _,j,d=hubs.find(o.matrix_world.translation);assert d<.0008,d
            warp(o,heights[j])
        for o in drops:
            c=o.matrix_world.translation
            p,j,d=tree.find(c)
            assert d<.0046,(o.name,d)
            mat=o.matrix_world.copy()
            mat.translation.z=level(p)+.00075+(p.z-heights[j])*.85
            o.matrix_world=mat
        for i,o in enumerate(leaves):
            assert len(o.data.vertices) in (181,529)
            gap=heights[i]-level(o.matrix_world.translation)
            spacing.append(gap);moved+=int(abs(gap)>.005)
            warp(o,heights[i])
        for o in small:
            low=min((o.matrix_world@v.co).z-level(o.matrix_world@v.co)for v in o.data.vertices)
            mat=o.matrix_world.copy();mat.translation.z-=low+.0031;o.matrix_world=mat
        bpy.context.view_layer.update()
        print('旧叶高差',min(spacing),max(spacing),'超过5毫米',moved,flush=True)
    # 每一片的几何表面与真实波面相交，检验实体化后的叶片正、背面。
    coords=[]
    for o in leaves+small:
        _,b,_=actual([o])
        crosses=b.overlap(water)
        assert crosses,(o.name,'叶未触水')
        coords.append(len(crosses))
    result=dict(池叶=len(leaves),近花叶=len(small),叶脉=len(veins),水珠=len(drops),交面数=[min(coords),max(coords)],水面='整片复测 Solidify 后的实面与波面相交')
    print('睡莲复核',result,flush=True)
    return result
def patio(s,m):
    correct(s,m)
    m['湿岸林色']=slopes(s,willow)
    m['桥面反射']=dew(s)
    s.view_settings.exposure-=.237
    for o in s.objects:
        if o.type=='LIGHT'and o.name.startswith(('睡莲点光','池边高侧天光','桃林一侧天光')):o.data.energy*=.686
    for name in m['桥面反射']:
        mt=bpy.data.materials[name];bs=next(n for n in mt.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        bs.inputs['Coat Roughness'].default_value=.209
        l=bs.inputs['Coat Weight']
        if l.is_linked and l.links[0].from_node.type=='MAP_RANGE':
            n=l.links[0].from_node
            n.inputs[1].default_value=.437;n.inputs[2].default_value=.572;n.inputs[3].default_value=.038;n.inputs[4].default_value=.516
    bpy.context.view_layer.update()
    m['叶底触水']=shorewater(s,True)
if __name__=='__main__':
    src,dst,k=sys.argv[sys.argv.index('--')+1:]
    folder=D/dst;folder.mkdir(exist_ok=True)
    _,m,s=load(src,k);patio(s,m);persist(folder,k,s,m)

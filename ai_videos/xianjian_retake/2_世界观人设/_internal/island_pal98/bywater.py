"""长桥与宫前共景。按定装的两个桥头拍摄相反方向，沿实地位置添加湿岸与山林。"""
import sys,os,math,random
sys.path.insert(0,os.path.dirname(__file__))
from stoneweir import *
from banklight import sky,airlight,Wild,foliage
from monsoon import area
from mathutils import noise
from supports import surface
import bmesh
def slopes(s,foliate=Wild.woodlot):
    random.seed(7892303)
    sky(s)
    s.view_settings.exposure+=.209
    surfaces=[]
    for o in objects(s,'outside.mount'):
        if o.type!='MESH':continue
        mt=o.active_material
        if o.name.startswith('长桥林樾'):
            airlight(mt,22.88,107.03,.591)
            continue
        if o.name.startswith('睡莲池外 · 林脊'):
            airlight(mt,22,93.8,.598)
            surfaces.append(o)
        elif o.name.startswith('远岫'):
            # 冷白旧山与青灰近山采用同一空气色。
            pass
        else:continue
        if o.data.users>1:o.data=o.data.copy()
        bm=bmesh.new();bm.from_mesh(o.data)
        pts=[v for v in bm.verts if (o.matrix_world@v.co).z>-.186]
        for j in range(26 if o.name.startswith('远岫')else 9):
            bmesh.ops.smooth_vert(bm,verts=pts,factor=.827,use_axis_x=False,use_axis_y=False,use_axis_z=True)
        bm.to_mesh(o.data);bm.free();o.data.update()
        for p in o.data.polygons:p.use_smooth=True
    mats=[finish('宫外苍坡'+str(i),t,.75,17.7,.086,(.6,.86),(.74,1.12,1.32)) for i,t in enumerate([
        ['172522','334437','495342','696E4B'],['182222','2D3724','40573C','5F6E4A'],['111F23','213228','384739','485635']])]
    for mt in mats:
        scan(mt,'aerial_grass_rock',.643,.655,.699,.063,(.525,.672,.548))
        airlight(mt,25.,131.5,.739)
    for i,o in enumerate(objects(s,'outside.mount')):
        if o.type=='MESH' and o.name.startswith('远岫'):
            o.data.materials.clear();o.data.materials.append(mats[i%3])
            for p in o.data.polygons:p.material_index=0
    bpy.context.view_layer.update()
    # 从岸线向山背铺树林，同一视角应同时读到下层石岸、不等高的山肩、最高层背阴山林。
    ridge=surface(surfaces);col=getcol(s,'outside.mount')
    shrub=foliage('桥东榉林')
    for t in shrub.tree+shrub.wood:airlight(t,22.,123,.681)
    barks=[finish('曲岸 · 立石'+str(i),pal,.857,17.1,.033,(.513,.791))for i,pal in enumerate([
        ['211F19','353325','424635','8B7A6B'],['192017','343C2D','474F3A','777F6D']])]
    for t in barks:
        scan(t,'mossy_rock',.645,.735,.6,.023,(.717,.75,.63));airlight(t,22.,123,.618)
    rng=random.Random(19520);u=rng.uniform
    n=rocks=0
    for i,(a,b,d,e,density) in enumerate([(26.94,42.481,-49.,-4.8,1024),(34.14,59.,-57.1,-1.8,826),(-23.,25.,-118.,-87.,681),(28.,56.,-77.,-47.,411),(-19.,26.,52.,85.,424)]):
        for j in range(density):
            x=u(a,b);y=u(d,e)
            p,nr,*_=ridge.ray_cast((x,y,57.),(0,0,-1),57.61)
            if p is None or nr is None or nr.z<.246:continue
            if p.z<-.113:
                if p.z<-.54:continue
                r=u(.388,1.08)
                shrub.geo.rock(rng.choice(barks),tuple(p),(r*1.21,r,r*.938),11,6,.26);rocks+=1;continue
            scatter=noise.fractal(V((x*.143,y*.217,27.518)),.771,2.05,6)
            if scatter<-.39:continue
            h=u(1.116,3.86)*(.931+.386*scatter)
            foliate(shrub,x,y,p.z-.027,h,False,True);n+=1
            if n%171==0:unpack(shrub.geo,col,'outside.mount','长桥林樾 · 近山林线')
        unpack(shrub.geo,col,'outside.mount','长桥林樾 · 近山林线')
    print('沿岸湿石与榉木',rocks,n,flush=True)
    return dict(rocks=rocks,woods=n)
def dew(s):
    col=s.objects['桥身续石'].users_collection[0]
    for label,eye,aim,size,power,hue in [
        ('榉林回光',(-1.825,-7.32,4.409),(4.5,-10.713,.85),(6.7,5.9),418,(.966,.934,.852)),
        ('池边高侧天光',(-3.88,-24.777,5.778),(4.526,-26.48,.275),(17.82,3.45),1476,(.967,.948,.886)),
        ('桃林一侧天光',(5.333,-48.626,5.237),(3.627,-41.893,.841),(8.07,4.24),884,(.837,.918,.979)),
        ('睡莲点光',(-4.358,-28.246,2.618),(-1.442,-25.84,-.38),(3.93,1.33),165,(.995,.951,.9))]:
        area(s,col,label,eye,aim,size,power,hue)
    seen=set();checked=[]
    for o in list(s.objects):
        if o.type!='MESH' or o.get('part','') not in ('lotus.span','lotus.nymphaea','lotus.landing','outside.ocean','forest.bud'):continue
        mt=o.active_material
        if mt is None or mt in seen or not mt.node_tree:continue
        seen.add(mt)
        nodes=mt.node_tree.nodes;l=mt.node_tree.links
        bs=next((b for b in nodes if b.type=='BSDF_PRINCIPLED'),None)
        if not bs:continue
        if o.name.startswith(('桥身续石','石埠面','云栏','石栏望柱')):
            # 保留扫描表面，细分石面吸水差异，并给云栏顶端和不同石板错落的雨水光。
            pos=nodes.new('ShaderNodeNewGeometry');pos.location=(-1630,3370)
            coord=nodes.new('ShaderNodeVectorMath');coord.operation='MULTIPLY';coord.location=(-1440,3220)
            coord.inputs[1].default_value=(1.611,1.224,1.172)
            l.new(pos.outputs['Position'],coord.inputs[0])
            f=nodes.new('ShaderNodeTexNoise');f.location=(-1220,3240);f.inputs['Scale'].default_value=1.52
            f.inputs['Detail'].default_value=6.44;f.inputs['Roughness'].default_value=.673
            l.new(coord.outputs[0],f.inputs[0])
            q=nodes.new('ShaderNodeMapRange');q.interpolation_type='SMOOTHSTEP';q.location=(-879,3331)
            for i,u in enumerate([.39,.576,.047,.71],1):q.inputs[i].default_value=u
            l.new(f.outputs['Fac'],q.inputs[0]);l.new(q.outputs[0],bs.inputs['Coat Weight'])
            bs.inputs['Coat Roughness'].default_value=.141 if o.name.startswith(('云栏','石栏望柱'))else .071
            bs.inputs['Coat IOR'].default_value=1.418
            checked.append(mt.name)
        elif o.name=='外海及莲湖':
            rough=bs.inputs['Roughness']
            if not rough.is_linked:rough.default_value=.117
            for n in nodes:
                if n.type=='BUMP':
                    if not n.inputs['Strength'].is_linked:n.inputs['Strength'].default_value=.483
                    if not n.inputs['Distance'].is_linked:n.inputs['Distance'].default_value=.022
            if not bs.inputs['IOR'].is_linked:bs.inputs['IOR'].default_value=1.339
            c=bs.inputs['Base Color']
            mul=nodes.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.location=(8,1308)
            mul.inputs[0].default_value=.931;mul.inputs[2].default_value=(.751,.5,.417,1)
            if c.is_linked:l.new(c.links[0].from_socket,mul.inputs[1])
            else:mul.inputs[1].default_value=c.default_value[:]
            l.new(mul.outputs[0],c)
        elif '莲叶'in mt.name or '贴水嫩莲'in mt.name:
            if not bs.inputs['Coat Weight'].is_linked:bs.inputs['Coat Weight'].default_value=.283
            bs.inputs['Coat Roughness'].default_value=.191
            shade(mt,(.952,1.062,.705))
        elif '睡莲厚瓣'in mt.name:
            bs.inputs['Subsurface Weight'].default_value=.116;bs.inputs['Subsurface Scale'].default_value=.00292
            bs.inputs['Transmission Weight'].default_value=.079
    print('湿石',checked,flush=True)
    return checked
def correct(s,m):
    # 定装的桥南对照先由北向南看见南像的正面，反打再从南方朝北望见门楼。
    for name,eye,focus,lens in [
        ('bridgeback_front',(3.541,-7.86,1.66),(3.41,-33.086,.246),23.26),
        ('bridgeback_reverse',(3.597,-45.619,1.606),(3.402,-23.636,.062),18.81),
        ('bridgeback_side',(7.807,-43.768,1.743),(3.442,-39.171,.473),25.372),
        ('bridgeback_wide',(3.524,-47.781,3.069),(3.401,-35.851,.929),23.121)]:
        camera(s,m,name,eye,focus,lens)
    bpy.context.view_layer.update()
    for c in ['bridgeback_front','bridgeback_reverse','bridgeback_wide','bridgeback_plan']:
        poses={}
        for name,v in m['造像细节'].items():
            x,y,z=v['anchor']
            if y>-23:continue
            pts=[world_to_camera_view(s,s.objects[c],V((x,y,z+h)))for h in (.02,2.111)]
            assert all(.014<p.x<.986 and .012<p.y<.988 and p.z>0 for p in pts),(name,c,pts)
            poses[v['role']]=[[round(q,5)for q in p]for p in pts]
        assert len(poses)==2
        m['双像框位'][c]=poses
    s['长桥反打']='自北南眺见桃林、从南北望见宫门，石桥贯通。平桥尽头两尊南像面北。'
    print('南像复核',m['双像框位']['bridgeback_reverse'],flush=True)
if __name__=='__main__':
    src,ver,k=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    _,m,s=load(src,k)
    correct(s,m)
    m['湿岸林色']=slopes(s)
    m['桥面反射']=dew(s)
    bpy.context.view_layer.update()
    persist(folder,k,s,m)

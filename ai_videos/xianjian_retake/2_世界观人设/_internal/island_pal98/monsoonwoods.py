"""林岸、洞天与荷池共用的真实尺度表面和海岚。仅使用工程中的已署名贴图。"""
import os,sys,math,random
sys.path.insert(0,os.path.dirname(__file__))
from embankment import *
from habitat import Grove
from surface_pass import attach
from monsoon import overcast
from math import tau,sin,cos
from supports import surface
from stonefinish import rgb
def scan(m,dataset,amount,scale,gain,depth,tint=None):
    if m.get('扫描'):return
    bs=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    assert bs,m.name
    bs.name='Principled BSDF'
    attach(m,dataset,gain,amount,tint,dataset=='bark_brown_02',.463,depth,scale)
    assert m.get('扫描')==dataset,m.name
def atmos(s,bright=.154):
    overcast(s)
    s.view_settings.exposure+=bright
    for o in s.objects:
        if o.type=='LIGHT'and o.data.type=='AREA'and o.location.y<-25:
            o.data.energy*=.713;o.data.color=(.902,.954,1)
        if o.type=='LIGHT'and o.data.type=='SUN':
            o.data.energy=.252;o.data.color=(1.,.912,.799)
    for mt in list(bpy.data.materials):
        if not mt.use_nodes:continue
        n=mt.name.split(' · ',1)[-1]
        if n.startswith('积翠'):
            scan(mt,'rocky_terrain',.671,.357,.492,.042,(.656,.75,.673))
        if n.startswith(('潮蚀','池石','湿板','短桥石','桥外石缝')):
            scan(mt,'mossy_rock',.784,.695,.513,.0161,(.818,.863,.839))
        if n.startswith(('砂土','汀岸','林间浅泥')):
            scan(mt,'forest_ground_04',.907,1.067,.96,.014)
        if n.startswith('薄草'):
            scan(mt,'sparse_grass',.878,1.31,.714,.0125,(.75,.93,.752))
        if n.startswith(('老桃心木','峡谷','盐雾','板根','山间根木')):
            scan(mt,'bark_brown_02',.813,.883,.832,.0097,(.929,.836,.722))
        if n.startswith(('潮木','渔舟')):
            bs=next(q for q in mt.node_tree.nodes if q.type=='BSDF_PRINCIPLED')
            bs.inputs['Coat Roughness'].default_value=.168
            for nd in mt.node_tree.nodes:
                if nd.type=='MAP_RANGE'and nd.label=='渗水反光层':
                    for i,v in enumerate([.452,.633,.032,.471],1):nd.inputs[i].default_value=v
        if n.startswith('积翠'):
            for nd in mt.node_tree.nodes:
                if nd.type=='EMISSION':nd.inputs[0].default_value=(.308,.361,.398,1);nd.inputs[1].default_value=.467
                if nd.type=='MAP_RANGE'and nd.inputs[2].default_value>20:
                    nd.inputs[2].default_value*=1.53
                    nd.inputs[4].default_value=min(.772,nd.inputs[4].default_value)
    for ob in objects(s,'outside.ocean'):
        if not ob.name.startswith('外海及莲湖'):continue
        o=ob.active_material
        ns=o.node_tree.nodes;link=o.node_tree.links
        for n in list(ns):
            if n.type=='BSDF_PRINCIPLED':
                n.inputs['Roughness'].default_value=.109
                n.inputs['Base Color'].default_value=(.015,.049,.042,1)
                c=n.inputs['Base Color']
                if c.links:
                    dim=ns.new('ShaderNodeMixRGB');dim.blend_type='MULTIPLY';dim.location=(-133,844)
                    dim.inputs[0].default_value=.92;dim.inputs[2].default_value=(.433,.298,.277,1)
                    link.new(c.links[0].from_socket,dim.inputs[1]);link.new(dim.outputs[0],c)
            if n.type=='BUMP':
                n.inputs['Strength'].default_value=.476;n.inputs['Distance'].default_value=.0284
        # 单一连续湖面，微风从东南掠过。水波是纳入 Cycles 的真实反射。
        for bs in [n for n in ns if n.type=='BSDF_PRINCIPLED']:
            geo=ns.new('ShaderNodeNewGeometry');geo.location=(-1400,-832)
            k=ns.new('ShaderNodeVectorMath');k.operation='MULTIPLY';k.location=(-1200,-832)
            k.inputs[1].default_value=(1.13,3.76,1);link.new(geo.outputs['Position'],k.inputs[0])
            pat=ns.new('ShaderNodeTexNoise');pat.location=(-952,-819)
            pat.inputs['Scale'].default_value=3.07;pat.inputs['Roughness'].default_value=.57;pat.inputs['Detail'].default_value=4.3
            link.new(k.outputs[0],pat.inputs['Vector'])
            bp=ns.new('ShaderNodeBump');bp.location=(-65,-625);bp.inputs['Strength'].default_value=.34;bp.inputs['Distance'].default_value=.0131
            link.new(pat.outputs[0],bp.inputs['Height']);nrm=bs.inputs['Normal']
            if nrm.links:link.new(nrm.links[0].from_socket,bp.inputs['Normal'])
            link.new(bp.outputs[0],nrm)
def foliage(label):
    g=Grove.__new__(Grove);g.geo=Earth(None);g.leaves=Earth(None)
    g.tree=[make_foliage(label+' · 榉'+str(i),t)for i,t in enumerate([
        ['0B1C0F','213121','49582D','717D39'],['172419','263F1A','507632','738936'],['0D1D19','253B28','374D21','6B7732'],['1C2713','3C532B','718043','A6A650']])]
    g.peach=[make_foliage(label+' · 桃'+str(i),t)for i,t in enumerate([
        ['7B343B','CE8686','DEAB9E','F4D8CD'],['A4424B','C7626B','E29893','F2D2BE'],['863033','D47C78','EDB4AF','F9D1DA']])]
    g.wood=[finish('山间根木'+label,['160D0B','372317','524633','7F5B36'],2.47,201,.00238,(.51,.764),(1.44,1.71,.387))]
    for t in g.tree+g.peach+g.wood:air(t,23,83,.686)
    return g
def farshore(s):
    g=foliage('隔溪林树')
    W=Work(getcol(s,'outside.mount'),'outside.mount')
    # 消去孤立圆锥轮廓，保留原来群山的东西方位。
    for ob in objects(s,'outside.mount'):
        if ob.type!='MESH':continue
        if not ob.name.startswith('远岫'):continue
        m=ob.matrix_world.copy();im=m.inverted()
        if ob.data.users>1:ob.data=ob.data.copy()
        for pt in ob.data.vertices:
            p=m@pt.co
            if p.z<.03:continue
            a=noise.fractal(p*.163,.852,2.127,6)
            p.z=p.z*.526+min(p.z*.73,2.916)*a
            p.x+=a*min(.722,.0402*p.z)
            pt.co=im@p
        ob.data.update()
    cover=[finish('山雨远翠'+str(i),t,.924,23.85,.089,(.574,.91),(.86,1.27,1.04))for i,t in enumerate([
        ['142220','253524','3B5039','656127'],['142220','2F3827','4A553E','73734C'],['10161B','1F2B28','3E4934','58683C']])]
    for i,mt in enumerate(cover):
        scan(mt,'aerial_grass_rock',.578,.668,.536,.079,(.463,.714,.549))
        air(mt,17.1,64+14*i,.645)
    rng=random.Random(3418518);u=rng.uniform
    count=0
    # 避开所有实走格。在东池缘、后岭、西侧与海湾外做多道起伏的林脊。
    for j,(x,y,a,b,h)in enumerate([
        (-65,-34.6,13.93,17.21,5.09),(-90.8,-62,13.1,33,9.83),(-97,-107,17,48.5,16.3),
        (34.75,-70,7.85,31.97,6.71),(41,-62,13.3,24.8,12.29),(40.51,-92,13,37.84,9.17),
        (13.77,-126.4,11.53,20.3,7.09),(3,-155,19.8,22.27,7.891),
        (-14.71,-142.53,10.19,21.72,4.98),(-17.27,-165.5,9.15,16.56,5.89),
        (-56.95,-188.92,14,25,6.22),(-73.17,-221,21.32,39.28,7.12),(-21,-260,33,14,5.67),(6,-230,18,35.89,7.61)]):
        # 缓坡贴水。最高层同一点的树木落脚取自此处构建的地表。
        def z0(xx,yy):
            p=(xx-x)/a;q=(yy-y)/b
            r=noise.fractal(V((xx*.157,yy*.137,76.911+j)),.832,2.114,5)
            t=noise.ridged_multi_fractal(V((xx*.139,yy*.104,10.738+j)),.736,2.045,6,1.11,1.923)
            mask=max(0,1-p*p-q*q+.15*r)*max(0,min(1,8*(1-abs(p)),8*(1-abs(q))))
            return -1.23+h*mask**1.28*(.563+.251*t+.217*r)
        pts=[];fs=[];nx=99;ny=133
        for a0 in range(ny+1):
            for b0 in range(nx+1):
                xx=x+a*(2*b0/nx-1);yy=y+b*(2*a0/ny-1)
                pts.append((xx,yy,z0(xx,yy)));idx=len(pts)-1
                if a0 and b0:fs.append((idx-nx-2,idx-nx-1,idx,idx-1))
        o=W.mesh('水天 · 远岸层林',pts,fs,cover[j%3],True)
        mesh=surface([o])
        for _ in range(33 if j<10 else 18):
            xx=x+a*u(-.86,.86);yy=y+b*u(-.78,.78)
            if -46<xx<.7 and -126.34<yy<-54.1:continue
            z=mesh.ray_cast((xx,yy,42),(0,0,-1),44)[0]
            if not z or z.z<-.06:continue
            g.woodlot(xx,yy,z.z-.112,u(1.6,4.88),j in (0,3,4,5,6)and rng.random()<.255,True);count+=1
        if j%4==3:
            unpack(g.geo,getcol(s,'outside.mount'),'outside.mount','远林干')
            unpack(g.leaves,getcol(s,'outside.mount'),'outside.mount','叶片 · 远林')
    unpack(g.geo,getcol(s,'outside.mount'),'outside.mount','远林干')
    unpack(g.leaves,getcol(s,'outside.mount'),'outside.mount','叶片 · 远林')
    print('雾山植被',count,flush=True)
    return count

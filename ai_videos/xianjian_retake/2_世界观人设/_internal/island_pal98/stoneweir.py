"""同一片临水实景。近端曲桥与宫门保持接驳，给桥下留水光，宫前移开压在基座的花枝。"""
import os,sys,math,random
sys.path.insert(0,os.path.dirname(__file__))
from embankment import *
from monsoonwoods import scan
from lichens import block, shade
from coleus import sprout, daylight, objects
from wallfoot import bounds
from retinue import actual
from mathutils import Vector as V,Matrix
from bpy_extras.object_utils import world_to_camera_view
from math import pi,tau,sin,cos

def forecourt(s):
    moved=[]
    for start,num in [('枝梗',11),('叶丛',6),('山花',1)]:
        for j in (19,20):
            for n in range(j*num,(j+1)*num):
                o=s.objects[f'{start}.{n:03}']
                a,b,c,d,z,h=bounds(o)
                assert 3.82<a<6.78 and -12.2<d<-8.74,(o.name,bounds(o))
                o.location.x+=1.484 if j==19 else .937
                moved.append(o)
    bpy.context.view_layer.update()
    assert min(bounds(o)[0]for o in moved)>6.02
    return [o.name for o in moved]

def day(s,onlyNorth=False):
    seen=set()
    for o in s.objects:
        tag=o.get('part','')
        if o.type!='MESH' or not tag.startswith(('lotus.','stonegate.','outside.')):continue
        mt=o.active_material
        if not mt or mt in seen or not mt.use_nodes:continue
        seen.add(mt);k=mt.name
        if '岸畔石身'in k or '石像' in k:
            scan(mt,'mossy_rock',.663,.613,.672,.0055,(.851,.797,.731));shade(mt,(.665,.626,.575))
        elif '湿板'in k or '水磨板'in k:
            scan(mt,'coast_sand_rocks_02',.461,.198,.391,.0048,(.796,.738,.712))
            t=mt.node_tree;bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
            old=bs.inputs['Coat Weight']
            if not old.is_linked:
                geo=t.nodes.new('ShaderNodeNewGeometry');geo.location=(-1318,2227)
                no=t.nodes.new('ShaderNodeTexNoise');no.location=(-988,2218)
                no.inputs['Scale'].default_value=1.211;no.inputs['Detail'].default_value=6
                t.links.new(geo.outputs['Position'],no.inputs['Vector'])
                q=t.nodes.new('ShaderNodeMapRange');q.location=(-561,2274)
                for j,num in enumerate([.428,.61,.022,.827],1):q.inputs[j].default_value=num
                q.interpolation_type='SMOOTHSTEP';t.links.new(no.outputs['Fac'],q.inputs[0]);t.links.new(q.outputs[0],old)
            bs.inputs['Coat Roughness'].default_value=.127
            shade(mt,(.742,.679,.627))
        elif '栏板'in k or '长桥 · 地衣'in k:
            scan(mt,'mossy_rock',.582,.643,.733,.009,(.801,.842,.778))
        elif '莲叶'in k:
            shade(mt,(.754,.948,.615))
        elif any(w in k for w in ('湿苔','薄草','草甸','背阴草场')):
            scan(mt,'sparse_grass',.874,1.23,.635,.016,(.762,.854,.643));shade(mt,(.74,.713,.763))
        elif any(w in k for w in ('石桥远山','积翠')):
            scan(mt,'rocky_terrain',.766,.341,.416,.094,(.69,.796,.75))
        elif '野花'in k:shade(mt,(.951,.825,.775))
    for light in s.objects:
        if light.type=='LIGHT' and light.data.type=='AREA' and -16<light.location.y<-.2 and '折光'not in light.name:
            light.data.energy*=.796

def deck(s):
    # 保持本来桥面标高、望柱和路坎不动。改善桥身侧视，贴合支点。两道纵向石梁托住拼板。
    decking=objects(s,'stonegate.bridge','桥面整石')+objects(s,'lotus.span','桥身续石')
    piers=objects(s,'lotus.span','桥墩压顶')
    assert len(decking)==36 and len(piers)==11
    for ob in decking+piers:
        if ob.data.users>1:ob.data=ob.data.copy()
        mat=ob.matrix_world;inv=mat.inverted()
        for p in ob.data.vertices:
            q=mat@p.co
            if ob in decking and q.z<-.26:q.z=-.1645
            if ob in piers and q.z>-.34:q.z=-.2399
            p.co=inv@q
        ob.data.update()
    mt=finish('压桥石梁',['272F2E','3C433C','50564D','7F8176'],3.416,237,.0042,(.489,.789),moss='595D36')
    scan(mt,'mossy_rock',.718,.51,.483,.0137)
    col=piers[0].users_collection[0]
    for i,x in enumerate([2.48,4.6]):
        for j in range(10):
            a=-14.464-j*2.862
            lo=a-2.862 if j!=9 else -43.34
            hi=a if j else -13.688
            o=block(col,'石梁 · '+str(i+1)+'列'+str(j+1),mt,x-.125,x+.125,lo,hi,-.2399,-.1645,'lotus.span')
            mod=o.modifiers.new('旧石棱','BEVEL');mod.segments=3;mod.width=.0052
    bpy.context.view_layer.update()
    return validate_deck(s)
def validate_deck(s):
    P=objects(s,'lotus.span','桥墩压顶')
    D=objects(s,'stonegate.bridge','桥面整石')+objects(s,'lotus.span','桥身续石')
    L=objects(s,'lotus.span','石梁 · ')
    assert (len(P),len(D),len(L))==(11,36,20)
    _,spine,_=actual(L)
    residual=[]
    for stone in D+P:
        a,b,c,d,e,f=bounds(stone)
        for x in (2.48,4.6):
            y=.5*(c+d)
            if stone in D:
                q=spine.ray_cast((x,y,.06),(0,0,-1),1.)[0]
                assert q,(stone.name,x,y)
                residual.append(abs(q.z-e))
            else:
                y+=.097 if y<-43 else -.092
                q=spine.ray_cast((x,y,-.73),(0,0,1),1.)[0]
                assert q,(stone.name,x,y)
                residual.append(abs(q.z-f))
    assert max(residual)<.000074,max(residual)
    return {'桥面':len(D),'桥墩':len(P),'石梁':len(L),'射线':len(residual),'最大承托间距':max(residual)}

def lilies(s,m):
    # 每朵独立建模，有莲梗、萼瓣、花丝与展开叶。位置按真实水面算出。
    rnd=random.Random(762269);u=rnd.uniform
    c=objects(s,'lotus.nymphaea','莲心')[0].users_collection[0]
    petals=[finish('睡莲厚瓣'+str(j),pal,81,223,.00008,(.44,.645),coat=.248)for j,pal in enumerate([
        ['CE908C','E9BDB2','F5E1D0','FFF9E8'],['D9B3A7','F8DAD1','F9ECD6','FFFFEF'],['DECCC5','FFECE1','FFF4E3','FFFADF']])]
    filament=finish('湿莲粉蕊',['CA6812','DC8B15','E6AB22','F3CB45'],33,122,.0002,(.417,.673))
    sepal=finish('背阴绿萼',['212915','314024','516534','929748'],27,262,.00027,(.373,.58),coat=.365)
    leaf=finish('贴水嫩莲',['1C2F17','475F18','5A7627','819442'],12,284,.00036,(.314,.547),coat=.538)
    water=actual([s.objects['外海及莲湖']])[1]
    log=[]
    for cam,dist,off in [('lotusclose_front',1.623,-.314),('lotusclose_reverse',1.84,.423),('lotusclose_side',1.93,-.372),('lotusclose_wide',5.735,.218),('lotusclose_plan',.1,0.)]:
        cameraObj=s.objects[cam];wp=cameraObj.matrix_world;origin=wp.translation
        centre=wp@V((off,0,-dist))
        if cam.endswith('plan'):centre=V((-.11,-25.41,0))
        x,y=centre.x,centre.y
        hit=water.ray_cast((x,y,.5),(0,0,-1),1.65)[0];z=hit.z
        assert not 1.915<x<5.16,(cam,x,y)
        at=V((x,y,z+.078))
        rot=u(0,tau);unit=u(.93,1.147)
        g=Earth(None)
        g.rod(sepal,at-V((.011,-.014,.547)),at,.012,.006,12)
        g.rock(filament,at+V((0,0,.024)),(.022,.022,.018),24,11,.04)
        for j in range(53):
            phi=2.39996*j
            tangent=V((cos(phi),sin(phi),0))
            tip=at+tangent*u(.011,.026)+V((0,0,u(.035,.052)))
            g.rod(filament,at,tip,.00093,.00061,6)
            g.rock(filament,tip,(.0014,.0014,.0034),8,5,.07)
        for tier,(n,span,arc,half) in enumerate([(9,.151,-.003,.037),(13,.156,.042,.034),(12,.128,.088,.038),(10,.094,.128,.026),(8,.056,.116,.019)]):
            for j in range(n):
                angle=rot+j*tau/n+u(-.061,.061)+tier*.291
                dx=V((cos(angle),sin(angle),0));dy=V((-sin(angle),cos(angle),0))
                w=half*unit*u(.884,1.095);length=unit*span*u(.905,1.083);h=arc*u(.823,1.13)
                def tip(t,a):
                    r=sin(t*pi)**.866
                    return at+dx*(length*t)+dy*(a*w*(.001+r))+V((0,0,(h-.003)*t**1.55+(.011*a*a+.006)*r+.00042*sin(a*15)*r))
                for a in range(13):
                    for b in range(6):
                        i=a/13;l=(b-3)/3;mm=sepal if not tier else petals[min(tier-1,2)]
                        g.face(mm,tip(i,l),tip(i+1/13,l),tip(i+1/13,l+1/3),tip(i,l+1/3))
        g.rock(leaf,at+V((.164,.146,-.077)),(.148,.152,.005),37,8,.049)
        inst=unpack(g,c,'lotus.nymphaea','贴水睡莲 · 近处'+str(len(log)+1))
        view=world_to_camera_view(s,cameraObj,at)
        assert .028<view.x<.972 and .034<view.y<.916,(cam,view)
        log.append(dict(camera=cam,location=list(at),frame=list(view),bloom=[o.name for o in inst]))
    print('花心',[(a['camera'],[round(v,3)for v in a['frame']])for a in log],flush=True)
    return log

def revise(s,m):
    random.seed(427591)
    # 广角移到最近枝干之前。垂直机位覆盖真实宫门和跨水起止端。
    for name,eye,goal,lens in [
        ('lotuslake_wide',(-7.971,-33.16,4.872),(1.714,-17.736,.848),22.08),
        ('lotuslake_side',(-11.53,-27.448,1.612),(3.54,-26.206,.739),23.313),
        ('lotusclose_front',(-.959,-24.59,-.038),(2.43,-16.58,.358),27.12),
        ('lotusclose_reverse',(6.947,-26.018,-.033),(3.408,-35.54,.327),28.88),
        ('lotusclose_side',(-5.38,-29.57,-.02),(3.57,-29.43,.193),30.52),
        ('lotusclose_wide',(-5.188,-30.652,1.198),(1.43,-17.39,.464),22.692)]:
        camera(s,m,name,eye,goal,lens)
    for n,x,y,span in [('lotuslake_plan',3.54,-27.48,60.38),('courtyard_plan',3.061,-6.225,38.378),('stonepair_plan',3.53,-10.277,11.195),('lotusclose_plan',.946,-25.88,7.3)]:
        camera(s,m,n,(x,y,64),(x,y,0),32,span)
    bpy.context.view_layer.update()
    m['双护像基座旁']=forecourt(s)
    m['宫门山茶']=sprout(s)
    m['桥梁接点']=deck(s)
    daylight(s,'lotus');day(s)
    s.view_settings.exposure-=.352
    m['花心机位']=lilies(s,m)
    bpy.context.view_layer.update()
    s['石桥接点']='桥面不变，每榀横墩承双梁，梁上石板同高。广角在林枝前，低机位花朵按花心记录回查。'

if __name__=='__main__':
    src,ver,k=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    _,m,s=load(src,k);revise(s,m);persist(folder,k,s,m)

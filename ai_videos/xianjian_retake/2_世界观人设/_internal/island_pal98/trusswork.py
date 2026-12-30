"""水月宫内室。补药搁板插肩榫、角烛的墙托、红绸系带与柱脚。重开版本再验各连接。"""
import os,sys,math,random,collections
sys.path.insert(0,os.path.dirname(__file__))
from levels import persist,load,D
import bpy
from mathutils import Vector as V,Matrix
from math import cos,sin,tau,pi
from retinue import actual
from supports import cast_visible
from wallfoot import bounds
from niche import camera
from coleus import objects
from lichens import block
from monsoon import area
from stonefinish import finish,put
from repose import sync,actor,measured,stretch
def refresh():
    bpy.context.view_layer.update()
def matof(s,k):
    return s.objects[k].active_material
def clean(name,v,fs,sm=True):
    g=bpy.data.meshes.new(name)
    g.from_pydata(v,[],fs);g.update()
    if sm:g.polygons.foreach_set('use_smooth',[True]*len(fs))
    return g
def turn(name,path,N=80):
    ps=[(r*cos(j*tau/N),r*sin(j*tau/N),h)for h,r in path for j in range(N)]
    fs=[]
    for k in range(1,len(path)):
        for j in range(N):
            i=k*N+j;a=k*N+(j+1)%N
            fs.append((i-N,a-N,a,i))
    fs+=[tuple(reversed(range(N))),tuple(range(len(ps)-N,len(ps)))]
    g=clean(name,ps,fs)
    g.polygons[-2].use_smooth=g.polygons[-1].use_smooth=False
    return g
def add(src,name,mesh,mt):
    o=bpy.data.objects.new(name,mesh)
    src.users_collection[0].objects.link(o);o['part']=src['part'];o.data.materials.append(mt)
    return o
def dowel(src,name,mt,a,b,path,n=32):
    a,b=V(a),V(b);q=b-a
    mesh=turn(name,[(h*q.length,r) for h,r in path],n)
    ob=add(src,name,mesh,mt)
    ob.location=a;ob.rotation_euler=q.to_track_quat('Z','Y').to_euler()
    return ob
def rect(src,name,mat,bb,r=.003):
    o=block(src.users_collection[0],name,mat,*bb,src['part'])
    if r:
        mod=o.modifiers.new('木作倒棱','BEVEL');mod.segments=3;mod.width=r
        o.modifiers.new('平面','WEIGHTED_NORMAL')
    return o

def crock(name,ob,n,mat,refine=False):
    src=ob.data
    assert len(src.vertices)%n==0,(name,len(src.vertices),n)
    pr=[]
    for i in range(0,len(src.vertices),n):
        pts=[v.co for v in src.vertices[i:i+n]]
        a=pts[0]
        assert max(abs(v.z-a.z)for v in pts)<.00001
        radius=max((v.x*v.x+v.y*v.y)**.5 for v in pts)
        pr.append((a.z,radius))
    pp=[]
    for i,p in enumerate(pr):
        pp.append(p)
        if refine and 2<=i<=8:
            a,b,c,d=[V(q)for q in pr[i-1:i+3]]
            for t in [.25,.50,.75]:
                q=.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3)
                if b.x<q.x<c.x:pp.append(tuple(q))
    ob.data=turn(name,pp,120 if refine else 72)
    ob.data.materials.append(mat)
    for slot in ob.material_slots:slot.link='DATA'
def glaze():
    m=finish('丹房 · 青白窑变',['989C8B','BFC0AF','DEE2D6','F0EEDD'],16.4,412,.000043,(.194,.267),coat=.417)
    t=m.node_tree;n=t.nodes
    bs=next(q for q in n if q.type=='BSDF_PRINCIPLED')
    bs.inputs['Coat Roughness'].default_value=.099
    bs.inputs['IOR'].default_value=1.48
    if bs.inputs.get('Subsurface Weight'):bs.inputs['Subsurface Weight'].default_value=.031
    coords=n.new('ShaderNodeNewGeometry');coords.location=(-1440,1740)
    cell=n.new('ShaderNodeTexVoronoi');cell.location=(-1207,1790)
    cell.feature='DISTANCE_TO_EDGE';cell.inputs['Scale'].default_value=109.7
    t.links.new(coords.outputs['Position'],cell.inputs['Vector'])
    mix=n.new('ShaderNodeMapRange');mix.location=(-958,1720)
    for j,w in enumerate([0,.013,.283,0.],1):mix.inputs[j].default_value=w
    t.links.new(cell.outputs['Distance'],mix.inputs[0])
    tint=n.new('ShaderNodeMixRGB');tint.location=(-489,1737)
    c=bs.inputs['Base Color']
    t.links.new(c.links[0].from_socket,tint.inputs[1])
    t.links.new(mix.outputs[0],tint.inputs[0])
    tint.inputs[2].default_value=(.118,.119,.086,1)
    t.links.new(tint.outputs[0],c)
    return m
def apothecary(s,m):
    posts=objects(s,'pill.pharmacy','托座')
    boards=objects(s,'pill.pharmacy','悬挑搁板')
    jars=objects(s,'pill.pharmacy','白玉药瓶')
    corks=objects(s,'pill.pharmacy','木塞')
    assert (len(posts),len(boards),len(jars),len(corks))==(12,6,30,30)
    mt=finish('栗木层板 · 油蜡',['2B1811','41291D','714938','8F6652'],2.6,309,.00058,(.371,.566),(.56,17.8,21.3),coat=.219)
    support=finish('栗木立榫',['26170F','3C291C','654735','84573A'],2.49,218,.00068,(.383,.557),(13.6,13.3,.822),coat=.183)
    for board in boards:put(board,mt)
    for o in posts+objects(s,'pill.pharmacy','托架斜撑'):put(o,support)
    pieces=[]
    for post in posts:
        x0,x1,y0,y1,b,t=bounds(post)
        x=(x0+x1)*.5
        shelf=next(o for o in boards if bounds(o)[0]<x<bounds(o)[1] and abs(bounds(o)[4]-t)<.03)
        # 立木下端压住托座的背面，上端托住搁板直抵墙身。
        tenon=rect(post,'药架 · 入墙木枨',support,(x-.0455,x+.0455,y1-.027,31.862,b-.018,t+.027),.0038)
        pieces.append([shelf.name,post.name,tenon.name,'北壁'])
    enamel=glaze()
    for ob in jars:crock('丹药瓷 · 圆腹',ob,36,enamel,True)
    for cap in corks:crock('实木塞 · 车圆',cap,20,cap.active_material)
    for ob in objects(s,'pill.pharmacy','细釉圈'):put(ob,enamel)
    refresh()
    with cast_visible(s):
        # 按新圆腹实际指面反测，随肩关节原位只重新衔接一段前臂。
        A=actor(s,10);hand=A['右掌'];arm=A['右前臂']
        tray=actual([s.objects['白玉药瓶.012']])[1:]
        old=measured([hand],tray,1);e=old['gap']-.00037
        assert abs(e)<.009,e
        hand.location.y+=e;stretch(arm,V((0,e,0)))
        refresh()
        sync(next(r for r in m['rehearsal']if r['area']=='pill'and r['action']=='取瓶'),A)
    s['丹房柜架']='北墙三段双层。每层五只塞口青白瓷，三十瓶不变。十二件入墙木枨。照明来自西墙高处三组窗与漫反射。'
    return pieces

def lamp(s):
    wood=matof(s,'烛架托')
    tray=s.objects['角烛架'];leg=s.objects['烛架托']
    # 角托分别接北壁和西壁。两段过梁沿三角木案的两边，中央不添立灯。
    left=rect(leg,'角烛 · 西肩',wood,(-2.5225,-2.3045,25.823,25.89,1.547,1.641))
    right=rect(leg,'角烛 · 北肩',wood,(-2.343,-2.278,25.852,26.032,1.556,1.657))
    r=rect(leg,'角烛 · 角背木',wood,(-2.515,-2.318,25.902,26.027,1.486,1.594))
    return [[tray.name,leg.name,left.name,'榻头石壁'],[tray.name,leg.name,right.name,'北壁.001'],[right.name,r.name,'榻头石壁']]

def robes(s):
    result=[]
    # 两后柱都设凿孔小柱础，东边避开榻趾线。绒毯厚度在压脚处实测。
    down=actual(objects(s,'vow.floor')+objects(s,'vow.rug'))[1]
    brass=matof(s,'烛台');fibre=matof(s,'绸结芯')
    for k in ['后柱','后柱.001']:
        o=s.objects[k];a,b,c,d,e,f=bounds(o)
        x=(a+b)*.5;y=(c+d)*.5;pr=down.ray_cast((x,y,.25),(0,0,-1),.5)[0]
        assert pr is not None and .022<e-pr.z<.086,(k,e,pr)
        p=dowel(o,'帷后鎏铜小础',brass,(x,y,pr.z-.00031),(x,y,e+.0465),
            [(0,.0316),(.11,.0316),(.16,.0299),(.3,.0286),(.66,.0286),(.723,.031),(.813,.031),(.86,.0295),(.974,.0295),(1.,.0288)],48)
        result.append([k,p.name])
    ob=s.objects['绸结芯']
    strap=dowel(ob,'垂幅 · 缠心绳',fibre,(-1.15,25.39,2.392),(-1.15,25.869,2.41),[(0,.058),(.19,.051),(.39,.035),(.748,.057),(.837,.07),(1,.035)],48)
    for i in range(5):
        x=-1.15+(i-2)*.014
        dowel(ob,'绸结 · 合扎',fibre,(x,25.768,2.389),(x,25.881,2.415),[(0,.016),(.395,.022),(.765,.023),(1,.019)],28)
    result.append([ob.name,strap.name,'后帐梁'])
    wick=matof(s,'灯芯');wax=matof(s,'朱烛')
    for i,o in enumerate(sorted(objects(s,'vow.lamp','喜烛'),key=lambda it:it.name)):
        a,b,c,d,z,h=bounds(o)
        x=(a+b)*.5;y=(c+d)*.5
        wickobj=dowel(o,'喜烛 · 焦芯',wick,(x,y,h-.012),(x+.002,y-.001,h+.018),
            [(0,.00108),(.519,.00133),(.917,.00124),(1.,.00095)],16)
        put(o,wax)
        p=dowel(o,'喜烛 · 融口',wax,(x,y,h-.007),(x,y,h+.0046),[(0,.0267),(.53,.0274),(.89,.02676),(1,.022),(.822,.016),(.619,.003)],60)
        for vert in p.data.vertices:
            ang=math.atan2(vert.co.y,vert.co.x)
            vert.co.z+=(.00165*sin(ang*3)+.00046*cos(ang*7))*min(1,vert.co.z*100)
        p.data.update()
        for j in range(4):
            phi=j*1.345+.57*i
            px=x+.0261*cos(phi);py=y+.0261*sin(phi)
            dowel(o,'喜烛 · 垂泪',wax,(px,py,h-.022-.014*sin(phi*3)),(px,py,h+.0012),[(0,.00047),(.089,.00172),(.226,.00112),(.783,.00133),(1,.00268)],14)
        flame=s.objects['小灯苗'+('.001'if i else'')]
        flame.location.z+=.007
        for v in flame.data.vertices:
            v.co.x+=.0024*(v.co.z/.022)**2
            v.co.x*=.877;v.co.y*=.868
        flame.data.update()
        result.append([o.name,wickobj.name,flame.name])
    return result
def inlight(s,m,k):
    night=k=='shuiyue_wedding'
    def illum(group,name,pt,at,size,power,col):
        area(s,s.objects[group].users_collection[0],name,pt,at,size,power,col)
    # 仅在相应房间增添宽面反光。西侧药板仍只在原有窗透入天光。
    if not night:
        illum('北壁','西窗 · 釉面长光',(-9.22,28.98,3.388),(-5.067,31.542,1.432),(4.228,.659),268,(.778,.864,1.))
        illum('北壁','丹房 · 柔亮南壁',(-4.921,30.72,2.858),(-4.859,26.7,1.326),(5.18,2.15),231,(.852,.917,1.))
        illum('北壁','丹房 · 近架回光',(-4.316,28.826,2.785),(-5.21,31.82,1.562),(5.211,1.772),138,(.952,.919,.85))
        illum('北壁','丹房 · 过门散射',(-4.662,25.768,2.674),(-4.568,24.398,.618),(1.71,1.031),109,(.943,.965,1.))
    # 保留角烛的局部照明。正反面都要能看清席纹与毯毛。
    illum('角烛架','侧室 · 南边漏光',(-1.369,22.79,3.18),(.1,25.632,.673),(1.773,.583),31 if night else 153,(.68,.79,1.))
    illum('角烛架','榻头 · 毯边回光',(-1.136,25.476,2.032),(.876,22.956,.988),(2.003,1.23),42 if night else 82,(1,.674,.432)if night else(1,.827,.682))
    illum('角烛架','侧室 · 反打石纹',(.492,24.693,3.728),(2.674,23.116,1.496),(1.816,1.472),55 if night else 92,(.764,.814,.88)if night else(.942,.911,.794))
    for o in list(s.objects):
        if o.type=='LIGHT'and o.name=='案上烛光'and not night:o.data.energy*=.721
    if not night:
        for name,eye,at,lens in [
            ('pill_front',(-4.976,26.484,1.621),(-5.038,31.622,1.786),17.081),
            ('pill_reverse',(-4.077,31.222,1.641),(-5.218,26.517,1.606),17.613),
            ('pill_side',(-8.907,29.411,1.622),(-5.875,31.92,1.623),20.16),
            ('pillclose_reverse',(-4.822,31.699,1.466),(-4.498,26.48,1.444),15.213),
            ('pill_wide',(-4.516,25.89,1.319),(-5.463,31.48,1.708),15.317),
            ('pillclose_front',(-5.046,29.172,1.753),(-5.041,31.648,1.725),26.08)]:
            camera(s,m,name,eye,at,lens)
        if s.objects.get('pillclose_plan'):
            camera(s,m,'pillclose_plan',(-5.038,31.164,13.95),(-5.038,31.164,0.),35,3.604)
    for name in (['wedding_vow']if night else['vow']):
        camera(s,m,name+'_reverse',(-1.924,25.442,1.59),(1.317,22.514,1.377),17.317)
        camera(s,m,name+'_front',(-.217,21.746,1.379),(-.078,25.739,1.182),18.986)
        camera(s,m,name+'_wide',(2.652,22.729,1.574),(-.52,24.862,1.139),16.517)

def verify(s,meta):
    from itertools import pairwise
    out={};cache={}
    def get(n):
        if n not in cache:cache[n]=actual([s.objects[n]])
        return cache[n]
    def contact(a,b):
        pts,p,_=get(a);qs,q,_=get(b)
        cross=len(p.overlap(q))
        d=0 if cross else min([q.find_nearest(v)[-1]for v in pts]+[p.find_nearest(v)[-1] for v in qs])
        if d>.0007:print('接点松脱',a,b,d,flush=True)
        return dict(a=a,b=b,cross=cross,gap=d)
    for k,links in meta['木作接合'].items():
        pairs=[]
        for group in links:
            for a,b in pairwise(group):pairs.append(contact(a,b))
        out[k]=pairs
    if '喜帐与喜烛'in out:
        bases=objects(s,'vow.silks','帷后鎏铜小础')
        assert len(bases)==2
        out['柱脚对地']=[]
        floors=objects(s,'vow.floor')+objects(s,'vow.rug')
        _,tree,owners=actual(floors)
        for foot in bases:
            v,bv,_=get(foot.name)
            hits=bv.overlap(tree)
            assert hits,foot.name
            out['柱脚对地'].append(dict(a=foot.name,b=owners[hits[0][1]],cross=len(hits),gap=0))
        knot=objects(s,'vow.silks','垂幅 · 缠心绳')[0]
        att=contact(knot.name,'上方双弧绢绸')
        out['花结对绢带']=[att]
    if '药架'in out:
        levels=sorted(objects(s,'pill.pharmacy','悬挑搁板'),key=lambda v:bounds(v)[0])
        caps=objects(s,'pill.pharmacy','木塞')
        vials=objects(s,'pill.pharmacy','白玉药瓶')
        assert len(levels)==6 and len(caps)==len(vials)==30
        assert all(len(ob.data.vertices)>=2600 for ob in vials)
        for post in levels:
            x,x1,y,y1,z,z1=bounds(post)
            group=[v for v in vials if x<bounds(v)[0]<x1 and abs(bounds(v)[4]-z1)<.0006]
            assert len(group)==5,(post.name,len(group))
            for bottle in group:
                a,b,c,d,e,f=bounds(bottle)
                stopper=[v for v in caps if a<bounds(v)[0] and bounds(v)[1]<b and c<bounds(v)[2] and bounds(v)[3]<d and bounds(v)[4]<f<bounds(v)[5]]
                assert len(stopper)==1,(bottle.name,len(stopper))
        print('架上瓷',len(levels),len(vials),len(caps),flush=True)
    bad=[r for rows in out.values() for r in rows if r['gap']>.0007]
    assert not bad,bad[:3]
    return out
def revise(s,m,k):
    links={'角托':lamp(s)}
    if k=='shuiyue_wedding':links['喜帐与喜烛']=robes(s)
    links['药架']=apothecary(s,m)
    inlight(s,m,k)
    m['木作接合']=links
    refresh()
    result=verify(s,m)
    print('连接核对',k,{n:len(l)for n,l in result.items()},flush=True)
    from repose import resolve
    x=resolve(s,m,False)
    print('身体',x['issues'],x['medicine']['after']['gap'],flush=True)
    assert not x['issues'],x['issues']
    s['侧室角托']='北墙与榻头两面入枨，保留左上短烛，木几上两只花器。'
if __name__=='__main__':
    src,dst,*keys=sys.argv[sys.argv.index('--')+1:]
    directory=D/dst;directory.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k)
        revise(s,m,k)
        persist(directory,k,s,m)

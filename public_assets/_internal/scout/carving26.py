"""七环白城细部。结构均依墙身局部坐标，石材纹样按整座城的米制尺度铺设。"""
from math import sin,cos,pi,ceil,sqrt
from mathutils import Vector
from random import Random
from blocks import sides
from settlement import Kit,station


def upper_storey(k,at,angle,z,a,b,h,base,wall,i):
    """Two through openings. The west opening of a gallery house is a door onto its balcony."""
    windows=[-a*.503,a*.525]
    def piece(x1,x2,v0,v1):
        if x2>x1 and v1>v0:
            k.box(at((x1+x2)*.5,-b,z+(v0+v1)*.5),(x2-x1,.416,v1-v0),wall,angle)
    def box(x,y,v,w,d,t,m):
        k.box(at(x,-b-y,z+v),(w,d,t),m,angle)
    balcony=i%3==0
    w=.736
    piece(-a,windows[0]-w,base,h)
    piece(windows[0]+w,windows[1]-w,base,h)
    piece(windows[1]+w,a,base,h)
    box(0,.198,3.246,a*2+.246,.345,.234,'shell')
    box(0,.203,h-.146,a*2+.483,.519,.196,'pearl')
    for j,u in enumerate(windows):
        access=not j and balcony
        low=3.315 if access else 4.021
        high=min(5.974,h-.533)
        piece(u-w,u+w,base,low)
        piece(u-w,u+w,high,h)
        projected=not balcony and (j==0 or i%7==3)
        face=.898 if projected else .186
        if access:
            # Reachable landing and a hinged timber door on the inner side of the jamb.
            box(u,.131,base-.044,1.638,.866,.091,'lune')
            box(u+.604,-.686,(high+low)*.5,.092,1.312,high-low,'cedar')
            for e in [-1,1]:
                box(u+e*w,.213,(low+high)*.5,.18,.269,high-low,'pearl')
                box(u+.537,-.694,low+1.34+e*.896,.038,1.281,.113,'iron')
            box(u,.208,high,1.775,.451,.196,'shell')
            continue
        if projected:
            for e in (-1,1):
                x=u+e*.61
                k.beam(at(x,-b-.171,z+3.373),at(x,-b-.937,z+3.917),.168,.186,'cedar')
                box(x,.611,3.851,.207,1.037,.172,'wood')
                box(u+e*.689,.534,low+.198,.127,.839,.548,'cedar')
                box(u+e*.681,.54,high-.058,.18,.818,.231,'cedar')
                for t in [.221,.584,.923]:
                    box(u+e*.681,t,(high+low)*.5,.095,.091,high-low,'wood')
            box(u,.464,low-.025,1.714,1.146,.163,'cedar')
            box(u,.902,low+.177,1.511,.11,.389,'cedar')
            box(u,.563,high-.021,1.607,1.041,.147,'wood')
            for t in [-.629,-.311,0,.311,.629]:
                box(u+t,.982,low+.178,.051,.073,.356,'wood')
            for t in [low+.045,low+.391,high-.182,high-.067]:
                box(u,.917,t,1.584,.196,.073,'cedar')
            k.beam(at(u,-b-.104,z+high+.393),at(u,-b-1.247,z+high+.068),1.978,.13,'storm')
            box(u,1.194,high,2.061,.187,.167,'wood')
            for e in (-1,1):
                box(u+e*.728,.58,high+.087,.094,.987,.191,'cedar')
        else:
            box(u,.227,low,1.816,.673,.156,'shell')
            box(u,.195,high,1.787,.456,.208,'pearl')
            if i%4==0 and j==1:
                for e in (-1,1):
                    box(u+e*1.048,.279,(low+high)*.5,.523,.138,high-low,'cedar')
                    for v in [low+.19,high-.21]:
                        box(u+e*1.048,.347,v,.501,.061,.091,'iron')
        for e in [-1,0,1]:
            box(u+.688*e,face,(low+high)*.5,.098,.182,high-low,'wood')
        for v in [low+.081,low+.408,high-.429,high-.118]:
            box(u,face,v,1.474,.146,.086,'cedar')
        # Open leadwork admits daylight. No flat rectangle behind the frame.
        for e in [-1,1]:
            mid=u+e*.337
            for sign in [-1,1]:
                k.beam(at(mid-.292*sign,-b-face,z+low+.418),
                       at(mid+.292*sign,-b-face,z+high-.448),.025,.026,'bronze')
    return windows


def eaves(k,at,angle,z,a,b,h,i):
    def box(u,t,v,w,d,H,m):
        k.box(at(u,-b-t,z+v),(w,d,H),m,angle)
    def point(u,t,v):return at(u,-b-t,z+v)
    # Stone skirt stepped back at the door, continuous trough and a bent downpipe.
    door=-.333*a
    for start,end in [(-a-.215,door-1.099),(door+1.099,a+.215)]:
        box((start+end)*.5,.22,.176,end-start,.205,.423,'pumice')
        box((start+end)*.5,.252,.405,end-start+.052,.258,.092,'shell')
    if i%5!=2:
        u=a-.093 if i%2 else -a+.132
        k.rod(point(-a-.231,.582,h-.021),point(a+.194,.582,h-.021),.081,'iron',7)
        for p,q in [((.582,h),(.359,h-.499)),((.359,h-.49),(.359,.454)),((.359,.456),(.734,.187))]:
            k.rod(point(u,*p),point(u,*q),.067,'iron',7)
        for v in [.741,h*.532,h-.584]:
            box(u,.339,v,.212,.183,.094,'bronze')
        for e in [-1,1]:
            for j in range(4):
                x=e*(a-.032)*(j+.14)/3.344
                k.beam(point(x,.174,h-.38),point(x,.543,h-.151),.112,.121,'wood')
    # A few half-open shutters at standing height.
    u=a*.48
    if i%4==1:
        for e in [-1,1]:
            x=u+e*1.132
            for j in (-1,0,1):
                box(x+j*.149,.29,1.654,.141,.106,1.444,'cedar')
            for v in [1.143,2.129]:
                box(x,.352,v,.459,.067,.074,'iron')
    elif i%4==2:
        for j in range(5):
            box(u+(j-2)*.325,.235,1.383,.318,.069,.907,'cedar')
        for v in [1.118,1.725]:
            box(u,.306,v,1.573,.106,.084,'wood')


def leaf(detail,pt,angle,extent,m,down=False):
    base=Vector(pt)
    dx=Vector((cos(angle),sin(angle),0))
    dy=Vector((-sin(angle),cos(angle),0))
    dz=Vector((0,0,1))
    rise=-.67 if down else .822
    vec=(dx*.584+dz*rise)*extent
    q=base+vec*.46
    p=q+dx*extent*.109
    w=dy*(extent*.257)
    detail.poly(m,[base,q+w,p,base+vec,q-w],[(0,1,2),(2,1,3),(0,2,4),(4,2,3)])


def tendrils(detail,at,dy,height,seed,width=1.391,spread=2.826):
    rng=Random(seed*2257)
    ru=rng.uniform
    for j in range(11):
        u=ru(-width,width)
        v=ru(.948,1.134)*spread*(1.057-.53*abs(u)/width)*ru(.29,1)
        off=ru(0,6)
        prev=at(u,dy,height+.087)
        n=ceil(v/.121)
        for t in range(n):
            x=u+.087*sin(t*.458+off)
            p=at(x,dy-.024*cos(t*.763),height-v*(t+1)/n)
            detail.rod(prev,p,.012,'olive',4)
            prev=p
            for _ in range(3):
                leaf(detail,p,ru(-pi,pi),ru(.091,.219),rng.choice(['olive','sunolive','forest']),True)


def pine_sprays(detail,u,v,base,radius,length,slant,seed):
    rng=Random(seed)
    ru=rng.uniform
    # Crooked boughs carry shingled fans of needles, leaving gaps near the crown.
    for i in range(57):
        t=ru(.049,.932)
        a=i*2.399+.221*cos(i)
        r=radius*(.326+.74*sin(pi*t**.717)**.706)*(1-.33*t)*ru(.856,1.172)
        c=Vector((u+slant*t,v,base+length*t))
        ray=Vector((cos(a),sin(a),0))
        head=c+ray*r*.871
        head.z+=ru(-.16,.169)
        tip=head+ray*ru(.087,.243)
        tip.z+=ru(.127,.415)
        color=rng.choice(['olive','forest','forest','sunolive','olive'])
        basept=c+ray*r*.46
        detail.rod(basept,head,.033,'olive',4,.062)
        detail.rod(head,tip,.069,color,4,.022)
        for sign in (-1,0,1):
            angle=a+.48*sign
            q=head+Vector((cos(angle)*.106,sin(angle)*.106,.177))
            detail.rod(head,q,.034,color,3,.016)
            leaf(detail,q,angle,ru(.151,.326),color)
            leaf(detail,head,angle+.178,ru(.189,.321),color)
        leaf(detail,tip,a,ru(.129,.268),color)


def masonry(g,bsdf,geo,c,token):
    """Use the dominant face to lay courses in metres. No stretched projections at right angles."""
    paver=token in ('street26','kerb26')
    # Slab joints follow the XY plane on paving. Lime courses on upright walls use XZ or YZ.
    pt=g.node('SeparateXYZ',-3350,2767,'三向距离')
    g.link(geo,pt.inputs[0])
    n=g.node('NewGeometry',-3422,2384,'三向砌面')
    ab=g.node('VectorMath',-3170,2371,'朝向')
    ab.operation='ABSOLUTE'
    g.link(n.outputs['Normal'],ab.inputs[0])
    split=g.node('SeparateXYZ',-2936,2336,'立面与铺地')
    g.link(ab.outputs[0],split.inputs[0])
    def test(x,y,title,first,second):
        op=g.node('Math',x,y,title)
        op.operation='GREATER_THAN'
        g.link(first,op.inputs[0])
        if isinstance(second,float):op.inputs[1].default_value=second
        else:g.link(second,op.inputs[1])
        return op.outputs[0]
    yz=test(-2685,2295,'纵墙',split.outputs[0],split.outputs[1])
    top=test(-2662,2051,'顶面',split.outputs[2],.72)
    # Horizontal component comes from the good axis, height stays in Z on both elevations.
    def combine(x,y,title,u,v):
        nd=g.node('CombineXYZ',x,y,title)
        g.link(pt.outputs[u],nd.inputs[0])
        g.link(pt.outputs[v],nd.inputs[1])
        return nd.outputs[0]
    xz=combine(-2667,2988,'横向石墙',0,2)
    side=combine(-2667,2792,'纵向石墙',1,2)
    flat=combine(-2667,2577,'街心',0,1)
    def choose(x,y,title,f,u,v):
        nd=g.node('Mix',x,y,title)
        nd.data_type='VECTOR'
        g.link(f,nd.inputs[0])
        g.link(u,nd.inputs[4])
        g.link(v,nd.inputs[5])
        return nd.outputs[1]
    vertical=choose(-2324,2808,'墙向',yz,xz,side)
    uv=choose(-2021,2808,'向上铺设',top,vertical,flat)
    grain=g.node('TexNoise',-1639,2260,'碎砂和磕损')
    g.link(geo,grain.inputs['Vector'])
    grain.inputs['Scale'].default_value=9.691
    grain.inputs['Detail'].default_value=3.844
    grain.inputs['Roughness'].default_value=.698
    size=g.linear(.197,.893,.004,.018 if paver else .012,grain.outputs[0],-1360,2227,'灰缝宽度')
    st=g.node('TexBrick',-1116,2712,'米制铺地' if paver else '错缝石材')
    g.link(uv,st.inputs['Vector'])
    for key,num in [('Scale',1.),('Mortar Smooth',.783),('Bias',.028),
                    ('Brick Width',.627 if paver else 1.091),('Row Height',.396 if paver else .512)]:
        st.inputs[key].default_value=num
    st.offset=.524
    st.offset_frequency=2
    # Two neighbouring stones vary in albedo and the same boundary drives recessed mortar.
    st.inputs['Color1'].default_value=(1.093,1.073,1.064,1.)
    st.inputs['Color2'].default_value=(.664,.646,.621,1.) if paver else (.831,.809,.776,1.)
    st.inputs['Mortar'].default_value=(.228,.213,.197,1.) if paver else (.389,.376,.332,1.)
    g.link(size,st.inputs['Mortar Size'])
    # Preserve the base shader's fine relief and soften the dressing in the distance.
    far=g.node('CameraData',-1198,1983,'远处降低接缝对比').outputs['View Distance']
    factor=g.linear(24,238,.91 if paver else .776,.282,far,-873,1866,'砌面远近')
    cut=g.tint(c,st.outputs['Color'],factor,-433,2904,'石块底色')
    spot=g.linear(.362,.836,.009,.311,grain.outputs[0],-628,2458,'粗凿面')
    cut=g.tint(cut,'b3a885',spot,-164,2928,'磨损和砂砾')
    bump=g.node('Bump',156,2213,'铺地浅缝' if paver else '砂浆退缝')
    bump.invert=True
    bump.inputs['Distance'].default_value=.018 if paver else .011
    g.link(factor,bump.inputs['Strength'])
    g.link(st.outputs['Fac'],bump.inputs['Height'])
    before=bsdf.inputs['Normal']
    if before.is_linked:g.link(before.links[0].from_socket,bump.inputs['Normal'])
    g.link(bump.outputs['Normal'],before)
    return cut


def boss(k,at,angle,x,y,z):
    """A lantern, a forged angular bracket, glazing bars, and a hook."""
    def p(dx,dy,dz):return at(x+dx,y+dy,z+dz)
    k.box(p(0,0,.071),(.186,.137,.911),'iron',angle)
    k.beam(p(0,-.034,.258),p(0,-.691,.267),.073,.09,'iron')
    k.beam(p(0,-.056,-.169),p(0,-.541,.249),.057,.056,'iron')
    k.rod(p(0,-.647,.268),p(0,-.647,-.086),.036,'iron',6)
    k.rod(p(0,-.647,-.748),p(0,-.647,-.215),.172,'amber',8,.217)
    k.rod(p(0,-.647,-.241),p(0,-.647,-.041),.304,'iron',8,.063)
    k.rod(p(0,-.647,-.884),p(0,-.647,-.728),.051,'bronze',8,.243)
    for j in range(6):
        a=pi/3*j
        k.rod(p(.229*cos(a),-.647+.229*sin(a),-.178),
              p(.177*cos(a),-.647+.177*sin(a),-.75),.018,'iron',5)


def arch_casing(k,at,angle,z,rise,inside,breadth,front,depth,n,mats):
    """Independent voussoirs with a slight centre boss and a narrow recessed joint."""
    for j in range(n):
        a=pi*j/n+.00171;b=pi*(j+1)/n-.00171
        key=j==n//2
        rim=inside+breadth+(.124 if key else 0)
        lower=inside-(.091 if key else 0)
        k.poly(mats[j%len(mats)],[at(r*cos(t),dy,z+rise+r*sin(t)) for dy in
          [front-depth*(1.341 if key else 1.),front] for r,t in
          [(lower,a),(lower,b),(rim,b),(rim,a)]],sides(4))


def gateway(s,k,xyz,r,ang,sign,alt,opening,level):
    """An open cross arch spans a ramp in advance of the turning landing."""
    x,y,_=xyz(r,ang,alt)
    yaw=ang-sign*pi*.5
    at=station(x,y,yaw)
    z=alt-.391
    h=6.216
    opening(k,x,y,z,yaw,4.183,3.16,1.078,h,'pearl','shell',.827,17)
    arch_casing(k,at,yaw,z,3.16,2.089,.449,-.568,.14,17,['lune','pearl','shell','lune'])
    for d in (-1,1):
        u=d*2.71
        k.box(at(u,0,z+3.196),(.882,1.528,6.579),'lune',yaw)
        for zz,b,w in [(.755,1.381,.312),(1.118,1.117,.134),(3.18,1.064,.246),
                       (6.131,1.184,.258),(6.604,1.274,.187),(6.802,.976,.247)]:
            k.box(at(u,0,z+zz),(b,1.676,w),'shell',yaw)
        boss(k,at,yaw,u,-.741,z+3.997)
        k.rod(at(u,0,z+6.691),at(u,0,z+7.234),.521,'pumice',4,.053)
    for h0,b,t in [(5.872,1.367,.158),(6.103,1.548,.133),(6.324,1.467,.262)]:
        k.box(at(0,0,z+h0),(5.466,b,t),'shell',yaw)
    for j in range(-5,6):
        k.box(at(.427*j,-.529,z+6.129),(.2,.56,.281),'lune',yaw)
    return at(0,0,alt)


def ramp_detail(s,k,xyz,opening,i,r,a,end,z,h,steps,sign):
    # Both arches and a course of corbels support the upper ramps. Keep the low end open.
    for j in range(0,steps,2):
        ang=a+(end-a)*j/steps
        top=(h-z)*j/steps
        q=(end-a)*r/steps
        if top>1.97:
            for t in (-.733,-.237,.237,.733):
                b=ang+t*q/r
                v=z+(j+t)*(h-z)/steps
                k.box(xyz(r+3.317,b,v-.431),(.34,.374,.468),'shell',b)
        if top<4.121 or j+2>=steps or i==0:continue
        x,y,_=xyz(r+3.249,ang,z)
        run=abs(q)*2.013
        w=run-.623
        at=station(x,y,ang)
        rise=max(1.428,top-2.311)
        opening(k,x,y,z-.051,ang,w,rise,.344,top-.55,'pearl','shell',.349,11)
        k.box(at(0,.023,z+(top-1.231)*.5),(w,.164,top-1.129),'ashlar',ang)
        k.box(at(0,-.067,z+.325),(w+.181,.432,.714),'pumice',ang)
        for d in (-1,1):
            k.box(at(run*.497*d,-.037,z+rise*.5),(.594,.662,rise+.099),'lune',ang)
    j=steps-6
    ang=a+(end-a)*j/steps
    v=z+(h-z)*j/steps
    gateway(s,k,xyz,r,ang,sign,v,opening,i)
    # Regular transverse joints divide the walking surface and mark each landing.
    for j in range(1,steps):
        ang=a+(end-a)*j/steps
        zz=z+(h-z)*j/steps
        k.box(xyz(r,ang,zz-.017),(.033,5.771,.031),'pumice',ang)


def flower_box(k,detail,at,angle,u,v,z,num):
    rng=Random(num*197)
    def box(x,y,h,w,d,l,m):
        k.box(at(x+u,y+v,z+h),(w,d,l),m,angle)
    box(0,0,.269,1.673,.814,.512,'lune')
    box(0,0,.488,1.741,.907,.182,'shell')
    box(0,0,.579,1.549,.746,.052,'soil')
    for j in range(30):
        x=u+rng.uniform(-.698,.693)
        y=v+rng.uniform(-.247,.237)
        top=z+rng.uniform(.797,1.308)
        start=at(x,y,z+.599)
        end=at(x+.052*sin(j),y+.082*cos(j),top)
        k.rod(start,end,.043,'olive' if j%2 else 'sunolive',5,.085)
        for q in range(6):
            p=Vector(start).lerp(Vector(end),rng.uniform(.42,1.))
            leaf(detail,p,rng.uniform(0,pi*2),rng.uniform(.126,.325),rng.choice(['forest','olive','sunolive']))
        if j%3:
            k.rod(end,(end[0],end[1],top+.087),.061,'heather' if j%4 else 'ivory',6,.029)


def gallery(s,level,height,radius,first,last,count,xyz,arc_path,opening,lid):
    """Sheltered walk returning to the same ring street, independent of the ramp to the next tier."""
    s.group('第%d环 · 街边骑楼'%level)
    k=Kit(s,'外排柱与壁灯')
    detail=Kit(s,'沿街挂藤与叶梢')
    roof=Kit(s,'回廊覆板与排水檐')
    front=radius+9.348
    walk=radius+5.837
    z=height
    step=(last-first)/count
    span=step*front
    for j in range(count):
        a=first+(j+.5)*step
        x,y,_=xyz(front,a,z)
        at=station(x,y,a)
        opening(k,x,y,z-.123,a,span-.954,3.31,.938,6.568,'pearl','shell',.492,13)
        arch_casing(k,at,a,z-.123,3.31,span*.5-.437,.336,-.447,.201,15,
                    ['lune','pearl','lune','lightlime','shell'])
        for dy,dz,w,t,mat in [(.04,.173,1.343,.483,'pumice'),(.031,.473,1.174,.216,'shell'),
                          (.04,3.184,1.192,.259,'lune'),(.035,3.376,1.376,.172,'shell')]:
            k.box(xyz(front+dy,a-step*.5,z+dz),(w,w,t),mat,a-step*.5)
            if j==count-1:k.box(xyz(front+dy,a+step*.5,z+dz),(w,w,t),mat,a+step*.5)
        # The corner pilaster is aligned radially, the deck on both sides of it is continuous.
        k.box(xyz(front,a-step*.5,z+1.774),(.979,1.077,3.278),'pearl',a-step*.5)
        if j==count-1:k.box(xyz(front,a+step*.5,z+1.774),(.979,1.077,3.278),'pearl',a+step*.5)
        if j%4==1:
            boss(k,at,a,-span*.5,-.526,z+3.012)
        elif j%3==0:
            flower_box(k,detail,at,a,-span*.5,-1.189,z,j+131*level)
        for u in [-1.864,-.948,0,.948,1.864]:
            k.box(at(u,-.446,z+5.81),(.347,.832,.569),'lune',a)
            k.box(at(u,-.655,z+6.106),(.523,.893,.165),'shell',a)
        if j%3==1:tendrils(detail,at,-.846,z+6.689,level*34+j,1.731,2.413)
        for d in (-1,1):
            roof.beam(at(d*span*.392,-.117,z+6.196),at(d*span*.392,7.897,z+6.196),.191,.411,'wood')
        for rr,th,ht,d,mat in [(5.37,8.822,6.394,.415,'pumice'),(9.27,1.887,6.602,.231,'shell'),
                              (9.259,.968,7.05,.782,'pearl'),(9.27,1.364,7.517,.178,'lune')]:
            roof.poly(mat,[xyz(r,t,v+z) for v in [ht-d*.5,ht+d*.5] for r,t in [
                      (radius+rr+th*.5,a-step*.5),(radius+rr+th*.5,a+step*.5),
                      (radius+rr-th*.5,a+step*.5),(radius+rr-th*.5,a-step*.5)]],sides(4))
        if j%3==0:
            # Seating against the rear retaining wall and a clear lane through the middle.
            k.box(xyz(radius+3.216,a,z+.456),(2.772,.577,.151),'cedar',a)
            for sign in (-1,1):
                k.box(xyz(radius+3.216,a+sign*1.061/(radius+3.216),z+.174),(.337,.464,.489),'lune',a)
    k.finish(.009)
    detail.finish(0,True)
    s.group(lid)
    roof.finish(.011)
    # Enter through the middle of the first bay, walk under the roof, and leave through the last.
    a=first+step*.5
    b=last-step*.5
    path=[xyz(radius+16,a,z+.018),*arc_path(walk,a,b,z-.061,1.411),xyz(radius+16,b,z+.018)]
    outline=arc_path(front+.625,first,last,z,4.33)+arc_path(radius+1.735,last,first,z,4.34)
    return ('第%d环檐下通道'%level,path),dict(fill='roof',points=outline)


def stone_gate(s,k,detail,mid,z,w,rng):
    for d in (-1,1):
        yaw=d*pi*.5
        at=station(d*w,mid,yaw)
        arch_casing(k,at,yaw,z-.094,4.439,4.53,.462,-.063,.306,33,
                    ['shell','lune','pearl','lightlime','lune'])
        arch_casing(k,at,yaw,z-.094,4.439,5.012,.29,.032,.267,33,['pearl','shell'])
        for j in (1,2,3):
            # Bands across the actual tunnel barrel recede through the shadow.
            arch_casing(k,at,yaw,z-.094,4.439,4.397,.169,w*j/4,.511,17,['pearl','pumice'])
        for u in (-1,1):
            for j in range(6):
                k.box(at(u*4.959,-.181,z+.312+j*.719),(.936,.976,.696),'pearl' if j%2 else 'lune',yaw)
            k.box(at(u*4.972,-.216,z+.28),(1.178,1.276,.647),'pumice',yaw)
            k.beam(at(u*4.855,-.366,z+2.323),at(u*4.855,-.765,z+2.513),.126,.137,'iron')
            for a in [-.124,.124]:
                k.rod(at(u*4.851+a,-.905,z+2.397),at(u*4.851+a,-.905,z+3.066),.023,'iron',5)
            for j in range(12):
                r=rng.uniform(.344,1.932)
                offset=6.828+.44*j
                s.rock('山脊崩岩',at(offset*u,-.248,z+r*.393),(r*.885,r*.621,r*.834),
                       'chalk' if j%3==0 else 'bedrock',9,.273)
        for j in range(11):
            x=1.091*(j-5)
            height=4.439+sqrt(max(0,5.41**2-x*x))
            h=rng.uniform(.421,1.047)
            s.rock('岩脊片石',at(x,-.026,z+height+.783*h),(1.026,1.181,h*.94),'bedrock',10,.214)
        for sign in [-1,1]:
            tendrils(detail,station(d*w,mid+sign*5.415,yaw),-.732,z+10.749,
                     int(z*217+sign*55),1.297,3.111)


def crest(s,k,x,y,z):
    for j in [-3,-2,-1,1,2,3]:
        u=x+j*4.831
        at=station(u,y,0)
        arch_casing(k,at,0,z+3.425,6.018,1.784,.371,-.594,.171,19,
                    ['shell','lightlime','pearl','shell'])
        for v in [-1.678,1.678]:
            for h0,h1,rim,mat in [(3.21,9.419,.154,'lune'),(3.21,3.62,.261,'shell'),
                                      (9.365,9.522,.297,'pearl'),(9.195,9.311,.221,'shell')]:
                k.rod((u+v,y-.742,z+h0),(u+v,y-.742,z+h1),rim,mat,10)
        for dx in [-1.42,-.557,.557,1.42]:
            top=9.411+sqrt(max(0,1.735**2-dx*dx))
            k.rod((u+dx,y-.087,z+3.44),(u+dx,y-.087,z+top),.031,'iron',6)
        for h0 in [4.517,5.657,6.794,7.975]:
            k.box((u,y-.061,z+h0),(3.391,.157,.053),'bronze')
        for u0 in [-1.263,0,1.263]:
            k.box((u+u0,y-.59,z+1.697),(.117,.157,2.624),'shell')
        for h in [.353,2.998]:
            k.box((u,y-.636,z+h),(4.614,.366,.178),'lune')
        for q in [-2,-1,0,1,2]:
            k.box((u+q*.842,y-.823,z+13.842),(.385,.699,.563),'pearl')
        if abs(j)==1:boss(k,at,0,-1.956*j,-.932,z+4.541)
    for u in (-1,1):
        for j in range(6):
            k.box((x+u*2.426,y-1.146,z+.637+1.379*j),(.543,.272,1.181),'shell')
        for j in range(11):
            k.box((x+u*4.151,-.756-j*.573,z-.061),(.447,.557,.283),'lune')


def street_cart(s,xyz,z,r,angle):
    """Human-scale hand cart with a pair of spoked wheels and a low load of sealed crates."""
    x,y,_=xyz(r,angle,z)
    at=station(x,y,angle)
    k=Kit(s,'街边 · 双轮板车')
    def p(u,v,h):return at(u,v,z+h)
    k.rod(p(-.214,-.932,.582),p(-.214,.932,.582),.076,'iron')
    for d in [-1,1]:
        for j in range(18):
            a=j*pi/9;b=a+pi/9
            def point(t):return p(-.214+.526*cos(t),d*.789,.552+.526*sin(t))
            k.beam(point(a),point(b),.093,.092,'cedar')
            if j%2:k.rod(p(-.214,d*.789,.552),point(a),.028,'wood',5)
        k.beam(p(-1.442,d*.491,.647),p(3.124,d*.562,1.053),.133,.168,'wood')
        k.box(p(1.357,d*.492,.462),(.14,.124,.929),'cedar',angle)
        for j in range(3):k.box(p(-.133,d*.657,.937+.173*j),(2.637,.102,.149),'wood',angle)
        for q in [-1,1]:
            k.box(p(-.133+q*1.173,d*.697,1.103),(.146,.186,.74),'cedar',angle)
    for t in range(7):k.box(p(-.133,(t-3)*.178,.754),(2.611,.165,.09),'wood',angle)
    for j in range(3):
        u=-.976+j*.798
        k.box(p(u,0,1.196),(.729,.933,.784),'sandwood',angle)
        for d in (-1,1):
            k.box(p(u+d*.24,0,1.21),(.068,.967,.844),'cedar',angle)
    k.finish(.01)

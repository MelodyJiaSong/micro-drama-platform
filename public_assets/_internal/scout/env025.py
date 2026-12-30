"""涧门角堡。横墙走道接圆台，角塔、山廊与水口均为独立可进入的实体空间。"""
from math import cos,sin,pi,tau,sqrt,atan2,hypot,ceil
from mathutils import Vector
from blocks import Stage,loop,sides
from settlement import Kit,station,pigments,surface,ring_wall,pitched_roof,bed,hearth,stairs
from openings import arch,turn_arch
from dressing import lathe,crock,sack,oil_lamp,table,basket
from landscape import striations
from surfaces import finish,brush
from palette import RECIPES,rgb
B=8.64
M=12.96
H=17.28
T=31.68
TX,TY=9.173,16.652
ROOFS=['揭顶 · 三跨议事厅','揭顶 · 营房','揭顶 · 山廊与岩顶','揭顶 · 角楼','揭顶 · 岩壁','揭顶 · 门楼']
GRANITE=('ashlar','ashlar','ashlar','ash','flint','marl')
ROAD=[(-11,-66,0),(4,-61,0),(20,-55,0),(25,-50,0),(25,-14,B),(25,-5,B),
      (25,-2.529,B),(18,-2.529,B),(18,0,B),(18,2.84,B)]


def rubble(s,label,a,b,z,h,t=.67,pitch=.522,plain='mortar',keys=GRANITE):
    """Bond with staggered embedded stretchers and recessed continuous bedding."""
    length=hypot(b[0]-a[0],b[1]-a[1])
    yaw=atan2(b[1]-a[1],b[0]-a[0])
    at=station(*a,yaw)
    if length<.028 or h<.055:return
    k=Kit(s,label)
    k.box(at(length/2,0,z+h/2),(length,t-.117,h),plain,yaw)
    n=ceil(h/pitch)
    for j in range(n):
        start=0.
        while start<length:
            w=s.r(1.51,2.89)*h/n
            if start==0 and j%2:w*=.512
            if start+w>length-.347:w=length-start
            k.box(at(start+w/2,0,z+h*(j+.5)/n),(w-.024,t+s.r(-.026,.037),h/n-.019),s.rnd.choice(keys),yaw)
            start+=w
    k.finish(.011 if h*length<330 else 0)


def parapet(s,a,b,t=.588,h=.625,high=.678,sep=1.95):
    k=Kit(s,'垛口与墙帽')
    p,q=Vector(a),Vector(b)
    d=(q-p).length
    yaw=atan2(q.y-p.y,q.x-p.x)
    for z,w,hh,key in [(h*.5,t,h,'ashlar'),(h-.011,t+.081,.114,'ash')]:
        k.beam(p+Vector((0,0,z)),q+Vector((0,0,z)),w,hh,key)
    n=max(1,round(d/sep))
    for j in range(n):
        u=p+(q-p)*((j+.5)/n)
        w=d/n*.535
        k.box(u+Vector((0,0,h+high/2)),(w,t,high),s.rnd.choice(GRANITE),yaw)
        k.box(u+Vector((0,0,h+high)),(w+.081,t+.124,.119),'ash',yaw)
    k.finish(.013)


def curtain(s,x,y,r,z,h,a,b,w=.917,crenel=True):
    """A continuous solid wall, individual exposed voussoirs and a profiled corbel course."""
    n=max(7,ceil((b-a)*r/.985))
    ring_wall(s,'弧墙 · 芯',x,y,r,z,h,w-.104,a,b,'mortar',max(n,ceil((b-a)/.122)))
    k=Kit(s,'弧墙 · 错缝条石')
    rows=ceil(h/.553)
    def stone(t,u,R,th,zz,dh,mat):
        # Curve both exposed faces on a common radius. Straight chords left the
        # centres of the blocks inside the core of the small gate turrets.
        count=max(1,ceil((u-t)/.107))
        verts=[];faces=[]
        for i in range(count+1):
            aa=t+(u-t)*i/count
            for rad,z0 in ((R+th*.5,zz),(R-th*.5,zz),(R-th*.5,zz+dh),(R+th*.5,zz+dh)):
                verts.append((x+sin(aa)*rad,y-cos(aa)*rad,z0))
            if i:
                for q in range(4):
                    p=(i-1)*4+q
                    m=(i-1)*4+(q+1)%4
                    faces.append((p,p+4,m+4,m))
        faces.extend([(0,1,2,3),tuple(4*count+j for j in (3,2,1,0))])
        k.poly(mat,verts,[f[::-1] for f in faces])
    for j in range(rows):
        t=a
        while t<b-.00001:
            e=t+s.r(.828,1.497)/r*(.587 if j%2 and t==a else 1.)
            u=b if e>b-.369/r else e
            stone(t+.009/r,u-.009/r,r,w+s.r(-.026,.042),z+j*h/rows+.012,h/rows-.024,s.rnd.choice(GRANITE))
            t=u
    cap=z+h
    for j in range(n):
        p=a+(b-a)*j/n
        q=p+(b-a)/n
        for offset,depth,rise in [(-.62,w+.162,.207),(-.226,w+.312,.208)]:
            stone(p,q,r,depth,cap+offset,rise,'ash')
        if crenel:
            stone(p,q,r,.681,cap-.027,.659,'ashlar')
            if not j%2:
                stone(p,q,r,.711,cap+.594,.688,'flint')
                stone(p,q,r,.778,cap+1.256,.104,'ash')
    k.finish(.009 if h*r<135 else 0)


def landscape(s):
    s.group('谷底 · 浅涧与苔石')
    def stream(y):
        return -36 if abs(y)<5 else -36+.026*(y+5)*sin(.12*(y+5))+2.35*sin(.068*(y+5))
    def bedrock(x,y):
        dist=abs(x-stream(y))
        t=max(0,min(1,(dist-1.322)/.875))
        z=min(.887,.002*max(0,abs(x)-40)**1.88)+.056*cos(.437*x+.21*y)
        return (z-.079)*t-(1-t)*.799
    s.ground('谷底卵石',(-90,-153,94,124),bedrock,'shingle',259,196)
    ps=[(stream(y),y,-.178+.015*sin(y*.453)) for y in range(-152,117)]
    surface=[];faces=[]
    for j,(x,y,z) in enumerate(ps):
        for i in range(20):
            u=(i/19-.5)*(5.81+.286*cos(y*.251))
            surface.append((x+u,y,z+.014*sin(5.237*u+j*.893)+.011*cos(3.429*y+u*1.2)))
            if i*j:
                p=20*j+i
                faces.append((p-21,p-20,p,p-1))
    s.mesh('谷涧',surface,faces,'water',smooth=True)
    shrubs=[]
    for i in range(318):
        y=s.r(-93,92)
        sign=1 if i%2 else -1
        if abs(y)<3:continue
        x=stream(y)+s.r(1.44,5.3)*sign
        if -12<y<-3 and x>-35.232:continue
        r=s.r(.158,.916)
        z=bedrock(x,y)
        s.rock('岸岩',(x,y,z),(r,.841*r,.593*r),s.rnd.choice(['moss','rock','wet']),9,.251)
        if r>.574 and not i%3:shrubs.append((x,y,r*.878))
    for i in range(28):
        y=s.r(-15,-2.394)
        x=stream(y)+s.r(-1.451,1.434)
        s.rock('水沫',(x,y,-.175),(.027,s.r(.036,.187),.009),'foam',7,.23)
    for i in range(296):
        x,y=s.r(-55,53),s.r(-111,-9)
        if -32.2<x<44 and y>-83:continue
        if abs(x-stream(y))<4:continue
        r=s.r(.416,2.655)
        s.rock('岸岩',(x,y,bedrock(x,y)),(r,1.22*r,.746*r),'rock',10,.23)
        if not i%2:shrubs.append((x,y,r*.629))
    brush(s,shrubs,bedrock,'moss','越橘')
    s.group(ROOFS[4])
    # These are continuous elevated beds reaching from the stream plain to a set of
    # offset ridges. Real relief leaves the top edge different from the distant skyline.
    from mathutils.noise import noise
    from math import exp
    from random import Random
    rng=Random(2174)
    def nf(x,y,z=3.736):
        return noise(Vector((x,y,z)),noise_basis='PERLIN_ORIGINAL')
    def detail(x,y):
        return (nf(x*.156,y*.156)*2.076+.952*nf(x*.312,y*.312,7.641)+
              .51*nf(x*.61,y*.61,19.519)+.237*nf(x*1.32,y*1.32,9.14))
    # Canyon faces join the valley on all sides. Use a hollow for the cut stone refuge.
    for side in [-1,1]:
        n=407;v=[];f=[]
        for j in range(117):
            t=j/116
            for i in range(n):
                y=-177+352*i/(n-1)
                u=y+71*side
                h=nf(u*.031,t*2.16,12.335)
                m=nf(u*.011,t*1.9,2.317)
                a=nf(u*.064,t*5.127,17.46)
                b=nf(u*.163,t*12.26,24.72)
                l=t*108
                c=detail(u,l)
                g=l+.577*m+1.323*h+.848*c
                skirt=3.061*nf(u*.049,1.449)+.748*nf(u*.126,12.77)
                ramp=min(1.,max(0,t*3.8))
                x=54.83+skirt+110*t**1.96+(.526*c+2.426*a+3.987*h+4.336*m+.563*b)*ramp
                x+=1.55*(1-abs(nf(g*.188,u*.023)))*ramp
                height=41+15*nf(u*.018,t*.384,14.334)+24*nf(u*.008,t*1.37)+9*h
                z=-4.639+height*(min(1,t*2.131)-.36*max(0,t-.602))
                z+=ramp*(2.672*a+2.233*b+1.189*c+5.194*h)+3.17*sin(.044*u+1.34*t)
                if side>0:
                    x=max(54.729,x)
                    # Hollowed foot, with the stone rising behind the shelter returning over the roof.
                    fall=min(1,max(0,(y-10.)/10),max(0,(68.-y)/14))
                    if fall and y>10:x=max(x,54.311+fall*(29.546+max(0,1.-abs(z-18)*.12)*1.741+.373*c))
                v.append((side*x,y+.211*c+.792*a+.713*h,z))
                if i*j:
                    p=j*n+i;face=(p-n-1,p-n,p,p-1)
                    f.append(face if side<0 else face[::-1])
        s.mesh('峡壁断层',v,f,'schist',smooth=True)
        # Sample actual ledge vertices, reserving the low floor and the cavern mouth.
        roots=[]
        for i in range(141):
            u=rng.randrange(13,n-11);t=rng.randrange(16,64)
            x,y,z=v[t*n+u]
            if z<2.5 or x>0 and 10<y<62 or abs(y)>119 or nf(y*.105,z*.137)<-.155:continue
            height=rng.uniform(1.281,4.838)*(1-.003*t)
            roots.append((x,y,z,height))
            for j in range(rng.randrange(2,6)):
                l=max(1,min(115,t+rng.randrange(-3,4)))
                a,b,c=v[n*l+u+rng.randrange(-4,5)]
                if c>1.5:roots.append((a,b,c,height*rng.uniform(.39,.943)))
        ravine_trees(s,roots,'石隙铁杉',4386+side)
        # Crest behind this wall with irregular foothills and erosion channels.
        v=[];f=[]
        for j in range(34):
            t=j/33
            for i in range(n):
                y=-208+442*i/(n-1)
                u=y+346*side
                r=101+95*t
                peak=72+45*nf(.018*u,.179)+24*nf(.036*u,1.281)+7*nf(.173*u,14.99)
                x=side*(r+4.283*nf(.026*u,.09*r)+.728*detail(u,r))
                z=-3+(peak+13*nf(.071*u,.039*r)+3*detail(u,r))*t
                v.append((x,y,z))
                if i*j:
                    p=j*n+i;face=(p-n-1,p-n,p,p-1)
                    f.append(face if side<0 else face[::-1])
        s.mesh('后列峡峰',v,f,'basalt',smooth=True)
    for d in [-1,1]:
        n=267
        for j in range(2):
            pts=[];fs=[]
            for b in range(60):
                t=b/59
                for i in range(n):
                    x=-183+i*366/(n-1)
                    u=x+39*j+37*d
                    y=(71 if d>0 else 108)+41*j+55*t
                    h=nf(.027*u,.056*y)
                    r=detail(u,y)
                    y+=3.724*h+5.946*nf(.01*u,3.42)+1.28*r
                    peak=41+36*j+22*nf(.023*u,.272)+17*nf(.014*u,17.16)+12*h+2.183*r
                    if d<0:peak*=.481
                    z=-6.151+min(t*1.127,1)*peak+1.553*r
                    pts.append((x,y*d,z))
                    if i*b:
                        p=b*n+i
                        face=(p-n-1,p-n,p,p-1)
                        fs.append(face if d>0 else face[::-1])
            s.mesh('雾中远山',pts,fs,'basalt' if j else 'schist',smooth=True)
    for d in [-1,1]:
        for i in range(173):
            y=s.r(-100,85)
            x=d*s.r(55.62,75.441)
            if d>0 and -1<y<63:continue
            r=s.r(3.27,11.93)
            h=r*s.r(.55,1.22)
            z=s.r(-.85,.316*h)
            s.rock('峭壁',(x,y,z),(r,r*1.141,h),'schist',10,.204)
            if i%4==0:s.rock('峭壁',(x-d*r*.391,y,z+h*.527),(r*.613,.46*r,h*.318),'schist',7,.146)


def basin(s):
    """Weathered footslope. Keep the travelled way and riparian approach clear."""
    from random import Random
    from mathutils import Vector
    rng=Random(16215)
    r=rng.uniform
    s.group('峡口 · 草甸、冲积带与乱石坡')
    paths=[ROAD[:4],[(-11,-66),(-23,-32),(-30,-8),(-32.477,-4.283)],
           [(4,-61),(4,-37.275),(6,-29),(45,-29)],
           [(25,-51),(25,-13)],[(-36,-10),(-36,24)],[(-34,6.7),(-12,6.7)],
           [(-6,9),(-6,0)],[(13,-11),(33,-11)]]
    def dist(x,y):
        best=1e6
        for line in paths:
            for p,q in zip(line,line[1:]):
                u=q[0]-p[0];v=q[1]-p[1]
                a=x-p[0];b=y-p[1]
                t=max(0,min(1,(a*u+b*v)/(u*u+v*v)))
                best=min(best,hypot(a-t*u,b-t*v))
        return best
    def stream(y):
        return -36 if abs(y)<5 else -36+.026*(y+5)*sin(.12*(y+5))+2.35*sin(.068*(y+5))
    def h(x,y):
        gap=abs(x-stream(y))
        t=max(0.,min(1.,(gap-1.471)/.933))
        z=min(.887,.002*max(0,abs(x)-40)**1.88)+.053*cos(.437*x+.21*y)
        q=max(0,min((dist(x,y)-2.334)/4,1))
        if 11<x<47 and y>-18 and y<42:q*=.14
        if y>0 and y<11 and -35<x<0:q=0
        g=.238*sin(.415*x-.17*y)+.193*sin(.692*y+.215*x)+.079*cos(.861*y-.474*x)+.353*cos(.115*y-.213*x)
        return (z-.116+q*(.25+g+abs(sin(.235*y))*.026*max(0.,abs(x)-24)))*t-(1.-t)*.731
    s.ground('雨后谷地',(-61,-83,60,86),h,'moor',223,272)
    patches=[]
    for i in range(948):
        x=r(-52.839,47.46)
        y=r(-74,78)
        if x>0 and y>-13 and y<49 or abs(y)<4.114 or abs(x-stream(y))<2.857:continue
        if y>0 and y<11 and -35<x<0:continue
        q=dist(x,y)
        if q<4.73:continue
        rr=min(r(.137,1.673),.13*(q-2.33)+.614)
        if i%7==0:patches.append((x,y,min(rr,.962)))
        if i%4==0:
            s.rock('坡石',(x,y,h(x,y)-.132),(rr,rr*.938,rr*.616),'schist' if i%3 else 'moss',9,.223)
    for sign in [-1,1]:
        for i in range(64):
            u=sign*r(45.56,56.128)
            v=r(-79,76)
            if sign==1 and v>-15:continue
            q=r(1.513,5.282)
            s.rock('坡石',(u,v,h(u,v)-.211),(q,q*.817,q*r(.644,1.751)),'schist',10,.177)
            patches.append((u-sign*2.912,v,.992))
    for i in range(19):
        x=r(-28,-5)
        y=r(-77,-39)
        if dist(x,y)<4.012 or abs(x+22.598)<4.542 and y<-61:continue
        q=r(.439,1.809)
        s.rock('坡石',(x,y,h(x,y)-.216),(q,q*.734,q*.593),'schist',9,.163)
    # Thickets follow the dry side of the channels in the fan rather than a regular scatter.
    for sx,sy,u,v in [(-6.9,-38.6,6.4,6.5),(13.277,-42.7,3.427,5.7),(-21.173,-53,3.48,5.55),
                       (-26.353,-25.,4.88,5.234),(15.54,-21.14,4.347,3.364),(-9.1,-13.8,7.9,4.128),
                       (-27.,14.,6.,4.9),(-16.,26.,4.11,6.4),(-25.2,33.2,3.93,7.43)]:
        for j in range(34):
            a=r(0,tau)
            m=r(.025,1.)**.719
            x=sx+u*cos(a)*m
            y=sy+v*sin(a)*m
            if dist(x,y)<4.141 or abs(x-stream(y))<2.955:continue
            patches.append((x,y,r(.18,.458)+.535*(1.-m)))
    brush(s,patches,h,'moss','岸草')
    groves=[]
    for sx,sy,u,v,n in [(-45,-19,6.,16.,29),(-46,46,8.,24.,44),(45,-53,9.,15.,37),
            (43,68,9.,15.,38),(-26.,40.,8.,21.,31),(-9.,59.,24.,17.,37),
            (-41.,-65.,4.51,16.,38),(12.,-82.,25.,7.,41),(9.,-34.,3.,2.,5)]:
        for i in range(n):
            p=r(0,tau);q=r(0,1)**.5
            x=sx+u*q*cos(p);y=sy+v*q*sin(p)
            if dist(x,y)<3.717 or abs(x-stream(y))<3.331:continue
            if -33.<x<45. and -72<y<-3:continue
            if x>0 and y>0 and y<49:continue
            groves.append((x,y,h(x,y)-.117,r(2.286,6.48)))
    ravine_trees(s,groves,'河岸松林',2547)
    ground=[[],[],[]]
    for j in range(9853):
        x=r(-46,47);y=r(-81,76)
        if abs(y)<3.654 or (x>0 and -11<y<39) or abs(x-stream(y))<2.054:continue
        d=dist(x,y)
        if d<2.4 or (d<3.53 and j%5):continue
        if 0<y<10 and x>-35:continue
        ground[j%3].append((x,y,h(x,y)-.046))
    for j,p in enumerate(ground):
        s.tufts('谷底草丛',p,['moss','reed','grass'][j],.274 if j else .326,11,(-.076,.041))
    # Broken shale at the waterline. Keep the eastern path open.
    for i in range(436):
        y=r(-75,79)
        if abs(y)<3.691:continue
        d=(-1 if i%2 else 1)
        x=stream(y)+d*r(1.38,2.396)
        size=r(.086,.517)
        if dist(x,y)<1.492:continue
        s.rock('滩石',(x,y,-.189+r(-.129,.133)),(size,size*r(.887,1.642),size*r(.55,1.051)),
              'wet' if i%3 else 'flint',7,.191)
    # Rain rivulets catch light against the dark river bed without forming a full-width white cap.
    k=Kit(s,'流水纹')
    for j in range(592):
        y=r(-62,62)
        if abs(y)<2.83:continue
        x=stream(y)+r(-1.856,1.868)
        height=-.168+.015*sin(y*.453)+r(.002,.021)
        k.beam((x,y,height),(x+r(-.052,.114),y+r(.084,.633),height),r(.005,.035),.006,'foam' if j%4==0 else 'water')
    k.finish()


def haze(s):
    import bpy
    from surfaces import Graph
    for m in tuple(bpy.data.materials):
        key=m.get('类别')
        if not key or key not in {'schist','ashlar','mortar','ash','marl','flint','moor','shingle','cave','basalt','pathsoil','fir25','juniper25','rut'}:continue
        if not m.node_tree:continue
        tree=m.node_tree
        bsdf=next((n for n in tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if not bsdf or not bsdf.inputs['Base Color'].is_linked:continue
        g=Graph(tree)
        c=bsdf.inputs['Base Color'].links[0].from_socket
        geo=g.node('NewGeometry',-187,873,'峡内山岩').outputs['Position']
        mineral=key in {'schist','basalt','cave'}
        grain=g.noise(geo,(.956,.798,2.496) if mineral else (.864,.871,.237),.792,-137,622,'水蚀')
        pool=g.linear(.398,.728,0,.71 if mineral else .427,grain,311,624,'脉络')
        c=g.tint(c,'3d4731' if mineral else '4a5354',pool,549,538,'潮痕')
        if mineral:
            pocket=g.noise(geo,(.154,.201,.198),.471,-276,1801,'湿润与裸露岩层')
            patch=g.linear(.33,.671,.011,.936,pocket,236,1632,'岩壁深色')
            c=g.tint(c,'343732',patch,527,1823,'谷底灰藓')
            salt=g.noise(geo,(.933,1.189,3.166),1.617,-76,1011,'石英细脉')
            pick=g.linear(.398,.662,.014,.137,salt,444,1019,'风化色')
            c=g.tint(c,'a0917c',pick,856,729,'细石','MIX')
            vein=g.noise(geo,(.17,.18,1.872),.326,-233,1260,'页岩层理')
            gran=g.linear(.442,.68,.013,.647,vein,471,1226,'深层')
            c=g.tint(c,'363833',gran,1216,1017,'泥岩')
        # Local lichen and soot; the weathering slowly follows vertical runoff.
        stains=g.noise(geo,(1.314,1.161,.418),1.146,-934,748,'雨痕')
        scuff=g.linear(.415,.653,.017,.753 if mineral else .541,stains,-469,781,'晕开边缘')
        c=g.tint(c,'626344',scuff,82,1277,'苔藓阴面')
        vein=g.noise(geo,(.978,1.144,1.764),5.846,-916,1257,'风化微孔')
        pores=g.linear(.317,.601,.029,.62,vein,-492,1271,'角砾')
        c=g.tint(c,'666960',pores,466,1546,'岩面明暗')
        speck=g.linear(.58,.747,.008,.114,vein,-452,1497,'砂粒')
        c=g.tint(c,'a4977d',speck,732,1477,'裸石','MIX')
        n=g.node('Bump',945,-584,'断面微起伏')
        n.inputs['Strength'].default_value=.612
        n.inputs['Distance'].default_value=.041 if mineral else .016
        g.link(vein,n.inputs['Height'])
        if bsdf.inputs['Normal'].is_linked:
            g.link(bsdf.inputs['Normal'].links[0].from_socket,n.inputs['Normal'])
        g.link(n.outputs['Normal'],bsdf.inputs['Normal'])
        dist=g.node('CameraData',527,-322,'深度').outputs['View Distance']
        sat=g.linear(36,193,.011,.286 if mineral else .083,dist,808,-273,'山雾')
        c=g.tint(c,'788891',sat,1227,539,'雾色','MIX')
        bsdf.location=(1655,183)
        next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL').location=(2040,128)
        g.link(c,bsdf.inputs['Base Color'])
        bsdf.inputs['Emission Color'].default_value=(*rgb('becfd2'),1)
        amp=g.linear(37,165,.0,.126 if mineral else .024,dist,1198,-331,'远谷空气光')
        g.link(amp,bsdf.inputs['Emission Strength'])


def plinths(s):
    """Fit facing courses to arch rings. Each stone is scribed to its own soffit."""
    from random import Random
    dice=Random(25816)
    def facing(label,x,y,z,r,half,start,stop,n,depth=.161,pitch=1.035):
        k=Kit(s,label)
        for j in range(n):
            a=start+(stop-start)*j/n+.009
            b=start+(stop-start)*(j+1)/n-.009
            u=-half
            while u<half-.005:
                v=min(half,u+dice.uniform(.691,1.292)*pitch*(.562 if u==-half and j%2 else 1))
                if half-v<.335:v=half
                w=u+.011
                t=v-.011
                seg=max(1,ceil((t-w)/.132)) if a<z+r else 1
                mat=dice.choice(GRANITE)
                dep=depth+dice.uniform(-.016,.014)
                for d in [-1,1]:
                    vs=[];fs=[]
                    for i in range(seg+1):
                        q=w+(t-w)*i/seg
                        base=max(a,z+sqrt(max(0,r*r-q*q)))
                        if base>b-.014:
                            if vs and abs(q)>abs(w):break
                            if abs(q)<.016:break
                            if b<=z:continue
                            stopx=sqrt(max(0,r**2-(b-z-.016)**2))
                            if q<0 and w< -stopx: q=-stopx
                            elif q>0 and t>stopx: q=stopx
                            else: continue
                            base=b-.009
                        if vs and q<=vs[-1][0]-x+.0001:continue
                        for dv,h in [(-.078,base),(dep,base),(dep,b),(-.078,b)]:
                            vs.append((x+q,d*(y+dv),h))
                    if len(vs)<8:continue
                    m=len(vs)
                    fs=[(3,2,1,0),tuple(range(m-4,m))]
                    for i in range(0,m-4,4):
                        for f in range(4):
                            q=i+(f+1)%4
                            fs.append((i+f,q,q+4,i+f+4))
                    k.poly(mat,vs,fs if d>0 else [f[::-1] for f in fs])
                u=v
        k.finish(.008)
    s.group('跨谷长墙 · 水门与雉堞')
    facing('券肩层石',-36.,2.322,.535,2.477,2.284,.535,B-.028,13,.081)
    for d in (-1,1):
        for j in range(23):
            a=j*pi/23+.003
            b=(j+1)*pi/23-.003
            k=1 if j==11 else 0
            s.arc('水门楔石',(-36,d*2.409,.535),1.836,2.448+.136*k,.311+.118*k,
                  'marl' if k else dice.choice(GRANITE),a,b,3,bevel=.009)
        s.arc('水门滴线',(-36,d*2.423,.535),2.475,2.565,.198,'ash',0,pi,51)
        for p in [-1,1]:
            x=-36.+p*2.151
            for i in range(3):
                s.box('护口方脚',(x,d*2.471,-.51+i*.403),(.613,.281,.387),dice.choice(GRANITE))
            s.box('拱座',(x,d*2.366,.562),(.813,.526,.212),'ash')
        for z,h,t in [(6.885,.353,4.937),(8.376,.328,4.986)]:
            s.box('续腰石',(-36,d*2.323,z),(4.568,t-4.646,h),'marl',.024)
    # Buttresses taper below the observation walk and return to a drain course.
    for j,x in enumerate([-58.18,-49.133,-40.509,-31.479,-22.813,-14.111,-5.427,2.33]):
        k=Kit(s,'承压壁墩')
        for i in range(12):
            z=-.284+i*.573
            a=1.028-i*.058
            b=1.57-i*.056
            k.box((x,-2.281-a*.442,z),(b,a+.082,.557),dice.choice(GRANITE))
            if i in (2,7,11):k.box((x,-2.282-a*.431,z+.263),(b+.177,a+.197,.129),'ash')
        k.finish(.015)
    k=Kit(s,'城墙石托')
    for i in range(41):
        x=-63.27+i*1.635
        for lift,t,w in [(0,.203,.336),(.168,.35,.419),(.356,.522,.497)]:
            k.box((x,-2.337,7.737+lift),(w,t,.184),'marl')
        k.box((x,-2.397,7.117),(.146,.244,.11),'flint')
    k.finish(.011)
    # Fire baskets have a broad, stable footing and sit clear of the walking line.
    s.group('墙上夜哨与步阶')
    for x,y in [(-45.994,-1.673),(-24.34,1.672),(-9.315,-1.696),(3.181,1.659),
                (15.457,2.179),(20.532,2.179),(8.071,11.537),(11.318,11.537)]:
        for high,r,t,mat in [(0,.279,.182,'flint'),(.178,.176,.886,'ashlar'),
                (1.052,.252,.123,'ash'),(1.162,.114,.129,'bronze')]:
            s.post('夜哨灯台',x,y,B+high,B+high+t,r,mat,n=8)
        lantern(s,x,y,B+1.563,161)
    for x in [15.391,20.602]:
        for y,v,lo,hi in [(2.91,12.258,B,M),(14.813,23.764,M,H)]:
            for top in [.533,.664]:
                s.beam('石梯扶手',(x,y,lo+top),(x,v,hi+top),.324 if top<.6 else .415,
                       .167,'ashlar' if top<.6 else 'ash',.016)
            for j in range(12):
                u=j/11;h=lo+u*(hi-lo);w=(1.-u)*y+u*v
                s.post('石梯望柱',x,w,h-.146,h+.623,.163,'marl',n=8)
    s.group('角堡 · 双门与弧墙')
    # Archive stones cut into three shallow ribs over the gate.
    for d in [-1,1]:
        for j in range(25):
            a=j*pi/25+.003;b=(j+1)*pi/25-.003
            s.arc('主拱琢石',(25.,-11.843+d*1.579,B+3.211),2.674,3.105+.073*(j==12),
                  .284+.074*(j==12),dice.choice(GRANITE),a,b,4,bevel=.009)
        s.arc('主拱挑线',(25.,-11.843+d*1.59,B+3.211),3.104,3.153,.267,'ash',0,pi,47)
    for u in (-1,1):
        # Recessed, framed sight ports on the two blind cheeks of the gate.
        x=25+u*4.614
        for z in (B+1.923,B+4.031):
            for angle in [-.758,0,.758]:
                def at(dist,dx=0,h=0):
                    return (x+sin(angle)*dist+dx*cos(angle),-12.165-cos(angle)*dist+dx*sin(angle),z+h)
                s.box('门楼狭龛',at(2.458),(.159,.043,1.049),'iron',.004,angle)
                for sign in [-1,1]:
                    s.box('窄边框',at(2.461,.136*sign),(.12,.169,1.094),'marl',.009,angle)
                    s.box('孔压石',at(2.476,0,.593*sign),(.504,.201,.127),'ash',.009,angle)
    # Continuous raised bands under the return windows.
    s.group('下院 · 券石与层带')
    for x in [25.58,27.82,30.101,32.352,34.522,22.91]:
        for z in (B+3.911,M+3.897):
            y=12.355 if z<M else 23.735
            s.box('院壁垂肩石',(x,y,z),(2.352,.283,.184),'ash',.021)
    for j in range(3):
        u=23.271+4.368*j
        for h0,y in [(B,12.246),(M,23.635)]:
            for m in range(15):
                a=pi*m/15+.004;b=pi*(m+1)/15-.004
                s.arc('盲拱错缝',(u,y,h0+1.811),1.432,1.714+.128*(m==7),.181,
                      dice.choice(GRANITE),a,b,3,bevel=.006)
            for sign in [-1,1]:
                x=u+sign*1.552
                s.post('壁柱',x,y,h0,h0+1.811,.16,'marl',n=8)
                for z in [h0+.182,h0+1.741]:
                    s.box('拱座', (x,y,z),(.441,.454,.193),'ash',.019)
    # Supports of ironwork and night lanterns project into the open court.
    for z,y in [(B,12.199),(M,23.606)]:
        for x in [21.327,25.452,29.806,34.281]:
            s.beam('院灯铁挂',(x,y+.384,z+3.05),(x,y-.313,z+2.891),.064,.064,'iron')
            lantern(s,x,y-.313,z+2.617,104)


def ravine_trees(s,points,label,seed):
    """Tapered conifers. Irregular whorls carry both old needles and lighter new shoots."""
    from random import Random
    rg=Random(seed);r=rg.uniform
    k=Kit(s,label); tips=Kit(s,label+' · 侧枝与针簇')
    for x,y,z,h in points:
        # The water gate has a bare approach on both banks.
        if -53<x<3 and abs(y)<8.:continue
        dx=r(-.052,.052)*h;dy=r(-.052,.052)*h
        k.rod((x,y,z-.182*h),(x+dx,y+dy,z+h),h*.018,'bark',6,h*.004)
        m=rg.choice(['fir25','forest','fir25','juniper25'])
        spread=r(.141,.242)
        # Slender shadow mass in the centre of the terminal foliage.
        k.rod((x+.24*dx,y+.24*dy,z+.182*h),(x+dx,y+dy,z+1.016*h),spread*.456*h,m,9,h*.007)
        levels=9
        for i in range(levels):
            t=.153+i*.093+r(-.027,.027); rad=spread*h*(1.-.101*i)
            heading=r(0,6.)
            for v in range(7):
                a=tau*v/7+heading+r(-.253,.213)
                run=rad*r(.537,1.168)
                f0=t+r(-.046,.051)
                px,py=x+dx*f0,y+dy*f0
                p=Vector((px,py,z+h*f0))
                g=Vector((cos(a)*run,sin(a)*run,h*r(-.079,.036)))
                across=Vector((-sin(a)*run,cos(a)*run,0))
                rise=Vector((0,0,.118*h*(1-.046*i)))
                new=m if rg.random()<.73 else 'juniper25'
                # Separate branch fans with a broken lower edge in place of concentric cones.
                dest=k if v%2==0 and i%2==0 else tips
                dest.poly(m,[p+rise*.916,p+g*.463-across*.304,p+g,
                             p+g*.616+across*.292,p+g*.437-rise*.331],
                        [(0,1,2),(0,2,3),(0,4,1),(1,4,2),(2,4,3),(3,4,0)])
                for d in (-1,1):
                    base=p+g*r(.237,.648)
                    tail=base+across*d*r(.168,.392)+g*.369-rise*.244
                    tips.poly(new,[base+rise*.463,tail,base+g*.219-rise*.29,tail+rise*r(.138,.421)],
                              [(0,1,2),(0,3,1)])
    k.finish()
    tips.finish(small=True)


def vault(s):
    s.group(ROOFS[2])
    k=Kit(s,'山廊圆顶与嵌券')
    # The centre at 48.704 leaves 2.69 m of clear width to either impost.
    for i in range(4):
        y=4.158+6.374*i
        for q in range(21):
            a=pi*q/21+.004;b=pi*(q+1)/21-.004
            s.arc('横券',(48.704,y,B+2.382),2.527,2.876,.474,
                  'marl' if q%3 else 'ashlar',a,b,3,bevel=.011)
        for d in [-1,1]:
            x=48.704+d*2.745
            k.box((x,y,B+1.166),(.468,.491,2.421),'ashlar')
            k.box((x,y,B+2.318),(.676,.712,.201),'ash')
            for t in [.184,.621,1.084,1.582,1.964]:
                k.box((x,y,B+t),(.497,.546,.362),'marl' if t<1 else 'ashlar')
        if i>=3:continue
        for j in range(9):
            width=6.374/9-.014
            v=y+(j+.5)*6.374/9
            for p in range(17):
                a=pi*p/17+.002;b=pi*(p+1)/17-.002
                k.poly(GRANITE[(j*13+p*7)%len(GRANITE)],[(48.704+r*cos(u),v+t,B+2.38+r*sin(u))
                      for t in [-width/2,width/2] for r,u in [(2.734,a),(2.734,b),(2.879,b),(2.879,a)]],sides(4))
    k.finish(.008)
    s.group('山廊 · 三券与侧路')
    for j in range(3):
        yy=7.115+6.374*j
        s.box('临崖矮栏',(45.48,yy,B+.294),(1.202,5.423,.63),'ashlar')
        s.box('临崖压石',(45.48,yy,B+.614),(1.312,5.45,.155),'marl')
        s.beam('铜灯肘',(51.584,yy,B+2.137),(50.793,yy,B+2.258),.074,.086,'bronze')


def sedge(s):
    """Layered river plants, flood grass and low fern clumps at the entrance."""
    from random import Random
    rng=Random(19429);r=rng.uniform
    s.group('石岸 · 水生草叶')
    k=Kit(s,'蕨草')
    for sx,sy,u,v,m in [(-38.54,-3.981,.69,1.464,78),(-38.127,-7.123,.61,2.53,71),
                (-33.869,-4.375,.34,2.068,79),(-34.261,-8.131,.163,2.245,37),
                (-32.661,-2.699,2.453,.246,68),(-25.238,-2.656,4.61,.218,133),
                (-12.,-2.733,5.321,.334,114),(21.339,-36.546,.47,2.836,145),
                (28.755,-17.914,.368,3.617,112),(28.618,-23.11,.278,.791,78)]:
        for i in range(m):
            a=r(0,tau);size=r(0,1)**.458
            x=sx+cos(a)*u*size;y=sy+sin(a)*v*size
            z=-.232 if x<-33.31 else -.106
            h=r(.189,.639)*(1-.242*size)
            for j in range(10):
                a=r(0,tau);span=r(.115,.748)*h
                f=(cos(a),sin(a))
                length=h*r(.483,1.381)
                hue=rng.choice(['grass','moss','forest','juniper25','reed'])
                w=r(.008,.026)
                vs=[];fs=[]
                for step in range(5):
                    q=step/4.
                    l=span*(.513*q+.487*q*q)
                    height=z+length*(1.168*q-.634*q**4)
                    p=x+f[0]*l;v0=y+f[1]*l
                    factor=(1.28-.261*step)*w
                    for sign in [-1,0,1]:
                        vs.append((p-f[1]*factor*sign,v0+f[0]*factor*sign,height+(.32*w if not sign else 0)))
                    if step:
                        b=step*3
                        fs.extend([(b-3,b,b+1,b-2),(b-2,b+1,b+2,b-1)])
                k.poly(hue,vs,fs)
    k.finish(small=True)


def causeway(s):
    s.group('东桥 · 拱下横路与斜面')
    # Each approach has a level spine and shoulders pressed into the grass. Bent edges
    # follow a traveller's corners instead of cutting straight through the ground.
    from random import Random
    rng=Random(2811)
    def path(label,route,width,depth,lift):
        points=[]
        for p,q in zip(route,route[1:]):
            n=max(2,ceil((Vector(p)-Vector(q)).length/.78))
            for j in range(n):
                points.append(Vector(p).lerp(Vector(q),j/n))
        points.append(Vector(route[-1]))
        mesh=[];faces=[];k=Kit(s,label+' · 砂砾')
        for j,p in enumerate(points):
            v=points[min(j+1,len(points)-1)]-points[max(0,j-1)]
            vec=Vector((-v.y,v.x,0)).normalized()
            for i,(t,z) in enumerate([(-.649,-depth),(-.429,-.036),(-.181,-.016),(0,0),(.223,-.014),(.461,-.038),(.708,-depth)]):
                fac=t*width*(1+.1*sin(.421*j)+.072*cos(.286*j)+rng.uniform(-.064,.064))
                vtx=p+fac*vec+Vector((0,0,z+lift))
                mesh.append(tuple(vtx))
                if j*i:
                    a=len(mesh)-1
                    faces.append((a-8,a-7,a,a-1))
                if abs(t)<.4 or rng.random()>.68 or p.y>=-4 or abs(p.x-25)<4:continue
                for r in range(3):
                    size=rng.uniform(.021,.116)
                    q=vtx+vec*rng.uniform(-.268,.344)
                    k.rod((q.x,q.y,q.z-.113),(q.x+.017,q.y+.011,q.z+.022),size,'marl' if r else 'flint',6,size*.681)
        # Two shallow ruts disappear into the shoulders after bends.
        for approach in [-1,1]:
            shift=.187*width*approach
            last=None
            for i,p in enumerate(points):
                v=points[min(i+1,len(points)-1)]-points[max(0,i-1)]
                vec=Vector((-v.y,v.x,0)).normalized()
                q=p+vec*(shift+.061*cos(.823*i)+.137*sin(.323*i))+Vector((0,0,lift-.017))
                if last is not None and i%17 not in (0,1,2) and width>3.51:
                    k.beam(last,q,.129+.06*sin(.211*i),.012,'rut')
                last=q
                if i%7==0 or q.y>=-4 or abs(q.x-25)<4:continue
                for j in range(3 if width>3 else 1):
                    base=p+vec*approach*width*rng.uniform(.333,.56)
                    for stem in range(4):
                        x,y,z=base+vec*rng.uniform(-.241,.251)
                        a=rng.uniform(0,tau);h=rng.uniform(.049,.189);d=rng.uniform(.039,.116)
                        k.poly('moss' if stem%2 else 'reed',[(x-.026,y,z-.118),(x+.026,y,z-.118),
                            (x+d*cos(a),y+d*sin(a),z+h)],[(0,1,2)])
        s.mesh(label,mesh,faces,'pathsoil',smooth=True)
        k.finish()
    path('碎石辙',[(-29,-128,-.088),(-26,-105,-.022),(-15,-83,.023),(-13.634,-76,.023),
        (-13.25,-71,.016),(-12.79,-68,.007),(-11.52,-66.4,.003),(-10.282,-65.41,.003),
        (-8.417,-64.62,0),(-3.627,-63.11,0),(1.253,-61.914,0),(4,-61,.005),(9.943,-59.011,.015),
        (17.71,-56.308,.011),(20,-55,.002),(22.389,-53.371,.008),(24.332,-51.468,.018),
        (25,-50,.028),(25,-49.656,.08256)],5.744,.316,.013)
    path('拱桥横路引道与桥洞',[(2.217,-61.348,.007),(3.607,-59.852,.005),(4.142,-57.94,.009),
            (4.478,-54.789,.007),(4.086,-50.7,0),(3.161,-46.31,0),(3.324,-41.411,.007),
            (4,-37.275,0),(5.229,-32.2,.009),(5.853,-30.727,.011),(6.54,-29.88,.012),
            (7.09,-29.472,.012),(7.876,-29.199,.012),(9.315,-29.,.012),(13.542,-29.28,.012),
            (18.5,-29.303,.012),(23.,-29.,.012),(28.,-29.,.012),(31.673,-29.42,.012),
            (36.,-30.663,.012),(42.74,-33.862,.01),(45.626,-34.416,.014),(48.68,-34.55,.012),
            (50.2,-34.33,.016),(57.85,-32.04,.19)],4.027,.246,.015)
    path('西岸小径',[(-12.186,-67.452,0),(-12.963,-65.726,0),(-14.044,-60.491,0),
        (-14.917,-57.615,0),(-16.763,-53.276,0),(-17.492,-50.218,0),(-19.526,-39.341,0),
        (-21.752,-33.5,0),(-25.886,-25.561,0),(-27.12,-22.324,0),(-28.18,-16.,0),
        (-29.16,-12.61,0),(-31.828,-7.71,.003),(-32.477,-4.283,0)],2.221,.163,.017)
    def slope(y):return min(B,(y+50)*.24)
    start=-50
    deck=[(25,y,slope(y)) for y in (-50,-14,-11)]
    s.slab('整面石桥',deck,6.464,.368,'mortar',.007)
    # Raked backing above the opening; its underside is an elliptical arch.
    def underside(y):
        if -33.6<=y<=-24.4:
            d=(y+29)/4.6
            return .8+2.71*sqrt(max(0,1-d*d))
        return -.571
    k=Kit(s,'大拱芯与两侧石皮')
    for a,b in [(-50,-33.6),(-24.4,-14),(-14,-10)]:
        k.poly('mortar',[(x,y,z) for x in (21.844,28.156)
                  for y,z in [(a,-.563),(b,-.563),(b,slope(b)-.097),(a,slope(a)-.097)]],sides(4))
        for j in range(18):
            z=j*.492-.241
            y=max(a,(z+.5)/.24-50)
            if y>=b:break
            while y<b-.001:
                u=min(b,y+s.r(.739,1.411))
                if u>b-.354:u=b
                for sign in [-1,1]:
                    k.box((25+3.122*sign,(u+y)/2,z+.181),(.266,max(.12,u-y-.026),.468),s.rnd.choice(GRANITE))
                y=u
    for i in range(31):
        a=pi*i/31
        b=pi*(i+1)/31
        ya=-29-4.6*cos(a)
        yb=-29-4.6*cos(b)
        za=underside(ya)
        zb=underside(yb)
        k.poly('ashlar',[(x,y,z) for x in (21.772,28.228)
              for y,z in [(ya,za),(yb,zb),(yb,slope(yb)-.117),(ya,slope(ya)-.117)]],sides(4))
        for sign in [-1,1]:
            k.poly('ash' if i!=15 else 'marl',[(25+sign*r,-29-rr*cos(t),.8+h*sin(t)) for r in (3.144,3.466)
               for rr,h,t in [(4.6,2.71,a+.001),(4.6,2.71,b-.001),(5.061,3.236,b-.001),(5.061,3.236,a+.001)]],sides(4))
    for j in range(56):
        y=-50+j*(36/56)
        q=y+36/56-.017
        for i in range(5):
            k.beam((22.452+i*1.274,y,slope(y)-.058),(22.452+i*1.274,q,slope(q)-.058),1.26,.15,s.rnd.choice(GRANITE))
    k.finish(.007)
    for d in [-1,1]:
        x=25+2.973*d
        for y in (-33.928,-24.051):
            rubble(s,'桥拱脚',(x-.457,y),(x+.457,y),-.7,1.517,.638,.373)
        for y,end in [(-50,-14),(-14,-11.657)]:
            s.beam('桥栏体',(x,y,slope(y)+.436),(x,end,slope(end)+.436),.476,1.005,'ashlar',.013)
            s.beam('栏帽',(x,y,slope(y)+.929),(x,end,slope(end)+.929),.591,.132,'ash',.013)
        for j in range(17):
            y=-50+j*2.25
            s.box('石角柱',(x,y,slope(y)+.524),(.706,.693,1.258),'flint')
            s.box('柱帽',(x,y,slope(y)+1.17),(.785,.835,.161),'ash')
    # Leave room to turn at both bridge abutments.
    for i in range(44):
        x,y=25+(-1 if i%2 else 1)*s.r(3.673,6.943),s.r(-47,-14)
        if abs(y+29)<5.53 or x<22 and y>-19:continue
        r=s.r(.131,.759)
        s.rock('岸岩',(x,y,-.027),(r,r*1.2,r*.56),'schist',8,.15)


def wall(s):
    s.group('跨谷长墙 · 水门与雉堞')
    for a,b in [(-65,-38.272),(-33.728,4.621)]:
        rubble(s,'横墙',(a,0),(b,0),-1.11,B+1.092,4.627,.633)
        for z,h,t in [(.58,.34,4.998),(6.885,.353,4.937),(8.376,.328,4.986)]:
            s.box('墙带',((a+b)/2,0,z),(b-a,t,h),'marl',.032)
    arch(s,'小水口',(-36.,0,-1.13),1.665,3.64,4.652,B+1.115,'ashlar','ash',.452,19)
    s.arc('外层护口',(-36.,-2.36,.535),2.257,2.517,.212,'marl',0,pi,29)
    for j in range(-6,7):
        x=.274*j
        z=.535+sqrt(1.817**2-x*x)
        s.post('方栅竖铁',x-36,-.42,-.616,z,.058,'iron',n=6)
    for z in (.344,1.218):
        s.box('铆合铁档',(-36,-.49,z),(3.649,.093,.114),'iron')
        for j in range(-6,7):s.tube('锈钉',(-36+j*.274,-.53,z),(-36+j*.274,-.568,z),.037,'bronze',n=8)
    for i in range(9):
        x=-35.997-1.689+i*.421
        s.slab('倾水口',[(x,.32,.133),(x,-2.401,.082),(x,-2.703,.016),(x,-2.937,-.134)],.44,.226,'water')
        s.rock('水沫',(x,-3.087,-.132),(.186,.213,.029),'foam',8,.431)
    for d in [-1,1]:
        for a,b in ([(-64,4.2)] if d<0 else [(-64,-36.157),(-33.78,4.2)]):
            parapet(s,(a,d*2.114,B),(b,d*2.114,B))
        s.box('连通压顶',(-30,d*2.123,B-.207),(68,.781,.265),'ash')
    surface(s,'横墙步道',(-64.387,-1.843,5,1.843),B,.213,'ashlar',1.416,.757,GRANITE)
    # Access to the foot of the curtain on the inner side, with a visible joining landing.
    s.group('墙里 · 山涧回梯')
    # Start from a break in a stair-side return wall on the west end rather than breaching the water gate.
    up=stairs(s,'山涧石梯',(-16.513,6.737,0),(-33.652,6.737,B),2.272,50,'marl','ashlar','iron')
    s.floor('回梯平台',-36.288,1.533,-33.65,7.873,B,'marl',.374)
    parapet(s,(-36.133,2.33,B),(-36.133,7.677,B),.271,.612,.388)
    parapet(s,(-33.848,2.33,B),(-33.848,5.481,B),.247,.612,.388)
    parapet(s,(-36.133,7.687,B),(-33.698,7.687,B),.246,.612,.388)
    for x in [-35.743,-34.175]:
        for y in [6.108,7.174]:
            s.post('梯顶支柱',x,y,-.91,B,.379,'ashlar')
    s.floor('山脚平石',-16.526,5.606,-11.331,7.859,.004,'marl',.35)
    return up


def lantern(s,x,y,z,power=108):
    s.tube('壁灯芯',(x,y,z-.166),(x,y,z+.183),.119,'amber',n=8)
    for q in [-1,1]:s.tube('铜盖',(x,y,z+q*.196),(x,y,z+q*.286),.189,'bronze',r2=.097,n=8)
    for a in loop(5):
        s.post('铜灯框',x+.139*cos(a),y+.139*sin(a),z-.193,z+.194,.014,'bronze',n=6)
    s.lamp('灯池',(x,y,z),power,'ffb871',.594)


def gates(s,x,y,z,w,d,rise,key):
    r=w/2
    for sign in (-1,1):
        xx=x+sign*(r-.152)
        k=Kit(s,key+' · 对开门')
        n=max(5,round(r/.224))
        for i in range(n):
            t=(i+.5)*r/n
            h=rise+sqrt(max(0,r*r-(r-t)**2))-.066
            k.box((xx,y+t,z+.041+h/2),(.216,r/n-.012,h),'wood')
        for q in [.166,.728]:
            k.box((xx-sign*.121,y+r/2,z+q*rise),(.076,r-.092,.106),'iron')
            for j in range(n):
                k.rod((xx-sign*.149,y+(j+.5)*r/n,z+q*rise),(xx-sign*.186,y+(j+.5)*r/n,z+q*rise),.033,'bronze')
        k.box((xx,y-.038,z+rise/2),(.278,.141,rise),'iron')
        k.finish(.011)
        s.hoop('门环',(xx-sign*.206,y+r*.725,z+1.245),.144,.189,.087,'iron','X')
        if key=='谷门':
            p=x+sign*2.983
            lantern(s,p,-14.416,z+2.729,396)
            s.beam('锻铁灯挑',(p+sign*.412,-13.83,z+2.249),(p,-14.416,z+2.487),.067,.078,'iron')
            s.beam('锻铁灯耳',(p+sign*.412,-13.83,z+3.084),(p,-14.416,z+3.008),.047,.063,'iron')
        else:
            lantern(s,x+sign*(r+.678),y-d*.5-.218,z+2.611,263)


def gatehouse(s):
    s.group('角堡 · 双门与弧墙')
    s.post('整座圆台',25,15,-1.683,B-.051,27.035,'mortar',n=116)
    s.post('下院铺石',25,15,B-.41,B,26.946,'ash',n=136)
    curtain(s,25,15,26.531,-1.47,B+1.47,.253, .912,1.156)
    curtain(s,25,15,26.531,-1.47,B+1.47,-.887,-.253,1.156)
    curtain(s,25,15,26.531,-1.47,B+1.47,2.516,5.215,1.156)
    # Below the east approach the circular core continues without a wall across the path.
    ring_wall(s,'接洞厅平台',25,15,26.524,-1.47,B+1.454,1.176,.893,2.543,'ashlar',63)
    ring_wall(s,'主门底基',25,15,26.531,-1.47,B+1.454,1.176,-.274,.274,'ashlar',13)
    s.box('入口平台',(25,-11.816,B-.288),(11.646,5.137,.564),'ashlar')
    for d in [-1,1]:
        x=25+d*4.614
        s.post('主门半圆墩',x,-12.165,-1.167,B+6.237,2.064,'mortar',n=36)
        curtain(s,x,-12.165,2.214,-1.237,B+7.551,-pi,pi,.428,True)
        for z in [B-.697,B+2.793,B+5.31]:
            s.post('束石',x,-12.165,z,z+.263,2.627,'ash',n=36)
    arch(s,'通行大拱',(25,-11.843,B),3.211,5.354,3.072,6.341,'marl','ashlar',.528,23)
    gates(s,25,-11.843,B,5.354,3.072,3.211,'谷门')
    s.group(ROOFS[5])
    s.box('顶台',(25,-11.772,B+6.356),(9.488,3.761,.299),'ashlar')
    for d in [-1,1]:
        parapet(s,(20.916,-11.772+d*1.616,B+6.474),(29.084,-11.772+d*1.616,B+6.474))
    s.group('角堡 · 下院铺面与阶前')
    surface(s,'下院铺地',(8.37,-4.929,42.173,3.632),B+.021,.151,'ashlar',1.266,.803,GRANITE)
    surface(s,'入城地石',(21.964,-13.647,28.036,-4.865),B+.017,.242,'ash',1.133,.697,GRANITE)
    low=stairs(s,'下院大阶',(18,2.84,B),(18,12.42,M),5.741,26,'ash','ashlar')
    high=stairs(s,'上院大阶',(18,14.6,M),(18,23.8,H),5.741,26,'ash','ashlar')
    for a,b,c,d,top in [(13.864,12.42,35.584,23.82,M),(13.864,23.8,35.584,38.611,H)]:
        s.box('石坪台基',((a+c)/2,(b+d)/2,(top+B-.132)/2),(c-a,d-b,top-B+.101),'ashlar',.022)
        surface(s,'院上角石',(a,b,c,d),top,.366,'ash',1.302,.734,GRANITE)
        for p,q in [(a,14.951),(21.048,c)]:
            rubble(s,'退台叠石',(p,b+.383),(q,b+.383),M if top==H else B,top-(M if top==H else B),.818)
            parapet(s,(p,b+.259,top),(q,b+.259,top),.493,.571,.368)
        for x in (a+.274,c-.274):
            parapet(s,(x,b,top),(x,d,top),.427,.669,.351)
    for j in range(3):
        u=23.271+4.368*j
        s.arc('矮盲拱',(u,12.332,B+1.811),1.427,1.697,.231,'ash',0,pi,19)
        for sign in [-1,1]:
            s.post('拱脚',u+sign*1.552,12.332,B,B+1.811,.144,'marl',n=8)
    return low,high


def tower(s):
    s.group('西圆塔 · 石心及螺旋梯')
    # 32 sectors per turn, four full turns. The outside clearance widens with the radius.
    x,y=TX,TY
    r=4.274
    def at(a,d,z):
        return (x+d*sin(a),y-d*cos(a),z)
    curtain(s,x,y,r,B,4.512,.302,tau-.302,.77,False)
    arch(s,'塔门',(x,y-4.089,B),2.134,2.216,.791,4.512,'ashlar','ash',.271,13)
    s.post('旋梯中轴',x,y,B-.276,T+.494,1.174,'flint',n=32)
    for i in range(13):
        s.post('石轴套圈',x,y,B+i*1.822,B+i*1.822+.223,1.284,'ash',n=32)
    s.group(ROOFS[3])
    for i in range(4):
        start=B+4.512+i*4.632
        yaw=pi*.5*(i+1)
        curtain(s,x,y,r,start,4.632,yaw+.167,yaw+tau-.167,.773,False)
        p,q,_=at(yaw,4.218,start)
        s.box('箭窗下',(p,q,start+.543),(1.523,.782,1.086),'marl',.008,yaw)
        turn_arch(s,'细窗',(p,q,start+1.087),yaw,1.928,.894,.774,3.545,'flint','ash',.274,11)
        s.lamp('塔内天光',at(yaw,3.778,start+2.331),168,'cbe3ed',1.14,at(yaw,0,start+1.32))
    ring_wall(s,'冠缘',x,y,r,T-.621,.622,1.359,0,tau,'ash',51)
    for i in range(16):
        a=i*tau/16
        ring_wall(s,'望垛',x,y,r,T-.127,.731,.898,a,a+tau/16,'marl',3)
        ring_wall(s,'垛石',x,y,r,T+.586,.774,.846,a,a+tau/32,'ashlar',3)
        ring_wall(s,'垛帽',x,y,r,T+1.359,.127,.935,a-.006,a+tau/32+.006,'ash',3)
    s.group('西圆塔 · 石心及螺旋梯')
    k=Kit(s,'楔形石板阶与扶栏')
    route=[(x,y-4.868,B),at(0,2.56,B)]
    for i in range(128):
        a=i*tau/32
        b=(i+1)*tau/32
        h=B+(i+1)*.18
        k.poly('marl' if i%3 else 'ash', [at(ang,d,z) for z in [h-.256,h] for ang,d in [
            (a,3.453 if i<3 else 4.017),(b,3.453 if i<3 else 4.017),(b,1.108),(a,1.108)]],sides(4))
        k.rod(at(a,1.622,h+.821),at(b,1.622,h+1.001),.045,'bronze')
        if not i%3:k.rod(at(a+.08,1.622,h-.076),at(a+.08,1.622,h+.914),.049,'iron')
        route.append(at(.5*(a+b),2.56,h))
    for j in range(16):
        a=j*tau/32
        b=(j+1)*tau/32
        k.poly('ashlar',[at(ang,d,z) for z in (T-.309,T) for ang,d in [
            (a,4.249),(b,4.249),(b,1.09),(a,1.09)]],sides(4))
    k.finish(.008)
    route.extend(at(j*tau/32,2.56,T) for j in range(0,13))
    return route


def windows(s,label,x,y1,y2,z,h,side,centres,w=.982,rise=1.826,sill=1.088):
    a=y1
    rim=.267
    r=w*.5+rim
    for c in centres:
        if c-r>a:rubble(s,label,(x,a),(x,c-r),z,h,.667)
        rubble(s,'窗下砌石',(x,c-r),(x,c+r),z,sill,.673)
        turn_arch(s,label+' · 透窗',(x,c,z+sill),pi/2,rise,w,.685,h-sill,'ashlar','ash',rim,15)
        s.box('石窗台',(x,c,z+sill),(.959,w+.727,.164),'marl',.017)
        for yy in [c-w*.224,c+w*.224]:
            s.post('窄铁竖格',x,yy,z+sill,z+sill+rise+w*.469,.024,'iron')
        s.box('横窗棂',(x,c,z+sill+rise*.697),(.097,w,.042),'iron')
        s.lamp('窗洞反光',(x+side*.334,c,z+sill+rise*.517),328,'cde0ff',1.417,
               (x+side*6,c+.818,z+.723))
        a=c+r
    if y2>a:rubble(s,label,(x,a),(x,y2),z,h,.684)


def council(s):
    s.group('上院 · 三拱议事厅')
    x=24.227
    y=26.129
    a,b=14.571,33.883
    end=38.173
    lvl=H+.027
    surface(s,'室内石面',(a-.193,y-.213,b+.194,end+.25),lvl,.22,'ashlar',1.437,.919,GRANITE)
    for u,v in [(a,x-2.214),(x+2.214,b)]:
        rubble(s,'议事厅南墙',(u,y),(v,y),H,9.524,.806)
    arch(s,'厅门',(x,y,H),2.83,3.689,.815,9.524,'ashlar','ash',.384)
    gates(s,x,y,H,3.689,.814,2.83,'殿门')
    windows(s,'西侧高窗',a,y,end,H,9.524,1,[28.1,32.029,36.09],1.712,3.51,1.564)
    rubble(s,'东墙',(b,y),(b,end),H,9.524,.751)
    rubble(s,'北墙',(a-.39,end),(b+.347,end),H,9.524,.811)
    for u in [a+2.27,b-2.27]:
        for i in range(2):
            s.arc('厅头盲拱',(u,y-.452,H+4.894),1.217+.233*i,1.434+.234*i,.172,'ash',0,pi,19)
        for q in [-1,1]:
            s.box('盲拱墙垛',(u+q*1.459,y-.454,H+2.437),(.456,.361,4.936),'flint')
    for zz,t in ((5.853,.214),(8.892,.268),(9.276,.347)):
        s.box('南墙腰线',(x,y-.481,H+zz),(b-a+1.071,.534,t),'ash')
    for j in range(-6,7):
        for d in [-1,1]:
            s.box('南墙小券立柱',(x+j*1.358+d*.496,y-.541,H+7.042),(.145,.183,1.965),'flint')
        s.arc('窄盲窗',(x+j*1.358,y-.541,H+7.981),.408,.572,.229,'flint',0,pi,14)
    for j,v in enumerate([28.728,32.765,36.766]):
        for d in [-1,1]:
            u=x+6.472*d
            for zz,w,h in [(0,1.11,.268),(.244,.943,.248),(.49,.812,2.708),(3.194,.961,.286),(3.465,1.228,.264)]:
                s.box('承券石柱',(u,v,H+zz+h*.5),(w,w*1.073,h),'marl' if zz!=.49 else 'ashlar',.022)
            lantern(s,u-d*.738,v,H+2.527,215)
            s.box('托灯臂',(u-d*.548,v,H+2.21),(.616,.085,.1),'bronze')
            s.beam('墙间系梁',(u,v,H+3.578),(x+d*9.511,v,H+3.578),.447,.316,'beam')
        s.group(ROOFS[0])
        # An elliptical transverse arch leaves the aisle below the roof truss.
        k=Kit(s,'议事厅 · 扁石拱')
        for t in range(27):
            aa=t*pi/27+.001
            bb=(t+1)*pi/27-.001
            k.poly('ash' if t%2 else 'flint',[(x+r*cos(th),v+yy,H+3.559+height*sin(th)) for yy in [-.416,.416]
                for r,height,th in [(6.059,4.385,aa),(6.883,5.178,aa),(6.883,5.178,bb),(6.059,4.385,bb)]],sides(4))
        k.finish(.011)
        s.beam('穿堂屋架',(a,v,H+9.22),(b,v,H+9.22),.366,.453,'beam')
        for d in [-1,1]:
            s.beam('抬梁',(x,v,H+12.046),(x+d*9.498,v,H+9.216),.374,.461,'wood')
            s.beam('肩撑',(x+d*8.721,v,H+7.761),(x+d*5.014,v,H+9.212),.286,.329,'wood')
        s.group('上院 · 三拱议事厅')
    hearth(s,x,end-.764,lvl,3.2,'ash')
    s.box('烟道',(x,end-.793,H+5.543),(1.947,.771,6.977),'flint')
    table(s,'长议案',x,32.18,lvl,2.036,6.397,.863,'wood',True,.155)
    for d in [-1,1]:
        table(s,'条凳',x+1.476*d,32.173,lvl,.424,5.27,.453,'cedar')
        table(s,'墙案',x+d*4.321,37.031,lvl,3.412,.927,.881,'wood')
        for q in [-1,0,1]:crock(s,x+d*4.321+.522*q,37.03,lvl+.913,.177,'bronze')
        oil_lamp(s,x+.167*d,32.18+2.293*d,lvl+.907,1.232)
    s.lamp('炉堂泛射',(x,36.511,H+1.636),503,'ffb359',2.491)
    s.lamp('石拱下漫光',(x-.58,32.547,H+6.186),1427,'ffe0b3',5.887)
    s.lamp('厅门反光',(x,27.673,H+3.497),694,'b4d6f6',2.512,(x,33,H+.448))
    s.group(ROOFS[0])
    pitched_roof(s,x,(y+end)*.5,H+9.612,end-y+.987,b-a+1.352,3.421,'storm','beam','ashlar',pi/2,True)
    s.box('穿瓦烟道',(x,end-.68,H+11.357),(1.783,1.153,5.142),'ashlar')
    s.box('烟道帽',(x,end-.68,H+13.896),(2.199,1.473,.239),'flint')


def stewardship(s):
    """On-duty quarters and the high room. The inlaid plain wooden board is removable as one group."""
    x=24.227
    z=H+.027
    s.group('议事厅 · 炉台、壁毯和议案')
    k=Kit(s,'炉侧壁毯')
    for sign in (-1,1):
        u=x+sign*3.929
        # Narrow rust and charcoal strips curve independently along the stone wall.
        for j in range(15):
            xx=u+(j-7)*.169
            y=37.482+.082*cos(j*.845)
            low=1.54+.047*sin(j*.414)
            h=5.981-low
            tone='ochre25' if j in (1,13) else 'storm' if j in (0,14) else 'flax25'
            k.box((xx,y,z+low+.5*h),(.178,.153,h),tone)
            for p in [.181,.279,3.942]:
                k.box((xx,y-.083,z+low+p),(.169,.037,.062),'weave')
            for t in range(3):
                k.rod((xx-.057+t*.057,y,z+low),(xx-.057+t*.057,y-.025,z+low-.181),.018,'weave',5,.013)
        k.rod((u-1.526,37.481,z+5.987),(u+1.526,37.481,z+5.987),.064,'bronze',9)
        for d in (-1,1):
            k.box((u+d*1.359,37.656,z+5.961),(.142,.532,.303),'iron')
            for j in range(3):
                y=37.286-j*.009
                for e in (-1,1):
                    k.beam((u,y,z+3.709+e*(1.412-j*.32)),(u+d*(.876-.181*j),y,z+3.709),.067,.062,'ochre25')
        k.box((x+sign*1.011,37.011,z+3.258),(.278,.236,3.363),'ashlar')
        for h in (1.623,4.849,5.112):k.box((x,36.997,z+h),(2.697,.288,.144),'ash')
        # Andirons, a basket of split logs, and fire irons at either jamb.
        k.rod((x+sign*.91,37.013,z+.066),(x+sign*.91,37.013,z+.768),.053,'iron',8,.039)
        k.rod((x+sign*.91,37.013,z+.226),(x+sign*.91,37.67,z+.226),.051,'iron')
        for j in range(6):
            k.rod((x+sign*1.937,36.874+j%3*.186,z+.154+.196*(j//3)),
                  (x+sign*2.623,36.878+j%3*.186,z+.152+.187*(j//3)),.112,'bark',8,.092)
        # Lamplit side of the entry, with long benches and stacked crockery along the wall.
        for j in range(2):
            u=x+sign*(3.841+j*1.277)
            k.box((u,26.67,z+2.51),(.171,.476,.234),'iron')
            k.box((u,26.914,z+2.107),(.258,.298,.511),'amber')
            for h0 in (1.747,2.441):
                k.box((u,26.911,z+h0),(.387,.356,.194),'bronze')
            k.box((u,26.896,z+1.361),(.092,.118,.739),'wood')
            s.lamp('门侧油灯',(u,27.167,z+2.184),54,'ffd392',.377)
        for j in range(-2,3):
            v=32.18+j*1.006
            u=x+sign*.755
            k.rod((u,v,z+.864),(u,v,z+.887),.167,'bronze',16,.186)
            k.rod((u,v+.233,z+.864),(u,v+.233,z+1.036),.064,'ceramic25',12,.087)
            k.rod((u,v+.233,z+1.033),(u,v+.233,z+1.038),.071,'umber',12)
    k.finish(.009)
    k=Kit(s,'围炉石雕')
    for j in range(20):
        a=tau*j/20
        def p(r,b):return (x+r*cos(b),36.867,z+3.274+r*sin(b))
        k.beam(p(.761,a),p(.761,a+tau/20),.088,.114,'ash')
        for e in (-1,1):
            k.beam(p(.431,a),p(.683 if j%2 else .58,a+.124*e),.039,.045,'bronze')
        k.beam(p(.426,a),p(.426,a+tau/20),.059,.054,'gilt')
    k.finish(.008)
    s.group('议事厅 · 可移除的推演棋盘')
    k=Kit(s,'木棋盘与城关')
    k.box((x,32.234,z+.883),(1.174,2.714,.039),'cedar')
    for j in range(13):
        for i in range(5):
            k.box((x+(i-2)*.216,32.234+(j-6)*.197,z+.907),(.215,.196,.019),
                  'ivory' if (i+j)%2 else 'wood')
    for j in (-1,1):
        for i in range(5):
            if (i==3 and j==1) or (i==1 and j==-1):continue
            p=x+(i-2)*.216
            v=32.234+j*(.975-.193*((i+j)%3))
            m='iron' if j==-1 else 'bronze'
            k.rod((p,v,z+.914),(p,v,z+.966),.071,m,12,.056)
            k.rod((p,v,z+.961),(p,v,z+1.095),.048,m,10,.024)
            k.rod((p,v,z+1.052),(p,v,z+1.14),.056,m,10,.009)
    k.finish(.004)
    s.group('东院 · 盥洗架与床边挂物')
    z=B+.043
    k=Kit(s,'营房 · 盥洗与挂物')
    for x0 in (33.237,40.833):
        k.box((x0,2.714,z+2.462),(2.826,.211,.193),'wood')
        for i in range(4):
            u=x0+(i-1.5)*.605
            k.rod((u,2.678,z+2.41),(u,2.989,z+2.513),.042,'cedar')
            if (i+int(x0))%3:
                k.box((u,2.891,z+1.743),(.482,.105,1.418),'bluecloth' if i%2 else 'flax25')
                k.box((u,2.827,z+1.167),(.493,.027,.072),'weave')
                k.box((u,2.831,z+1.303),(.493,.027,.037),'weave')
    for u in [36.338,39.387]:
        k.box((u,2.971,z+2.896),(.351,.309,.454),'amber')
        k.box((u,2.742,z+2.63),(.418,.877,.131),'iron')
        k.box((u,2.971,z+3.205),(.398,.433,.138),'iron')
        s.lamp('营舍门灯',(u,3.326,z+2.893),83,'ffe0ae',.311)
    k.finish(.006)


def quarters(s):
    s.group('东院 · 营舍与储藏')
    a,b=31.52,44.229
    y,end=2.187,11.639
    x=37.871
    top=4.647
    z=B+.043
    surface(s,'营房地面',(a,y-.31,b,end),z,.235,'ash',1.25,.72,GRANITE)
    for u,v in [(a,x-1.524),(x+1.524,b)]:rubble(s,'营房正面',(u,y),(v,y),B,top,.675)
    arch(s,'营房门',(x,y,B),1.861,2.485,.649,top,'ashlar','ash',.293)
    gates(s,x,y,B,2.485,.656,1.861,'营门')
    windows(s,'营房侧窗',b,y,end,B,top,-1,[3.677,6.914,10.073],1.184,1.54,1.097)
    rubble(s,'西墙',(a,y),(a,end),B,top)
    rubble(s,'储物柜墙',(a,end),(b,end),B,top)
    for i in range(4):
        u=a+1.224+i*2.409
        bed(s,u,9.392,z,1.551,2.748,'wood','bluecloth')
        table(s,'木条凳',u,7.523,z,1.348,.51,.412,'cedar')
    for t in [-.35,.35]:sack(s,42.769+t,10.281,z,.276,.597)
    for i in range(2):bed(s,a+1.248+2.417*i,4.849,z,1.609,2.54)
    for i in range(3):
        u=42.933
        v=3.36+2.355*i
        s.box('衣物木箱',(u,v,z+.368),(1.137,1.756,.741),'wood',.048)
        for m in [-1,1]:s.box('扣带',(u,v+.594*m,z+.373),(1.168,.091,.761),'iron')
        s.hoop('箱环',(u-.587,v,z+.442),.075,.097,.042,'bronze','X')
    oil_lamp(s,42.998,5.645,z+.782,1.122)
    for v in [3.076,5.542,8.036,10.763]:
        s.group(ROOFS[1])
        s.beam('寝梁',(a,v,B+4.331),(b,v,B+4.331),.223,.358,'beam')
        for sign in [-1,1]:
            s.beam('搁栅',(x,v,B+6.274),(x+sign*6.253,v,B+4.341),.243,.249,'wood')
        s.group('东院 · 营舍与储藏')
    s.lamp('营房反光',(39.078,7.821,B+3.545),472,'fff1d6',4.241)
    s.lamp('门廊反光',(x,2.814,B+2.747),274,'daeaf3',2.67,(x,8.334,B+.783))
    s.group(ROOFS[1])
    pitched_roof(s,x,(y+end)*.5,B+top+.027,end-y+1.043,b-a+1.141,2.373,'storm','wood','marl',pi/2,True)


def shelter(s):
    s.group('山廊 · 三券与侧路')
    # The barrel roof stops at the stone lintel where the mined chamber starts.
    s.floor('东向长台',38.8,-1.28,53.971,25.173,B,'ashlar',10.32)
    parapet(s,(41.417,-1.014,B),(52.726,-1.014,B),.441,.718,.468)
    for i in range(3):
        y=7.115+6.374*i
        turn_arch(s,'山廊拱',(45.537,y,B),pi/2,2.016,5.378,.927,5.894,'ashlar','ash',.502,21)
        s.box('侧廊石柱',(45.537,y-3.167,B+1.123),(1.235,1.011,2.342),'ashlar')
        s.box('侧廊柱帽',(45.537,y-3.172,B+2.056),(1.499,1.317,.298),'marl')
        lantern(s,50.793,y,B+2.491,189)
        s.lamp('山廊散射',(45.627,y,B+2.571),283,'d6e6f1',2.743,(50.312,y+.778,B+1.191))
    rubble(s,'内侧护壁',(51.957,3.818),(51.957,23.872),B,6.328,1.12,.714)
    for i in range(61):
        y=s.r(3.8,23.4)
        s.rock('山腹岩壁',(52.877,y,B+s.r(.216,6.02)),(s.r(1.117,2.579),1.23,s.r(1.472,4.19)),'schist',9,.229)
    surface(s,'廊道石砖',(45.293,.661,51.442,23.534),B+.028,.311,'ashlar',1.325,.823,GRANITE)
    s.group(ROOFS[2])
    s.floor('连廊顶',44.88,3.986,53.738,23.695,B+6.141,'ashlar',.329)
    for y in (4.19,10.32,16.711,23.061):
        s.beam('顶梁',(45.171,y,B+5.494),(52.673,y,B+5.494),.447,.591,'ashlar')
    parapet(s,(45.318,4.13,B+6.071),(45.318,23.493,B+6.071))
    s.group('后山 · 石窟与卧席')
    x=48.489
    y=23.527
    s.floor('山窟基座',41.666,23.24,82.831,51.134,B,'cave',11.1)
    rubble(s,'西侧券脚',(41.936,y),(46.458,y),B,9.407,1.19)
    rubble(s,'东侧券脚',(50.521,y),(82.221,y),B,9.408,1.19)
    arch(s,'避难所门',(x,y,B),2.174,3.288,1.201,9.408,'ashlar','marl',.392,17)
    for d in [-1,1]:lantern(s,x+2.214*d,y-.906,B+2.614,279)
    for a,b in [((42.641,23.493),(42.641,51.131)),((81.512,23.271),(81.512,50.7)),
                ((42.738,49.611),(81.6,49.611))]:
        s.wall('山窟背石',(*a,B-.26),(*b,B-.26),10.735,1.781,'cave')
        for i in range(42):
            f=s.r(.006,.992)
            u=a[0]+(b[0]-a[0])*f
            v=a[1]+(b[1]-a[1])*f
            s.rock('山腹岩壁',(u,v,B+s.r(.617,9.386)),(s.r(1.483,3.978),s.r(1.629,3.612),s.r(2.183,6.149)),'schist',9,.261)
    for j in range(60):
        u=s.r(53.186,82)
        s.rock('山腹岩壁',(u,23.979,B+s.r(1.743,9.181)),(1.56,s.r(.771,2.24),4.123),'schist',10,.218)
    for u,v in [(54.127,29.018),(60.973,33.658),(70.443,31.246),(52.817,41.049),(69.66,42.319),(76.112,37.191)]:
        s.rock('钟乳岩柱',(u,v,B+4.766),(1.545,1.587,8.629),'marl',12,.22)
        for j in range(6):
            r=s.r(.332,.828)
            a=j*pi/3
            s.post('岩柱挂帘',u+1.01*cos(a),v+1.147*sin(a),B-.272,B+10.172,r,'schist',r2=r*.62,n=9)
    for i in range(3):
        v=27.296+5.752*i
        for side in [-1,1]:
            u=x+side*2.027
            s.box('排架',(u,v,B+2.911),(.347,.357,5.841),'wood')
            s.beam('隅撑',(u,v,B+3.534),(x+side*.24,v,B+5.691),.224,.271,'wood')
            s.box('铁套',(u,v,B+.753),(.376,.366,.187),'iron')
        s.box('过梁',(x,v,B+5.775),(4.793,.448,.363),'beam')
        lantern(s,x+1.656,v-.392,B+2.44,406)
        s.beam('承顶短撑',(x,v,B+5.892),(x,v,B+9.98),.287,.28,'wood')
    k=Kit(s,'木栈道')
    for a,b in [((x,24.239),(x,36.542)),((47.197,37.736),(66.317,37.736))]:
        ang=atan2(b[1]-a[1],b[0]-a[0])
        at=station(*a,ang)
        dn=hypot(b[0]-a[0],b[1]-a[1])
        n=round(dn/.367)
        for j in range(n):
            k.box(at(dn*(j+.5)/n,0,B+.045),(dn/n-.011,2.518,.189),'wood' if j%4 else 'beam',ang)
    k.finish(.01)
    for i in range(10):
        u=53.996+(i%5)*2.941
        v=42.484-14.657*(i//5)
        if i in (5,):continue
        s.box('席架',(u,v,B+.167),(1.945,2.632,.369),'wood')
        s.box('草席',(u,v,B+.455),(1.841,2.553,.241),'weave',.088)
        s.box('卷起的毯子',(u,v-.218,B+.624),(1.706,1.935,.168),'bluecloth',.073)
        s.box('席枕',(u,v+.757,B+.673),(1.317,.551,.192),'ivory',.067)
    for j in range(9):
        u=52.94+j*.994
        v=35.148
        if j%3==0:
            lathe(s,'取水木桶',(u,v,B),[(.305,0),(.375,.079),(.439,.753),(.437,.798),(.357,.803),(.327,.131)],'wood',16)
            s.hoop('铁箍',(u,v,B+.651),.398,.449,.102,'iron',n=16)
            s.post('水面',u,v,B+.71,B+.723,.352,'water')
        else:sack(s,u,v,B,.374,.961)
    for u,v,h,p in [(57.142,31.716,4.67,1746),(58.762,40.618,5.64,1377),(73.719,38.777,5.364,1386),
                    (47.24,31.213,4.64,1342)]:
        s.lamp('洞内反光',(u,v,B+h),p,'ffc68d',4.338)
    s.lamp('洞口天光',(x,24.875,B+2.794),886,'c5d9fc',3.239,(x,31.41,B+.243))
    s.group(ROOFS[2])
    s.floor('原岩穹顶',41.32,22.735,83.631,51.796,B+10.938,'schist',1.656)
    for j in range(91):
        u,v=s.r(41.536,81.179),s.r(23.343,51.328)
        s.rock('山腹岩壁',(u,v,B+10.194),(3.477,3.281,s.r(1.069,3.826)),'schist',10,.187)
        s.rock('峭壁',(u,v,B+14.812),(5.157,5.687,s.r(6.771,11.719)),'schist',9,.293)


def survey(s,low,high,top,return_way):
    tx,ty=TX,TY
    h=H+.027
    u=37.871
    x=48.489
    c=24.227
    route=[*ROAD,*low[1:],*high,(18,24.781,H),(c,24.781,H),(c,28.507,h),(21.181,28.507,h),
             (21.181,36.118,h),(c,36.118,h)]
    tower_approach=[(18,0,B),(tx,0,B),*top]
    wallroute=[(18,0,B),(-34.976,0,B),(-47.916,0,B)]
    sidegate=[(18,0,B),(-34.976,0,B),(-34.976,6.737,B),*return_way[::-1],(-13.184,6.737,0)]
    billet=[(25,-2.529,B),(29.871,0,B),(u,0,B),(u,4.123,B+.044),(38.784,4.123,B+.044),(38.784,6.735,B+.044)]
    refuge=[(25,-2.529,B),(29.871,0,B),(u,0,B),(42,.317,B),(x,.317,B),(x,13.596,B+.028),
            (x,23.621,B+.016),(x,24.166,B),(x,24.468,B+.139),(x,37.736,B+.139),(63.762,37.736,B+.139)]
    s.setup('长墙走道中心线与东西坐标零点的交点投至谷底。北为 +Y。谷底 0、墙头 8.64、内院 12.96、议事厅 17.28、塔顶 31.68 m。',
        [-66,-73,86,55],route,
        [('峡口','land',[-66,-73,86,55]),('涧水','water',[-37.7,-73,-34.3,55]),
          ('跨谷墙','wall',[-65,-2.36,3.917,2.36]),('长斜桥','road',[21.774,-50,28.226,-11]),
          ('山门','wall',[18.12,-14.615,31.88,-9.26]),('下阶','ramp',[15.12,2.841,20.88,12.42]),
          ('中庭','court',[13.864,12.42,35.584,23.8]),('上阶','ramp',[15.12,14.6,20.88,23.8]),
          ('殿前','court',[13.864,23.8,35.584,26.129]),('议厅','floor',[14.574,26.129,33.883,38.17]),
          ('营舍','floor',[31.521,2.21,44.219,11.63]),('山廊','road',[45.56,4.01,51.46,23.4]),
          ('避难所','quarry',[42.66,23.42,81.616,49.74])],
        [('谷口',(-11,-66,0),'向右取斜桥，左边小路抵涵洞外岸。'),('桥头',(25,-50,0),'桥洞内的道路与桥面互不相通。'),
         ('外门',(25,-11.843,B),'双扇全开，保持直行到下院。'),('西路口',(18,0,B),'沿墙向西或往北上阶。'),
         ('歇台',(18,13.39,M),'转身能看见下院道路与桥头。'),('议事厅',(c,26.129,H),'进门后从长案西侧走到北端。')],
        [('涧口',(-36,-2.377,.122)),('内墙阶',(-27,6.737,5.184)),('斜桥孔',(25,-29,.061)),
          ('门墩',(29.614,-12.165,B)),('塔顶',(tx,ty,T)),('营床',(34.235,9.62,B+.617)),
          ('主厅壁炉',(c,37.409,H+.827)),('连廊',(45.537,13.487,B+.018)),('洞厅',(58.385,37.736,B+.139))],
        [('拱下看横路',(15.226,-29,1.672),(39.726,-29,1.621),True),
         ('桥墩遮挡',(18.121,-19.863,1.416),(31.793,-19.879,1.413),False),
         ('门里见阶',(25,-16.77,B+1.652),(25,-1.23,B+1.541),True),
         ('室外见木案',(c,24.611,H+1.741),(c,31.537,H+1.512),True),
         ('长墙不透',(1.001,-7.128,3.823),(1.001,8.635,3.821),False),
         ('山廊贯通洞口',(x,12.141,B+1.711),(x,33.754,B+1.634),True)])
    s.cameras(((-13.053,-79.914,6.824),(-.531,-8.513,12.113),23),
        ((tx-3.944,ty-3.117,T+3.116),(-7.341,-8.721,6.435),16),
        ((-40.186,-15.672,1.296),(-19.188,-.336,4.427),17),
        ((41.037,-38.84,1.997),(19.471,-20.244,5.978),16),
        ((-44.871,-86.391,113.795),(5.13,-6.53,7.161),23))
    s.add_cameras([
        ('culvert','溪岸近看水口',(-31.826,-9.756,1.279),(-36.226,-2.357,1.489),19),
        ('gate','上坡抵达主门',(26.63,-21.364,8.733),(24.316,-11.747,11.774),17),
        ('walk','长墙朝东',(-32.763,.756,B+1.65),(12.412,1.762,B+6.178),23),
        ('court','院中上望',(22.413,-4.074,B+1.681),(21.124,13.87,B+9.462),14),
        ('quarters','营房内回望',(38.535,10.173,B+1.829),(37.718,2.128,B+1.369),16),
        ('hall','进门望向壁炉',(24.072,27.127,H+1.809),(24.148,36.926,H+2.456),15),
        ('return','炉前回看',(25.142,36.679,H+1.835),(23.573,26.379,H+2.12),16),
        ('passage','贴山三拱',(49.456,4.623,B+1.694),(47.563,19.428,B+2.319),18),
        ('refuge','洞内看山廊',(59.22,39.711,B+2.232),(49.629,33.873,B+1.964),16)])
    s.structure('涧门角堡',
        [('vale','峡口、斜桥和水门','outdoor',[-66,-100,-3,87,58,132],'front side wide overhead gate culvert',
          '斜桥有独立的桥下横路，水流穿过长墙底部的小涵洞，墙后另有一架回梯。'),
         ('bailey','下院与上层阶庭','outdoor',[1.342,-14.486,B-.29,52.429,41.366,32.285],'court',
          '大门两侧有成对半圆墩。向西出长墙，中间转身登两段石阶，东侧分别进营舍和山廊。'),
         ('tower','角塔和旋梯','transition',[tx-4.78,ty-4.956,B-.128,tx+4.78,ty+4.656,T+3.4],'reverse',
          '环绕塔芯四整圈，共一百二十八级石阶。最后半圈到达挑出塔身的垛顶。'),
         ('curtain','长墙和内侧回梯','outdoor',[-65.132,-2.49,-.228,4.63,8.162,12.418],'walk',
          '横向走道越过涧水，内侧支路从转台下五十级至溪东岸。'),
         ('billet','六床营舍','indoor',[31.11,1.81,B-.142,44.679,11.995,B+7.583],'quarters',
          '室内有三道侧窗，六张窄木床，床尾木凳和三只包铁木箱。'),
         ('hall','上院议事厅','indoor',[14.121,25.674,H-.15,34.33,38.725,H+13.979],'hall return',
          '三道扁石拱撑住大跨屋架。西面三扇深窗引入天光，尽头石炉和长案共线。'),
         ('aisle','山壁连廊','transition',[45.11,3.41,B-.152,52.306,23.873,B+6.979],'passage',
          '三道侧拱对着内院，顶板随山止于北门，尽头是避难所的券洞。'),
         ('cavern','避难窟','indoor',[41.91,22.984,B-.244,82.476,51.326,B+11.172],'refuge',
          '三组排架、九张卧席、岩柱、木桶和贯入侧腹的折角栈道，出入口与廊道在同一轴线。')],
        [('外门口','vale','bailey',(25,-11.843,B+.021),'Y',3.863,4.002,3.24),
         ('墙头接缝','bailey','curtain',(3.376,0,B),'X',2.681,2.41,.744),
         ('塔门','bailey','tower',(tx,ty-4.089,B),'Y',1.71,2.188,.959),
         ('营舍门','bailey','billet',(u,2.187,B+.042),'Y',1.614,2.287,.938),
         ('厅门','bailey','hall',(c,26.129,h),'Y',2.586,3.391,.992),
         ('连廊南口','bailey','aisle',(x,4.127,B+.027),'Y',3.734,3.263,.744),
         ('洞厅券门','aisle','cavern',(x,23.527,B+.027),'Y',2.406,2.634,1.417)],
        [('岔路',(-11,-66,0),.648),('桥下',(25,-29,.012),.692),('下院',(18,0,B),.871),
         ('长墙',(-34.976,0,B),.781),('塔顶',top[-5],.662),('营房内',(38.784,6.735,B+.044),.678),
         ('歇脚坪',(18,13.384,M),.728),('长案西',(21.181,32.482,h),.739),
         ('廊道',(x,13.596,B+.028),.761),('栈桥',(58.355,37.736,B+.139),.644)],
        [('长墙西巡',wallroute),('下回梯至溪东',sidegate),('塔内旋梯',tower_approach),('营房',billet),
         ('连廊入洞',refuge),('水口外岸',[(-11,-66,0),(-23,-32,0),(-30,-8,0),(-32.477,-4.283,0)]),
         ('石拱下横穿',[(4,-61,0),(4,-37.275,0),(6,-29,.012),(44,-29,.012)])],
        ROOFS,['桥下横路和桥面相交在不同标高。水口只至外岸，不穿栅格或涉水。',
            '塔顶保留半环楼面，另一半通往下层。营房的陈设作为轮值宿舍，避难窟的草席供临时起居。'])
    s.layout['districts']=[dict(name='峡口关防',rooms=['vale','curtain','tower']),
        dict(name='角堡上下院',rooms=['bailey','hall','billet']),dict(name='山腹后路',rooms=['aisle','cavern'])]
    s.layout['footprints']=[
        dict(points=[(25+26.722*cos(t),15+26.722*sin(t),B) for t in loop(72)],fill='stone'),
        dict(points=[(tx+4.625*cos(t),ty+4.625*sin(t),T) for t in loop(32)],fill='wall'),
        dict(points=[(-11,-66,0),(4,-61,0),(20,-55,0),(25,-50,0)],fill='road',width=4.85),
        dict(points=[(6,-29,0),(44,-29,0)],fill='road',width=3.758),
        dict(points=[(u,v,B) for u,v in [(38.81,-1.28),(53.971,-1.28),(53.971,23.516),(45.64,23.516)]],fill='court'),
        dict(points=return_way,fill='ramp',width=2.267)]
    # Zone fills under the lines identify separate buildings at the same elevation.
    for z,p,q,u,v,fill in [(M,13.864,12.42,35.584,23.8,'court'),(H,13.864,23.8,35.584,26.129,'court'),
        (B,31.52,2.187,44.229,11.64,'roof'),(B,45.53,4,51.97,23.52,'deck'),(H,14.57,26.13,33.88,38.17,'roof'),
        (B,18.87,-14.28,31.13,-9.91,'wall')]:
        s.layout['footprints'].append(dict(points=[(p,q,z),(u,q,z),(u,v,z),(p,v,z)],fill=fill))


def build(s:Stage):
    pigments()
    RECIPES.update({
        'flax25':('暗绛麻织','492625','963e2e',.38,.912,0,.024),
        'ochre25':('金棕织带','8d5c30','dab769',.31,.872,0,.011),
        'ceramic25':('灰釉瓷','576563','9ca499',.218,.331,.128,.014),
        'fir25':('铁杉','13241d','324736',1.823,.826,0,.016),
        'juniper25':('杜松新枝','2b3826','6f7641',1.449,.813,0,.017),
        'rut':('辙间湿土','453225','716451',.371,.646,0,.035),
        'pathsoil':('混砂土路','513e2c','938576',.737,.864,0,.051),
        'moor':('湿草甸','29372d','71804b',2.465,.883,0,.078),
        'flint':('燧石','404144','7c807b',.751,.783,0,.022),
        'schist':('峡谷片岩','192329','596560',1.824,.795,.007,.164),
        'shingle':('岸底碎石','3a4336','716b54',.371,.842,0,.073),
        'marl':('泥灰岩','535754','a19b86',.591,.781,0,.021),
        'mortar':('炭灰勾缝','232525','454c49',.752,.718,0,.017)})
    landscape(s)
    causeway(s)
    return_way=wall(s)
    low,high=gatehouse(s)
    top=tower(s)
    council(s)
    quarters(s)
    shelter(s)
    basin(s)
    stewardship(s)
    plinths(s)
    vault(s)
    sedge(s)
    striations(s,{'坡石','岸岩','山腹岩壁','峭壁','钟乳岩柱'},.112)
    finish(s,'gorge')
    haze(s)
    from surfaces import sky
    sky(s,'b3c4cf','647d91')
    for ob in s.scene.objects:
        if ob.type=='LIGHT' and '窗洞反光' in ob.name:ob.visible_glossy=False
    s.daylight((-5.821,-6.78,7.145),4.981,.891,'fff4d6','cee1fa',6.031)
    survey(s,low,high,top,return_way)

"""Measured reusable construction details for multi-building film locations."""
from math import sin,cos,pi,tau,atan2,sqrt,hypot,ceil
from collections import defaultdict
from mathutils import Vector
from blocks import sides, loop
from dressing import lathe, leaves, crock, table
from palette import RECIPES, material, rgb


def pigments():
    RECIPES.update({
        'limestone': ('暖色雕石','99896f','dfd2ba',.59,.78,0,.014),
        'shell': ('贝灰细砂岩','b4a68b','eee0c7',.69,.68,0,.006),
        'pearl': ('雾白石','909392','d6d4cc',1.1,.8,0,.009),
        'ashlar': ('青灰粗切石','50595b','8a8983',.75,.77,0,.012),
        'ash': ('粉砂灰岩','606562','969889',.62,.71,0,.027),
        'umber': ('褐砂岩','514134','9b8566',.89,.76,0,.024),
        'laurel': ('铜绿屋面','224b4a','60928b',.34,.38,.41,.008),
        'gilt': ('陈金','815622','dcb571',.52,.34,.63,.004),
        'bronze': ('烟铜','50371e','ac7c41',.43,.38,.62,.009),
        'sandwood': ('浅黄木','95643b','d7b076',.29,.62,0,.003),
        'forest': ('深林','163229','314c36',.47,.82,0,.018),
        'copperleaf': ('红枫','8d321b','c5752f',.134,.76,0,.002),
        'slab': ('石灰岩铺地','81735e','c9baa2',.76,.65,0,.011),
        'weave': ('茅草脊','7d4e23','d9a655',.179,.94,0,.022),
        'cave': ('矿脉','1b2429','576166',1.52,.67,.14,.054),
        'chiseled': ('凿光青黑岩','27333c','646969',.45,.459,.28,.007),
        'nebula': ('冷光砂玻璃','425861','869b9e',.31,.24,.19,.0004),
        'ivory': ('素麻布','b9a88e','faf0d9',.074,.84,0,.0017),
        'storm': ('冷灰瓦','2b3038','505962',.48,.61,0,.009),
        'bluecloth': ('雨青染织','3f5154','819094',.053,.88,0,.0018),
        'bookred': ('褐红书革','4e1c15','8e4931',.091,.53,0,.0021),
        'mist': ('瀑面','c1d6d6','efebe1',.487,.38,0,.05),
    })


class Kit:
    """Combine small, like-material repeated components, keeping separate building collections."""
    def __init__(self,s,label):
        self.s=s
        self.label=label
        self.geom=defaultdict(lambda:([],[]))

    def poly(self,mat,verts,faces):
        vs,fs=self.geom[mat]
        index=len(vs)
        vs.extend(verts)
        fs.extend(tuple(i+index for i in face) for face in faces)

    def box(self,p,size,mat='stone',yaw=0):
        x,y,z=p
        a,b,c=[w*.5 for w in size]
        cc,ss=cos(yaw),sin(yaw)
        self.poly(mat,[(x+u*cc-v*ss,y+u*ss+v*cc,z+h) for h in [-c,c]
                  for u,v in [(-a,-b),(a,-b),(a,b),(-a,b)]],sides(4))

    def beam(self,p,q,w,t,mat='wood'):
        p,q=Vector(p),Vector(q)
        f=(q-p).normalized()
        g=Vector((-f.y,f.x,0))
        if g.length<.001:g=Vector((1,0,0))
        g.normalize()
        h=f.cross(g)
        self.poly(mat,[v+g*(w*i/2)+h*(t*j/2) for v in (p,q) for i,j in
                       [(-1,-1),(1,-1),(1,1),(-1,1)]],sides(4))

    def rod(self,p,q,r,mat='wood',n=8,r2=None):
        a,b=Vector(p),Vector(q)
        f=(b-a).normalized()
        g=f.orthogonal().normalized()
        h=f.cross(g)
        self.poly(mat,[v+radius*(cos(t)*g+sin(t)*h) for v,radius in [(a,r),(b,r if r2 is None else r2)]
                       for t in loop(n)],sides(n))

    def strip(self,points,w,h,mat='wood',up=(0,0,1)):
        for a,b in zip(points,points[1:]):
            self.beam(a,b,w,h,mat)

    def finish(self,bevel=0,small=False):
        parts=[]
        for m,(verts,faces) in self.geom.items():
            if verts:
                obj=self.s.mesh(self.label,verts,faces,m,bevel=bevel)
                if small:obj['微细叶面']=True
                parts.append(obj)
        self.geom.clear()
        return parts


def station(x,y,yaw=0):
    a,b=cos(yaw),sin(yaw)
    def at(u,v,z):return (x+a*u-b*v,y+a*v+b*u,z)
    return at


def surface(s,label,rect,top,depth=.25,mat='slab',w=1.12,d=.781,choices=None):
    x,y,u,v=rect
    s.floor(label+'基底',x,y,u,v,top-.074,mat,depth)
    kit=Kit(s,label+'面砖')
    count=max(1,round((v-y)/d))
    for j in range(count):
        t=(v-y)/count
        left=x
        while left< u-.012:
            step=min(u-left,w*(.46 if left==x and j%2 else s.r(.818,1.204)))
            if u-left-step<w*.28:step=u-left
            kit.box((left+step*.5,y+(j+.5)*t,top-.043+s.r(-.003,.003)),
                    (step-.013,t-.012,.086),s.rnd.choice(choices) if choices else mat)
            left+=step
    kit.finish(.006 if count<17 else 0)


def stairs(s,label,p,q,width,steps,mat='stone',edge=None,rail=False):
    """A flush top landing and a stair composed of physical treads. Return the centre-line elevations."""
    x,y,z=p
    a,b,c=q
    length=hypot(a-x,b-y)
    yaw=atan2(b-y,a-x)
    at=station(x,y,yaw)
    pitch=length/steps
    rise=(c-z)/steps
    assert 0<rise<=.185 and pitch>.252
    route=[p]
    for i in range(steps):
        t=z+rise*(i+1)
        s.box(label+' · 踏步',at((i+.5)*pitch,0,(z+t-.21)*.5),(pitch+.002,width,t-z+.21),mat,.012,yaw)
        s.box(label+' · 鼻口',at(i*pitch+.032,0,t-.035),(.083,width+.018,.068),edge or mat,.009,yaw)
        route.append(at((i+.5)*pitch,0,t))
    for sign in [-1,1]:
        d=sign*(width*.5+.113)
        if edge:
            s.beam(label+' · 夹道压石',at(-.05,d,z+.165),at(length+.05,d,c+.165),.31,.319,edge,.012)
        if rail:
            n=max(2,round(length/1.48))
            s.beam(label+' · 扶栏',at(0,d,z+1.07),at(length,d,c+1.07),.103,.117,rail,.014)
            for i in range(n+1):
                h=(c-z)*i/n
                s.box(label+' · 立柱',at(length*i/n,d,z+h+.48),(.175,.175,1.26),rail,.013,yaw)
    return [*route,q]


def balustrade(s,name,points,body='limestone',trim='shell',h=1.057):
    a=Kit(s,name)
    for start,end in zip(points,points[1:]):
        p,q=Vector(start),Vector(end)
        al=atan2(q.y-p.y,q.x-p.x)
        n=max(1,round((q-p).length/.47))
        for z,w,t in [(.122,.223,.244),(h-.08,.244,.15),(h,.279,.056)]:
            a.beam(p+Vector((0,0,z)),q+Vector((0,0,z)),w,t,trim if z>.4 else body)
        for j in range(n):
            x,y,z=p+(q-p)*(j/n)
            a.box((x,y,z+h*.5),(.105,.143,h),body,al)
            for dh in (.286,h-.202):
                a.box((x,y,z+dh),(.201,.177,.103),trim,al)
    a.finish(.006)


def ring_wall(s,label,x,y,r,z,h,depth,a,b,mat,n=24):
    hpts=[(x+sin(t)*rr,y-cos(t)*rr,z+zz) for i in range(n+1) for t in [a+(b-a)*i/n]
           for rr,zz in [(r+depth*.5,0),(r+depth*.5,h),(r-depth*.5,h),(r-depth*.5,0)]]
    return s.mesh(label,hpts,sides(4,n+1),mat,bevel=.009)


def pier(s,x,y,z,h,r,mat='limestone',trim='shell',n=12):
    s.box('方础',(x,y,z+.081),(2.91*r,2.91*r,.164),trim,.014)
    lathe(s,'柱身 · 柱帽',(x,y,z),[(1.32*r,.15),(1.37*r,.209),(1.25*r,.27),
        (1.25*r,.37),(1.09*r,.44),(r,.5),(.904*r,h-.52),(.961*r,h-.389),
        (1.207*r,h-.337),(1.34*r,h-.179),(1.316*r,h-.122)],mat,n)
    s.box('柱顶方垫',(x,y,z+h-.064),(2.992*r,2.992*r,.14),trim,.012)
    for v in [.394,h-.426]:
        s.hoop('柱环',(x,y,z+v),r*.869,r*1.28,.071,trim,n=n)


def gathered_roof(s,name,x,y,z,rx,ry,rise,n=8,mat='laurel',ribs='gilt',phase=pi/8):
    """A flared polygonal cap with raised eaves, folded seams and a timber soffit."""
    verts=[]
    rings=[(1.,.047),(.914,.018),(.751,.069),(.525,.24),(.256,.531),(.082,.806),(.028,.997)]
    def pt(i,scale,level,extra=0):
        t=phase+i*tau/n
        return (x+rx*scale*cos(t),y+ry*scale*sin(t),z+rise*level+extra)
    for off in [0,-.128]:
        verts.extend(pt(i,r,h,off) for r,h in rings for i in range(n))
    span=len(rings)*n
    faces=sides(n,len(rings),False)
    faces=faces+[tuple(j+span for j in reversed(f)) for f in faces]+[
        (j,j+span,(j+1)%n+span,(j+1)%n) for j in range(n)]+[tuple(range(span-n,span))]
    s.mesh(name,verts,faces,mat,bevel=.009)
    kit=Kit(s,name+' · 飞檐与铜肋')
    for i in range(n):
        for j in range(len(rings)-1):
            kit.rod(pt(i,*rings[j],.025),pt(i,*rings[j+1],.025),.051,ribs)
        kit.beam(pt(i,1,.047,-.13),pt(i+1,1,.047,-.13),.124,.187,'wood')
        for scale in [.343,.584,.797,.927]:
            lev=next((ha+(scale-ra)*(hb-ha)/(rb-ra) for (ra,ha),(rb,hb) in zip(rings,rings[1:])
                      if rb<=scale<ra),.03)
            kit.rod(pt(i,scale,lev,.006),pt(i+1,scale,lev,.006),.026,mat,7)
    kit.finish()
    s.post('顶尖',x,y,z+rise-.164,z+rise+.958,.162,ribs,r2=.022,n=n)


def pitched_roof(s,x,y,z,w,d,rise,mat='storm',trim='beam',gable='pearl',yaw=0,deep=False):
    """East-west main ridge, weathering courses, ridge beam and actual trussed underside."""
    at=station(x,y,yaw)
    box=Kit(s,'双坡 · 屋瓦与檐木')
    for sign in [-1,1]:
        for j in range(3):
            lo=-w/2+j*w/3
            box.beam(at(lo+w/6,sign*d*.5,z),at(lo+w/6,0,z+rise),w/3+.004,.21,mat)
        box.beam(at(-w/2,sign*d/2,z-.055),at(w/2,sign*d/2,z-.055),.174,.277,trim)
        n=max(6,ceil(d*.5/.287))
        for j in range(1,n):
            a=(1-j/n)*d/2
            box.beam(at(-w/2,sign*a,z+rise*j/n+.14),at(w/2,sign*a,z+rise*j/n+.14),
                     .075,.063,mat if j%5 else trim)
        k=max(3,ceil(w/(.88 if deep else 1.7)))
        for j in range(k):
            a=-w/2+(j+.5)*w/k
            box.beam(at(a,sign*d*.5,z-.165),at(a,0,z+rise-.164),.129,.213,trim)
        if gable:
            for e in [sign]:
                pts=[at(e*(w*.5-.431)+dx,dy,z+dz) for dx in [-.131,.131] for dy,dz in [
                    (-d/2+.384,-.152),(d/2-.384,-.152),(0,rise-.099)]]
                box.poly(gable,pts,sides(3))
        for e in [-1,1]:
            box.beam(at(sign*(w/2-.16),e*d/2,z+.062),at(sign*(w/2-.16),0,z+rise+.076),.218,.172,trim)
    box.beam(at(-w/2-.135,0,z+rise+.13),at(w/2+.135,0,z+rise+.13),.246,.21,trim)
    box.finish(.006)


def hearth(s,x,y,z,w=1.676,stone='ashlar',lit=True):
    for d in [-1,1]:
        s.box('壁炉石垛',(x+d*(w/2-.166),y,z+.47),(.333,.77,.95),stone)
    s.box('炉后石',(x,y+.353,z+.55),(w,.174,1.12),'rock')
    s.box('壁炉楣',(x,y,z+1.077),(w+.282,.968,.277),stone,.023)
    s.box('集烟罩',(x,y+.025,z+1.702),(w*.78,.707,1.006),stone,.042)
    s.box('落灰槽',(x,y-.144,z+.066),(w+.163,.934,.14),'basalt')
    if lit:
        from dressing import coals
        coals(s,x,y-.079,z+.165,w*.447,.344)
        s.lamp('炉光',(x,y-.394,z+.469),19,'ff9745',.24)


def bed(s,x,y,z,w=1.639,d=2.371,wood='wood',cover='bluecloth'):
    table(s,'床架',x,y,z,w,d,.388,wood,leg=.133)
    s.box('床头',(x,y+d*.46,z+.554),(w+.116,.12,1.102),wood,.023)
    s.box('床垫',(x,y,z+.464),(w-.061,d-.092,.189),'ivory',.073)
    s.box('床枕',(x,y+d*.29,z+.621),(.731*w,.432,.185),'ivory',.081)
    for sign in [-1,1]:
        s.post('床柱',x+sign*w*.5,y+d*.46,z,z+1.12,.091,wood,n=12)
        s.rock('床头木球',(x+sign*w*.5,y+d*.46,z+1.139),(.133,.133,.145),wood,12,.045)
    verts,faces=[],[]
    for i in range(29):
        t=i/28
        for j in range(41):
            u=(j-20)*.05
            xx=max(-.904,min(.904,u*1.164))
            roll=max(0,abs(u)-.774)
            zz=.596-.254*roll-.257*(roll/.226)**1.25+.019*sin(i*1.286+j*.432)+.013*cos(2.23*j)
            verts.append((x+w*.51*xx+.14*w*roll*(1 if u>0 else -1),y+(t*.678-.543)*d,z+zz))
            q=i*41+j
            if i*j:faces.append((q-42,q-41,q,q-1))
    s.mesh('床面织物',verts,faces,cover,smooth=True)


def books(s,p,q,z,tiers=5,height=.399):
    """A shelf with real book blocks placed along an arbitrary wall."""
    dx,dy=q[0]-p[0],q[1]-p[1]
    length=hypot(dx,dy)
    yaw=atan2(dy,dx)
    at=station(p[0],p[1],yaw)
    n=ceil(length/1.11)
    b=Kit(s,'柜身与藏书')
    for i in range(n+1):
        b.box(at(length*i/n,0,z+tiers*height/2),(.061,.423,tiers*height+.147),'wood',yaw)
    for j in range(tiers+1):
        b.box(at(length/2,0,z+j*height),(length+.102,.448,.067),'wood',yaw)
        if j==tiers:break
        for i in range(n):
            u=length*i/n+.053
            while u<(i+1)*length/n-.128:
                if s.r(0,1)<.083:
                    u+=.141
                    continue
                t=s.r(.039,.089)
                h=height*s.r(.574,.881)
                c=s.rnd.choice(['bookred','bark','cedar','char','bronze','forest'])
                b.box(at(u+t*.5,.009,z+j*height+.0315+h/2),(t,.316,h),c,yaw)
                for dh in [.073,h-.027]:
                    b.box(at(u+t*.5,.009,z+.0315+j*height+dh),(t+.003,.327,.009),'gilt',yaw)
                u+=t+.006
    b.finish()


def surroundings(s,x,y,w,d,z,high,mat='ashlar',count=43):
    """Layered enclosing landscape with irregular talus faces and far summits."""
    for j in range(4):
        pts=[]
        faces=[]
        m=count*5
        for k in range(12):
            v=k/11
            for i in range(m):
                a=i*tau/m
                r=.97+.264*j+v*.394+.06*sin(a*5+v+j*2)+.031*sin(a*9-2*v)
                t=1-abs(v-.69)/.69
                peak=high*(.43+.29*j+.23*sin(3*a+j+2)+.112*cos(8*a-j)+.051*cos(19*a+j*5))
                b=z-2.347+peak*(max(0,t)**.78)+s.r(-.033,.033)*high
                pts.append((x+w*r*cos(a),y+d*r*sin(a),b))
                if k:
                    u=(k-1)*m+i
                    e=(k-1)*m+(i+1)%m
                    faces.append((u,u+m,e+m,e))
        s.mesh('地平山谷',pts,faces,[mat,'ash','rock','slate'][j],smooth=False)

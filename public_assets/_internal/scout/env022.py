"""金叶栖庭 · 五株主树的环形悬居、双旋梯、四道索桥、树厅、林哨和钟台。"""
from math import sin,cos,pi,tau,hypot,atan2,sqrt
from mathutils import Vector
from blocks import Stage,loop,sides
from settlement import Kit,pigments,station,bed,gathered_roof,ring_wall,books,surface
from palette import material,rgb,RECIPES
from dressing import canopy,leaves,lathe,table,crock,basket,oil_lamp
from surfaces import finish
from landscape import crowns, striations
import woodland22 as woodlands

H=8.4
HIGH=10.395
A=pi/4
LIDS=['揭顶 · 东西起居室','揭顶 · 中央大厅','揭顶 · 钟台与抄录所','揭顶 · 林口门亭','树冠 · 揭顶时隐藏']
BASE=['东','西']


def radial(p,r,t,z):
    return (p[0]+r*cos(t),p[1]+r*sin(t),z)


def sector(k,p,ra,rb,a,b,z,depth,mat='cedar'):
    # Concentric tapered planks with matching radial ends.
    k.poly(mat,[radial(p,r,t,v) for v in [z-depth,z] for r,t in
              [(ra,a),(rb,a),(rb,b),(ra,b)]],sides(4))


def arcroute(p,r,a,b,h,n=12):
    return [radial(p,r,a+(b-a)*i/n,h) for i in range(n+1)]


def leaf(k,at,width,h,axis):
    for s in [-1,1]:
        def line(t,d,z):
            return at(s*width*.5*(1-t**d),0,z+h*t)
        for i in range(10):
            a,b=i*.1,(i+1)*.1
            k.beam(line(a,2.3,0),line(b,2.3,0),.148,.087,'wood')
            k.rod(line(a,1.43,-.073),line(b,1.43,-.073),.028,'sandwood',6)
        for v in [1,2,3]:
            k.rod(line(v*.22,2.3,0),line(v*.22,1.43,-.073),.022,'bronze',6)


def woven(k,a,b,z):
    v=Vector(b)-Vector(a)
    n=2
    for u in [0,1]:
        t=Vector(a)+v*u
        k.rod(t,t+Vector((0,0,1.108)),.07,'wood')
        k.rod(t+Vector((0,0,.976)),t+Vector((0,0,1.121)),.083,'bronze')
    for base,rad,m in [(.107,.064,'wood'),(.985,.029,'gilt'),(1.044,.069,'wood')]:
        d=Vector((0,0,base))
        k.rod(Vector(a)+d,Vector(b)+d,rad,m)
    for u in range(n):
        for sign in [-1,1]:
            pts=[]
            for i in range(6):
                f=i/5
                pts.append(Vector(a)+v*((u+.5+sign*.5*(1-f*f))/n)+Vector((0,0,.117+.887*f)))
            k.strip(pts,.037,.045,'sandwood')


def trunk(s,name,p,r,h,spread):
    x,y=p
    k=Kit(s,'脊皮与外露根盘')
    n=53
    radii=[s.r(.93,1.077) for i in range(n)]
    tiers=[(-.42,1.51),(.17,1.276),(2.473,1.077),(6.7,.995),(10.3,.97),(15,.91),(19,.798)]
    pts=[]
    for j,(z,taper) in enumerate(tiers):
        for i,t in enumerate(loop(n)):
            pts.append(radial(p,r*taper*radii[i]*(1+.026*cos(9*t+j*.4)),t+j*.027,z))
    k.poly('bark',pts,sides(n,len(tiers)))
    for i,t in enumerate(loop(n)):
        if i%2:
            for j in range(len(tiers)-1):
                k.rod(pts[j*n+i],pts[(j+1)*n+i],.039+.013*(i%5),'rind',6)
    for a in loop(11):
        end=radial(p,s.r(1.97,2.67)*r,a,-.085)
        split=radial(p,r*1.57,a+.148,.343)
        k.rod(radial(p,r*.78,a,3.727),split,r*.223,'bark',9,r*.29)
        k.rod(split,end,r*.263,'bark',7,.042)
    k.finish()
    woodlands.bark(s,p,r,tiers,radii)
    s.group(LIDS[4])
    c=Kit(s,'老枝与分杈')
    c.rod((x,y,18.57),(x+.75,y-.93,h),r*.806,'bark',19,r*.1)
    for j,t in enumerate(loop(12)):
        z=s.r(17.9,21.216)
        a=radial(p,spread*.494,t,z+3.491)
        b=radial(p,spread*s.r(.72,1.152),t+.173,z+5.981)
        c.rod((x,y,z-.535),a,r*.31,'bark',10,r*.222)
        c.rod(a,b,r*.238,'bark',9,r*.079)
        for u in [-1,1]:
            start=Vector(a).lerp(Vector(b),s.r(.17,.88))
            end=Vector(b)+Vector((cos(t+.833*u)*3,sin(t+.833*u)*3,s.r(1.2,4)))
            c.rod(start,end,.155,'bark',7,.063)
            s.rock('树冠簇',end,(s.r(2.168,4.125),s.r(2.431,4),s.r(1.861,3.156)),
                   s.rnd.choice(['autumn','leaf','sunleaf']),10,.298)
            sprays=[]
            for q in range(12):
                out=Vector(end)+Vector((s.r(-3,3),s.r(-3,3),s.r(-3,-.8)))
                c.rod(end,out,.061,'rind',6,.012)
                for n in range(22):
                    delta=Vector((s.r(-.694,.694),s.r(-.691,.691),s.r(-.55,.56)))
                    sprays.append((*(out+delta),s.r(.132,.292),s.r(.067,.133)))
            leaves(s,'林叶透光',sprays,'sunleaf' if j%3 else 'autumn')
    c.finish()
    s.group(name)


def platform(s,p,r,z,stem,openings):
    woodlands.braces(s,p,r,z,stem,openings)
    k=Kit(s,'放射龙骨和鱼尾撑')
    for j,t in enumerate(loop(16)):
        k.beam(radial(p,stem*.77,t,z-.51),radial(p,r+.09,t,z-.51),.311,.43,'beam')
        k.beam(radial(p,stem*.8,t,z-4.541),radial(p,r*.847,t,z-.692),.318,.36,'wood')
        for d in [-1,1]:
            k.beam(radial(p,r*.539,t,z-2.276),radial(p,r*.749,t+d*.18,z-.513),.158,.212,'cedar')
        k.beam(radial(p,r-.1,t,z-.422),radial(p,r-.1,t+pi/8,z-.422),.18,.45,'wood')
        k.beam(radial(p,stem*1.11,t,z-3.932),radial(p,stem*1.11,t+pi/8,z-3.932),.36,.447,'bronze')
    for i in range(96):
        a=i*tau/96
        b=a+tau/96
        sector(k,p,stem*.639,r,a,b,z-.049,.244,'wood')
        for j in range(4):
            u=stem*.788+(r-stem*.788)*j/4
            v=stem*.788+(r-stem*.788)*(j+1)/4
            sector(k,p,u+.004,v-.005,a+.00067,b-.00067,z,.065,'cedar' if (i*13+j*7)%8<3 else 'honey')
    k.finish(.0025)
    k=Kit(s,'镂空连叶栏与铜箍')
    for i in range(32):
        a=tau*i/32
        b=tau*(i+1)/32
        if any(abs(atan2(sin((a+b)/2-t),cos((a+b)/2-t)))<opening for t,opening in openings):
            continue
        woven(k,radial(p,r-.147,a,z),radial(p,r-.147,b,z),z)
    k.finish()


def roof(s,p,r,z,rise,r0,phase=0):
    k=Kit(s,'起翘鱼鳞木瓦与八道叶脊')
    n=88
    tiers=14
    def pt(a,t,dz=0):
        v=max(0,1-t)
        edge=.37*cos(a*8-phase)*(.314+.686*v)
        return radial(p,r+(r0-r)*t,a,z+rise*(.52*t+.48*t*t)+edge+dz)
    for i,a in enumerate(loop(n)):
        b=a+tau/n
        pts=[]
        for j in range(tiers):
            u=j/tiers
            v=(j+1)/tiers
            mid=(a+b)*.5
            # Each tile has its own projecting rounded lower lip.
            top=[pt(a,u,.029),pt(mid,u-.017,.033),pt(b,u,.029),pt(b,v),pt(a,v)]
            k.poly('burl' if (i+3*j)%7 else 'honey',
                   [(x,y,h-.075) for x,y,h in top]+top,sides(5))
        k.beam(pt(a,.001,-.173),pt(b,.001,-.173),.199,.322,'wood')
        k.beam(pt(a,0,-.033),pt(b,0,-.033),.219,.074,'bronze')
    for a in loop(16):
        k.strip([pt(a,j/16,.103) for j in range(17)],.152,.165,'sandwood')
        k.strip([pt(a,j/16,-.219) for j in range(17)],.202,.36,'wood')
        k.beam(pt(a,.118,-.29),pt(a+.035,.446,-.262),.116,.2,'bronze')
    k.finish()


def facade(s,p,z,r,h,doors,closed=False,desk=False):
    woodlands.windows(s,p,z,r,h,doors,closed)
    k=Kit(s,'多边窗框与双拱花格')
    for i,a in enumerate(loop(8)):
        length=2*r*sin(pi/8)/cos(pi/8)
        x,y,_=radial(p,r,a,z)
        yaw=a+pi/2
        at=station(x,y,yaw)
        for d in [-1,1]:
            u=d*length*.5
            k.rod(at(u,0,z-.03),at(u,0,z+h+.16),.173,'wood',10)
            k.rod(at(u,0,z+.22),at(u,0,z+.51),.215,'bronze',10)
            k.beam(at(u,0,z+h-1.369),at(u*.41,0,z+h-.211),.151,.169,'wood')
        k.box(at(0,0,z+h-.12),(length,.274,.27),'wood',yaw)
        width=2.18 if closed else 3.144
        pieces=[(-length*.5,-width*.5),(width*.5,length*.5)] if i in doors else [(-length*.5,length*.5)]
        for u,v in pieces:
            count=max(1,round((v-u)/1.712))
            span=(v-u)/count
            for j in range(count):
                q=u+(j+.5)*span
                solid=closed and ((desk and i in (0,1,2,5,6)) or
                         (not desk and i in (1,2,5,6,7)))
                low=h-.127 if solid else (.876 if closed else .581)
                k.box(at(q,0,z+low*.5),(span,.151,low),'cedar' if solid else 'wood',yaw)
                k.box(at(q,.023,z+low),(span+.024,.209,.083),'bronze',yaw)
                for sign in [-1,1]:
                    k.box(at(q+sign*span*.5,0,z+h*.5),(.122,.143,h),'wood',yaw)
                if solid:
                    for index in range(6):
                        k.box(at(q+span*(index-2.5)/6,.078,z+low*.5),(.036,.036,low),'honey',yaw)
                    continue
                if not closed:
                    # Fixed glass behind the openwork. The four diagonal bays remain open for bridges.
                    panel=s.box('透光薄晶窗',at(q,-.046,z+(low+h)*.5),(span-.094,.018,h-low-.087),'glaze',0,yaw)
                    panel.visible_shadow=False
                def get(u,v,l):return at(q+u,v,z+low+.117+l)
                leaf(k,get,span-.115,h-low-.211,yaw)
                for m in range(1,4):
                    c=q+span*(m/4-.5)
                    k.rod(at(c,0,z+low),at(c,0,z+h-.33-abs(m-2)*.565),.021,'sandwood',6)
                k.box(at(q,.018,z+low+.456),(span,.053,.049),'sandwood',yaw)
        if i in doors:
            for sign in [-1,1]:
                u=sign*width*.5
                k.box(at(u,0,z+h/2),(.185,.22,h),'wood',yaw)
                for v in [.114,2.214]:
                    k.box(at(u,0,z+v),(.231,.27,.104),'bronze',yaw)
            def get(u,v,l):return at(u,v,z+2.198+l)
            leaf(k,get,width,h-2.356,yaw)
    k.finish()



def stairway(s,sign):
    p=(sign*20,-5)
    h=H
    n=64
    R=9.17
    delta=1.5*pi/n
    def mir(t):return t if sign>0 else pi-t
    def pt(t,r,z):return radial(p,r,mir(t),z)
    k=Kit(s,'盘梯踏步与梁枋')
    k2=Kit(s,'曲木扶手与菱形细栏')
    line=[pt(-pi-.029,R,0)]
    for i in range(n):
        a=-pi+delta*i
        b=a+delta
        z=h*(i+1)/n
        line.append(pt((a+b)*.5,R,z))
        start,end=sorted([mir(a-.00061),mir(b+.00061)])
        sector(k,p,R-1.141,R+1.141,start,end,z,.161,'honey' if i%4 else 'cedar')
        k.beam(pt(a,R-1.117,z-.053),pt(a,R+1.117,z-.053),.093,.077,'sandwood')
        if i%5==1:
            k.rod(pt(a,R,z-.356),pt(a,R,-.261),.151,'wood',9)
            if i>5:k.beam(pt(a,R,z-1.896),pt(a,R+.977,z-.217),.162,.197,'beam')
        for j,d in enumerate([-1,1]):
            r=R+d*1.047
            k.beam(pt(a,r,z-.381),pt(b,r,z-.25),.248,.322,'beam')
            if i%2==0:
                k2.rod(pt(a,r,z-.211),pt(a,r,z+.994),.066,'wood',8)
            for ht,mat,rad in [(1.037,'wood',.064),(.891,'bronze',.03),(.211,'wood',.044)]:
                k2.rod(pt(a,r,z+ht-.065),pt(b,r,z+ht+.066),rad,mat,9)
            k2.rod(pt(a,r,z+.146),pt(b,r,z+.958),.028,'sandwood',6)
            k2.rod(pt(a,r,z+.821),pt(b,r,z+.269),.028,'sandwood',6)
    # Landing changes direction into a radial connection at the same elevation.
    t=pi/2
    for i in range(6):
        aa=t+i*.044
        bb=aa+.0446
        a,b=sorted([mir(aa),mir(bb)])
        sector(k,p,7.117,R+1.14,a,b,h,.274)
        if i%2==0:woven(k2,pt(aa,R+1.05,h),pt(bb+.044,R+1.05,h),h)
    for edge in [t,t+.264]:
        limit=R-1.057 if edge==t else R+1.054
        k.beam(pt(edge,6.59,h-.304),pt(edge,limit,h-.303),.316,.334,'wood')
        woven(k2,pt(edge,7.026,h),pt(edge,limit,h),h)
    line.extend([pt(t+.119,R,h),pt(t+.119,6.352,h)])
    line.extend(arcroute(p,6.352,mir(t+.119),mir(3*A),h,7)[1:])
    line.extend([pt(3*A,7.191,h)])
    # Intermediate brackets reach the trunk independently of the radial platform beams.
    for j in range(19,63,8):
        a=-pi+j*delta
        current=h*(j+.5)/n
        for side in [-1,1]:
            base=pt(a,1.518,max(.221,current-3.849))
            tip=pt(a+side*.113,R-1.008,current-.483+side*.19)
            k.beam(base,tip,.21,.227,'cedar')
            k.beam(pt(a,5.711,current-1.917),pt(a,R-1.084,current-.467),.212,.123,'wood')
        if j%16==3:
            x,y,_=pt(a,R+1.067,current)
            k.rod((x,y,current+.644),(x,y,current+2.487),.063,'wood',8)
            aa=mir(a)
            k.beam((x,y,current+2.431),pt(a,R+1.621,current+2.431),.073,.073,'bronze')
            x,y,_=pt(a,R+1.557,current)
            woodlands.pendant(k,station(x,y,aa),current+2.446,.644,.128)
    k.finish(.006)
    k2.finish()
    return line


def span(s,p,q,r0,r1,z0,z1,sag,wide):
    a=atan2(q[1]-p[1],q[0]-p[0])
    x,y,_=radial(p,r0,a,z0)
    length=hypot(q[0]-p[0],q[1]-p[1])-r0-r1
    at=station(x,y,a)
    def pt(t,dz=0,u=0):
        return at(length*t,u,z0+(z1-z0)*t-4*sag*t*(1-t)+dz)
    n=round(length/.339)
    k=Kit(s,'悬桥栈板、系绳与吊杆')
    for j in range(n):
        lo=j/n
        hi=(j+1)/n
        mid=(lo+hi)*.5
        k.beam(pt(lo,-.119),pt(hi,-.119),wide,.103,'beam')
        k.box(pt(mid,-.041),(length/n-.016,wide+.038,.086),'honey' if j%4 else 'wood',a)
        for sign in [-1,1]:
            u=sign*(wide*.5-.103)
            for level,rad,mat in [(-.19,.096,'wood'),(.071,.051,'hemp'),(.791,.027,'hemp'),(1.084,.049,'hemp')]:
                k.rod(pt(lo,level,u),pt(hi,level,u),rad,mat,9)
            if j%3==0:k.rod(pt(lo,-.21,u),pt(lo,1.169,u),.052,'wood',7)
            k.rod(pt(lo,.102,u),pt(hi,.814,u),.021,'hemp',5)
            k.rod(pt(lo,.818,u),pt(hi,.119,u),.021,'hemp',5)
            for t in [lo,.5*(lo+hi)]:
                k.rod(pt(t,.014,u),pt(t,1.09,u),.011,'bronze',6)
    for t in [0,1]:
        for sign in [-1,1]:
            u=sign*(wide*.5-.052)
            k.rod(pt(t,-.375,u),pt(t,1.382,u),.107,'wood',9)
            k.rod(pt(t,1.192,u),pt(t,1.419,u),.121,'bronze',9)
    k.finish(.0036)
    woodlands.bridges(s,pt,n,wide)
    return [pt(i/n) for i in range(n+1)]


def quarters(s,d):
    p=x,y=(20*d,-5)
    name=('东' if d==1 else '西')+'楼 · 环形卧房'
    z=H
    s.group(name)
    t=3*A if d==1 else A
    u=pi/2+.127*d
    trunk(s,name,p,1.728,32.6,10)
    platform(s,p,7.249,z,1.728,[(t,.212),(u,.191)])
    facade(s,p,z,4.983,3.291,[3 if d==1 else 1],True)
    from mathutils import Matrix
    keep=set(s.layers[name].objects)
    bed(s,x-d*2.294,y-2.536,z+.01,1.523,2.315,'wood','bluecloth')
    origin=Matrix.Translation((x-d*2.294,y-2.536,z))
    turn=origin @ Matrix.Rotation(pi,4,'Z') @ origin.inverted()
    for node in set(s.layers[name].objects)-keep:
        node.matrix_basis=turn @ node.matrix_basis
    # Short partitions separate the sleeping end from storage around the back.
    s.wall('床尾隔板',(x-d*.71,y-1.17,z),(x-d*.71,y-4.898,z),2.541,.123,'cedar')
    s.wall('床侧围板',(x-d*.713,y-3.908,z),(x-d*3.073,y-3.908,z),2.311,.119,'cedar')
    woodlands.bedspace(s,p,d,z)
    table(s,'窗下小几',x-d*4.315,y+.023,z,.752,1.83,.788,'wood',True)
    crock(s,x-d*4.433,y-.319,z+.791,.133,'lime')
    oil_lamp(s,x-d*4.138,y+.513,z+.792,.719)
    s.box('床前小箱',(x-d*1.937,y-.551,z+.226),(.449,.677,.423),'wood',.025)
    s.box('铜扣箱盖',(x-d*1.936,y-.551,z+.472),(.467,.692,.091),'bronze')
    books(s,(x-1.651,y+4.79),(x+1.638,y+4.79),z,4)
    table(s,'灯案',x+d*3.539,y-.116,z,1.042,2.12,.82,'honey')
    for j in range(3):
        basket(s,x+d*3.453,y+2+j*.53,z,.233,.391)
    for a in loop(8):
        s.beam('内挑梁',radial(p,1.29,a,z+3.916),radial(p,5.45,a,z+3.028),.177,.27,'wood')
    s.lamp('树屋反射光',(x-3.391*d,y-.143,z+2.937),291,'ffdda7',2.6,(x-2.763*d,y-1.129,z+.84))
    s.lamp('门边回光',(x-2.795*d,y+2.73,z+2.442),288,'ffdfad',1.87,(x-2.327*d,y-2.322,z+.737))
    s.lamp('背室柔光',(x+2.483*d,y+.769,z+2.811),162,'ffceb0',1.9,(x+2.971*d,y,z))
    s.group(LIDS[0])
    roof(s,p,6.552,z+3.014,1.995,1.392)
    s.group(('东' if d==1 else '西')+'楼 · 落地盘梯')
    up=stairway(s,d)
    s.group(('东' if d==1 else '西')+'桥 · 前跨')
    bridge=span(s,p,(0,15),7.187,9.499,H,H,.621,2.234)
    return up,bridge


def hub(s):
    p=(0,15)
    name='金叶树厅 · 环座、门廊与枝梁'
    s.group(name)
    trunk(s,name,p,2.398,37.427,12.786)
    platform(s,p,9.586,H,2.398,[(i*A,.163) for i in [1,3,5,7]])
    facade(s,p,H,7.5,4.812,[1,3,5,7])
    woodlands.ring_lights(s,p,H)
    k=Kit(s,'十二边围坐与侧窗坐凳')
    for i,a in enumerate(loop(12)):
        for z,r,w,m in [(.404,3.112,.238,'wood'),(.522,3.143,.672,'honey')]:
            sector(k,p,r-w*.5,r+w*.5,a+.006,a+pi/6-.006,H+z,.107 if z>.5 else .418,m)
        for r in [2.807,3.419]:
            k.beam(radial(p,r,a,H+.495),radial(p,r,a+pi/6,H+.495),.051,.068,'bronze')
    for a in loop(4):
        for i in range(2):
            x,y,_=radial(p,6.784,a,H)
            at=station(x,y,a+pi/2)
            u=(i-.5)*2.513
            k.box(at(u,0,H+.518),(2.381,.627,.116),'cedar',a+pi/2)
            k.box(at(u,-.282,H+.787),(2.408,.087,.733),'wood',a+pi/2)
            for d in [-1,1]:
                k.box(at(u+d*.84,0,H+.237),(.131,.546,.47),'wood',a+pi/2)
    for i,a in enumerate(loop(16)):
        pts=[radial(p,7.5-5.69*j/12,a,H+4.411+2.081*(j/12)**.528) for j in range(13)]
        k.strip(pts,.291,.35,'beam')
        k.strip([(x,y,z-.191) for x,y,z in pts],.106,.064,'bronze')
        if i%2:
            s.lamp('叶拱反光',radial(p,5.17,a,H+4.061),213,'ffda94',2.37,radial(p,4.15,a,H+.25))
    k.finish(.007)
    s.group(LIDS[1])
    roof(s,p,9.086,H+4.283,3.778,1.894)


def rear(s,d):
    p=(20*d,35)
    name='西北 · 钟楼' if d<0 else '东北 · 抄录室'
    s.group(name)
    trunk(s,name,p,1.378,31.946,8.81)
    u=-A if d<0 else -3*A
    platform(s,p,5.882,HIGH,1.378,[(u,.219)])
    if d==1:
        facade(s,p,HIGH,4.323,3.247,[5],True,True)
        table(s,'抄录案',22.826,35,HIGH,1.23,2.815,.814,'wood')
        crock(s,22.391,35.918,HIGH+.821,.167,'lime')
        books(s,(18.591,39.14),(21.383,39.14),HIGH,5)
        s.lamp('壁灯补光',(22.495,35,HIGH+2.99),242,'ffe79d',2.48,(22.62,35,HIGH))
    else:
        for a in loop(8):
            t=a+pi/8
            s.post('钟楼廊柱',*radial(p,4.309,t,HIGH),HIGH+3.841,.139,'wood')
            s.beam('檐下通梁',radial(p,4.309,t,HIGH+3.523),radial(p,4.309,t+A,HIGH+3.523),.204,.261,'wood')
        lathe(s,'报信钟',(-18.988,31.096,HIGH+1.682),
              [(.378,0),(.382,.07),(.303,.121),(.232,.4),(.207,.508),(.041,.612)],'bronze')
        s.post('钟绳',-18.988,31.096,HIGH+2.263,HIGH+3.558,.031,'hemp')
        s.post('钟摆',-18.988,31.096,HIGH+.881,HIGH+1.83,.024,'wood')
        table(s,'瞭望长凳',-20.07,38.21,HIGH,2.857,.53,.478)
    s.group(LIDS[2])
    roof(s,p,5.36,HIGH+(3.332 if d<0 else 2.74),2.743,1.111)
    s.group(('东北' if d==1 else '西北')+' · 上行栈桥')
    return span(s,(0,15),p,9.489,5.811,H,HIGH,.096,2.221)


def layered_forest(s,height):
    """Close the horizon with receding layers of narrow stems, fallen logs and branches."""
    from random import Random
    rng=Random(976)
    r=rng.uniform
    s.group('林下 · 林幕、根际与苔上倒木')
    k=Kit(s,'远景杉木')
    green=Kit(s,'远景枝梢')
    for j in range(238):
        a=j*2.399956
        radius=r(44.6,75.7)
        x=radius*cos(a)
        y=9+radius*sin(a)
        if x<0 and y<-19 and abs(x-.642*y)<12:continue
        z=height(x,y)
        top=(x+r(-1.4,1.4),y+r(-1.14,1.14),z+r(15,37))
        k.rod((x,y,z-.61),top,r(.409,1.1),'bark',10,.16)
        for i in range(6):
            start=Vector((x,y,z)).lerp(Vector(top),r(.34,.85))
            end=start+Vector((r(-4,4),r(-5,5),r(1,5)))
            k.rod(start,end,.187,'rind',6,.027)
            w=r(1.4,3.5)
            # Separate sprays make holes in the skyline and cast small, mottled shadows.
            # Use a separate random stream so the forest edge and clearings stay surveyed.
            twigs=Random(95373+11*j+i)
            a1=twigs.uniform
            tone=['moss','forest','sunleaf','leaf'][i%4]
            for g in range(6):
                theta=g*2.3999+.56*j+i*.75
                tip=end+Vector((cos(theta)*w*.65,sin(theta)*w*.65,a1(-.6,1.24)))
                green.rod(end,tip,.042,'bark',5,.009)
                for h in range(13):
                    b=theta+h*2.399963
                    delta=w*a1(.025,.542)
                    stem=tip+Vector((delta*cos(b),delta*sin(b),a1(-.89,.91)))
                    u=Vector((cos(b),sin(b),a1(-.884,.751)))*a1(.35,1.115)
                    v=Vector((-sin(b),cos(b),a1(-.182,.169)))*a1(.142,.355)
                    c=stem+u*.58
                    green.poly(tone if h%5 else 'leaf',
                         [stem,c-v,c+Vector((0,0,.13)),c+v,stem+u],
                         [(0,1,2),(0,2,3),(1,4,2),(2,4,3)])
    k.finish()
    green.finish(small=True)
    for d in [-1,1]:
        for i in range(38):
            x=d*r(4,22)
            y=r(-38,-16.484)
            if i<6 and abs(x)>7.28:
                canopy(s,x,y,height(x,y)-.06,r(6.41,13.654),.213,'leaf','autumn')
            z=height(x,y)
            s.rock('林下苔石',(x,y,z-.336),(r(.452,1.862),r(.64,2.04),r(.33,1.645)),'moss' if i%3 else 'rock',9,.246)
        for i in range(23):
            x=d*r(12,28)
            y=r(9.423,22.486)
            z=height(x,y)
            s.rock('林下苔石',(x,y,z-.164),(r(.452,1.16),r(.666,1.94),r(.33,.939)),'moss',9,.271)
            if i<6:canopy(s,x,y,z-.063,r(3.12,6.543),.132,'leaf','sunleaf')
    for x,y in [(-14.728,12.32),(11.872,17.212),(0,29.821),(-8.131,25.712)]:
        s.tube('横卧树枝',(x,y,height(x,y)+.266),(x+2.86,y+5.65,height(x+2.86,y+5.65)+.129),.391,'bark',.236,11)
    for y in [-9.3,-5.99]:
        s.lamp('枝下漫反射',(10.761,y,6.322),261,'ffe3b8',3.557,(16.255,-10.3,4.019))
    s.slab('继续南下的林径',[(0,-37.649,-.024),(0,-41.26,-.02),(2.56,-46,-.02),(3.939,-52,.011),(4.068,-61,.266)],
           [4.28,4.261,3.896,3.406,2.762],.319,'road',.008)


def forest_floor(s):
    s.group('林下 · 石径、护栏与草坡')
    def elevation(x,y):
        edge=max(0,hypot(x,y-9)-18.811)*min(1,max(0,(abs(x)-4.166)/5 if y<0 else (y-23.31)/7))
        return -.191+.092*cos(.6*x+.14*y)+.038*sin(x*.811)+min(8,.079*edge)*(1+.414*cos(.22*y))
    s.ground('地形',[-108,-86,108,114],elevation,'moss',139,145)
    surface(s,'门前石路',(-2.198,-37.71,2.216,-9.591),0,.26,'road',1.173,.691,('road','stone','ash'))
    for d in [1,-1]:
        s.slab('分道',[(0,-10.3,-.002),(d*6.3,-10.32,-.002),(d*8.031,-3.483,-.002),
                 (d*10.83,-3.476,-.002),(d*10.83,-5.241,-.002)],3.121,.263,'slab',.006)
        for j in range(10):
            y=-34+j*2.17
            x=d*(2.554+.939*sin(.46*y+.85*d)**2)
            s.post('矮栏柱',x,y,-.253,1.016,.127,'wood',r2=.092,n=8)
            if j:
                for h in [.312,.81]:
                    s.beam('榫卯横栏',(prev,y-2.17,h),(x,y,h+.018),.101,.157,'cedar')
            prev=x
    # Bushes and fallen leaves avoid the ground-level path and loading area.
    for i in range(9):
        group=[]
        for j in range(463):
            x=s.r(-48,48)
            y=s.r(-44,47)
            if abs(x)<3 or (abs(x)<15 and -13<y<-.01) or hypot(abs(x)-20,y+5)<10.76:
                continue
            group.append((x,y,elevation(x,y)-.016))
        s.tufts('林下草丛',group,['grass','leaf','herb'][i%3],s.r(.241,.617),11)
    leaves(s,'路面落叶',[(s.r(-2.1,2.15),s.r(-37,-10),.008,.116,.064) for _ in range(535)],'sunleaf')
    s.group('外围 · 缓坡与林幕')
    for j in range(155):
        x=s.r(-65,65)
        y=s.r(-49,84)
        if (abs(x)<32 and -20<y<47) or (abs(x)<25 and y<=-20) or (x<0 and y<-18 and abs(x-.715*y)<18):continue
        z=elevation(x,y)
        if j%11==0:canopy(s,x,y,z,17.654,.637,'leaf','sunleaf')
        else:s.tree(x,y,z-.16,s.r(14,32),s.r(.35,1.379),['autumn','leaf','sunleaf','forest'][j%4])
    for i,t in enumerate(loop(32)):
        x,y,_=radial((0,10),89,t,0)
        s.rock('远山',(x,y,-4.2),(21,19,s.r(11.7,36.2)),'forest',10,.3)
    layered_forest(s,elevation)
    woodlands.edge(s,elevation)
    s.group('林口 · 八角岗亭')
    p=(-4.682,-9.605)
    s.post('亭石座',*p,-.378,.104,2.334,'ashlar',n=8)
    s.post('岗亭台板',*p,.096,.155,2.301,'honey',n=8)
    s.floor('接道',-4.8,-10.93,-.55,-8.216,.039,'road',.293)
    for i,t in enumerate(loop(8)):
        t+=pi/8
        x,y,_=radial(p,2.09,t,0)
        s.post('岗哨细柱',x,y,.133,2.996,.113,'wood',n=10)
        s.beam('门亭通梁',(x,y,2.832),radial(p,2.09,t+A,2.832),.173,.207,'wood')
        if i!=7:
            s.beam('腰拦',(x,y,1.018),radial(p,2.09,t+A,1.018),.118,.127,'wood')
    k=Kit(s,'门亭 · 联花、矮凳与灯笼')
    for j,a in enumerate(loop(8)):
        if j==7:continue
        for sign in (-1,1):
            k.beam(radial(p,2.098,a+pi/4+sign*pi/8,1.926),radial(p,1.93,a+pi/4,2.827),.073,.101,'cedar')
        if j%2==1:
            u,v,_=radial(p,1.91,a+pi/4,.1)
            woodlands.pendant(k,station(u,v),2.814,.531,.169)
    k.finish()
    table(s,'岗亭值班凳',-5.919,-9.65,.156,.561,1.78,.481)
    s.group(LIDS[3])
    s.lamp('门岗向光',(-4.5,-9.415,2.402),83,'ffda99',1.8,(-4.83,-9.429,.397))
    gathered_roof(s,'岗亭冠顶',*p,2.912,2.713,2.713,2.519,8,'burl','bronze')


def layout(s,e,w,ne,nw):
    hub=(0,15)
    x,y,H0=20,-5,H
    east=(20,-5)
    west=(-20,-5)
    south=arcroute(hub,5.318,-A,-3*A,H,20)
    path=[(0,-30.291,0),(0,-10.3,0),(6.302,-10.32,0),(8.031,-3.483,0),(10.83,-3.476,0),
          *e[0],*e[1][1:],radial(hub,7.5,-A,H),*south,radial(hub,7.5,-3*A,H),
          *reversed(w[1]),*reversed(w[0][:-1]),(-10.83,-3.476,0),(-8.031,-3.483,0),(-7.953,-4.106,0)]
    # A room on either side is reached from the bridge landing via a separate door.
    def bedroom(p,d):
        t=3*A if d==1 else A
        return [radial(p,r,t,H) for r in (6.352,4.984,3.538)]+[(p[0]-d*3.047,-4.461,H),(p[0]-d*3.046,-5.554,H)]
    alto=[*arcroute(hub,5.318,-3*A,-5*A,H),radial(hub,7.5,3*A,H),
          *nw,radial((-20,35),3.351,-A,HIGH),(-17.035,35.386,HIGH)]
    office=[*arcroute(hub,5.318,-A,A,H),radial(hub,7.5,A,H),*ne,radial((20,35),4.324,-3*A,HIGH),
            radial((20,35),2.995,-3*A,HIGH),(17.313,35,HIGH),(17.482,36.219,HIGH)]
    stairs=[e[0],w[0]]
    line=arcroute(hub,5.318,-A,5*A,H,60)
    s.setup('中央树厅主干向南 15 米的地面为原点。地面 0，南楼和会堂 8.4，北楼及钟台 10.395。',
      [-35,-35,35,45],path,
      [('林下','land',[-35,-35,35,45]),('入口石路','road',[-2.18,-35,2.19,-9.61]),('岗亭','floor',[-6.841,-11.76,-2.52,-7.441])],
      [('南口',(0,-30.291,0),'朝北，进入林道。'),('东盘梯',(10.83,-4.736,0),'由西面接入，沿树身转过四分之三圈。'),
       ('东索桥',e[1][0],'西北向直达树厅。'),('西盘梯',(-10.83,-4.736,0),'从树厅返程。'),
       ('北引桥',nw[-1],'西北端接高处观测台。')],
      [('林口岗亭',(-4.682,-9.605,.15)),('树厅围坐',(0,11.879,H+.526)),('东楼卧榻',(17.71,-7.536,H+.641)),
       ('西楼卧榻',(-17.71,-7.536,H+.641)),('信号铜钟',(-18.988,31.096,HIGH+2.041)),('抄录案',(22.826,35,HIGH+.814))],
      [('桥头可望进主厅',radial(hub,9.11,-A,H+1.667),radial(hub,4.493,-A,H+1.667),True),
       ('厅心巨干遮断穿堂视线',(0,10.072,H+1.688),(0,19.531,H+1.688),False),
       ('高处俯视钟台板面',(-16.926,34.639,HIGH+2.27),(-17.172,34.629,HIGH+.023),True),
       ('隔树干看不到东柜',(16.99,-5,H+1.35),(23.217,-5,H+1.35),False)])
    s.cameras(((1.596,-32.552,2.172),(.151,5.881,9.679),19),
              ((-1.492,6.487,H+1.687),(5.168,-9.228,4.789),16),
              ((15.343,-12.914,3.604),(3.2087,6.078,8.5322),18),
              ((-29.279,-46.156,17.131),(-1.9886,7.422,9.8576),21),
              ((0,8.826,70.58),(0,8.826,14.264),14))
    s.add_cameras([
        ('foot','林口看岗亭',(-.236,-10.472,1.497),(-4.493,-9.541,1.687),18),
        ('bridge','东桥朝向树厅',(13.794,1.217,9.861),(5.372,9.581,10.319),24),
        ('hall','围坐与树冠', (4.774,10.11,10.067),(-3.946,13.146,10.786),15),
        ('backhall','向东南门反拍',(-3.21,10.247,10.142),(5.678,9.472,10.433),17),
        ('lodge','东楼卧榻',(17.032,-2.211,9.946),(17.463,-7.853,9.662),17),
        ('backroom','东楼望门',(17.109,-8.384,10.174),(16.629,-1.711,9.834),18),
        ('high','钟台南望',(-17.696,32.437,HIGH+1.711),(-8.338,24.057,H+2.933),18)])
    # Exclude the foreground leaves from this one survey lens, retaining all five roof systems.
    top=next(o for o in s.scene.objects if o.type=='CAMERA' and o.get('id')=='overhead')
    top.data.clip_start=52.08
    s.layout['cameras'][4]['near']=top.data.clip_start
    s.layout['cameras'][4]['hideLayers']=[4]
    s.structure('金叶栖庭',
        [('floor','林地石路与岗亭','outdoor',[-34,-34,-.32,34,40.71,6.12],'front wide overhead foot',
             '南口碎石路旁有岗亭，沿树根之间的石道可达两座盘梯。'),
         ('lifts','东西盘梯与悬桥','transition',[-30.489,-15.486,-.16,30.489,10.728,10.681],'side bridge',
             '两组各 64 级、转过 270 度的盘梯接两座环形门廊，主桥中段下垂约 62 厘米。'),
         ('sleep','东楼与西楼两间树舍','indoor',[-25.419,-10.47,8.311,25.42,.461,13.713],'lodge backroom',
             '两座环树起居室，卧榻朝窗下书桌，入门后绕开活树抵达储物区。'),
         ('hall','中央八角树厅','indoor',[-8.299,6.713,8.362,8.299,23.288,16.79],'hall backhall',
             '中央巨干旁围一圈十二边长凳。四道门对应四条桥，窗下另有八组侧凳。'),
         ('balcony','主厅环廊和上行桥','transition',[-16.31,5.415,8.235,16.31,31.263,14.48],'reverse',
             '外廊围绕整个主厅，北面两桥分别通往钟台和抄录室，二者比厅面高约两米。'),
         ('loft','北侧钟台与抄录所','transition',[-25.918,29.116,10.317,25.918,40.977,16.8],'high',
             '西北楼只有柱子，能望见索桥和厅脊。东北楼里有书架、工作桌和一盏灯。')],
        [('东梯首','floor','lifts',(10.83,-4.613,0),'Y',1.611,2.2,.204),
         ('西梯首','floor','lifts',(-10.83,-4.613,0),'Y',1.611,2.2,.204),
         ('东卧门','lifts','sleep',radial(east,4.984,3*A,H),'X',1.421,2.118,.576),
         ('西卧门','lifts','sleep',radial(west,4.984,A,H),'X',1.421,2.118,.576),
         ('东南厅口','lifts','hall',radial(hub,7.5,-A,H),'Y',1.936,2.34,.606),
         ('西南厅口','lifts','hall',radial(hub,7.5,-3*A,H),'Y',1.936,2.34,.606),
         ('西北厅口','hall','balcony',radial(hub,7.5,3*A,H),'X',1.936,2.34,.606),
         ('东北厅口','hall','balcony',radial(hub,7.5,A,H),'X',1.936,2.34,.606),
         ('钟楼落板','balcony','loft',nw[-1],'X',1.419,2.11,.232),
         ('藏书楼落板','balcony','loft',ne[-1],'X',1.419,2.11,.232)],
        [('林口辨向',(0,-10.3,0),.68),('哨亭值守',(-4.427,-9.626,.155),.548),
         ('东上桥台',e[0][-2],.468),('西上桥台',w[0][-2],.468),
         ('东楼取物',(16.953,-4.461,H),.524),('西楼取物',(-16.953,-4.461,H),.524),
         ('南侧围坐',(0,9.682,H),.699),('东侧回身',(5.318,15,H),.726),
         ('北外廊',radial(hub,8.601,A,H),.466),('西北高台',(-17.035,35.386,HIGH),.514),
         ('东抄录室',(17.313,35,HIGH),.592)],
        [('进入门亭',[(0,-10.3,0),(-1.68,-9.626,.04),(-2.41,-9.626,.155),(-4.427,-9.626,.155)]),
         ('东桥下榻',bedroom(east,1)),('西桥下榻',bedroom(west,-1)),
         ('绕树厅北半圈',line),('上西北钟楼',alto),('上东北抄录所',office)],
        LIDS,['俯视机位使用 52.08 m 近裁切，让镜头越过上层枝叶。网页俯视仅移开树冠，保留屋面。切到揭顶可查看屋内。','揭顶组隐藏了树冠和五座建筑的屋面，主干、楼板、梁、桥和梯都保留。','主桥在厅东南、西南。东北与西北桥要再上行约 2 米。'])
    for r in s.layout['structure']['rooms']:
        if r['key']=='hall':
            r['outlines']=[[radial(hub,7.5/cos(pi/8),a+pi/8,H) for a in loop(8)]]
        if r['key']=='sleep':
            r['outlines']=[[radial(p,4.984/cos(pi/8),a+pi/8,H) for a in loop(8)] for p in (east,west)]
    s.layout['districts']=[
        {'name':'地面门禁','rooms':['floor']},{'name':'双梯与住区','rooms':['lifts','sleep']},
        {'name':'中央议事','rooms':['hall','balcony']},{'name':'高层警戒与书藏','rooms':['loft']}]
    forms=[]
    for p,r,v in [(hub,9.586,2.41),(east,7.249,1.746),(west,7.249,1.746),((20,35),5.88,1.39),((-20,35),5.88,1.39)]:
        for span,style in [(r,'floor'),(r*.777,'roof'),(v,'tree')]:
            forms.append(dict(fill=style,points=arcroute(p,span,0,tau,0,48)))
    for route in [e[1],w[1],nw,ne]:
        forms.append(dict(fill='deck',width=2.278,points=route))
    for i,t in enumerate(stairs):
        forms.append(dict(fill='deck',width=2.361,points=t[:67]))
    s.layout['footprints']=forms


def build(s:Stage):
    pigments()
    RECIPES.update({
        'olive22':('深苔绿','263621','576125',.175,.883,0,.011),
        'fern':('林下蕨','384523','8d9234',.164,.784,0,.006),
        'lichen':('脊皮地衣','44462b','858152',.141,.824,0,.015),
        'greyfern':('灰绿叶','615f41','a39e76',.168,.781,0,.011),
        'greybark':('老木皮','3e392c','827960',.334,.948,0,.054),
        'heather':('碎花','772f45','c58e86',.096,.781,0,.007),
        'sage22':('苔绿寝织','46432a','848364',.044,.942,0,.002),
        'glaze':('烟蜜玻璃','aa8c63','f5dfb6',.93,.18,0,.0002),
        'honey':('蜂蜜木','80522f','bd854b',.198,.534,0,.006),
        'hemp':('黄麻绳','755933','c79c5c',.108,.85,0,.021),
        'burl':('木瓦','594131','957253',.189,.76,0,.017),
        'rind':('树皮裂缝','463e32','746d59',.243,.94,0,.026),
        'sunleaf':('背光金叶','685b23','f4c660',.114,.614,0,.006)})
    forest_floor(s)
    e=quarters(s,1)
    w=quarters(s,-1)
    hub(s)
    ne=rear(s,1)
    nw=rear(s,-1)
    crowns(s,('树冠簇','树冠'),.576)
    striations(s,{'远山','林下苔石'},.065)
    finish(s,'canopy')
    woodlands.weather(s)
    thin=next(node for node in material('glaze').node_tree.nodes if node.type=='BSDF_PRINCIPLED')
    thin.inputs['Transmission Weight'].default_value=.72
    thin.inputs['Alpha'].default_value=.236
    thin.inputs['IOR'].default_value=1.368
    s.daylight((-5.253,-4.81,3.722),6.794,1.115,'ffe1ad','fff0da',4.12)
    layout(s,e,w,ne,nw)

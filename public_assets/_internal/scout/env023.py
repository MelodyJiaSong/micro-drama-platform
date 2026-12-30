"""悬渊石城 · 接山口、二层工匠街、两组柱列、上层会议厅、轨道库和桥下炉房。"""
from math import pi, sin, cos, sqrt, tau, radians
from mathutils import Vector, Matrix
from blocks import Stage, loop, sides
from dressing import lathe,table,crock,basket,oil_lamp,sack,coals
from settlement import Kit,pigments,station,bed,stairs,books,surface,hearth
from landscape import striations, crowns
from surfaces import finish
from palette import RECIPES,material,rgb

HIGH=4.536
FREIGHT=3.78
DEEP=-12.96
LIDS=['揭顶 · 山腹与柱顶梁架','揭顶 · 北殿','揭顶 · 二楼和街廊顶板','揭顶 · 东库','揭顶 · 两座守望室']
MATS=['ashlar','ash','ashlar','chiseled','cave']


def masonry(s,label,a,b,z,h,mat='ashlar',th=.477):
    """End joints alternate on each course. The bearing core is never transparent through masonry joints."""
    x,y=a
    w=b[0]-a[0]
    d=b[1]-a[1]
    L=sqrt(w*w+d*d)
    angle=Vector((w,d)).angle_signed(Vector((1,0)))
    at=station(x,y,angle)
    k=Kit(s,label)
    k.box(at(L/2,0,z+h*.5),(L,th*.958,h),mat,angle)
    count=max(1,round(h/.636))
    for i in range(count):
        low=z+i*h/count
        p=0
        while p<L-.015:
            length=min(s.r(1.046,1.65)*(.46 if i%2 and not p else 1),L-p)
            if L-p-length<.332:length=L-p
            k.box(at(p+.5*length,0,low+h/count/2),(length-.016,th*s.r(1,1.078),h/count-.015),
                  mat if s.r(0,1)<.643 else s.rnd.choice(MATS[:3]),angle)
            p+=length
    k.finish(.012)


def plinth(s,label,p,z,width,depth,h,bevel,mat):
    x,y=p
    a=width*.5
    b=depth*.5
    q=bevel
    ring=[(-a+q,-b),(a-q,-b),(a,-b+q),(a,b-q),(a-q,b),(-a+q,b),(-a,b-q),(-a,-b+q)]
    s.mesh(label,[(x+u,y+v,z+dz) for dz in [0,h] for u,v in ring],sides(8),mat,bevel=.019)


def stepped_gate(s,label,centre,z,width,height,thick,yaw=0):
    at=station(*centre,yaw)
    k=Kit(s,label)
    for sign in [-1,1]:
        for i,m in enumerate(['ashlar','bronze','chiseled','gilt','ash']):
            w=[.375,.071,.276,.087,.156][i]
            extra=sum([.375,.071,.276,.087,.156][:i])+w*.5
            poly=[at(sign*(width*.5+extra),0,z),at(sign*(width*.5+extra),0,z+height*.696),
                  at(sign*(width*.28+extra*.35),0,z+height+extra),at(0,0,z+height+extra)]
            k.strip(poly[1:],thick+i*.093,w,m)
            k.box(at(sign*(width*.5+extra),0,z+height*.35),(w,thick+i*.093,height*.7),m,yaw)
        verts=[at(sign*x,y,z+u) for y in [-thick*.43,thick*.43] for x,u in
               [(width*.5,height*.694),(width*.5+1.077,height*.694),
                (width*.5+1.077,height+1.114),(width*.271,height+1.114),(width*.271,height)]]
        if sign<0:verts=list(reversed(verts))
        k.poly('cave',verts,sides(5))
        k.box(at(sign*(width*.5+.558),0,z+.442),(1.359,thick+1.079,.896),'chiseled',yaw)
        k.box(at(sign*(width*.5+.558),0,z+.856),(1.442,thick+1.159,.14),'bronze',yaw)
    k.finish(.013)


def pier(s,x,y,z,r,h,full=False):
    # Recessed faces, three splayed capitals and gilt fillets are modelled on all eight sides.
    plinth(s,'八角柱基',(x,y),z,r*3.017,r*3.017,.561*r,r*.555,'chiseled')
    for low,high,radius,finish in [
        (.541,.723,1.482,'ashlar'),(.723,.789,1.348,'bronze'),(.789,1.378,1.211,'chiseled'),
        (1.372,1.468,1.261,'gilt'),(1.458,1.628,1.18,'ashlar')]:
        s.post('墩柱束带',x,y,z+low*r,z+high*r,r*radius,finish,n=8,bevel=.018)
    b=z+1.619*r
    c=z+h-2.674*r
    s.post('高柱',x,y,b,c,r,'chiseled',r2=r*.904,n=8,bevel=.023)
    k=Kit(s,'铜嵌竖槽')
    for j,t in enumerate(loop(8)):
        at=station(x,y,t)
        k.beam(at(r*1.007,0,b),at(r*.922,0,c+.08),r*.116,r*.098,'ashlar')
        k.rod(at(r*1.031,0,b),at(r*.936,0,c),r*.014,'bronze',6)
        if j%2:
            k.beam(at(r*.9,0,c+1.07*r),at(r*2.896,0,z+h),r*.621,r*.442,'ashlar')
    k.finish(.009)
    for a,d,v,w,m in [(0,.224,.959,1.073,'ashlar'),(.224,.289,1.081,1.082,'bronze'),
               (.289,.528,1.027,1.043,'chiseled'),(.528,1.939,1.039,1.81,'ashlar'),
               (1.939,2.138,1.891,1.893,'bronze'),(2.138,2.702,1.98,2.072,'chiseled')]:
        s.post('柱头折枋',x,y,c+a*r,c+d*r,r*v,m,r2=w*r,n=8,bevel=.012)
    if full:
        for i in [-1,1]:
            s.beam('通长斜撑',(x,y,c+.682*r),(x-i*3.944,y,z+h),.794,.646,'chiseled')
            s.beam('铜线',(x,y-.387,c+.611*r),(x-i*3.944,y-.387,z+h),.138,.068,'bronze')


def lantern(s,x,y,z,scale=1.,strong=1):
    for a,b,r,m in [(0,.14,.361,'cave'),(.125,.194,.363,'bronze'),(.187,.343,.232,'chiseled'),
                    (.318,.436,.336,'bronze'),(.387,.901,.204,'amber'),(.899,.996,.322,'bronze')]:
        s.post('六角琥珀灯',x,y,z+a*scale,z+b*scale,r*scale,m,n=6)
    k=Kit(s,'铁灯罩')
    for t in loop(6):
        p=(x+cos(t)*.221*scale,y+sin(t)*.221*scale)
        k.rod((*p,z+.392*scale),(*p,z+.914*scale),.019*scale,'iron',6)
    k.finish()
    s.post('小铜冠',x,y,z+.986*scale,z+1.237*scale,.242*scale,'bronze',r2=.04,n=6)
    s.lamp('灯下侧光',(x,y-.32*scale,z+.666*scale),78*scale*scale*strong,'ff9f46',.32*scale)


def cavern(s):
    s.group('山体 · 峡口与地层')
    s.floor('山外砂砾',-112,-155,112,-41.67,-.282,'moss',3.112)
    surface(s,'入城山路',(-5.492,-74,5.412,-41.91),0,.539,'ashlar',1.841,.984,('ash','ashlar','rock','ashlar'))
    # A complete side shell, open only at the portal and high natural skylights.
    for sign in [-1,1]:
        x=sign*35.466
        s.box('侧面矿壁',(x,14.086,-4.216),(6.517,118,61.612),'cave')
        for i in range(31):
            y=-38.15+i*3.521
            z=s.r(-5,9)
            x=sign*s.r(33.195,36.977)
            if y>0 and y<37:x=sign*36.112
            s.rock('石壁节理',(x,y,z),(s.r(3.061,5.09),s.r(3.44,9.01),32.078),'cave',10,.22)
        for j in range(38):
            x=sign*(j*2.247+9.119)
            y=(-50.861 if j<6 else -43.274)+s.r(-2.445,1.851)
            z=s.r(12,21)
            s.rock('山隘玄石',(x,y,z),(4.489,8.368,1.316*z),'ashlar' if j%3 else 'rock',13,.206)
            if j%2==0:
                s.tree(x,y-8.021,0,s.r(5.15,10.31),.224,'leaf')
        for j in range(37):
            x=sign*s.r(6.73,27.412)
            y=s.r(-77,-48.836)
            s.rock('落砾',(x,y,.079),(s.r(.27,2.591),s.r(.45,2.391),s.r(.21,1.324)),'rock',9)
        s.box('门侧山壁',(sign*19.741,-41.185,11.34),(29.429,3.991,25.65),'ashlar')
        # Alcoves in front of each gate guard, with windows overlooking the path.
        x=sign*9.621
        s.floor('守望间基座',x-3.014,-39.63,x+3.014,-32.667,0,'ashlar',.441)
        s.box('守望间后墙',(x,-39.158,2.314),(6.311,.439,4.684),'cave')
        s.box('岗哨侧墙',(x+sign*3.033,-36,2.314),(.417,6.781,4.67),'ashlar')
        for y in [-38.187,-33.863]:
            s.box('哨所入口侧石',(x-sign*3.073,y,2.312),(.541,2.372,4.691),'ashlar')
        s.box('岗门顶梁',(x-sign*3.073,-36.021,3.673),(.529,2.241,1.584),'chiseled')
        s.box('望口下墙',(x,-32.861,.669),(6.317,.477,1.341),'ashlar')
        s.box('望口顶石',(x,-32.861,3.732),(6.316,.472,1.87),'ashlar')
        for u in [-2.921,0,2.921]:
            s.box('观察窗柱',(x+u,-32.861,2),(.442,.53,2.061),'chiseled')
        table(s,'值守桌',x+sign*1.661,-35.117,0,1.078,2.119,.842,'wood',True)
        lantern(s,x+sign*1.583,-35.781,.849,.661)
        s.group(LIDS[4])
        s.floor('哨位盖板',x-3.353,-39.43,x+3.355,-32.439,4.982,'cave',.387)
        s.group('山体 · 峡口与地层')
    s.box('门楣岩体',(0,-41.221,17.093),(10.312,3.977,13.911),'ashlar')
    stepped_gate(s,'隘口外门',(0,-41.22),0,8.021,9.171,4.461)
    for sign in [-1,1]:
        s.box('双扇门轴', (sign*4.773,-39.034,3.311),(.36,.36,6.616),'bronze')
        s.box('开启的木门',(sign*4.631,-37.191,3.593),(.289,3.726,7.236),'beam')
        for h in [.923,3.13,6.929]:s.box('门带',(sign*4.633,-37.184,h),(.377,3.734,.211),'iron')
    # Solid banks on either side. The pit remains continuous beneath the bridge.
    s.floor('南岸岩核',-35,-45,35,-24,-.152,'cave',36.746)
    s.floor('北岸岩核',-34,0,34,72,-.152,'cave',36.112)
    s.floor('暗河床',-36,-43,36,71,-34.116,'cave',5.79)
    for sign,edge in [(-1,-24),(1,0)]:
        for i in range(26):
            x=-32+2.66*i
            if x>-4 and x<16:continue
            s.rock('断崖折角',(x,edge+sign*1.336,-18.11),(3.686,3.343,16.445),'chiseled' if i%2 else 'cave',9,.18)
    surface(s,'桥头关道',(-32.61,-41.935,32.61,-24),0,.46,'ashlar',2.458,1.818,('ashlar','ashlar','ash','chiseled'))
    surface(s,'北岸前庭',(-32.61,.001,32.61,44.124),0,.411,'ashlar',2.722,1.691,('cave','ashlar','ashlar','ash'))
    s.group(LIDS[0])
    for lo,hi in [(-35,-3.73),(3.73,35)]:
        s.floor('采光裂口两侧石穹',lo,-43.191,hi,46.46,26.612,'cave',3.74)
    for a,b in [(-43,-23.36),(-16.174,3.483),(11.76,25.313),(28.498,46.461)]:
        s.floor('顶上横岩',-4.214,a,4.214,b,26.527,'cave',3.736)
    for j in range(11):
        for sign in [-1,1]:
            s.rock('顶缝', (sign*5.714,-36.924+7.767*j,24.784),(3.113,4.638,2.214),'cave',10,.234)
    for i in range(27):
        xx=-32.4+i*2.532
        s.rock('崖口上岩',(xx,-41.073,26),(3.317,5.347,s.r(8.92,13.44)),'ashlar',10,.21)
    s.group('洞顶补光')
    for i,y in enumerate([-19.75,7.46,26.972]):
        s.lamp('天隙',(0,y,23.043),24645 if i==1 else 13668,'dfe8fe',6.534,
               (-3.842,y+3.763,1.467))
    s.lamp('压暗部蓝返光',(-1.2,-13.93,12.93),4586,'aec6e7',24,(0,6,-8))
    s.lamp('洞侧柔光',(-12.271,-9.936,7.842),2677,'becfea',12,(-20.321,3.753,2.019))


def bridge(s):
    s.group('独拱桥 · 楔石与引灯')
    line=[(0,-24+i*.375,1.298*sin(pi*i/64)) for i in range(65)]
    s.slab('桥面基底',line,3.792,.492,'chiseled',.016)
    k=Kit(s,'放射楔石和桥侧阴线')
    def soffit(t):return -9.78+10.21*sqrt(max(0,1-(2*t-1)**2))
    for i in range(64):
        a,b=i/64,(i+1)/64
        def pt(v):return -24+24*v
        def surface(t):return 1.298*sin(pi*t)
        pts=[(x,pt(t),z) for x in [-1.824,1.824] for t,z in [(a,soffit(a)),(b,soffit(b)),
             (b,surface(b)-.413),(a,surface(a)-.413)]]
        k.poly('cave' if i%5 else 'chiseled',pts,sides(4))
        for d in (-1,1):
            k.beam((d*1.844,pt(a),soffit(a)+.179),(d*1.844,pt(b),soffit(b)+.179),.149,.354,'ashlar')
            k.beam((d*1.778,pt(a),surface(a)-.018),(d*1.778,pt(b),surface(b)-.018),.173,.063,'bronze')
        k.beam((-1.701,pt(a),surface(a)+.001),(1.701,pt(a),surface(a)+.001),.023,.015,'ash')
    k.finish()
    for d in [-1,1]:
        for y in [-24.783,.76]:
            x=d*2.864
            plinth(s,'灯座',(x,y),0,1.336,1.336,1.031,.266,'chiseled')
            lantern(s,x,y,1.036,1.041,2.34)
    return line


def frontage(s,x,y,z):
    # Opening on the east long wall, narrow windows set deep into either reveal.
    for d in [-1,1]:
        lo=y+2.193*d
        for h,th in [(.491,.981),(3.497,1.266)]:
            s.box('窄窗墙带',(x,lo,z+h),(.631,2.25,th),'ashlar',.026)
        for pos in [1.204,3.247]:
            s.box('窗垛',(x,y+pos*d,z+1.973),(.681,.37,1.98),'ashlar')
        for pos in [1.752,2.227,2.709]:
            s.post('敷铁窗栅',x,y+pos*d,z+.951,z+2.944,.041,'iron',n=8)
        s.box('窗台',(x,lo,z+1.02),(.847,1.942,.132),'chiseled')
    s.box('门楣',(x,y,z+3.557),(.921,2.237,1.188),'cave')
    for d in [-1,1]:
        s.box('门侧刻石',(x+.119,y+d*1.131,z+1.551),(.793,.244,3.121),'chiseled')
        s.beam('小过角',(x+.319,y+d*1.11,z+2.393),(x+.319,y+d*.631,z+2.939),.381,.24,'bronze')


def chambers(s):
    x=-21.948
    for level in range(2):
        z=4.32*level
        label='西岩 · 下层工匠街' if not level else LIDS[2]
        s.group(label)
        if level:s.floor('楼廊整体楼板',-31.15,3.2,-18.58,24.35,z,'chiseled',.342)
        for i,y in enumerate([6.976,13.998,21.02]):
            frontage(s,x,y,z)
            xx=x-7.728
            masonry(s,'内壁',(xx,y-3.451),(xx,y+3.54),z,4.137,'cave')
            for sign in ([-1,1] if i==0 else [1]):
                masonry(s,'分户墙',(xx,y+sign*3.51),(x,y+sign*3.51),z,4.139,'ashlar',.334)
            # A bed recessed into the far west wall. Keep the doorway and the central aisle free.
            bed(s,-28.241,y-.029,z,1.491,2.441,'beam','bluecloth' if (level+i)%2==0 else 'ivory')
            table(s,'床头案',-28.115,y+1.964,z,.997,.866,.649,'wood',True)
            oil_lamp(s,-28.017,y+1.841,z+.651,.767)
            table(s,'饭桌',-24.957,y-1.614,z,1.571,.873,.777,'cedar')
            table(s,'皮杌',-24.453,y-.837,z,.419,.461,.453,'wood')
            crock(s,-25.342,y-1.521,z+.781,.171,'ashlar')
            crock(s,-24.484,y-1.693,z+.777,.097,'bronze')
            for w in [-.46,.46]:
                s.box('陶碗架边',(-24.438+w,y+2.946,z+1.042),(.136,.634,2.055),'wood')
            for j in range(4):
                s.box('碗架',(-24.438,y+2.952,z+.073+j*.541),(1.149,.692,.078),'cedar')
                for n in range(2):
                    crock(s,-24.65+.4*n,y+2.946,z+.119+j*.541,.128,'brick' if j%2 else 'lime')
            # A local coal hearth looking north.
            s.box('灶台',(-26.622,y-2.89,z+.288),(1.464,.855,.578),'ashlar')
            for sign in [-1,1]:
                s.box('灶石',(-26.622+sign*.61,y-2.891,z+.712),(.243,.912,.354),'cave')
            s.box('铁架',(-26.62,y-2.873,z+.897),(1.241,.71,.107),'iron')
            coals(s,-26.623,y-2.811,z+.586,.462,.317)
            crock(s,-26.668,y-2.851,z+.956,.283,'iron',True)
            s.box('烟道',(-26.721,y-3.164,z+2.972),(.71,.442,2.246),'cave')
            s.box('灶罩',(-26.621,y-2.959,z+1.991),(1.464,.826,.329),'iron',.055)
            for j in range(4):
                s.box('岩居梁',(-25.821,y-2.96+j*1.966,z+3.713),(7.856,.299,.463),'chiseled')
            s.lamp('石壁照明',(-25.477,y+.436,z+3.131),336,'ffd29a',2.901,(-26.11,y,z+1.188))
            s.lamp('炉反光',(-26.61,y-2.398,z+.762),28,'ff8231',.28)
            s.lamp('洞厅入射',(-22.617,y-.127,z+2.644),116,'a2c7fa',1.81,(-26.01,y+.65,z+.8))
            lantern(s,-21.228,y+2.84,z,.844,1.368)
        for j in range(4):
            y=3.476+7.02*j
            s.box('临街柱',(-18.971,y,z+2.036),(.462,.527,4.114),'chiseled')
            s.box('临街柱脚',(-18.972,y,z+.245),(.743,.784,.483),'ashlar')
            for d in [-1,1]:
                s.beam('街檐撑',(-18.971,y,z+2.932),(-18.971,y+1.35*d,z+4.019),.31,.297,'chiseled')
        if level:
            s.rail('上层临街栏',(-18.93,3.497,z),(-18.93,24.114,z),1.679,1.06,'iron',.073)
            s.rail('南侧护栏',(-18.999,3.488,z),(-21.753,3.488,z),1.417,1.051,'iron')
            s.floor('岩居顶板',-31.43,3.19,-18.152,24.58,8.827,'cave',.531)
            masonry(s,'屋后岩芯',(-30.847,2.337),(-30.847,25.746),0,15.372,'cave',1.851)
    s.group('西岩 · 接驳上层')
    # Lower landing at the east end, returning south via the west gallery.
    up=stairs(s,'工匠街外阶',(-10.115,27.24,0),(-20.148,27.24,4.32),3.168,26,'ashlar','chiseled','iron')
    s.floor('外阶转角',-23.832,24.226,-20.141,29.133,4.32,'chiseled',.503)
    s.floor('转角接阔板',-20.172,24.226,-18.616,25.531,4.32,'chiseled',.503)
    s.rail('阔板侧护',(-18.933,24.114,4.32),(-18.933,25.427,4.32),.819,1.06,'iron',.073)
    for x in [-20.708,-22.7]:
        s.post('挑台支柱',x,27.922,0,4.084,.296,'chiseled',n=8)
    s.rail('转台护栏',(-23.502,28.94,4.32),(-20.26,28.94,4.32),1.48,1.068,'iron')
    return up


def council(s):
    s.group('北岸 · 八柱与大阶')
    for side in [-1,1]:
        for y in [5.61,13.432,21.254,29.076]:
            pier(s,side*7.212,y,0,1.319,19.911,True)
            lantern(s,side*5.593,y-1.635,.562*1.319,1.118,1.54)
            s.group(LIDS[0])
            s.box('纵梁',(side*7.21,y,20.969),(2.684,8.191,2.306),'chiseled')
            s.box('下饰枋',(side*7.21,y,19.974),(2.794,8.116,.171),'bronze')
            s.box('柱间折架',(side*12.696,y,21.114),(18.773,1.241,2.974),'cave')
            s.group('北岸 · 八柱与大阶')
        lo,hi=sorted((side*6.118,side*32.932))
        s.box('主阶侧墙',((lo+hi)/2,39.283,2.251),(hi-lo,11.338,4.499),'cave')
        for j in range(2):
            x=side*(8.371+j*6.386)
            plinth(s,'阶旁异形台',(x,36.783),4.519,3.112,3.101,1.25,.566,'ashlar')
            lantern(s,x,36.781,5.769,1.356,2.36)
        s.box('后墙封岩',(side*23.43,47.092,14.568),(21.124,5.674,38.118),'cave')
    stairs0=stairs(s,'北殿登阶',(0,32.32,0),(0,43.751,HIGH),12.261,27,'ashlar','chiseled')
    surface(s,'殿前高台',(-32.641,43.745,32.641,47.229),HIGH,5.192,'ashlar',1.846,1.381)
    s.group('北殿 · 会议与内廊')
    z=HIGH
    surface(s,'折角石堂',(-13.121,47.191,13.111,68.213),z,5.314,'chiseled',2.612,1.733,
            ('chiseled','chiseled','ashlar'))
    for d in [-1,1]:
        s.box('北门侧石',(d*8.791,47.276,z+7.962),(9.119,1.283,15.964),'cave')
        masonry(s,'石堂侧墙',(d*13.231,47.668),(d*13.231,68.22),z,14.113,'cave',.946)
        for y in [51.76,57.76,63.76]:
            pier(s,d*8.198,y,z,.816,12.642)
            lantern(s,d*5.978,y,z,1.014,2.13)
        for j in range(4):
            x=d*(1.281+j*2.864)
            s.box('北墙石棱',(x,67.436,z+6.688),(.667,1.011,13.379),'chiseled')
            s.box('北墙金线',(x,66.902,z+6.683),(.065,.081,13.398),'bronze')
    s.box('北门过梁',(0,47.27,z+12.621),(8.877,1.267,6.66),'cave')
    stepped_gate(s,'石殿门',(0,47.184),z,6.449,8.437,1.72)
    masonry(s,'石殿背壁',(-13.412,68.076),(13.412,68.076),z,13.316,'cave',1.041)
    k=Kit(s,'六边形石桌与金属封口')
    for dz,r,m,h in [(.186,.913,'cave',.299),(.584,.621,'ashlar',.532),(.86,1,'chiseled',.228),(.964,1.015,'bronze',.042)]:
        k.poly(m,[(x*r,y*r+57.692,z+dz+d*h/2) for d in [-1,1] for x,y in
              [(0,-4.203),(1.887,-2.426),(1.887,2.426),(0,4.203),(-1.887,2.426),(-1.887,-2.426)]],sides(6))
    for sign in [-1,1]:
        for j in range(5):
            y=54.927+1.394*j
            for h,r,m in [(.239,.49,'cave'),(.524,.729,'ashlar')]:
                k.box((2.791*sign,y,z+h),(r,r,.463 if h<.5 else .128),m)
    k.finish(.018)
    stairs(s,'北墙低阶',(0,64.714,z),(0,65.94,z+.546),6.764,3,'ashlar')
    plinth(s,'后壁石台',(0,66.548),z,7.862,1.406,.546,.31,'ashlar')
    s.group(LIDS[1])
    for p,q in [(-13.66,-2.511),(2.511,13.66)]:
        s.floor('石殿穹盖',p,46.318,q,69.263,z+14.726,'cave',1.945)
    for a,b in [(46.342,60.053),(64.842,69.262)]:
        s.floor('天窗石框',-2.613,a,2.613,b,z+14.826,'chiseled',2.088)
    for y in [51.76,57.76,63.76]:
        for d in [-1,1]:
            s.beam('天花斜梁',(d*8.237,y,z+11.329),(d*2.161,y,z+13.162),.824,.756,'chiseled')
            s.beam('封铜线',(d*8.237,y-.406,z+11.119),(d*2.161,y-.406,z+12.936),.105,.113,'bronze')
    s.mesh('天窗切角',[(-2.5,60.081,z+13.42),(2.5,60.081,z+13.42),(0,64.818,z+13.42)],[(0,1,2)],'glow')
    s.group('北殿 · 三角高窗')
    s.lamp('北殿天窗',(0,61.77,z+12.417),5755,'d7edff',4.84,(1.013,56.45,z+.59))
    s.lamp('门口亮度',(0,43.14,z+7.421),4211,'e9e9ee',4.827,(0,47.172,z+2.411))
    return stairs0


def cart(s,x,y,z):
    base=z+.441
    k=Kit(s,'木斗车钢箍与车轮')
    for sign in [-1,1]:
        for d in [-1,1]:
            t=(x+sign*.551,y+d*.676,z+.256)
            k.rod((t[0]-.073,*t[1:]),(t[0]+.073,*t[1:]),.257,'iron',16)
            u=t[0]+sign*.091
            k.rod(t,(u+.054*sign,*t[1:]),.084,'bronze',12)
            for a in loop(6):
                k.rod((u,t[1],t[2]),(u,t[1]+.202*cos(a),t[2]+.202*sin(a)),.023,'chiseled',6)
        k.rod((x-.618,y+sign*.676,z+.247),(x+.618,y+sign*.676,z+.247),.061,'iron')
    k.box((x,y,base),(1.514,2.297,.147),'beam')
    for i in range(4):
        for d in [-1,1]:
            k.box((x+d*.715,y,base+.162+i*.18),(.105,2.251,.172),'cedar')
            k.box((x,y+d*1.073,base+.162+i*.18),(1.378,.102,.172),'wood')
    for d in [-1,1]:
        for h in [.18,.689]:
            k.box((x+d*.777,y,base+h),(.038,2.268,.088),'iron')
            k.box((x,y+d*1.142,base+h),(1.519,.063,.079),'iron')
    k.finish(.011)
    for i in range(36):
        s.rock('碎矿',(x+s.r(-.563,.563),y+s.r(-.908,.908),base+s.r(.566,.828)),
               (.163,.219,.159),'ashlar' if i%2 else 'iron',8)


def rail_track(s,x,y0,y1,z):
    rail=Kit(s,'铁轨、枕木与道钉')
    for d in [-1,1]:
        rail.box((x+d*.551,(y0+y1)/2,z+.179),(.091,y1-y0,.128),'iron')
        rail.box((x+d*.551,(y0+y1)/2,z+.238),(.132,y1-y0,.046),'chiseled')
        rail.box((x,y0 if d<0 else y1,z+.32),(1.902,.167,.649),'wood')
    n=round((y1-y0)/.712)
    for j in range(n):
        y=y0+(y1-y0)*(j+.5)/n
        rail.box((x,y,z+.053),(1.845,.217,.132),'beam')
        for d in [-1,1]:
            rail.rod((x+.698*d,y,z+.1),(x+.698*d,y,z+.152),.04,'iron',6)
    rail.finish(.007)


def works(s):
    z=FREIGHT
    s.group('东栈 · 货台与窄轨')
    # The cantilever sits above the open forge. Walkers remain clear of the track gauge.
    rise=stairs(s,'上货栈石梯',(15.204,4.384,0),(15.204,14.391,z),2.676,22,'ashlar','chiseled','iron')
    s.floor('卸料过桥',13.631,14.374,19.92,18.431,z,'wood',.426)
    for v in [14.511,18.311]:
        s.beam('货栈横木',(14.021,v,z-.737),(21.967,v,z-.737),.416,.583,'beam')
        s.post('栈脚',17.348,v,-.33,z-.703,.203,'wood',n=8)
    s.floor('料台底板',18.349,-18.331,31.463,32.433,z-.118,'beam',.435)
    k=Kit(s,'架空栈桥 · 榫卯木构')
    for j in range(152):
        y=-18.143+j*.332
        k.box((24.881,y,z-.064),(13.071,.325,.127),'wood' if j%4 else 'cedar')
    for i in range(13):
        y=-17.72+4.119*i
        bottom=-17.38 if y<0 else -.17
        k.beam((18.378,y,z-.721),(31.677,y,z-.721),.473,.578,'beam')
        for x in [19.01,25.31,30.463]:
            k.rod((x,y,bottom),(x,y,z-.801),.357,'beam',8)
            k.rod((x,y,z-1.759),(x,y,z-1.582),.382,'iron',8)
            for d in [-1,1]:
                k.beam((x,y,z-3.283),(x,y+d*2.047,z-.939),.284,.261,'wood')
            if y<0:
                k.beam((x,y,-16.93),(x,y+3.944,-4.24),.352,.369,'wood')
                k.beam((x,y,-4.24),(x,y+3.944,-16.93),.352,.369,'wood')
                s.post('沉石柱脚',x,y,-34.331,-16.893,.784,'ashlar',n=8)
    k.finish(.009)
    for a,b in [(-18.212,14.371),(18.582,32.338)]:
        s.rail('货栈临空栏',(18.637,a,z),(18.637,b,z),2.058,1.093,'wood',.133)
    rail_track(s,23.017,-17.748,31.43,z)
    s.slab('过轨木道',[(21.169,9.357,z+.013),(22.12,9.357,z+.279),(23.874,9.357,z+.279),(24.889,9.357,z+.013)],1.72,.117,'wood',.006)
    for y in [-4.885,24.316]:cart(s,23.017,y,z+.259)
    for y in [-17.889,-9.861,-1.638,6.579,13.868,22.744,30.691]:
        lantern(s,19.168,y,z,.966,2.971)
    s.group('东栈 · 山内料库')
    masonry(s,'库后壁',(30.991,-9.41),(30.991,27.79),z,4.786,'ashlar',.678)
    for y in [-9.18,3.312,15.462,27.653]:
        masonry(s,'分库石墙',(25.286,y),(30.783,y),z,4.795,'cave',.596)
    for i,y in enumerate([-2.923,9.357,21.577]):
        for d in [-1,1]:
            s.box('库口边墙',(25.476,y+d*3.757,z+2.421),(.731,4.664,4.874),'ashlar')
        s.box('货库楣石',(25.476,y,z+4.135),(.769,3.217,1.297),'chiseled')
        for a in range(3):
            for b in range(2):
                for m in range(1+(a+b)%2):
                    cx=26.881+1.238*a
                    cy=y+1.857+1.086*b
                    s.box('矿石木箱',(cx,cy,z+.484+m),(.994,.973,.981),'wood',.03)
                    for d in [-1,1]:
                        s.box('箱边铁箍',(cx,cy+d*.277,z+.489+m),(1.028,.079,.998),'iron')
        for j in range(3):
            sack(s,27.046+j*.718,y-2.556,z)
        s.lamp('料库灯火',(27.239,y,z+3.447),391,'ffbf71',2,(27.178,y+1.076,z+.852))
    s.group(LIDS[3])
    s.floor('东库顶',24.738,-9.691,31.74,27.938,z+5.116,'cave',.521)
    s.group('东栈 · 作业照明')
    s.lamp('轨道间侧光',(21.114,15.722,z+7.264),2186,'ced1ee',8.624,(23.513,12.724,z+.17))
    s.lamp('栈桥侧光',(17.633,-1.812,z+6.387),2172,'bcdbff',7.761,(22.48,-4.118,z+1.222))
    return rise


def forge(s):
    z=DEEP
    s.group('裂谷 · 长梯和炉房')
    descent=stairs(s,'井壁长梯',(12.422,-22.894,z),(12.422,0,0),2.776,76,'cave','ashlar','iron')
    # The side landing is below the water-free ravine, connected by the last tread, not a floating floor.
    surface(s,'炉房石地',(4.161,-23.997,11.041,-1.964),z,1.713,'ash',1.417,.862)
    s.floor('下层梯口',9.228,-24.24,14.175,-22.865,z,'ashlar',1.073)
    for y in [-22.327,-16.278,-10.129,-4.384]:
        s.box('炉场石墩',(7.641,y,-23.959),(6.844,1.774,19.027),'cave')
    for j,y in enumerate([-18.13,-11.786,-5.419]):
        x=6.041
        for r,l,h,m in [(1.312,0,.39,'cave'),(1.117,.388,1.451,'brick'),(1.193,1.414,1.574,'iron'),
                      (1.143,1.554,2.773,'cave'),(1.204,2.771,3.023,'bronze')]:
            s.post('冶炼炉',x,y,z+l,z+h,r,m,n=12)
        s.post('烟道收口',x,y,z+2.98,z+4.829,1.147,'iron',r2=.392,n=12)
        s.post('铁烟管',x,y,z+4.751,-3.222,.394,'iron',n=12)
        s.box('炉口', (x+1.096,y,z+1.128),(.287,1.146,1.114),'iron',.041)
        s.box('炉膛', (x+1.272,y,z+1.124),(.083,.938,.874),'fire',.023)
        s.box('流槽',(x+1.577,y,z+.632),(1.881,.728,.177),'iron',.059)
        coals(s,x+1.77,y,z+.745,.618,.299)
        s.lamp('炉门余烬',(x+1.666,y,z+1.287),116,'ff8230',.535)
        s.lamp('井中暖光',(x,y,z+5.113),386,'ff9843',2.07)
        for h in [z+1.706,z+2.681,z+5.812]:s.hoop('炉壁束圈',(x,y,h),1.088 if h<z+4 else .336,
                    1.193 if h<z+4 else .438,.147,'iron',n=12)
        for dx in [0,.54]:
            s.box('风箱',(x-.354+dx,y+1.683,z+.438),(.524,1.004,.829),'wood')
        table(s,'锤台',6.718,y+2.354,z,1.692,.798,.789,'wood',True)
        s.box('铁砧',(6.787,y+2.36,z+.944),(.514,.346,.343),'iron',.034)
        s.box('锻锤',(6.367,y+2.34,z+.921),(.261,.196,.231),'chiseled')
    s.rail('坑沿护栏',(4.392,-23.848,z),(4.392,-2.113,z),1.876,1.044,'iron')
    for i in range(4):
        y=-3.37-i*5.08
        h=z*(y/-22.894)
        s.post('下梯灯架',14.347,y,h-.75,h+1.181,.123,'chiseled',n=8)
        lantern(s,14.347,y,h+1.181,.627,3.331)
    return list(reversed(descent))


def survey(s,bridgepts,homes,freight,forge_steps,high):
    a=HIGH
    b=FREIGHT
    c=DEEP
    road=[(0,-61.79,0),(0,-41.214,0),(0,-36.01,0),*bridgepts,(0,1.62,0),(0,3.1,0),(0,25.162,0),
          *high,(0,47.2,a),(0,51.744,a)]
    zones=[('山体','quarry',[-36,-66,36,71]),('山外','land',[-36,-66,36,-43.126]),
           ('外道','road',[-5.493,-66,5.415,-42.01]),('隘口','floor',[-4.041,-43.37,4.041,-38.671]),
           ('南台','floor',[-32.61,-39.041,32.61,-24]),('深井','void',[-32.54,-24,32.54,0]),
           ('北岸','floor',[-32.61,0,32.61,44.43]),('桥','stone',[-1.883,-24,1.883,0]),
           ('西守望室','wall',[-12.92,-39.43,-6.61,-32.49]),('东守望室','wall',[6.61,-39.43,12.92,-32.49]),
           ('工匠街','roof',[-30.163,3.396,-21.948,24.431]),('二层挑廊','road',[-21.91,3.396,-18.631,24.431]),
           ('上街阶','stonework',[-23.833,25.686,-10.115,28.876]),('炉场','roof',[4.16,-23.917,11.04,-1.962]),
           ('井梯','stonework',[11.032,-22.871,13.809,.016]),('矿栈','deck',[18.36,-18.311,31.48,32.4]),
           ('库房','roof',[25.29,-9.16,31,27.74]),('货梯','stonework',[13.883,4.4,16.49,14.39]),
           ('登殿','stonework',[-6.127,32.32,6.127,43.73]),('殿前台','floor',[-13.61,43.724,13.41,47.224]),
           ('议事殿','stone',[-13.21,47.211,13.21,68.1])]
    for i in [1,-1]:
        for j,yy in enumerate([5.61,13.432,21.254,29.076]):
            xx=i*7.212
            zones.append((('东' if i>0 else '西')+'柱 '+str(j+1),'wall',[xx-1.99,yy-1.99,xx+1.99,yy+1.99]))
    s.setup('桥北端踏面中心为原点。城内主街 0，向下是炉台，向上可到西楼、货栈和北殿。',[-36,-66,36,71],
        road,zones,[('南山石阶',(0,-61.79,0),'外景建筑的接入点。'),('外闸',(0,-41.214,0),'双门扇在洞内靠两侧。'),
          ('桥北',(0,0,0),'过桥后两边分流，先绕过最外一对灯柱。'),('料库',(25.481,9.357,b),'东栈道进中间库房。'),
          ('炉台',(9.522,-22.95,c),'下完长梯往西绕至炉台。'),('北殿口',(0,47.2,a),'高台与石厅相连。')],
        [('山门',(0,-41.214,5)),('西岗',(-9.6,-36,1.1)),('独拱桥',(0,-12,1.298)),
          ('工匠岩居',(-28.25,13.998,1.11)),('矿轨',(23.017,24.316,b+.125)),('八柱前庭',(0,17.27,.13)),
          ('东库',(28.076,-2.923,b)),('炉房',(6.041,-11.786,c+.819)),('长石桌',(0,57.692,a+.949))],
        [('南口可见通往桥面的轴线',(0,-46,1.723),(0,-4.129,2.228),True),
         ('厚柱挡住前庭后的西墙',(-4.97,13.432,1.631),(-13.618,13.432,1.631),False),
         ('西街门外能看见卧房',(-17.709,6.976,1.541),(-26.471,6.976,1.324),True),
         ('矿车不能从库墙后穿透看见',(27.227,-4.861,b+1.211),(23.017,-4.862,b+1.129),False)])
    s.cameras(((-6.721,-31.518,4.263),(1.174,2.064,3.876),19),
             ((2.613,5.745,3.241),(.047,-21.639,2.753),19),
             ((-17.268,-1.967,-.863),(0,-11.922,-.841),17),
             ((2.679,-37.994,12.927),(.672,6.612,3.292),18),
             ((-2.01,-18.126,21.691),(.946,-2.138,-.474),12))
    s.add_cameras([
        ('entry','山口回望石闸',(-3.46,-66.444,2.612),(-.14,-42.851,6.382),21),
        ('cross','桥上入城',(-.445,-12.713,2.659),(.677,21.342,5.218),21),
        ('hall','北殿长案',(-1.332,48.871,a+2.231),(.314,60.821,a+2.75),18),
        ('backhall','北壁台上反打',(1.126,65.983,a+2.27),(-.15,49.481,a+2.823),19),
        ('home','下层岩居',(-22.261,6.786,1.692),(-28.746,6.948,1.217),16),
        ('window','岩居门口反打',(-28.887,7.314,1.841),(-22.417,6.926,1.464),18),
        ('mine','东栈货轨',(20.321,-9.821,b+1.613),(22.731,2.823,b+1.067),16),
        ('kiln','桥下炉区',(10.587,-22.491,c+1.878),(4.127,-11.218,c+6.337),15)])
    s.structure('悬渊石城',
        [('gate','山隘与双岗楼','outdoor',[-29,-65,-.28,31,-23.15,23.05],'entry wide',
          '山路从日光下进入巨大的折角门，门后两扇厚板抵住侧墙。两间岗室朝桥面留横向望口。'),
         ('crossing','裂谷独拱桥','transition',[-21,-33.06,-15.672,22,2.98,24.438],'front side overhead cross',
          '踏面宽 3.79 m，桥心比两端高 1.30 m。左右不设高栏，两岸各有一对引灯。'),
         ('nave','八柱前庭与宽阶','transition',[-21.998,-.486,-.671,19.38,47.84,23.11],'reverse',
          '两列八角石柱承托纵梁。柱间路能直达宽阶，东西侧街接下层民居、窄轨与长梯。'),
         ('hall','北殿与后壁石台','indoor',[-13.739,46.671,a-.241,13.739,69.223,a+15.342],'hall backhall',
          '八柱院之外的独立议事厅。三对矮柱间是切角六边长案和十张石座，后部天窗向桌面落光。'),
         ('homes','两层工匠岩居','indoor',[-31.16,3.197,-.137,-18.324,24.644,8.851],'home window',
          '西岩两层共六户。卧榻靠内壁，朝东开门，门上方切角，餐桌、壁灶和置物架分列两边。共用外廊通二楼。'),
         ('store','东栈矿车道与货库','transition',[13.154,-18.93,3.635,31.97,32.91,9.31],'mine',
          '垛柱托起一列架空轨道，矿车在两端停靠。行走通道从轨道西侧接入，中间库房对着货道。'),
         ('forge','裂谷下层炉场','transition',[3.838,-24.338,-13.29,14.491,.526,1.61],'kiln',
          '东侧长梯有七十六级，贴井壁下降到三座矮炉和风箱旁。凿岩基础由厚石垛支承。')],
        [('南岸桥首','gate','crossing',(0,-24,0),'Y',3.421,2.487,.437),
         ('北岸桥端','crossing','nave',(0,0,0),'Y',3.421,2.487,.437),
         ('北殿折角门','nave','hall',(0,47.2,a),'Y',5.63,5.41,1.967),
         ('西楼下门','nave','homes',(-21.948,6.976,0),'X',1.798,2.199,1.161),
         ('上层转角','nave','homes',(-20.223,24.391,4.32),'Y',1.341,2.183,.546),
         ('东栈接桥','nave','store',(18.574,16.347,b),'X',2.446,2.282,.448),
         ('井梯上口','nave','forge',(12.422,.196,0),'Y',2.379,2.167,.243)],
        [('山门停步',(0,-41.21,0),.746),('守望室',(-9.186,-36.01,0),.514),('桥心停步',(0,-12,1.298),.768),
         ('柱间回身',(0,25.162,0),.724),('殿前议事',(0,51.744,a),.729),('桌侧落位',(4.383,57.664,a),.611),
         ('工匠居所',(-25.478,6.976,0),.484),('上层门廊',(-20.223,18.779,4.32),.46),
         ('料台', (20.362,16.347,b),.685),('库内回身',(28.413,9.357,b),.627),('炉口',(9.519,-11.788,c),.499)],
        [('入西哨',[(0,-36.01,0),(0,-33.137,0),(-5.644,-33.137,0),(-5.644,-36.01,0),(-9.186,-36.01,0)]),
         ('第一户起居',[(0,2.09,0),(-15.891,2.09,0),(-15.891,6.976,0),(-25.478,6.976,0),(-26.547,6.976,0)]),
         ('走街上楼',[(0,25.162,0),(-9.119,25.162,0),(-9.119,27.24,0),*homes,(-21.193,27.24,4.32),(-21.193,24.888,4.32),(-20.223,24.888,4.32),(-20.223,18.779,4.32),
                    (-20.223,13.998,4.32),(-25.478,13.998,4.32)]),
         ('料台上车',[(0,3.1,0),(15.204,3.1,0),*freight,(15.204,16.347,b),(20.362,16.347,b),
                    (20.362,-5.093,b)]),
         ('越轨入料库',[(0,3.1,0),(15.204,3.1,0),*freight,(15.204,16.347,b),(20.362,16.347,b),
                       (20.362,9.357,b),(21.169,9.357,b+.013),(22.12,9.357,b+.279),(23.874,9.357,b+.279),
                       (24.889,9.357,b+.013),(28.413,9.357,b)]),
         ('下长梯到炉床',[(0,3.1,0),(12.422,3.1,0),*forge_steps,(12.422,-23.443,c),
                     (9.519,-23.443,c),(9.519,-11.788,c),(9.519,-4.831,c)]),
         ('绕到北殿后排',[(0,51.744,a),(4.383,51.744,a),(4.383,57.664,a),(4.383,63.269,a),(0,63.269,a)])],
        LIDS,['按需隐藏洞顶和二层看下街。桥下炉床另从东面石梯下去。','桥面和熔炉用于镜头预演，未做机械运动、承载或工程安全验证。'])
    s.layout['districts']=[{'name':'南关与桥防','rooms':['gate','crossing']},
        {'name':'八柱与议事','rooms':['nave','hall']},{'name':'工匠街','rooms':['homes']},
        {'name':'储运与冶炼','rooms':['store','forge']}]


def spur(s):
    """The gate looks back onto the approach. Keep a real landscape behind it."""
    from dressing import canopy
    s.group('山隘 · 关外石道与山涧')
    s.slab('曲折石径',[(0,-73.88,-.027),(0,-81.423,-.01),(7.268,-89.176,.684),
           (12.537,-102.26,1.313),(8.118,-112,1.828)], [8.67,6.214,5.221,4.83,3.89],1.274,'ashlar')
    for d in [-1,1]:
        for i in range(6):
            y=-61.742-i*2.903
            x=d*(5.212 if i<5 else 4.847)
            s.box('路下矮墙墩',(x,y,.373),(.824,.829,1.397),'ashlar')
            s.box('压顶',(x,y,1.144),(.917,.916,.216),'chiseled')
            if i<5:s.box('夹道矮墙',(x,y-1.457,.138),(.438,3.124,.818),'ashlar')
            if i%3==0:lantern(s,x,y,1.24,.792)
        for i in range(17):
            x=d*s.r(6.86,19.161)
            y=s.r(-95.131,-65.459)
            if d<0 or y>-82.81 or x>12.63:
                canopy(s,x,y,-.441,s.r(7.317,14.314),s.r(.149,.537),'leaf','moss')
        for j in range(22):
            x=d*s.r(17.33,37.142)
            y=s.r(-118,-65)
            z=s.r(-1.215,7.374)
            s.rock('山谷裸石',(x,y,z),(s.r(2.43,6.816),s.r(3.129,8.102),s.r(4.2,15.422)),'rock',11,.257)
    for i in range(51):
        x=s.r(-94,94)
        s.rock('山谷裸石',(x,s.r(-153,-116),.761),(s.r(6.48,15.44),12.37,s.r(9.662,34.739)),
               'slate' if i%2 else 'rock',11,.279)
    for i in range(9):
        x=-1.773+s.r(-4.627,3.159)
        y=s.r(-114,-91.84)
        canopy(s,x,y,-.561,s.r(8.127,14.542),.278,'herb','leaf')
    # Scalloped spandrel over the opening rather than an uncut rectangular patch of rock.
    for d in [-1,1]:
        for i in range(4):
            w=4.982+i*.211
            for k in range(5):
                h=k*1.989+.995
                s.box('闸楼竖券石',(w*d,-43.378+i*.019,h),(.268,.296,1.967),
                     'chiseled' if i%2 else 'ash',.039)
        s.box('山门石墩',(d*5.473,-43.783,.986),(1.476,1.131,2.007),'chiseled')
        for i in range(4):
            s.box('叠涩门口压鼎',(d*5.413,-43.667,2.088+i*.233),
                 (1.728-.216*i,1.355-.178*i,.217),'ashlar' if i%2 else 'ash',.02)
        lantern(s,5.481*d,-43.684,2.936,1.019)
    for j in range(4):
        s.box('闸口过梁',(0,-43.391,10.009+.439*j),(11.633+.363*j,.532,.42),
              'chiseled' if j%2 else 'ashlar')
    s.box('嵌铜带',(0,-43.691,10.845),(12.347,.168,.135),'bronze')
    for j in range(-5,6):
        s.box('门楣封饰',(1.068*j,-43.814,10.873),(.396,.227,.39),'bronze',.037)
    s.lamp('门外散射',(3.163,-56.817,9.816),1831,'d9e6fb',9.483,(0,-43.672,3.609))


def inlays(s):
    # Lap the edges of each quay with projecting stone caps. The three open spans
    # remain clear for the crossing, the ore stair and the guard rooms.
    s.group('两岸 · 断崖护栏、斜撑与横缝')
    k=Kit(s,'两岸 · 石栏')
    for y,direction in [(-24.394,1),(.392,-1)]:
        for start,end in [(-30.128,-3.436),(3.427,10.511),(14.364,30.636)]:
            n=round((end-start)/2.717)
            for j in range(n+1):
                x=start+(end-start)*j/n
                for z,r,h,m in [(.134,.654,.374,'ashlar'),(.626,.497,.883,'chiseled'),(.872,.561,.105,'gilt'),(1.062,.713,.234,'ashlar')]:
                    k.box((x,y,z),(r,r,h),m)
                if not j:continue
                w=(end-start)/n
                for z,t,h,mat in [(.184,.325,.341,'cave'),(.596,.291,.632,'chiseled'),(.829,.413,.083,'ashlar'),(.723,.329,.047,'bronze')]:
                    k.box((x-w*.5,y,z),(w-.461,t,h),mat)
                for u in [-.252,0,.252]:
                    for d in [-1,1]:
                        k.beam((x-w*(.5+u)-d*.212,y+.154,.471),(x-w*(.5+u),y+.154,.687),.061,.043,'bronze')
                k.box((x-w*.5,y+direction*.31,-.313),(w,.657,.562),'ashlar')
                k.box((x-w*.5,y+direction*.37,-.682),(w,.791,.126),'chiseled')
                if direction<0 and abs(x)<16:continue
                if direction>0 and 2<x<16:continue
                k.beam((x,y+direction*.657,-.518),(x,y-direction*.662,-3.418),.461,.587,'ashlar')
    for d in [-1,1]:
        for j in range(28):
            y=-24+j*24/28
            a=(d*1.817,y+.012,1.298*sin(pi*j/28)+.054)
            b=(d*1.817,y+24/28-.012,1.298*sin(pi*(j+1)/28)+.054)
            k.beam(a,b,.197,.146,'ashlar')
        for j in range(5):
            y=5.64+j*5.728
            for q in [-1,1]:
                k.beam((d*4.177,y,.026),(d*4.66,y+q*1.317,.026),.109,.04,'chiseled')
                k.beam((d*4.177,y+q*2.643,.026),(d*4.66,y+q*1.317,.026),.109,.04,'bronze')
    k.finish(.011)
    s.group('西街 · 折角窗与檐灯')
    for i in range(2):
        z=i*4.32
        if i:s.group(LIDS[2])
        k=Kit(s,'檐楣与窗侧青铜')
        for j,y in enumerate([6.976,13.998,21.02]):
            x=-21.948
            for d in [-1,1]:
                for r in [-.693,0,.693]:
                    k.beam((x+.388,y+2.193*d+r,z+2.717),(x+.388,y+2.193*d+r+.234,z+2.373),.057,.049,'bronze')
                    k.beam((x+.388,y+2.193*d+r+.234,z+2.373),(x+.388,y+2.193*d+r,z+1.992),.057,.048,'bronze')
                for h,w,t in [(3.174,.166,.114),(3.331,.083,.073),(3.774,.464,.067)]:
                    k.box((x+.481,y+d*1.711,z+h),(.156+w,3.478,t),'bronze' if h==3.331 else 'chiseled')
                k.beam((x+.393,y+d*1.382,z+2.261),(x+.727,y+d*1.382,z+2.754),.073,.101,'iron')
            if i==0 or j!=2:
                u=x+.744
                v=y+1.38
                k.box((u,v,z+2.913),(.289,.389,.11),'bronze')
                k.box((u,v,z+2.714),(.224,.253,.33),'amber')
                k.box((u,v,z+2.532),(.329,.331,.108),'bronze')
                s.lamp('门灯',(u+.221,v,z+2.684),72.3,'ffbd6a',.42)
            # An alcove, chest and woven mat for each inhabitant.
            for n in range(4):
                q=y+(n-1.5)*.694
                k.box((-29.324,q,z+1.874),(.093,.657,3.274),'bluecloth' if (i+j)%2 else 'bookred')
                k.box((-29.257,q,z+2.747),(.078,.659,.137),'weave')
                k.box((-29.259,q,z+2.567),(.079,.652,.045),'ivory')
            for d in [-1,1]:
                k.box((-29.321,y+d*1.451,z+1.92),(.331,.183,3.894),'wood')
            k.box((-29.246,y,z+3.188),(.247,3.031,.154),'cedar')
            k.box((-26.421,y+2.817,z+.327),(1.672,.874,.679),'wood')
            k.box((-26.421,y+2.817,z+.737),(1.741,.941,.143),'cedar')
            for d in [-1,1]:k.box((-26.421+d*.519,y+2.819,z+.417),(.119,.963,.844),'iron')
            k.box((-26.252,y+.462,z+.023),(1.386,2.168,.046),'weave')
            for t in [-1,1]:
                for k1 in range(3):
                    k.box((-26.25,y+.462+t*(.879-.083*k1),z+.054),(1.371,.046,.032),'bluecloth')
        k.finish(.009)
    s.group('北殿 · 分层铜饰和折角浅浮雕')
    z=HIGH
    k=Kit(s,'折角石座与铜饰')
    for j in range(3):
        thick=.16+j*.045
        for side in [-1,1]:
            x=side*(2.134+j*1.484)
            # Over the centre, high on the meeting hall rear wall, a geometric relief.
            u=side*(1.191+.472*j)
            k.beam((u,66.731,z+5.317),(0,66.731,z+6.977+j*.824),thick,thick,'gilt')
            k.beam((u,66.731,z+5.317),(0,66.731,z+3.662-j*.823),thick,thick,'bronze')
            k.box((x,66.619,z+8.623),(.481,.461,6.82),'bluegrey23')
            k.box((x,66.377,z+8.718),(.116,.176,6.1),'gilt')
    k.box((0,66.903,z+5.374),(4.482,.199,6.958),'chiseled')
    for d in [-1,1]:
        for j in range(4):
            x=d*(1.224+j*2.898)
            k.box((x,66.737,z+1.623),(.561,.678,3.112),'chiseled')
            k.box((x,66.737,z+3.141),(.893,.748,.315),'gilt')
        for j in range(2):
            x=d*6.318
            y=54.74+j*5.525
            k.box((x,y,z+.527),(.81,4.371,.251),'ashlar')
            for u in [-1.427,1.427]:k.box((x,y+u,z+.23),(.561,.397,.481),'cave')
        for j in range(5):
            y=54.927+1.394*j
            k.box((d*2.791,y,z+.613),(.674,.674,.063),'bluecloth')
    k.finish(.012)
    s.lamp('北壁起伏',(1.633,64.26,z+2.731),484,'ffc279',2.222,(0,67.63,z+5.941))
    s.group('料栈 · 货位与吊灯')
    for j in range(7):
        y=-13.121+j*6.821
        for n in range(2 if j%2 else 3):
            x=19.179
            v=y+n*.629
            if 14.627<v<17.368:continue
            if n%2:crock(s,x,v,FREIGHT,.242,'umber')
            else:sack(s,x,v,FREIGHT,.276,.712)
        if 13.636<y<19:continue
        p=FREIGHT
        s.beam('挑梁',(18.519,y,p+.289),(18.519,y,p+4.115),.206,.206,'beam')
        s.beam('檐灯支架',(18.519,y,p+4.032),(19.723,y,p+4.032),.163,.188,'cedar')
        s.beam('檐灯斜撑',(18.519,y,p+3.007),(19.297,y,p+4.032),.131,.166,'cedar')
        s.post('灯杆',19.491,y,p+3.039,p+4.137,.039,'iron',n=8)
        lantern(s,19.491,y,p+2.682,.711,2.73)


def workings(s):
    from random import Random
    rng=Random(230612)
    u=rng.uniform
    # Fractured rock closes the cut above the northern entry. Leave a high triangular
    # clerestory, visible along the bridge, for the daylight that picks up the copper trim.
    s.group(LIDS[0])
    k=Kit(s,'石门上楣 · 三角光隙与石龛')
    for sign in (-1,1):
        k.box((sign*7.781,46.647,22.324),(10.268,1.734,3.984),'cave')
        k.poly('cave',[(x*sign,y,z) for y in [45.801,47.559] for x,z in
               [(0,22.696),(2.676,19.935),(2.676,24.525),(0,24.525)]],sides(4))
        k.beam((0,45.678,22.493),(sign*2.346,45.678,20.421),.348,.374,'chiseled')
        k.beam((0,45.532,22.514),(sign*2.311,45.532,20.456),.104,.128,'bronze')
        for j in range(6):
            v=sign*(4.637+j*1.541)
            h=4.137+j*.744
            k.box((v,46.517,20.541-h/2),(.868,.637,h),'chiseled')
            k.box((v,46.126,20.612-h*.5),(.109,.226,h*.984),'bronze')
        for i in range(34):
            y=-32.628+u(-1,1)+i*2.236
            x=sign*u(8.641,30.827)
            s.rock('悬岩',(x,y,u(22.988,24.467)),(u(2.716,6.978),u(3.75,6.824),u(2.772,7.356)),
                   'cave' if i%3 else 'chiseled',11,.291)
        for j in range(4):
            x=sign*(5.738+1.57*j)
            k.box((x,-39.026,14.721),(1.231,.777,9.317+j*.815),'chiseled')
            k.box((x,-38.565,14.701),(.144,.147,8.816+j*.815),'bronze')
            k.beam((x,-38.611,10.097-j*.395),(x+sign*1.573,-38.611,9.724-j*.395),.316,.284,'ashlar')
    k.box((0,46.178,20.23),(26.357,1.436,.368),'chiseled')
    k.box((0,45.986,20.325),(26.774,1.463,.092),'bronze')
    k.finish(.009)
    # Real flues elbow into a single cross-draft duct embedded in the northern rock face.
    s.group('下井 · 烟道、风箱和灰斗')
    k=Kit(s,'井下铁作')
    z=DEEP
    x=6.041
    k.rod((x,-24.964,-2.743),(x,.77,-2.743),.567,'iron',14)
    for i in range(11):
        y=-23.266+2.255*i
        k.rod((x,y-.122,-2.743),(x,y+.122,-2.743),.627,'bronze',14)
    for j,y in enumerate([-18.13,-11.786,-5.419]):
        k.rod((x,y,-3.341),(x,y,-2.724),.399,'iron',12)
        for h in (z+3.936,z+4.917,-5.258,-3.558):
            r=.902 if h<z+4. else .444
            k.rod((x,y,h-.083),(x,y,h+.083),r,'bronze',12)
        for i in range(7):
            yy=y+(i-3)*.143
            k.rod((x+1.347,yy,z+.701),(x+1.347,yy,z+1.569),.033,'iron',7)
        for h in (.705,1.482):
            k.box((x+1.361,y,z+h),(.173,1.067,.078),'iron')
        for sign in (-1,1):
            yy=y+sign*.455
            k.box((x+1.383,yy,z+1.117),(.198,.093,1.033),'iron')
            for t in range(3):
                k.rod((x+1.466,yy,z+.856+.281*t),(x+1.518,yy,z+.856+.281*t),.042,'bronze',6)
        # Ash carts have iron rims and handles. Their long sides run along the working side.
        ax,ay=7.227,y-1.693
        for q in [-.312,.312]:
            k.box((ax,ay+q,z+.564),(1.246,.07,.49),'iron')
            k.beam((ax-.104,ay+q,z+.447),(ax+.987,ay+q,z+.865),.061,.053,'wood')
        k.box((ax,ay,z+.277),(1.246,.701,.112),'iron')
        for d in (-1,1):
            k.box((ax+.591*d,ay,z+.559),(.073,.589,.516),'iron')
            k.rod((ax-.334,ay+.289*d,z+.273),(ax-.334,ay+.413*d,z+.273),.267,'iron',12)
            k.rod((ax-.334,ay+.288*d,z+.273),(ax-.334,ay+.464*d,z+.273),.079,'bronze',9)
            for t in range(4):
                k.rod((ax+.424*d,ay-.183+t*.126,z+.574),(ax+.406*d,ay-.133+t*.126,z+u(.715,.919)),
                      .164,'cave',6,.084)
        for n in range(8):
            w=u(5.21,6.483)
            v=y-1.872+u(-.633,.312)
            k.rod((w,v,z-.083),(w+u(-.115,.117),v,z+u(.153,.524)),u(.152,.354),'rock',6,.089)
        for h in (z+.42,z+.564):k.box((x-.297,y+1.727,h),(1.661,1.087,.063),'iron')
        for t in range(9):
            h=z+1.354+t*.267
            k.beam((4.713,y-.48,h),(4.713,y+.48,h),.149,.071,'iron')
        for q in (-.451,.451):k.box((4.712,y+q,z+2.17),(.088,.088,3.941),'bronze')
        s.lamp('炉间橙光',(x+1.993,y,z+.976),128,'ff7014',.567)
    k.finish(.009)
    # A deep natural drainage channel runs below the bridge and the foundry. It is not a floor.
    s.group('地下水 · 深涧与崩岩')
    s.floor('暗河',-32.875,-23.988,32.872,-.025,-33.228,'ink23',.667)
    for j in range(219):
        x=u(-31.67,31.67)
        y=u(-23.72,-.035)
        h=u(2.441,8.942)*min(1,(.103*abs(y+11.73))**1.523)
        if h<.679:continue
        s.rock('井底矿石',(x,y,-34.133),(u(1.01,4.71),u(.87,4.82),h),
              'chiseled' if j%5==2 else 'cave',9,.341)
    for j in range(31):
        y=u(-21.832,-1.861)
        x=u(-31.674,-22.053)
        s.rock('井底矿石',(x,y,-31.646),(u(2.41,3.77),u(2.107,4.189),u(7.343,15.172)),'cave',10,.267)
    for j in range(2):
        s.lamp('井下青光',(-16.896+28*j,-12,-20.366),1246,'79adbd',12.813,(-9.346+22*j,-10.916,-33.419))
    # A rope lift rises in front of the southern guard bay, clear of the bridge and its approach.
    s.group('南岸 · 矿石绞架')
    k=Kit(s,'手摇辘轳和吊斗')
    for x in [-17.261,18.631]:
        for d in [-1,1]:
            xp=x+d*1.41
            k.box((xp,-25.26,2.378),(.356,.41,4.966),'beam')
            k.box((xp,-25.26,.396),(.779,.835,.856),'ashlar')
            k.beam((xp,-29.133,0),(xp,-25.298,3.829),.249,.366,'wood')
            k.beam((xp,-25.279,4.57),(xp,-21.394,4.57),.297,.398,'beam')
            k.beam((xp,-25.246,2.367),(xp,-21.98,4.525),.296,.263,'wood')
            for v in [-24.969,-22.694]:
                k.box((xp,v,4.556),(.353,.178,.504),'iron')
        k.rod((x-1.68,-21.807,4.398),(x+1.68,-21.807,4.398),.299,'wood',12)
        k.rod((x-1.992,-25.216,1.78),(x+1.992,-25.216,1.78),.324,'wood',12)
        for m in range(9):
            xp=x-.361+.083*m
            k.rod((xp,-25.216,1.78),(xp+.064,-25.216,1.78),.407,'weave',12)
        k.rod((x,-25.616,1.788),(x,-25.616,4.683),.062,'weave',7)
        k.rod((x,-25.616,4.683),(x,-21.803,4.683),.062,'weave',7)
        k.rod((x,-21.803,4.683),(x,-21.491,4.431),.062,'weave',7)
        k.rod((x,-21.491,4.431),(x,-21.491,-5.173),.062,'weave',7)
        for d in [-1,1]:
            k.rod((x,-21.491,-5.151),(x+d*.691,-21.491,-6.238),.039,'iron',6)
        k.rod((x,-21.491,-7.147),(x,-21.491,-6.172),.58,'wood',13,.763)
        for t in (-7.01,-6.248):
            k.rod((x,-21.491,t-.076),(x,-21.491,t+.076),.81 if t>-6.637 else .684,'iron',13)
    k.finish(.012)


def fittings(s):
    """Removable items on the council table, copper-lined skylight and trolley dock furnishings."""
    s.group(LIDS[1])
    k=Kit(s,'风井 · 切角封边与檐槽')
    z=HIGH
    # Seal both triangular spandrels in the formerly rectangular stone opening.
    for d in (-1,1):
        k.poly('cave',[(u*d,v,z+h) for h in [12.814,14.786] for u,v in [(2.498,60.043),(2.654,64.864),(-.014,64.864)]],[f if d==1 else tuple(reversed(f)) for f in sides(3)])
        k.beam((d*2.496,60.072,z+12.812),(.002*d,64.863,z+12.812),.169,.217,'bronze')
    k.beam((-2.632,60.064,z+12.809),(2.632,60.064,z+12.809),.177,.211,'bronze')
    k.finish(.011)
    s.group('北殿 · 打制铜盘与切面石案')
    y=57.692
    k=Kit(s,'斜面石台、嵌铜线与包角')
    # Stepped foot, inlaid slate surface and a bronze band on every edge.
    for h,thick,r,mat in [(0.,.118,.973,'chiseled'),(.973,.019,.972,'bluegrey23')]:
        k.poly(mat,[(u*r,y+v*r,z+t) for t in [h,h+thick] for u,v in
              [(0,-4.203),(1.887,-2.426),(1.887,2.426),(0,4.203),(-1.887,2.426),(-1.887,-2.426)]],sides(6))
    for r,w in [(.917,.019),(.862,.009)]:
        points=[(u*r,y+v*r,z+.993) for u,v in
              [(0,-4.203),(1.887,-2.426),(1.887,2.426),(0,4.203),(-1.887,2.426),(-1.887,-2.426),(0,-4.203)]]
        k.strip(points,w,.009,'gilt')
    for i in range(5):
        yy=54.927+1.394*i
        k.rod((0,yy,z+.991),(0,yy,z+1.002),.306,'bronze',8)
        k.rod((0,yy,z+1.001),(0,yy,z+1.004),.256,'chiseled',8)
        for d in [-1,1]:
            # Anchor and cap each stone bench foot.
            k.box((d*2.791,yy,z+.047),(.611,.616,.094),'chiseled')
            k.box((d*2.791,yy,z+.463),(.706,.702,.053),'bronze')
            u=abs(yy-y)
            clip=1.887-1.887*max(0.,u-2.426)/(4.203-2.426)
            k.box((d*(clip-.046),yy,z+.938),(.188,.122,.124),'gilt')
    for d in (-1,1):
        for q in [-1,1]:
            k.beam((d*.663,y+q*2.95,z+.994),(0,y+q*3.476,z+.994),.025,.011,'bronze')
    k.finish(.003)
    s.group('北殿 · 可移走的杯盘与灯')
    for j in range(5):
        yy=54.927+1.394*j
        if j%2==0:oil_lamp(s,0,yy,z+1.004,1.169 if j==2 else .879)
        for d in [-1,1]:
            if (d,j) in [(-1,0),(1,4)]:continue
            t=.848+.078*sin(5.33*j)
            lathe(s,'八棱饮盏',(d*1.308,yy+.186*d,z+.993),[(.122*t,.0),(.109*t,.033),
                 (.063*t,.042),(.067*t,.099),(.113*t,.139),(.139*t,.237),(.132*t,.251),
                 (.119*t,.251),(.106*t,.17),(.042*t,.147)],'bronze',8)
    s.group('东料库 · 起吊架、门框与护角')
    z=FREIGHT
    k=Kit(s,'料栈 · 护角、滑轮和嵌铜门框')
    for j,y in enumerate([-2.923,9.357,21.577]):
        for sign in [-1,1]:
            yy=y+sign*1.627
            k.box((24.977,yy,z+1.817),(.419,.313,3.655),'beam')
            k.box((24.967,yy,z+.261),(.581,.456,.529),'chiseled')
            for h in (.66,1.379,3.322):
                k.box((24.978,yy,z+h),(.453,.361,.133),'iron')
                for d in (-1,1):
                    k.rod((24.747,yy+d*.097,z+h),(24.709,yy+d*.097,z+h),.031,'bronze',7)
            k.beam((24.992,yy,z+2.572),(24.992,y+sign*.831,z+3.573),.204,.169,'cedar')
        k.box((24.981,y,z+3.627),(.471,3.952,.346),'wood')
        k.box((24.713,y,z+3.638),(.078,3.943,.039),'bronze')
        if j!=1:
            k.box((23.963,y,z+4.454),(3.194,.256,.249),'beam')
            k.beam((23.878,y,z+4.379),(25.294,y,z+3.68),.183,.175,'wood')
            k.rod((22.769,y-.132,z+4.237),(22.769,y+.132,z+4.237),.278,'iron',16)
            k.rod((22.769,y-.167,z+4.237),(22.769,y+.167,z+4.237),.097,'bronze',10)
            k.rod((22.549,y,z+4.322),(22.549,y,z+3.129),.03,'weave',8)
            k.rod((22.987,y,z+4.322),(22.987,y,z+3.129),.03,'weave',8)
            k.rod((22.767,y-.092,z+3.099),(22.767,y+.092,z+3.099),.229,'iron',16)
    k.finish(.011)
    for j in range(2):
        z=4.32*j
        s.group(LIDS[2] if j else '西岩 · 窗棂与灶台配件')
        k=Kit(s,'双窗包边与生活器具')
        for y in [6.976,13.998,21.02]:
            for d in (-1,1):
                cy=y+2.193*d
                for h in [1.11,2.754]:
                    k.box((-21.93,cy,z+h),(.777,1.927,.087),'bronze')
                for x in [-22.253,-21.641]:
                    for a in [-1,1]:
                        k.beam((x,cy+a*.918,z+2.176),(x,cy+a*.37,z+2.758),.088,.11,'chiseled')
            k.rod((-27.667,y-3.356,z+1.989),(-27.667,y-2.46,z+1.989),.042,'iron')
            k.rod((-28.314,y-2.524,z+2.012),(-27.265,y-2.524,z+2.012),.041,'bronze')
            k.rod((-28.267,y-2.524,z+2.012),(-28.267,y-3.428,z+2.012),.039,'iron')
            for a in range(3):
                x=-28.137+a*.285
                k.rod((x,y-2.524,z+2.041),(x,y-2.524,z+1.446+.114*(a%2)),.026,'iron',7)
                k.rod((x,y-2.507,z+1.473+.114*(a%2)),(x,y-2.565,z+1.473+.114*(a%2)),.086,'bronze' if a%2 else 'iron',10)
        k.finish(.005)


def mineral(s):
    from surfaces import Graph
    import bpy
    for m in tuple(bpy.data.materials):
        token=m.get('类别')
        if token not in {'cave','ashlar','ash','chiseled','rock','slate','bronze'} or not m.node_tree:continue
        tree=m.node_tree
        g=Graph(tree)
        bsdf=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
        c=bsdf.inputs['Base Color'].links[0].from_socket
        geo=g.node('NewGeometry',-892,882,'全局位置').outputs['Position']
        cut=g.noise(geo,(1.319,.721,4.017),.334,-412,973,'层状岩脉')
        wet=g.linear(.336,.728,0,.602 if token!='bronze' else .348,cut,17,984,'矿迹')
        c=g.tint(c,'392e21' if token!='bronze' else '485340',wet,276,971,'矿脉')
        fine=g.noise(geo,(1.248,1.583,2.187),6.14,-319,1373,'石屑')
        t=g.linear(.299,.688,.0,.356,fine,211,1372,'微粒')
        c=g.tint(c,'2c3440',t,617,1034,'研磨')
        g.link(c,bsdf.inputs['Base Color'])
        bsdf.location=(931,613)
        next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL').location=(1271,612)
        if token=='bronze':
            g.link(g.linear(.289,.794,.324,.572,fine,612,1289,'包浆'),bsdf.inputs['Roughness'])


def build(s:Stage):
    pigments()
    RECIPES.update({'ink23':('暗涧','07171e','193235',.663,.218,.223,.039),'bluegrey23':('玄色石','202935','545f67',.41,.634,.083,.014),'glow':('薄晶天隙','94aeba','eff5fe',.391,.431,0,.001)})
    cavern(s)
    road=bridge(s)
    homes=chambers(s)
    high=council(s)
    freight=works(s)
    forge_steps=forge(s)
    spur(s)
    inlays(s)
    workings(s)
    fittings(s)
    crowns(s,ratio=.678)
    striations(s,{'井底矿石','悬岩','山谷裸石','山隘玄石','断崖折角','石壁节理','崖口上岩','落砾'},.052)
    finish(s,'cave')
    mineral(s)
    for k,col,value in [('amber','ffbe59',2.67),('glow','dcf4ff',1.387)]:
        b=next(n for n in material(k).node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        b.inputs['Emission Color'].default_value=(*rgb(col),1.)
        b.inputs['Emission Strength'].default_value=value
    s.daylight((-1.914,-3.81,8.624),3.77,.715,'dceefa','a6c6ea',6.83)
    survey(s,road,homes,freight,forge_steps,high)

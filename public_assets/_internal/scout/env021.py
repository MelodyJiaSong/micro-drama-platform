"""双瀑栖谷 · 河谷两岸的石桥、台地、三组客舍、叶拱厅与临崖藏书廊。"""
from math import pi,cos,sin,tau,sqrt
from mathutils import Vector
from blocks import Stage, loop, sides
from settlement import (Kit, pigments, surface, stairs, station, balustrade, pier, gathered_roof,
                        pitched_roof, bed, books, ring_wall)
from dressing import canopy, leaves, table, lathe, crock, basket
from surfaces import finish
import highland21
from landscape import striations, crowns
from dressing import oil_lamp, boarding
from palette import rgb, material, RECIPES

BANK = 3.12
TERRACE = 6.18
FLOOR = 7.146
LIDS = ['西台 · 揭顶与二层楼板','北台 · 议事厅屋架','东台 · 藏书廊及望亭屋顶']


def leafarc(s,x,y,z,span,h,yaw=0,mat='limestone',th=.18):
    """Mirrored ogives with an inner timber leaf and narrow gilt backs."""
    at=station(x,y,yaw)
    k=Kit(s,'叶尖拱与垂花')
    for sign in [-1,1]:
        def path(i,t,off=0):
            f=i/14
            return at(sign*span*(.5-.5*f**2.4)*t,off,z+h*f)
        for i in range(14):
            k.beam(path(i,1),path(i+1,1),th*1.61,th,mat)
            k.rod(path(i,1,-th*.841),path(i+1,1,-th*.841),th*.138,'gilt')
            for d in [-1,1]:
                a=i/14
                b=(i+1)/14
                def minor(t):return at(sign*span*(.5-.5*t**1.526),d*th*.4,z+h*(t-.06*sin(pi*t)))
                k.rod(minor(a),minor(b),th*.202,'wood',7)
            if i in [4,8,11]:
                k.rod(path(i,1),minor(i/14),th*.12,'bronze',7)
    k.finish()


def lattice(s,x,y,z,w,h,yaw=0,frost=True):
    at=station(x,y,yaw)
    lattice=Kit(s,'透光格扇')
    for d in [-1,1]:
        lattice.box(at(d*w*.5,0,z+h*.5),(.11,.16,h),'wood',yaw)
        lattice.box(at(0,0,z+h*.5+d*h*.5),(w+.12,.17,.11),'sandwood',yaw)
    if frost:
        s.box('青玻璃',at(0,0,z+h*.5),(w,.027,h),'nebula',.002,yaw).visible_shadow=False
    for j in range(1,7):
        u=w*(j/7-.5)
        lattice.box(at(u,0,z+h*.5),(.042,.071,h),'wood',yaw)
        if j<6:
            for d in [-1,1]:
                lattice.beam(at(u,-.023,z+h*(.68 if d<0 else .80)),
                             at(u+w/7,-.023,z+h*(.80 if d<0 else .68)),.042,.036,'gilt')
    for i in range(1,4):
        lattice.box(at(0,0,z+h*i/4),(w,.085,.039),'wood',yaw)
    lattice.finish(.005)


def forest(s):
    s.group('山谷与林径')
    highland21.ridge(s,0,8,69,63,0,54)
    s.floor('溪床',-92,-21,92,47,-1.06,'stone',3)
    # A stepped, mossy shore closes the space between cliff piers and the stream.
    s.floor('谷底',-118,-102,118,112,-2.421,'rock',2.415)
    s.ground('北溪滩',[-75,-1.923,75,44],
        lambda x,y:-.169+min(max(0,y),9)*.137+.102*sin(x*2.098+.85*y)+.063*sin(y*1.326+x*.389)
           -1.57*max(0,min(1,(3.392-abs(abs(x)-37.705))*1.633)),'moss',201,82)
    s.ground('山脚植被',[-105,-88,105,-56.631],
         lambda x,y:1.612+1.137*sin(x*.108-y*.142)+.67*cos(y*.291+x*.158),'moss',93,73)
    s.ground('水纹',[-78,-18.83,78,.82],lambda x,y:.0072*sin(y*2.51+x*.138+1.39*sin(x*.634+y*.18))+.0098*sin(2.17*x-y+.68*sin(y*1.626))+.005*cos(y*5.24+x*.782),
             'water',251,96)
    s.floor('南岸岩基',-72,-67,72,-18.306,2.651,'soil',5.3)
    s.ground('林坡',[-72,-64,72,-18.17],
             lambda x,y:2.958+.117*sin(x*.44+y*.32)+.141*max(0,abs(x)-7.21)*(1.23+.46*sin(y*.27)),
             'moss',127,65)
    surface(s,'接桥路',(-3.017,-37.442,3.03,-17.991),BANK,.48,'slab',1.62,1.037,
            ('slab','slab','road','limestone'))
    s.slab('入谷路',[(0,-37.4,BANK),(.34,-41,3.24),(5.139,-47.13,3.38),(5.819,-55.172,3.53),
            (2.172,-63.739,3.73)],5.412,.427,'road')
    for d in [-1,1]:
        for j in range(41):
            x=d*s.r(7.94,52.63)
            y=s.r(-47.01,-18.31)
            if x<0 and y<-26 and abs(x-1.05*(y-11))<11:continue
            if j<12:
                canopy(s,x,y,2.771,s.r(6.4,11.77),.264,'autumn','copperleaf')
            else:
                s.tree(x,y,2.64,s.r(5.118,13.122),.25,'autumn' if j%3 else 'copperleaf')
        for i in range(75):
            x=d*s.r(4.21,45.096)
            y=s.r(-18.667,-15.41) if i<45 else s.r(-2.48,.11)
            s.rock('岸石',(x,y,s.r(-.34,.46)),(s.r(.52,2.21),s.r(.42,1.377),s.r(.331,1.926)),
                   'ashlar' if i%2 else 'wet',9)
    for i in range(22):
        x,y=s.r(-32,32),s.r(-15.968,-1.834)
        if abs(x)<4.86:continue
        s.rock('破水卵石',(x,y,-.186),(.92,.78,s.r(.264,.712)),'wet',9)
    s.group('北岸台地 · 双瀑与谷底')
    for d in [-1,1]:
        x=d*37.12
        for k in range(13):
            xx=d*((46.195 if d>0 else 42.98)+k*1.94)
            s.rock('侧崖',(xx,23+k*.691,5.121),(5.99,17.19,s.r(6,18)),'rock',12)
        for j in range(20):
            xx=d*s.r(41.943,47.939)
            yy=s.r(3.119,34.77)
            s.rock('苔崖',(xx,yy,1.843),(s.r(1.343,2.063),2.831,s.r(1.829,6.43)),'rock',10)
            if j%3==0:
                canopy(s,xx,yy,3.279,s.r(5.481,10.96),.227,'autumn','copperleaf')
        for off in [-1,1]:
            s.rock('峡壁折面',(x+off*5.17,41.91 if d<0 else 37.1,13),(4.189,7.476,20.642),'ashlar',13)
        for k in range(22):
            xx=d*(k*2.99+.2)
            z=s.r(6.782,10.438)+2.664*sin(k*.371)
            s.rock('后山',(xx,52.51,z),(s.r(4.8,7.1),7.276,z+13.096),'rock' if k%3 else 'ashlar',12,.164)
            s.tree(xx,48.119,z*1.815+.89,s.r(5,12),.324,'autumn',(.22,.35))
        s.floor('瀑潭',min(35.45*d,40.46*d),-.16,max(35.45*d,40.46*d),40,.026,'water',1.192)
        for j in range(3):
            pts,fs=[],[]
            for i in range(52):
                f=i/51
                y=35.55-13.13*sqrt(f)-2.31*f
                z=33.021-33.598*f
                for k in range(19):
                    xx=x+(k-9)*(.216+.166*f)+j*.242+.097*cos(21*f+k*1.367)+.118*cos(f*12.37+j*3)
                    yy=y+sin(k*.818+j+f*3.119)*.343+.149*sin(i*.673+k*.901)+.339*j+.246*sin(3.274*f+.726*k)
                    pts.append((xx,yy,z+.083*sin(k*1.214+f)))
                    a=i*19+k
                    if i*k:fs.append((a-20,a-1,a,a-19))
            s.mesh('瀑布水帘',pts,fs,'mist' if j==0 else ('foam' if j==1 else 'water'),smooth=True)
        for k in range(37):
            s.rock('潭面白浪',(x+s.r(-2,2),s.r(17.26,21.074),.101),
                   (.80,.97,s.r(.15,.72)),'foam',8,.212)
    # Strands, spray, and the lip are separate from the thicker sheet visible at a distance.
    from random import Random
    fx=Random(8727)
    for d in [-1,1]:
        x=d*37.12
        film=Kit(s,'瀑唇、细流和断续水雾')
        for i in range(65):
            offset=fx.uniform(-2.063,2.112)
            start=fx.uniform(.035,.45)
            end=fx.uniform(max(.67,start+.37),1.)
            old=None
            for j in range(29):
                f=start+(end-start)*(j/28)
                y=35.55-13.13*sqrt(f)-2.31*f-.711-.222*sin(19*f+i*.737)-.033*cos(77*f-i)
                z=33.021-33.598*f
                p=(x+offset*(1+.459*f)+.147*sin(i+9.19*f),y,z)
                if old is not None:
                    m='foam' if i%4==1 else ('water' if i%3==0 else 'mist')
                    film.rod(old,p,.012+.034*abs(sin(f*41+i)),m,5)
                old=p
        film.finish()
        for i in range(31):
            s.rock('溅浪',(x+fx.uniform(-2,2),fx.uniform(17.266,19.931),fx.uniform(.34,1.027)),
                 (.31,.44,fx.uniform(.3,1.216)),'mist',9,.25)
    # Independent cliff strata support the buildings. The east observatory rests on corbels.
    for a,b,c,e in [(-35.67,8.94,32.25,37.83),(-11.33,23.55,11.33,43.28)]:
        s.floor('原生岩',a,b,c,e,5.787,'rock',9.16)
        for i in range(round((c-a)*.68)):
            x=s.r(a+.65,c-.65)
            if b<9 and abs(x)<8:continue
            s.rock('外露岩层',(x,b+1.042,s.r(-1.447,.167)),(2.274,s.r(2.131,4.179),3.842),
                   'ashlar' if i%4 else 'rock',10,.128)
    s.floor('北岸石脚',-5.78,-.102,5.78,9.05,BANK-.09,'rock',5.11)
    surface(s,'桥尾平台',(-5.45,-.044,5.45,2.119),BANK,.36,'limestone')
    for d in [-1,1]:
        x=d*4.331
        s.box('台阶翼墙',(x,5.694,2.689),(1.397,7.191,6.096),'ashlar',.036)
        s.box('台阶翼墙冠',(x,5.681,5.81),(1.621,7.368,.231),'limestone')
        for j in range(3):
            pier(s,x,2.468+j*2.94,5.918,1.72,.213,'limestone','warm')
    surface(s,'整片院台',(-35.663,9,32.241,37.814),TERRACE,.376,'slab',1.894,1.376,('slab','slab','road'))
    for xa,xb in [(-35.673,-4.095),(4.095,31.46)]:
        s.box('正面收边',((xa+xb)/2,8.934,5.692),(xb-xa,.624,.946),'limestone')
        balustrade(s,'临溪雕栏',[(xa,9.15,TERRACE),(xb,9.15,TERRACE)])
    for i in range(2):
        for j in range(7):
            x=(-1 if not i else 1)*s.r(11.43,34.339)
            s.tree(x,39.32,TERRACE-.18,s.r(6.73,12),.204,'autumn' if j%2 else 'leaf')
    for x,y in [(-10.661,19.709),(9.695,20.35),(-33.51,16.468),(16.753,24.72),(28.55,26.173)]:
        canopy(s,x,y,6.092,7.828,.26,'autumn','copperleaf')
        ring_wall(s,'围树石圈',x,y,1.49,6.176,.487,.245,0,tau,'limestone')
        s.post('护树泥',x,y,6.15,6.49,1.398,'soil',n=30)
    leaves(s,'圆庭落叶',[(s.r(-11.193,11.193),s.r(9.41,22.381),6.191,.109,.046) for k in range(692)],'autumn')


def bridge(s):
    s.group('下城 · 单孔桥与守望灯楼')
    def top(f):return BANK+1.366*sin(pi*f)
    line=[(0,-18+j*.36,top(j/50)) for j in range(51)]
    s.slab('拱桥石板',line,5.976,.403,'limestone',.014)
    b=Kit(s,'石栏与拱券')
    for i in range(50):
        f,g=i/50,(i+1)/50
        def soffit(t):return .214+3.47*sqrt(max(0,1-(2*t-1)**2))
        pts=[(x,-18+18*t,z) for x in [-2.803,2.803] for t,z in [(f,soffit(f)),(g,soffit(g)),
                     (g,top(g)-.38),(f,top(f)-.38)]]
        b.poly('ashlar' if i%5==0 else 'slab',pts,sides(4))
        for d in [-1,1]:
            for idx,u,w in [(0,.147,.319),(1,.928,.214),(2,1.036,.272)]:
                b.beam((2.817*d,-18+18*f,top(f)+u),(2.817*d,-18+18*g,top(g)+u),
                       w,.285 if idx==0 else .123,'shell' if idx else 'warm')
            b.rod((2.817*d,-18+18*f,top(f)+.22),(2.817*d,-18+18*f,top(f)+.947),
                    .074,'limestone',8)
            b.beam((2.808*d,-18+18*f,soffit(f)+.104),(2.808*d,-18+18*g,soffit(g)+.104),
                    .245,.284,'shell')
        b.beam((-2.67,-18+18*f,top(f)+.006),(2.67,-18+18*f,top(f)+.006),.018,.013,'ash')
    b.finish()
    for d in [-1,1]:
        x,y=d*3.46,-18.318
        s.box('守望灯基',(x,y,2.244),(1.594,1.594,3.213),'stone',.052)
        s.box('灯基线脚',(x,y,3.976),(1.736,1.736,.319),'shell',.03)
        for a in loop(6):
            dx,dy=.633*cos(a),.633*sin(a)
            s.post('灯亭小柱',x+dx,y+dy,4.129,6.615,.066,'warm',n=8)
        gathered_roof(s,'桥头灯帽',x,y,6.614,1.083,1.083,1.594,6)
        s.post('灯芯',x,y,4.371,5.836,.166,'amber',n=9)
        for off in [-1,1]:
            s.tube('吊灯托',(x,y,5.964),(x+off*.613,y,6.521),.041,'gilt',n=7)
    return line


def court(s):
    s.group('中台 · 议事圆庭')
    k=Kit(s,'十二瓣嵌石')
    for j in range(12):
        at=station(0,16.58,j*pi/6)
        for d in [-1,1]:
            for i in range(16):
                def p(idx):
                    u=idx/16
                    return at(.452*sin(pi*u)*d,-1.614-2.816*u,TERRACE+.014)
                k.beam(p(i),p(i+1),.069,.014,'bronze' if j%2 else 'ashlar')
    k.finish()
    for r in [1.52,4.942,5.281,5.827]:
        s.hoop('地面铜环',(0,16.58,TERRACE+.009),r-.03,r+.03,.021,'gilt',n=80)
    for i in range(4):
        a=i*pi/2
        ring_wall(s,'矮石凳',0,16.58,4.896,TERRACE,.378,.467,a+.332,a+1.24,'limestone')
        ring_wall(s,'弧凳面',0,16.58,4.896,TERRACE+.378,.117,.629,a+.32,a+1.255,'shell')
    s.post('圆庭石台',0,16.58,TERRACE,TERRACE+.467,.834,'limestone',n=42)
    s.post('圆庭压面',0,16.58,TERRACE+.447,TERRACE+.579,1.111,'shell',n=48)
    low=stairs(s,'接引长阶',(0,2.1,BANK),(0,9,TERRACE),7.18,18,'limestone','shell')
    upper=stairs(s,'门廊宽阶',(0,24,TERRACE),(0,26.4,FLOOR),8.2,6,'limestone','shell')
    return low,upper


def hall(s):
    s.group('北台 · 三叶议事厅')
    surface(s,'厅堂',(-9.584,26.36,9.584,40.487),FLOOR,1.52,'shell',1.163,.882,('slab','limestone','shell'))
    surface(s,'入厅基台',(-9.506,26.426,9.506,40.315),FLOOR-.122,4.46,'limestone',3.5,3.65)
    for y in (27.041,39.876):
        for x in [-9,-3,3,9]:
            pier(s,x,y,FLOOR,5.471,.282,'limestone','shell')
            if y<28:
                for dx in [-.293,.293]:
                    s.post('缠枝抱柱',x+dx,y,FLOOR+.17,FLOOR+5.193,.092,'warm',n=12)
        for x in [-6,0,6]:
            leafarc(s,x,y,FLOOR+5.311,6,4.38 if x==0 else 3.52,0,'shell',.282)
    for d in [-1,1]:
        x=d*9.014
        for j in range(4):
            y=27.041+3.209*j
            if j: pier(s,x,y,FLOOR,5.451,.224,'limestone','shell')
            leafarc(s,x,y+1.604,FLOOR+5.342,3.211,2.08,pi/2,'warm',.187)
        s.box('厅侧裙墙',(x,33.447,FLOOR+.69),(.327,12.81,1.38),'limestone')
        s.box('腰线',(x,33.447,FLOOR+1.41),(.443,12.906,.128),'shell')
        for j in range(4):
            y=28.63+3.208*j
            lattice(s,x,y,FLOOR+1.478,2.83,3.748,pi/2,False)
        for j in range(3):
            xx=d*(3.213+j*1.967)
            s.box('后壁石饰',(xx+d*.914,40.136,FLOOR+3.165),(1.991,.465,6.357),'warm')
            s.box('书墙凹壁',(xx+d*.907,39.883,FLOOR+2.159),(1.673,.075,3.201),'wood')
            books(s,(xx+.142*d,39.447),(xx+1.656*d,39.447),FLOOR+.466,6)
        s.box('侧门矮栏',(d*6,27.04,FLOOR+.661),(5.83,.321,1.317),'warm')
        s.box('侧门压栏',(d*6,27.04,FLOOR+1.369),(5.953,.433,.146),'shell')
    # A clear lancet with individual branching mullions keeps the woodland visible across the ring.
    lattice(s,0,40.063,FLOOR+.761,5.821,5.36,0,False)
    for x in [-1.866,0,1.866]:
        leafarc(s,x,39.958,FLOOR+4.673,1.862,1.491,0,'cedar',.092)
    for x in [-6,-3,3,6]:
        for v in [27.25,39.484]:
            for d in [-1,1]:
                s.tube('灯下铜片',(x,v,FLOOR+2.279+d*.232),(x,v,FLOOR+2.279+d*.38),.221,'bronze',r2=.091,n=8)
            s.tube('长明灯',(x,v,FLOOR+2.049),(x,v,FLOOR+2.529),.135,'amber',n=8)
            s.tube('吊灯索',(x,v,FLOOR+2.664),(x,v,FLOOR+(5.641 if abs(x)==3 else 6.956)),.018,'bronze',n=6)
            s.lamp('卷叶灯',(x,v-.104,FLOOR+2.309),48,'ffd790',.367)
    tree_state=s.rnd.getstate()
    for x in [-2.06,-.765,1.397,2.064]:
        s.tree(x,43.869,4.779,10.144+.89*cos(2.831*x),.244,'autumn' if x<0 else 'leaf')
    s.rnd.setstate(tree_state)
    s.box('主窗基',(0,40.121,FLOOR+.369),(6.21,.45,.752),'limestone')
    s.box('北过梁',(0,40.12,FLOOR+6.38),(18.45,.46,.32),'wood')
    s.group('议事厅 · 圆桌与席位')
    x,y=0,33.699
    lathe(s,'木座',(x,y,FLOOR),[(1.142,0),(1.204,.108),(.544,.352),(.492,.548),
          (.617,.599),(1.622,.739),(1.694,.839),(1.661,.892)],'wood',36)
    s.hoop('镶铜桌边',(x,y,FLOOR+.852),1.634,1.693,.054,'gilt')
    for i in range(12):
        if i in [6,0]:continue
        a=i*pi/6
        cx,cy=x+2.332*sin(a),y-2.332*cos(a)
        at=station(cx,cy,a)
        seat=Kit(s,'曲背靠椅')
        seat.box(at(0,0,FLOOR+.446),(.694,.568,.094),'wood',a)
        for u in [-.264,.264]:
            for v in [-.224,.224]:
                seat.box(at(u,v,FLOOR+.237),(.081,.089,.477),'wood',a)
            seat.beam(at(u,-.209,FLOOR+.411),at(u,-.341,FLOOR+1.094),.077,.092,'wood')
        for j in [0,1]:
            seat.box(at(0,-.314,FLOOR+.821+j*.203),(.614,.076,.121),'cedar',a)
        seat.finish(.01)
    ring=Kit(s,'圆桌镂空裙边')
    for i in range(18):
        angle=tau*i/18
        def point(t):
            return (1.464*cos(angle+t*tau/18),33.699+1.464*sin(angle+t*tau/18),
                FLOOR+.151+.551*sin(pi*t)**.645)
        for j in range(10):ring.rod(point(j/10),point((j+1)/10),.053,'wood',8)
        ring.rod(point(0),(point(0)[0],point(0)[1],FLOOR+.014),.069,'bronze',8)
    ring.finish()
    for r in [2.98,3.079,3.187]:
        s.hoop('厅地铜圈',(0,y,FLOOR+.012),r-.017,r+.017,.02,'gilt',n=64)
    s.group(LIDS[1])
    for x in [-9,-3,3,9]:
        s.box('廊柱顶梁',(x,33.466,FLOOR+5.463),(.351,14.56,.35),'wood')
    for y in [27.041,30.248,33.455,36.662,39.876]:
        for d in [-1,1]:
            s.beam('木弧交架',(d*9,y,FLOOR+5.431),(d*5.25,y,FLOOR+8.851),.268,.352,'cedar')
            s.beam('木弧交架',(d*5.25,y,FLOOR+8.851),(0,y,FLOOR+10.48),.24,.354,'cedar')
            s.beam('厅柱侧枝',(d*3,y,FLOOR+5.47),(d*4.92,y,FLOOR+8.793),.179,.19,'wood')
        leafarc(s,0,y,FLOOR+5.493,6,4.653,0,'cedar',.196)
    fan=Kit(s,'交织拱肋与铜棱')
    for side in [-1,1]:
        for j in range(4):
            v=27.041+3.209*j
            for q in [-1,1]:
                for e in [-1,1]:
                    def pt(t):
                        f=t/18
                        u=(f**1.756)
                        return (side*(9-6*u),v+1.606+e*1.606*(1-u)+q*.061,
                                FLOOR+4.25+3.538*f+.353*sin(pi*f))
                    for i in range(18):
                        fan.rod(pt(i),pt(i+1),.097 if q==-1 else .039,'sandwood' if q<0 else 'bronze',8)
        for j in (0,1,2,3):
            x=3*side
            y=27.041+3.209*j
            for i in range(12):
                def p(t):
                    f=t/12
                    return (x*(1-f**1.795),y+1.608*f,FLOOR+5.358+3.693*f)
                fan.rod(p(i),p(i+1),.112,'sandwood')
    fan.finish()
    # A bowed ridge roof with lifted ends. Both halves have actual soffits and standing seams.
    kit=Kit(s,'孔雀绿铜屋顶')
    def surface_pt(d,i,j):
        f=i/18
        p=j/24
        u=(p-.5)*2
        h=5.938+4.766*(1-f)**1.736+.38*f**8+1.233*u**6
        return (d*10.136*f,25.486+16.128*p,FLOOR+h)
    for d in [-1,1]:
        for i in range(18):
            for j in range(24):
                pts=[surface_pt(d,p,q) for p,q in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]]
                if d<0:pts.reverse()
                kit.poly('laurel',[(x,y,z-.15) for x,y,z in pts]+pts,sides(4))
                if i%3==0:kit.rod(pts[0],pts[3],.029,'bronze')
                if j in (0,23):
                    idx=0 if (j==0)==(d>0) else 2
                    kit.beam(pts[idx],pts[idx+1],.284,.24,'gilt')
        for j in range(24):
            kit.beam(surface_pt(d,18,j),surface_pt(d,18,j+1),.183,.237,'bronze')
        for i in range(18):
            for j in [2,6,10,14,18,22]:
                a,b=surface_pt(d,i,j),surface_pt(d,i+1,j)
                kit.beam((a[0],a[1],a[2]-.222),(b[0],b[1],b[2]-.222),.189,.201,'wood')
    kit.finish()
    # Three pointed entrance canopies echo the three portal stones.
    for i in [-1,0,1]:
        x=i*6.0
        z=FLOOR+5.61
        cap=Kit(s,'三道披檐')
        for d in [-1,1]:
            for k in range(8):
                def pt(j,end):
                    f=j/8
                    return (x+d*3.119*f,25.226+end*3.887,z+(.264+3.99*(1-f)**1.38)*(1-.17*abs(i))+.13*end)
                cap.poly('laurel',[(a,b,c-e) for e in [.074,0] for a,b,c in
                         [pt(k,0),pt(k+1,0),pt(k+1,1),pt(k,1)]],sides(4))
                cap.beam(pt(k,0),pt(k+1,0),.132,.167,'gilt')
        cap.finish()
    s.group('议事厅 · 采光')
    s.lamp('拱顶温光',(0,33.78,13.17),1551,'ffe1af',5.656,(0,33.71,7.33))
    s.lamp('北方高窗',(0,37.415,11.37),469,'c9e9ff',3.452,(0,34.361,7.74))


def west(s):
    s.group('西台 · 客舍与阶梯')
    def dwelling(x,y,main=False):
        z=TERRACE
        levels=2 if main else 1
        for k in range(levels):
            b=z+k*3.69
            under='西台 · 客舍与阶梯' if not k else LIDS[0]
            s.group(under)
            s.floor('客舍木地板',x-4.46,y-.094,x+4.46,y+7.776,b+.036,'wood',.151)
            if main:
                boarding(s,x-4.292,y+.08,x+4.292,y+7.481,b+.043,.294,3.27)
                for side in (-1,1):
                    s.box('背墙立边',(x+side*4.026,y+7.403,b+1.624),(.143,.187,3.191),'wood')
                    s.box('背墙板芯',(x+side*2.416,y+7.482,b+1.456),(2.917,.057,2.672),'limestone')
                    for h in [.192,.269,2.782]:
                        s.box('背墙横压条',(x+side*2.42,y+7.418,b+h),(3.122,.099,.058),'wood')
                    s.box('背墙铜枝',(x+side*.858,y+7.397,b+1.588),(.054,.074,2.937),'gilt')
                for position in [y+1.63,y+5.792]:
                    for sign in [-1,1]:
                        s.beam('卧房弧梁',(x+sign*4.285,position,b+2.158),(x+sign*3.635,position,b+2.981),.114,.137,'wood')
                        s.beam('卧房弧梁',(x+sign*3.635,position,b+2.981),(x+sign*2.084,position,b+3.231),.114,.137,'wood')
                    s.beam('卧房横架',(x-2.086,position,b+3.231),(x+2.086,position,b+3.231),.115,.141,'wood')
                if not k:
                    table(s,'床边几',x-1.614,y+5.971,b+.052,.948,.87,.561,'cedar')
                    oil_lamp(s,x-1.684,y+5.957,b+.616,.893)
                    for q in range(4):
                        s.box('书案札记',(x+3.542,y+3.377,b+.878+.054*q),(.366,.281,.053),'bookred' if q%2 else 'ivory',.008,.22-.1*q)
            # A west-facing door is left for the external gallery upstairs.
            for lo,hi in [(-4.431,-1.011),(1.011,4.431)]:
                mid=x+(lo+hi)/2
                s.box('门侧基墙',(mid,y,b+.422),(hi-lo,.263,.847),'limestone')
                s.box('窗楣',(mid,y,b+2.987),(hi-lo,.262,.914),'warm')
                lattice(s,mid,y,b+.847,hi-lo-.142,1.702)
                for u in [lo+.046,hi-.046]:
                    s.box('窗梃',(x+u,y,b+1.568),(.193,.331,3.12),'wood')
            s.box('门头',(x,y,b+3.052),(2.11,.256,.89),'wood')
            s.box('北墙',(x,y+7.627,b+1.81),(9.043,.269,3.68),'warm')
            if not k:
                s.box('西卧墙',(x-4.411,y+3.789,b+1.831),(.282,7.814,3.706),'warm')
            else:
                for lo,hi in [(-.114,3.104),(4.83,7.661)]:
                    s.box('楼廊西墙',(x-4.411,y+(lo+hi)*.5,b+1.827),(.282,hi-lo,3.677),'warm')
                s.box('廊门头',(x-4.411,y+3.968,b+3.11),(.279,1.824,1.04),'wood')
            for u in [1.54,6.044]:
                s.box('侧墙实段',(x+4.429,y+u,b+1.823),(.291,3.214,3.693),'warm')
            for v,h in [(.483,.973),(3.139,1.04)]:
                s.box('侧窗下墙',(x+4.418,y+3.789,b+v),(.274,1.286,h),'limestone')
            lattice(s,x+4.416,y+3.792,b+.98,1.481,1.666,pi/2)
            for u in [-4.421,-1.039,1.039,4.421]:
                s.box('门廊承柱',(x+u,y-.148,b+1.852),(.25,.279,3.685),'wood')
            s.box('承梁',(x,y-.114,b+3.53),(9.013,.429,.318),'wood')
            leafarc(s,x,y-.224,b+2.337,2.064,.839,mat='wood',th=.115)
            for j in range(4):
                s.box('房顶梁',(x,y+.525+2.08*j,b+3.341),(8.703,.131,.225),'cedar')
            if k:
                s.floor('晒台',x-4.623,y-1.623,x+4.58,y+.114,b+.041,'cedar',.192)
                balustrade(s,'花栏',[(x-4.45,y-.28,b),(x-4.45,y-1.508,b),(x+4.45,y-1.508,b),(x+4.45,y-.069,b)],'wood','sandwood')
            bed(s,x-(2.49 if k else 3.028),y+(6.064 if k else 4.557),b+.04,wood='cedar',cover='ivory')
            table(s,'窗下书案',x+3.536,y+3.95,b+.04,.828,2.11,.804)
            table(s,'茶凳',x+2.461,y+3.935,b+.04,.51,.575,.44)
            crock(s,x+3.459,y+4.565,b+.85,.137,'lime')
            s.box('行李木箱',(x,y+6.887,b+.36),(1.571,.776,.641),'wood',.037)
            for d in [-1,1]:
                s.box('箱箍',(x+d*.55,y+6.887,b+.366),(.073,.79,.669),'iron',.009)
            s.lamp('卧房返光',(x+.418,y+3.86,b+2.943),352,'ffdda8',2.227,(x-.35,y+3.461,b+.3))
            s.lamp('窗下天光',(x+3.978,y+3.781,b+2.271),166,'ffedcf',1.182,(x+1.146,y+3.168,b+.74))
        s.group(LIDS[0])
        pitched_roof(s,x,y+3.146,z+3.671*levels,10.812,10.217,2.853,'laurel','wood','cedar',deep=True)
        s.group('西台 · 客舍与阶梯')
        for d in [-1,1]:
            s.post('柱廊',x+d*4.358,y-1.427,z,z+levels*3.644,.131,'wood',n=12)
    dwelling(-20,15,True)
    dwelling(-29.17,26.142)
    dwelling(-16.609,27.285)
    stair=stairs(s,'西楼外梯',(-25.757,10.466,TERRACE),(-25.757,18,9.87),1.923,21,'wood','cedar','wood')
    s.floor('二楼外廊',-26.872,17.984,-24.321,20.279,9.876,'wood',.244)
    balustrade(s,'楼梯围栏',[(-26.778,18.087,9.872),(-26.778,20.152,9.872),(-24.632,20.152,9.872)],'wood','sandwood')
    for x in [-26.66,-24.741]:
        for y in [18.137,20.116]:s.box('廊下支撑',(x,y,7.985),(.178,.189,3.734),'wood')
    return stair


def gallery(s):
    s.group('东台 · 藏书廊')
    surface(s,'廊内石地',(11.993,10.779,30,16.765),6.199,.212,'limestone')
    s.box('书廊实背',(21,16.674,8.592),(18.21,.413,4.855),'warm')
    for j in range(5):
        x=12.22+j*4.396
        pier(s,x,11,6.198,3.548,.191)
        s.box('书墙立柱',(x,16.214,8.474),(.217,.268,4.613),'wood')
        if j<4:
            leafarc(s,x+2.198,11,9.641,4.395,1.642,0,'warm',.211)
            books(s,(x+.217,16.111),(x+4.178,16.111),6.342,5,.367)
    balustrade(s,'朝水栏杆',[(12.14,11.,6.185),(29.88,11.,6.185)])
    for x in [12.119,29.884]:
        for a,b in [(11.023,12.727),(14.891,16.715)]:
            s.box('山墙',(x,(a+b)/2,8.511),(.34,b-a,4.671),'warm')
        s.box('廊口横楣',(x,13.82,10.135),(.338,2.28,1.322),'wood')
        leafarc(s,x,13.808,8.822,2.182,1.022,pi/2,'wood',.127)
    for x in [16.791,23.881]:
        table(s,'阅书桌',x,12.191,6.197,2.27,.793,.795)
        table(s,'阅书杌',x,12.946,6.197,.405,.41,.43)
    s.group(LIDS[2])
    pitched_roof(s,21,13.731,11.187,19.576,7.696,2.245,'laurel','wood','warm',deep=True)
    s.group('东台 · 悬挑观瀑亭')
    x,y=34.58,13.71
    surface(s,'挑廊',(29.89,12.637,33.28,14.833),6.198,.351,'warm')
    s.post('亭基',x,y,5.498,6.202,4.136,'limestone',n=8)
    lathe(s,'临崖斗拱',(x,y,-.543),[(.331,.02),(.592,1.603),(1.321,3.32),(3.64,6.12)],'stone',8)
    for i,a in enumerate(loop(8)):
        pt=lambda t:(x+3.792*cos(t),y+3.792*sin(t))
        u,v=pt(a)
        if i!=4:pier(s,u,v,6.206,3.428,.158)
        if i not in (3,4):
            balustrade(s,'临崖花栏',[(*pt(a),6.204),(*pt(a+pi/4),6.204)])
        s.beam('斜撑',(x,y,1.103),(u,v,5.574),.313,.394,'stone')
        s.beam('亭顶围枋',(u,v,9.642),(*pt(a+pi/4),9.642),.19,.239,'wood')
    table(s,'亭中矮凳',34.77,11.435,6.21,1.623,.441,.481)
    s.group(LIDS[2])
    gathered_roof(s,'观水八角亭',x,y,9.668,4.664,4.664,3.429,8,phase=0)
    s.group('书廊灯光')
    s.lamp('水面回光',(34.714,13.827,8.993),253,'ffe5c8',3.813,(35.072,16.143,7.369))
    s.lamp('瀑布冷漫反射',(36.832,16.031,15.813),1946,'b5d5ea',9.452,(35.721,14.033,5.482))
    s.lamp('藏书壁反光',(27.132,13.293,9.834),258,'ffe2b5',3.468,(26.12,15.819,6.953))
    s.lamp('侧廊漫反射',(21.132,14.554,10.334),392,'ffe2b5',5.168,(21.12,15.819,6.953))


def setup(s,line,first,upper,lift):
    p=BANK
    z=TERRACE
    a=FLOOR
    s.setup('桥北端中点的水面投影为原点。中轴向北，溪面高程 0，桥尾 3.12，院面 6.18，主厅 7.146。',[-47,-35,47,49],
        [(0,-29,p),*line,*first,(0,9.742,z),(0,13.741,z),(-2.288,14.651,z),(-2.288,18.428,z),
         (0,19.771,z),(0,22.743,z),*upper,(0,28.761,a),(0,30.177,a)],
        [('山谷','land',[-47,-35,47,49]),('溪流','water',[-47,-18,47,0]),('石桥','floor',[-3,-18,3,0]),
         ('东瀑','water',[35.45,0,40.46,39]),('西瀑','water',[-40.46,0,-35.45,39]),
         ('入城台阶','floor',[-3.58,2.1,3.58,9]),('中庭台地','floor',[-35.66,9,32.24,37.81]),
         ('主厅台阶','floor',[-4.1,24,4.1,26.4]),('三叶厅','floor',[-9.57,26.36,9.57,40.49]),
         ('议事圆台','wall',[-1.09,15.49,1.09,17.67]),('客舍','wall',[-24.44,15,-15.56,22.67]),
         ('西楼外梯','floor',[-26.72,10.466,-24.79,18]),('北客舍','wall',[-33.61,26.14,-24.73,33.82]),
         ('上客舍','wall',[-21.05,27.29,-12.17,34.95]),('藏书廊','floor',[12,10.78,30,16.77]),
         ('观瀑亭','floor',[30.46,9.61,38.72,17.83])],
        [('南岸林道',(0,-29,p),'南行绕入狭谷，回头见两座灯亭。'),('北岸台阶',(0,2.099,p),'十八级到中台石庭。'),
         ('议事厅门',(0,27.04,a),'从三道拱中间走进大厅。'),('西客舍',(-20,15,z+.036),'面向南面溪流。'),
         ('廊口',(12.12,13.81,z+.019),'穿过廊道到观瀑亭。')],
        [('西瀑',(-37.12,25.41,12)),('东瀑',(37.12,25.41,12)),('圆形石台',(0,16.58,6.759)),
         ('议事桌',(0,33.699,8.03)),('木床',(-23.028,19.56,6.75)),('藏书柜',(16.56,16.11,7.83)),('望亭',(34.58,13.71,9.67))],
        [('自桥上望向中央拱门',(0,-9,6.11),(0,28,11.289),True),
         ('隔着客舍西墙看不到床',(-27.48,19.32,7.66),(-23.137,19.32,7.49),False),
         ('藏书廊中轴可通望亭',(11,13.82,7.73),(34.56,13.82,7.73),True),
         ('中央圆案挡住脚下视线',(0,31.64,7.497),(0,35.756,7.497),False)])
    s.cameras(((-2.981,-31.554,7.218),(1.129,17.858,12.684),20),
              ((0,26.11,9.143),(0,-8.537,6.372),21),
              ((-18.21,-12.467,1.83),(-3.861,-8.059,3.611),20),
              ((-33.106,-51.412,38.817),(0,12.386,9.844),22.4),
              ((12.62,-12.583,106.46),(0,9.974,6.348),23))
    s.add_cameras([('court','庭前看主厅',(-5.613,14.305,7.788),(0,26.533,11.696),18),
                   ('hall','厅内北望',(-1.956,27.876,8.903),(0,38.858,11.41),17),
                   ('backhall','厅内反打',(.818,38.924,9.153),(0,26.949,9.622),18),
                   ('lodge','客舍正向',(-19.964,15.193,7.815),(-20.117,20.681,7.632),16),
                   ('backroom','客舍南望',(-20.36,21.371,7.687),(-19.927,14.217,7.446),18),
                   ('books','东向书廊',(12.744,13.891,7.882),(29.267,13.741,7.778),23),
                   ('watch','亭内观瀑',(32.482,12.117,7.461),(37.237,19.794,9.671),20)])
    s.structure('双瀑栖谷',
        [('cross','南岸与过溪石桥','outdoor',[-47,-35,-.45,47,9.26,38.67],'front side wide overhead',
          '唯一整跨石拱桥联通南北岸，桥头两座石基铜帽灯亭标出警戒点，拱下可顺水望见溪谷。'),
         ('court','北岸枫庭与客舍街','transition',[-35.68,8.98,6.03,33,37.83,16.11],'reverse court',
          '十八级长阶接四段弧凳围合的圆庭，中心保留石台。自此西入客舍、东入长廊、北登六级到主厅。'),
         ('hall','三叶议事厅','indoor',[-9.63,26.354,7.066,9.63,40.56,19.59],'hall backhall',
          '三道叶形门廊中间通行，北墙高窗和书柜，低圆桌两端各留一处空口，侧廊借山光。'),
         ('rooms','西台双层客舍','indoor',[-24.61,14.892,6.141,-15.4,22.887,15.974],'lodge backroom',
          '一楼西面是带帘低床，东窗下放写字台。独立木梯通往楼上和晒台。后排另有两栋低客舍。'),
         ('books','东台藏书廊','indoor',[11.921,10.773,6.149,30.114,16.86,13.721],'books',
          '沿北墙四组书架，阅书桌靠南侧通花栏，廊内中线可以一直通到尽头。'),
         ('watch','八角望亭','transition',[29.727,9.391,5.683,38.934,17.96,14.48],'watch',
          '八角挑亭由斜撑承托，临水台面有低凳，外侧栏杆俯视瀑潭和谷口。')],
        [('上岸长阶','cross','court',(0,9.104,z),'Y',6.78,2.61,.188),
         ('中央叶拱','court','hall',(0,27.041,a),'Y',5.087,4.94,.812),
         ('一层客房门','court','rooms',(-20,15,z+.036),'Y',1.746,2.287,.624),
         ('二层外廊门','court','rooms',(-24.411,18.962,9.903),'X',1.563,2.277,.634),
         ('西廊口','court','books',(12.119,13.82,6.199),'X',2.031,2.423,.533),
         ('东廊口','books','watch',(29.884,13.82,6.199),'X',2.031,2.423,.533)],
        [('桥心停步',(0,-9,4.486),.739),('圆庭分路',(0,13.739,z),.696),
         ('厅前回身',(0,29.47,a),.727),('客房取物',(-20.018,18.459,z+.036),.612),
         ('二楼落脚',(-22.211,18.962,9.907),.408),('书廊停步',(18.904,13.871,6.199),.6),
         ('观瀑转身',(34.179,13.858,6.203),.668)],
        [('入一层客舍',[(0,10.836,z),(-20,10.836,z),(-20,15,z+.036),(-20,18.459,z+.036),(-21.532,19.71,z+.036)]),
         ('上客舍外梯',[(0,9.742,z),(-25.757,9.742,z),*lift,(-25.757,18.962,9.876),(-24.411,18.962,9.903),
                    (-22.211,18.962,9.907)]),
         ('绕到两座后排客舍',[(0,10.836,z),(-13.49,10.836,z),(-13.49,23.942,z),(-29.17,24.147,z),
                    (-29.17,26.14,z+.036),(-29.17,28.712,z+.036)]),
         ('进上客舍',[(0,22.743,z),(-12.267,22.743,z),(-12.267,25.264,z),(-16.609,25.264,z),
                    (-16.609,27.29,z+.036),(-16.609,30.339,z+.036)]),
         ('入东廊至临崖亭',[(0,10.836,z),(9.521,10.836,z),(10.712,13.82,z),(12.119,13.82,6.199),(29.884,13.82,6.199),
                   (34.179,13.858,6.203),(35.783,14.52,6.203)]),
         ('绕圆桌到北窗',[(0,30.177,a),(3.753,30.017,a),(3.753,37.386,a),(0,38.507,a)])],
        LIDS,['北岸十一跨券廊在主台下方。主台、横街和圆庭同高。绕石台走，避开弧凳。','西座二层及阳台随楼板隐藏。东廊、主厅与客舍可分别揭顶。'])
    s.layout['districts']=[
        {'name':'水系与桥防','rooms':['cross']}, {'name':'中台议事区','rooms':['court','hall']},
        {'name':'西台居住区','rooms':['rooms']}, {'name':'东台书藏与瞭望','rooms':['books','watch']}]


def banks(s):
    """Irregular clay banks, fissures and darkened grass roots following the two wet lines."""
    from random import Random
    rng=Random(462)
    q=rng.uniform
    s.group('山谷 · 溪岸、林缘和崖缝')
    for sign in [-1,1]:
        def shoreline(x):
            return 2.628+.552*sin(.26*x)+.394*cos(.92*x)+.201*sin(x*1.217)
        for upper in [True,False]:
            lo=6.272 if upper else 3.324
            verts=[]
            faces=[]
            for i in range(201):
                x=sign*(lo+(72-lo)*i/200)
                ztop=(.861 if upper else 2.935+.113*sin(x*.44-6.333)+.14*max(0,abs(x)-7.21)*.766)
                for j in range(10):
                    t=j/9
                    y=(4.63*(1-t)-shoreline(x)*t) if upper else -19.508+(2.976+shoreline(x)*1.089)*t
                    z=ztop-(ztop+.614)*t**1.623+.124*sin(2*x-t*9.469)+.063*cos(x*4.39+t*9.019)
                    if not upper:
                        # Same contour as the forest floor, dipping only after the seam.
                        high=2.958+.117*sin(x*.44+y*.32)+.141*max(0,abs(x)-7.21)*(1.23+.46*sin(y*.27))
                        high+=min(1,t*4.9)*(.205+.088*cos(x*.634))-.37*max(0,1-7.2*t)
                        v=max(0,min(1,(t-.363)/.637))
                        z=high*(1-v)-.633*v+.074*sin(x*1.981+2.772*y)
                    verts.append((x,y,z))
                    if i*j:
                        p=i*10+j
                        face=(p-11,p-1,p,p-10)
                        if (sign>0)==upper:face=face[::-1]
                        faces.append(face)
            s.mesh('林岸土峪',verts,faces,'turf' if upper else 'moss',smooth=True)
        for i in range(168):
            x=sign*q(4.34,48.283)
            y=q(-18.31,-15.249)
            z=.908+max(0,abs(x)-7.21)*.042
            r=q(.561,1.799)
            s.rock('破碎溪石',(x,y,q(-.18,z)),(r*q(.89,1.34),r*q(.82,1.52),r*q(.58,1.642)),
                   ['stone','rock','wet','moss'][i%4],9,.253)
        for i in range(81):
            x=sign*q(7.99,33.412)
            y=q(.97,6.432)
            r=q(.553,1.421)
            s.rock('台下细岩',(x,y,.612),(r,r*q(.761,1.446),r*q(.472,1.743)),'rock' if i%2 else 'moss',9,.247)
        for tone,w in [('reed',.581),('herb',.413)]:
            group=[]
            for j in range(638):
                x=sign*q(6.546,35.172)
                y=q(.391,3.473)
                v=(4.63-y)/(4.63+shoreline(x))
                z=.793-1.462*v**1.623+.124*sin(2*x-v*9.469)+.063*cos(x*4.39+v*9.019)
                group.append((x,y,z))
            s.tufts('岸草',group,tone,w,9,(-.11,.026))
        # Complete the slender creeks below the two falls and interrupt their parallel edges.
        for j in range(70):
            d=(-1,1)[j%2]
            x=sign*37.898+d*q(2.387,2.821)
            y=q(.0,24.162)
            s.rock('潭缘',(x,y,.21),(q(.488,1.144),q(.618,1.162),q(.519,1.639)),'wet',8,.23)
        for i in range(27):
            x=sign*q(8.012,44.597)
            y=q(-39,-21.33)
            if x<0 and y<-24 and abs(x-(y-11))<14:continue
            z=2.852+.117*sin(x*.44+y*.32)+.141*max(0,abs(x)-7.21)*(1.23+.46*sin(y*.27))
            group=[(x+q(-.36,.36),y+q(-.31,.31),z-.156) for j in range(17)]
            s.tufts('林下枯草',group,'reed',.59,15)
        for j in range(13):
            x=sign*(q(5.71,8.519)+.218*j)
            y=-23.12-3.27*j
            if x<0 and j<2:continue
            z=2.856+.117*sin(x*.44+y*.32)+.141*max(0,abs(x)-7.21)*(1.23+.46*sin(y*.27))
            if x>0 and x<9.696 and y<-40:continue
            canopy(s,x,y,z-.373,q(5.13,9.423),q(.16,.286),'autumn','leaf')
    # The grasses are rooted directly in the bank and continue over the change in pitch.
    for d in [-1,1]:
        for tone,power in [('reed',.617),('moss',.374),('herb',.451)]:
            spots=[]
            for j in range(586):
                x=d*q(3.412,21.442)
                y=q(-28.51,-17.999)
                z=2.861+.117*sin(x*.44+y*.32)+.141*max(0,abs(x)-7.21)*(1.23+.46*sin(y*.27))
                spots.append((x,y,z-.017))
            s.tufts('林缘生草',spots,tone,power,12,(-.18,.063))
    # Dark rock behind the south bank is completely sealed to the forest from the stream bed.
    for d in [-1,1]:
        for j in range(83):
            x=d*(3.32+.84*j)
            y=-18.438
            z=2.717+.117*sin(x*.44+y*.32)+.141*max(0,abs(x)-7.21)*(1.21+.46*sin(y*.27))
            s.rock('南岸节理',(x,y,.46*z-1.54),(.98,1.226,.57*z+1.723),'rock',10,.146)
    # Additional forest beyond the trail. Low contours close the gap behind the descent.
    s.ground('南坡余脉',[-75,-104,75,-56],lambda x,y: .549+min(17,max(0,(-y-57))*.439)*
        (.854+.107*sin(x*.44-y*.213)+.268*cos(.154*x)),'forest',111,64)
    for i in range(49):
        x=q(-32,32)
        y=q(-83,-67)
        z=.384+min(17,max(0,(-y-57))*.439)*(.854+.107*sin(x*.44-y*.213)+.268*cos(.154*x))
        canopy(s,x,y,z-.279,q(5.08,10.092),q(.149,.312),['autumn','leaf','copperleaf'][i%3],'herb')


def abutments(s):
    """Arcades set out from the solid ledge, with full arch rings, spandrels and keyed wall ties."""
    from random import Random
    rng=Random(612)
    q=rng.uniform
    s.group('临溪台基 · 两翼券廊与石脚')
    shoots=[[],[]]
    for entry,end,n in [(-35.11,-5.544,6),(5.544,31.326,5)]:
        k=Kit(s,'分跨石脚与券廊')
        delta=(end-entry)/n
        # The wide top course bears directly under the front board of the terrace.
        for z,w,h,mat in [(5.152,2.19,.337,'limestone'),(5.348,2.357,.094,'shell'),(5.595,2.184,.434,'slab'),
                         (5.831,2.376,.144,'limestone'),(5.997,2.551,.194,'shell')]:
            k.box(((entry+end)*.5,8.291,z),(end-entry+1.134,w,h),mat)
        for j in range(n+1):
            x=entry+delta*j
            for i in range(10):
                w=1.434 if i==0 else 1.265 if i==1 else 1.169 if i==8 else 1.227 if i==9 else 1.004
                k.box((x,8.124,-.667+.343*i),(w,2.013+.637*(w-1),.341),rng.choice(['slab','ashlar','slab']))
            k.box((x,7.047,1.169),(.431,.306,3.111),'limestone')
            k.box((x,7.007,2.737),(.665,.543,.178),'warm')
            k.box((x,7.007,2.878),(.841,.662,.122),'shell')
            for a in [-1,1]:
                k.beam((x+a*.076,7.007,2.962),(x+a*.641,7.007,4.683),.303,.338,'slab')
            k.box((x,7.116,3.898),(.91,.366,2.105),'slab')
            for z in (1.033,2.494):
                k.box((x,6.912,z),(.538,.162,.128),'warm')
            if j==n:continue
            at=x+delta*.5
            r=delta*.5-.5
            def edge(f,rr,dy):
                a=pi*f
                return at+(r+rr)*cos(a),dy,2.576+(1.994+rr)*sin(a)
            for i in range(21):
                a=(i+.012)/21
                b=(i+.988)/21
                # Trapezoid in elevation, extruded into the stone ledge.
                m=['limestone','shell','slab'][i%3]
                k.poly(m,[edge(t,l,y) for y in (7.014 if i!=10 else 6.926,9.211)
                           for t,l in [(a,.0),(b,.0),(b,.374),(a,.374)]],sides(4))
                k.poly('ashlar',[v for y in (7.418,9.15)
                         for v in (edge(a,.321,y),edge(b,.321,y),(edge(b,.321,y)[0],y,5.033),(edge(a,.321,y)[0],y,5.033))],sides(4))
                for h in [.042,.318]:
                    k.rod(edge(a,h,7.012),edge(b,h,7.012),.041,'shell',7)
            # Vines hang from real joints in the masonry, with denser leaves at their origins.
            for j2 in range(4):
                a=at+q(-delta*.486,delta*.486)
                h=q(.34,1.662)
                p=(a,7.171,5.923)
                for b in range(1,14):
                    f=b/13
                    u=(a+sin(b*.711)*.174*f,6.951-.125*sin(f*pi),5.918-f*h)
                    k.rod(p,u,.015,'bark',5)
                    p=u
                    for i in range(3):
                        shoots[rng.randrange(2)].append((u[0]+q(-.09,.104),u[1]+q(-.05,.074),u[2],q(.09,.274),q(.039,.093)))
        k.finish(.008)
    for i in range(2):
        leaves(s,'檐下常春藤',shoots[i],('leaf','herb')[i])
    k=Kit(s,'石桥伸脚、分水鼻与压条')
    for side in [-1,1]:
        x=side*4.282
        for j in range(11):
            k.box((x,-.138,.174+j*.256),(2.714,.458,.251),('ashlar','stone','slab')[j%3])
        k.box((x,-.196,2.885),(2.714,.514,.17),'limestone')
        for j in range(9):
            k.box((side*5.579,.981,.201+j*.313),(.741,2.422,.309),'slab')
        for i in range(4):
            u=x+side*(i-1.5)*.593
            k.beam((u,-.392,.521),(u,-.343,2.69),.094,.094,'ashlar')
        # Branching stone ribs on both sides of the central flight.
        for j in range(3):
            y=2.692+j*2.327
            k.box((side*5.141,y,4.429),(.438,.422,2.911),'slab')
            for d in (-1,1):
                k.beam((side*5.143,y,4.586),(side*5.143,y+.87*d,5.74),.261,.193,'limestone')
    k.finish(.014)
    s.group('临崖挑亭 · 下部承石')
    x,y=34.58,13.71
    k=Kit(s,'入岩承柱、八角石斗和挑梁')
    for z,top,r1,r2,mat in [(-2.761,.883,1.535,1.063,'wet'),(.882,1.174,1.181,1.113,'slab'),
                             (1.17,3.398,.982,1.164,'ashlar'),(3.251,4.865,1.151,2.698,'slab'),
                             (5.326,5.521,3.909,4.195,'warm'),(5.832,5.964,4.261,4.281,'limestone')]:
        k.rod((x,y,z),(x,y,top),r1,mat,8,r2)
    for a in loop(8):
        def pt(r,z):return x+r*cos(a),y+r*sin(a),z
        for r,z,R,h in [(.82,1.362,1.685,3.749),(1.685,3.749,3.714,5.379)]:
            k.beam(pt(r,z),pt(R,h),.331,.572,'warm')
        k.rod(pt(3.822,5.532),pt(3.859,5.988),.214,'limestone',8)
    k.finish(.011)
    for j in range(16):
        x,y=34.23+q(-1.671,1.082),13.57+q(-2.29,1.592)
        s.rock('挑亭水下岩', (x,y,q(-1.081,.073)),(q(.769,1.796),q(.396,1.765),q(.787,1.4)),'wet',10,.192)



def traceries(s):
    """Carved balustrades at the reading room and the guest balcony."""
    def panel(a,b,z,n,material='cedar'):
        a=Vector(a); b=Vector(b)
        k=Kit(s,'枝叶栏芯、铜榫与曲栏')
        width=(b-a).length
        m=width/n
        vec=(b-a).normalized()
        out=Vector((vec.y,-vec.x,0))
        def pt(u,v,h):return a+vec*u+out*v+Vector((0,0,z+h))
        for t,r in [(.152,.067),(.932,.056)]:
            k.rod(pt(0,.112,t),pt(width,.112,t),r,material,9)
        for j in range(n):
            x=m*(j+.5)
            for side in (-1,1):
                line=[]
                for i in range(13):
                    f=i/12
                    offset=side*m*(sin(pi*f)**.75*.264+.039*(1-2*f))
                    line.append(pt(x+offset,.117+.027*sin(f*tau),.164+f*.729))
                for p,r in zip(line,line[1:]):k.rod(p,r,.022,material,7)
                k.rod(pt(x,.128,.318),pt(x+m*side*.114,.121,.57),.014,'gilt',6)
            k.rod(pt(x,.121,.165),pt(x,.124,.907),.014,'bronze',6)
            k.rod(pt(x,.083,.721),pt(x,.189,.721),.048,'gilt',7)
        k.finish()
    s.group(LIDS[0])
    panel((-24.45,13.492,0),(-15.55,13.492,0),TERRACE+3.69,17)
    s.group('东台 · 廊栏与花格')
    panel((12.14,11,0),(29.88,11,0),6.185,32,'sandwood')
    for i,a in enumerate(loop(8)):
        if i in (3,4):continue
        def end(t):return (34.58+3.792*cos(t),13.71+3.792*sin(t),0)
        panel(end(a),end(a+pi/4),6.204,5,'wood')
    s.group('东台 · 灯具和书廊藏柜')
    for j in range(4):
        x=14.418+4.396*j
        s.box('书墙背板',(x,16.347,9.634),(4.397,.307,2.711),'limestone',.008)
        s.box('书墙踢脚',(x,16.111,6.257),(4.112,.562,.155),'cedar',.01)
        s.box('柜顶压板',(x,16.112,8.263),(4.221,.571,.126),'wood',.014)
        s.box('柜顶铜边',(x,15.818,8.254),(4.169,.024,.043),'bronze',.006)
        for sign in [-1,1]:
            u=x+sign*2.069
            s.beam('书廊抹角',(u,16.185,9.932),(u-sign*1.482,16.165,10.927),.216,.257,'wood')
        s.box('书墙横楣',(x,16.141,9.588),(4.378,.236,.116),'wood')
        for d in [-1,1]:
            s.box('小画框',(x+1.546*d,16.137,8.983),(.082,.124,1.171),'bronze')
        for t in range(3):
            u=x+(t-1)*.878
            for d in [-1,1]:
                s.beam('藏柜山形木雕',(u-.44,16.174,8.887),(u,16.156,8.887+d*.31),.073,.082,'cedar')
                s.beam('藏柜山形木雕',(u,16.156,8.887+d*.31),(u+.44,16.174,8.887),.073,.082,'cedar')
    for x in [16.791,23.881]:
        oil_lamp(s,x+.813,12.243,6.995,.864)
        s.lamp('阅书案灯',(x+.812,12.231,7.33),12,'ffb053',.162)
        for j in range(3):
            s.box('横放书册',(x-.692,12.145,7.013+.054*j),(.367,.268,.054),'bluecloth' if j%2==0 else 'bookred',.004,.126*j)
        for j in (-1,1):
            s.box('摊开的书页',(x+.148*j,12.186,7.006),(.296,.353,.023),'ivory',.006)
        s.tube('装订线',(x,12.011,7.018),(x,12.36,7.018),.017,'cedar',n=7)
    # The open pavilion has a tension ring and radial rafters just below the copper cover.
    s.group(LIDS[2])
    s.box('两侧山墙压木',(21.0,16.519,11.022),(18.19,.378,.231),'wood',.012)
    for x in (12.119,29.884):
        s.box('木起架',(x,13.747,11.064),(.356,6.21,.234),'wood',.008)
        for d in [-1,1]:
            s.beam('山墙纵撑',(x,13.773+d*2.982,11.126),(x,13.773,13.248),.203,.224,'cedar')
        s.box('山墙短柱',(x,13.769,12.134),(.174,.181,2.152),'cedar')
    for v in (1.122,1.276,2.571,3.798):
        s.hoop('八角亭铜环',(34.58,13.71,9.639),v-.043,v+.05,.132,'bronze' if v<1.22 else 'wood',n=32)
    k=Kit(s,'八角亭辐条与翼撑')
    for i,a in enumerate(loop(16)):
        def pt(r,z):return (34.58+r*cos(a),13.71+r*sin(a),z)
        k.beam(pt(.044,9.627),pt(3.867 if i%2==0 else 3.511,9.637),.149,.124,'wood')
        if i%2 or i==8:continue
        for d in (-1,1):
            b=(a+pi/4*d)
            k.beam(pt(3.789,8.621),(34.58+3.691*cos(a)*.58+3.789*cos(b)*.42,13.71+3.691*sin(a)*.58+3.789*sin(b)*.42,9.634),
                   .144,.197,'cedar')
    k.finish(.01)
    s.group('北台 · 议事厅藏柜')
    for d in [-1,1]:
        for j in range(3):
            x=d*(4.112+1.967*j)
            for z,w,h,t,m in [(.079,1.798,.161,.616,'limestone'),(.253,1.631,.235,.527,'wood'),
                               (.394,1.728,.105,.579,'cedar'),(2.936,1.74,.118,.546,'cedar')]:
                s.box('后柜落地座',(x,39.447,FLOOR+z),(w,t,h),m,.012)
            for sign in [-1,1]:
                s.box('踏脚刻铜',(x+sign*.541,39.171,FLOOR+.254),(.047,.042,.199),'gilt',.007)
            for t in range(4):
                u=x+(-1.5+t)*.414
                s.beam('背柜铜叶',(u-.203,39.611,FLOOR+3.107),(u,39.609,FLOOR+3.427),.039,.048,'bronze')
                s.beam('背柜铜叶',(u+.203,39.611,FLOOR+3.107),(u,39.609,FLOOR+3.427),.039,.048,'bronze')
            s.box('幕墙下压条',(x,39.652,FLOOR+3.068),(1.773,.426,.151),'wood')
    # A narrow inset and conoid cups leave the table centre free for each production.
    s.group('议事厅 · 独立茶器')
    for r in [.347,1.04,1.49]:
        s.hoop('桌面嵌线',(0,33.699,FLOOR+.895),r-.012,r+.012,.009,'gilt',n=60)
    for i in range(12):
        if i in (0,6):continue
        a=i*pi/6
        x,y=1.252*sin(a),33.699-1.252*cos(a)
        lathe(s,'一组小盏',(x,y,FLOOR+.895),[(.15,.0),(.15,.018),(.07,.034),(.061,.064),(.104,.172),(.091,.174),(.064,.093)],'lime',18)
    for side in [-1,1]:
        s.box('案上空白卷纸',(side*.797,33.799,FLOOR+.897),(.32,.592,.012),'ivory',.005,side*.151)


def textiles(s):
    """Floor-to-lintel linen, turned brass rings, laced bed veil and a separate writing set."""
    def drape(x,y,z,width,height,colour,yaw=0,side=1,bunched=True):
        at=station(x,y,yaw)
        k=Kit(s,'轻帘、绳环与下缘丝绦')
        n=36
        rows=22
        def point(i,j,dy=0):
            u=i/n
            v=j/rows
            pull=(1-abs(.663-v)**.689)**1.54 if bunched else 0
            reach=(.806+.286*v-pull*.384)
            dx=side*(width*(u-.5)*reach+(.141*pull if bunched else .0))
            cloth=.062*sin(pi*13*u+.331*sin(5.912*v))+.014*cos(tau*11*u+v)+.042*sin(5.554*v)
            zz=z+height*(1-v)+.037*v*cos(8.51*u)+.023*v*sin(40*u)
            return at(dx,cloth+dy,zz)
        vs=[point(i,j) for i in range(n+1) for j in range(rows+1)]
        fs=[]
        for j in range(rows):
            for i in range(n):
                a=j*(n+1)+i
                f=(a,a+n+1,a+n+2,a+1)
                fs.append(f if side==1 else f[::-1])
        s.mesh('垂褶窗纱',vs,fs,colour,smooth=True)
        for i in range(n):
            for j in (20,22):
                k.rod(point(i,j,-.009),point(i+1,j,-.009),.015 if j==22 else .008,'sandwood',5)
        if bunched:
            for i in range(n):
                k.rod(point(i,14,-.028),point(i+1,14,-.028),.025,'bronze',6)
            p=point(n,14,-.033)
            u=(p[0],p[1],p[2]-.232)
            k.rod(p,u,.012,'gilt',7)
            k.rod(u,(u[0],u[1],u[2]-.136),.014,'sandwood',8,.059)
        k.rod(at(-width*.476,0,z+height+.042),at(width*.476,0,z+height+.042),.038,'cedar',10)
        for i in range(0,n+1,6):
            p=point(i,0)
            k.rod((p[0],p[1],p[2]-.029),at(side*width*(i/n-.5)*.806,0,z+height+.049),.026,'bronze',8)
        k.finish()
    s.group('西台 · 帷幔与起居用具')
    b=TERRACE
    for x in (-22.697,-17.303):
        s.tube('门窗帘杆',(x-1.63,15.253,b+2.716),(x+1.63,15.253,b+2.716),.046,'cedar',n=10)
    for d in (-1,1):
        for x in (-22.697,-17.303):
            drape(x+1.328*d,15.253,b+.136,.626,2.536,'sage21',side=d)
        drape(-15.892,18.792+d*.731,b+.963,.442,1.794,'ivory',pi/2,d)
        drape(-23.02+d*.844,20.696,b+.289,.514,2.294,'ivory',side=d)
        s.post('床头立柱',-23.028+d*.836,20.659,b+1.104,b+2.667,.065,'cedar',n=12)
        for h in (1.334,1.441,2.481,2.644):
            s.post('床头环箍',-23.028+d*.836,20.659,b+h-.038,b+h+.038,.082,'bronze',n=12)
        s.beam('床上抹角',(-23.028+d*.836,20.659,b+2.084),(-23.028+d*.487,20.659,b+2.634),.067,.061,'wood')
    s.tube('床头横档',(-24.116,20.663,b+2.626),(-21.94,20.663,b+2.626),.055,'cedar',n=12)
    drape(-23.032,20.854,b+.729,1.83,1.854,'sage21',side=-1,bunched=False)
    s.tube('东窗帘杆',(-15.892,17.842,b+2.798),(-15.892,19.781,b+2.798),.046,'cedar',n=10)
    # Short wall brackets transfer both ends of each rod into a timber post or window head.
    for x in (-24.194,-21.146,-18.851,-15.826):
        s.tube('托木',(x,15.028,b+2.729),(x,15.304,b+2.692),.056,'wood',n=9)
    for y in (17.946,19.642):
        s.tube('侧托木',(-15.551,y,b+2.781),(-15.942,y,b+2.781),.053,'wood',n=10)
    for x in (-23.716,-22.452):
        s.tube('榻上帘挂',(x,20.617,b+2.627),(x,20.913,b+2.627),.039,'bronze',n=8)
    k=Kit(s,'铜扣、绒枕与编织毯')
    k.box((-23.028,18.947,b+.638),(1.491,.594,.061),'sage21')
    for d in [-1,1]:
        k.box((-23.028,18.947+.218*d,b+.673),(1.487,.021,.013),'ribbon21')
        k.box((-23.028+.746*d,18.947,b+.484),(.051,.593,.356),'sage21')
        k.box((-23.028+.776*d,18.947,b+.346),(.011,.594,.018),'ribbon21')
    # Keep a hard central lane and low thresholds. The carpet follows the floorboards.
    k.box((-19.788,18.616,b+.062),(3.612,3.461,.031),'flax21')
    for x in (-1,1):
        for j in [0,1,2]:
            k.box((-19.788+x*(1.688-.077*j),18.616,b+.081),(.066 if j==1 else .022,3.369,.008),'sage21')
            k.box((-19.788,18.616+x*(1.65-.077*j),b+.086),(3.328-2*j*.067,.037,.007),'sage21')
        for j in range(48):
            u=-19.788-1.742+j*.074
            k.rod((u,18.616+x*1.724,b+.065),(u+x*.023*sin(j),18.616+x*1.829,b+.054),.016,'flax21',6)
    for angle in loop(12):
        def petal(j,sign):
            g=j*pi/12; u=angle+sign*.147*sin(g)
            r=.11+.91*j/12
            return (-19.788+r*cos(u),18.616+r*sin(u),b+.079)
        for sign in [-1,1]:
            for j in range(12):
                k.rod(petal(j,sign),petal(j+1,sign),.017,'sage21',6)
    # Chest corners, lock plate and clasps.
    for side in (-1,1):
        k.box((-20+side*.704,21.492,b+.368),(.064,.024,.568),'bronze')
        k.box((-20+side*.542,21.477,b+.488),(.143,.051,.107),'gilt')
    k.box((-20,21.484,b+.46),(.144,.038,.151),'bronze')
    k.finish(.003)
    # Reading shelf above a second work surface.
    s.box('靠墙矮柜',(-17.564,22.038,b+.452),(2.119,.676,.809),'cedar',.023)
    s.box('矮柜台面',(-17.56,22.03,b+.884),(2.236,.696,.087),'wood',.018)
    for d in [-1,1]:
        s.box('矮柜门',(-17.56+d*.512,21.7,b+.472),(.961,.084,.701),'wood',.017)
        s.tube('拉钮',(-17.56+d*.147,21.667,b+.617),(-17.56+d*.147,21.578,b+.617),.053,'bronze',n=10)
    for i in range(2):
        s.box('后墙立档',(-17.56+(i-.5)*1.936,22.314,b+1.687),(.088,.138,1.614),'wood')
    s.box('上层搁板',(-17.561,22.191,b+1.872),(2.164,.411,.103),'cedar',.013)
    for j in [0,1,2]:
        crock(s,-18.364+j*.323,22.193,b+1.926,.114+j*.016,'lime')
    basket(s,-16.978,22.181,b+1.93,.199,.282)
    basket(s,-16.995,22.063,b+.931,.239,.357)
    crock(s,-18.416,22.061,b+.93,.166,'umber')
    crock(s,-18.007,22.011,b+.93,.115,'lime')
    s.box('翻开的纸册',(-16.504,19.006,b+.865),(.447,.632,.032),'ivory',.008,.17)
    s.tube('案笔',(-16.639,19.128,b+.899),(-16.457,18.939,b+.899),.012,'wood',n=9)
    s.lamp('榻边灯影',(-21.681,20.854,b+.985),18,'ffc36c',.276)
    s.group(LIDS[0])
    for d in (-1,1):s.box('上层窗台',(-20+d*2.726,14.865,b+4.512),(3.268,.287,.088),'wood',.014)
    for d in [-1,1]:
        drape(-20+d*3.722,15.256,b+3.833,.73,2.526,'ivory',side=d)
        s.box('窗帘杆托',(-20+d*3.722,15.095,b+6.39),(.861,.44,.116),'cedar',.012)
    # A carved leg and a front band support the overhanging guest gallery.
    s.group('西台 · 栏廊托架')
    for x in [-24.37,-22.117,-17.884,-15.634]:
        s.beam('廊下斜撑',(x,14.978,b+2.233),(x,13.579,b+3.428),.165,.177,'wood')
        s.beam('廊下承檐',(x,14.987,b+3.433),(x,13.484,b+3.45),.163,.242,'cedar')
    s.box('横枋',(-20.001,13.552,b+3.461),(9.116,.278,.251),'wood')
    for d in [-1,1]:
        leafarc(s,-20+d*3.066,13.532,b+2.536,2.619,.883,mat='cedar',th=.128)
    leafarc(s,-20,13.532,b+2.536,3.516,.882,mat='wood',th=.129)
    # A paired middle column on either side of the entrance keeps the central doorway open.
    for x in [-21.751,-18.249]:
        pier(s,x,13.568,b,2.561,.129,'wood','sandwood')


def cascades(s):
    from random import Random
    rng=Random(511)
    q=rng.uniform
    s.group('山崖 · 瀑头溪道与水雾')
    k=Kit(s,'双溪 · 并流与飞溅')
    for sign in [-1,1]:
        x=sign*37.12
        # The upper channel continues behind the lip up into the ridge.
        for y in [39.27,45.472,51.78]:
            s.rock('瀑顶断面',(x,y,14.748),(5.34,4.527,18.278),'rock',13,.078)
        s.ground('高溪床',[x-3.147,35.639,x+3.216,55.86],
                 lambda u,v:32.938+.077*(v-35.639)+.035*sin(1.827*u+v*2.721),'ashlar',28,52)
        s.ground('上游流水',[x-2.04,35.394,x+2.622,55.289],
                 lambda u,v:33.085+.075*(v-35.394)+.027*cos(v*5.221+u*.739),'water',40,82)
        for t in (-1,1):
            for j in range(12):
                y=36.788+j*1.645
                v=x+t*q(3.328,4.128)
                z=33.05+.072*(y-35.34)
                s.rock('峡肩',(v,y,z-q(1.47,3.637)),(q(1.311,2.569),q(2.31,3.881),q(3.155,5.807)),'rock',10,.197)
                if j in (0,4,9):
                    s.tree(v,y,z-1.312,q(5.13,9.112),.176,'leaf' if j%2 else 'autumn')
        # Broken ribbons split the mist into independent streaks with varying cross-section.
        for j in range(226):
            t=q(.026,.953)
            delta=min(.997-t,q(.017,.154))
            a=q(-2.236,2.256)
            w=q(.017,.061)
            def p(f):
                return (x+a*(1+.56*f)+.095*sin(28.41*f+j*.623),
                         35.55-13.13*sqrt(f)-2.31*f-1.031+.437*sin(j*.471)+.207*cos(f*51+j),
                         33.021-33.598*f+.096*sin(6*f+j))
            for i in range(5):
                start,end=t+delta*i/5,t+delta*(i+1)/5
                k.rod(p(start),p(end),w*(1.128-i*.139),'foam' if j%3 else 'mist',5,w*(.972-i*.139))
        # Lifted spray follows short ballistic curves. Keep the far boardwalk and sightline clear.
        for j in range(582):
            a=q(0,tau)
            x0=x+q(-2.181,2.069)
            y0=q(18.121,21.568)
            u,v=q(1.03,3.657),q(1.362,5.731)
            t=q(.071,.994)*2*v/9.81
            def pt(t):return (x0+t*u*sin(a),y0+t*u*cos(a),.344+v*t-4.905*t*t)
            k.rod(pt(t),pt(t+.046),q(.017,.063),'mist' if j%2 else 'foam',5,.016)
        for i in range(61):
            z=q(1.263,26.702);f=(33.021-z)/33.598
            xx=x+q(4.612,7.937)*sign
            s.rock('外侧水蚀',(xx,38.991-f*13.461+q(-2.263,1.958),z),
                 (q(1.927,3.287),q(3.164,5.841),q(2.298,4.897)),'wet' if i%3 else 'ash',10,.19)
        for i in range(14):
            xx=sign*(43.024+q(.267,6.217))
            y=q(17.663,32.491)
            z=q(3.943,11.653)
            s.rock('崖肩树穴',(xx,y,1.03),(2.866,3.701,z-.454),'rock',11,.124)
            s.tree(xx,y,z-1.942,q(5.184,9.142),.179,('leaf','autumn','copperleaf')[i%3])
    k.finish()
    # Fill the exposed foot of the slope with loose leaf litter, high brush and a second row of trunks.
    s.group('南岸 · 远林与林间灌木')
    m=[]
    for d in [-1,1]:
        for j in range(46):
            x=d*q(11.711,51.131)
            y=-1*q(34.178,62.068)
            zz=2.953+.117*sin(x*.44+y*.32)+.141*max(0,abs(x)-7.21)*(1.23+.46*sin(y*.27))
            if x<0 and y<-27 and abs(x-1.05*(y-11))<14:continue
            if d==1 and y<-40 and x<11.716:continue
            for i in range(5):
                m.append((x+q(-2.075,2.053),y+q(-1.941,1.813),zz-.176))
            if j%3==0:s.tree(x,y,zz-.414,q(5.772,11.72),q(.141,.44),'autumn' if j%2 else 'leaf')
    s.tufts('野地石竹',m,'herb',1.389,9,(-.18,.14))


def aged(s):
    import bpy
    from surfaces import Graph,sky
    for m in tuple(bpy.data.materials):
        token=m.get('类别')
        stone=token in {'ashlar','slab','warm','shell','limestone','rock','wet','ash'}
        cliff=token in {'rock','wet','ashlar','ash'}
        water=token in {'foam','mist'}
        if (not stone and not water) or not m.node_tree:continue
        tree=m.node_tree
        bsdf=next((n for n in tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if not bsdf or not bsdf.inputs['Base Color'].is_linked:continue
        c=bsdf.inputs['Base Color'].links[0].from_socket
        g=Graph(tree)
        geo=g.node('NewGeometry',-884,1489,'表面坐标').outputs['Position']
        if stone:
            n=g.noise(geo,(.51,.69,2.773) if cliff else (2.78,2.489,.42),.371 if cliff else 1.126,
                      -551,1476,'岩层和水渍')
            t=g.linear(.363,.667,.013,.682 if cliff else .244,n,-223,1482,'雨水和沉积')
            c=g.tint(c,'3c3421' if cliff else '7b644e',t,447,739,'天然色差')
            if cliff:
                n=g.noise(geo,(2.619,2.711,.613),.52,-293,1763,'潮湿')
                t=g.linear(.496,.773,0,.558,n,71,1742,'地衣')
                c=g.tint(c,'485022',t,674,796,'绒苔','MIX')
                distance=g.node('CameraData',217,176,'空气视距').outputs['View Distance']
                t=g.linear(61.3,181,.041,.459,distance,610,304,'远天')
                c=g.tint(c,'8c9da8',t,868,912,'天空映色','MIX')
        if water:
            n=g.noise(geo,(4.677,6.209,.431),2.733,-556,1618,'水沫')
            t=g.linear(.343,.729,.087,.741,n,-262,1586,'碎浪')
            c=g.tint(c,'548583',t,449,731,'溪水冷色')
            g.link(g.linear(.224,.743,.318,.966,n,148,1784,'瀑面透光'),bsdf.inputs['Alpha'])
        bsdf.location=(1271,351)
        next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL').location=(1664,341)
        g.link(c,bsdf.inputs['Base Color'])
    sky(s,'c6d9df','5d91b9')


def build(s:Stage):
    pigments()
    RECIPES.update({'fir21':('深秋冷杉','182926','465536',.192,.913,0,.013),
                    'spruce21':('林边云杉','313b2f','787943',.168,.923,0,.009),
                    'sage21':('松石青纱','224237','799d81',.066,.846,0,.001),
                    'ribbon21':('黄铜金丝','ab7539','ecd185',.114,.596,.142,.002),
                    'flax21':('淡金亚麻','9e734a','d4b886',.081,.89,0,.006)})
    forest(s)
    line=bridge(s)
    first,upper=court(s)
    hall(s)
    lift=west(s)
    gallery(s)
    banks(s)
    abutments(s)
    traceries(s)
    textiles(s)
    cascades(s)
    highland21.valley(s)
    striations(s,{'挑亭水下岩','瀑顶断面','峡肩','外侧水蚀','崖肩树穴','南岸节理','破碎溪石','台下细岩','潭缘','侧崖','苔崖','峡壁折面','后山','岸石','外露岩层','林下溪岸'},.057)
    crowns(s,ratio=.936)
    finish(s,'glen')
    aged(s)
    highland21.cliff_light(s)
    # In a high survey view, haze should not turn the grass and leaves into a flat plane.
    import bpy
    for item in bpy.data.materials:
        if item.get('类别') not in {'moss','leaf','autumn','reed','turf','herb','bark','rock','slate'}:continue
        for n in item.node_tree.nodes:
            if n.label in ('谷中薄雾','天光散射'):
                n.inputs['From Min'].default_value=38
                n.inputs['From Max'].default_value=174
                n.inputs['To Max'].default_value=.413 if n.label=='谷中薄雾' else .084
    for key,col,pow in [('nebula','fedaa6',.419),('mist','b2e9f8',.239)]:
        m=material(key)
        b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        b.inputs['Emission Color'].default_value=(*rgb(col),1)
        b.inputs['Emission Strength'].default_value=pow
        if key=='nebula':
            b.inputs['Transmission Weight'].default_value=.44
            b.inputs['Alpha'].default_value=.578
            b.inputs['Roughness'].default_value=.791
            b.inputs['Specular IOR Level'].default_value=.043
    for ob in s.scene.objects:
        if ob.type=='LIGHT' and '北方高窗' in ob.name:ob.visible_glossy=False
    s.daylight((-4.98,-5.82,6.71),5.158,.719,'ffe7bf','cee1ee',2.32)
    setup(s,line,first,upper,lift)

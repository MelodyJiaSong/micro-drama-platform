"""光井蓄水厅 · 双列柱架、通长低弧拱顶与东侧采光井。"""
from blocks import Stage,sides
from openings import arch
from math import pi,sin,cos
from lightwell import patina
from surfaces import brush
from dressing import tiles,canopy,hills,fieldstone


def dam(s):
    s.group('南坡 · 拱门与分水渠')
    s.floor('坪下碎岩',-33,-39,33,-.875,-.664,'rock',1.456)
    s.floor('前庭地基',-5.642,-22.144,5.642,-.85,-.026,'wet',.94)
    tiles(s,(-5.598,-21.963,5.598,-1.002),.009,1.171,1.016,('road','stone','stone','rock','stone'))
    for d in (-1,1):
        a,b=sorted((d*5.651,d*6.447))
        s.floor('分流底板',a,-22.147,b,-.863,-.46,'wet')
        s.ground('渠水',(a,-22.147,b,-.883),lambda x,y:-.195+.011*cos(y*4)*sin(x*12),'shallows',11,91)
        for x in (5.584,6.457):
            s.blocks('收水槽石',(x*d,-22.06,-.587),(x*d,-.863),2,.202,.325,1.81,('stone','wet'))
        s.box('排水暗口',(d*6.035,-.929,.03),(.657,.261,.738),'char')
        for i in range(6):
            s.box('过筛铁栅',(d*(5.781+.111*i),-1.08,.005),(.039,.062,.747),'iron')
        for x in [4.486,8.253]:
            # Tapered buttress. Stones in successive courses follow the same batter.
            x=x*d
            for j in range(21):
                z0=-.212+j*.531
                z1=z0+.533
                front0=-5.144+.331*z0
                front1=-5.144+.331*z1
                a=.698-.0195*z0
                b=.698-.0195*z1
                pts=[(x+u*w,y,z) for z,w,front in [(z0,a,front0),(z1,b,front1)]
                     for u,y in [(-1,front),(1,front),(1,-.881),(-1,-.881)]]
                s.mesh('收分扶壁',pts,sides(4),'wet' if j<=1 else s.rnd.choice(['stone','stone','rock']),bevel=.013)
        for i in range(24):
            j=2.687
            while j<9.374:
                end=min(j+s.r(1.261,2.195),9.612)
                if end>9.111:end=9.612
                s.box('门壁大块石',(d*(j+end)/2,-.921,.236+.509*i),(end-j-.004,.119,.505),
                      'wet' if i==0 else s.rnd.choice(['rock','stone','stone','stone']),.014)
                j=end
    for i in range(23):
        a=pi*i/23
        b=pi*(i+1)/23
        s.arc('迎面楔石',(0,-1.031,3.85),2.321,2.719,.232,'warm' if i%5 else 'stone',a+.001,b-.001,4)
    for x in (-2.511,2.511):
        s.blocks('拱券石脚',(x-.175,-1.031,-.036),(x+.175,-1.031),8,.223,.485,.48,('warm','stone'))
    for i in range(11):
        s.box('拱顶上墙面石',(0,-.91,6.821+.499*i),(5.33,.1,.494),'stone',.008)
    s.group('北口与检修道')
    s.floor('后院沟床',-26,30.671,26,59,-.45,'rock',1.13)
    s.floor('后路基床',-2.32,30.811,2.32,49,-.039,'stone',.732)
    tiles(s,(-2.18,31.02,2.18,48.975),.004,.794,.664,('road','stone','wet'))
    for d in [-1,1]:
        fieldstone(s,'北端护栏',(2.17*d,30.751,-.132),(2.17*d,43.919),4,.564,.254,.912)
        for i in range(10):
            s.box('北口门框',(1.014*d,30.725,.191+i*.38),(.358,.149,.38),'stone',.007)
        for j in range(25):
            x=.867
            while x<9.462:
                end=min(x+s.r(1.17,2.468),9.62)
                if end>9.14:end=9.62
                s.box('北壁面石',(d*(x+end)/2,30.683,.217+.486*j),(end-x,.131,.483),
                      s.rnd.choice(['wet','rock','stone']) if j<3 else 'stone',.009)
                x=end
    s.box('检修门石楣',(0,30.772,4.061),(2.76,.379,.527),'warm')
    for i in range(9):
        s.box('检修门外上板',(0,30.716,4.774+.87*i),(1.711,.097,.865),'stone',.009)


def hillside(s):
    s.group('坡面与岩壁')
    def rise(a,y):
        offset=max(0,-y-.9,y-30.7)
        inner=9.65-min(7.17,offset*(1.91 if y>30 else .654))
        edge=max(0,abs(a)-inner)
        return max(-.27,12.876-.794*offset-1.01*edge+.423*sin(.46*a+.54*y)+.256*cos(.66*y)*sin(.892*a))
    def ground(x,y):
        X=abs(x)
        if X<9.468:
            radius=max(0,(9.57-X)/(3.017 if y<0 else 7.341))
            return rise(x,y)*(1-radius**.4)-.233*radius
        return rise(x,y)
    for d in (-1,1):
        # Keep the south spillways and the narrow north ramp open to the sky.
        for bounds in [(9.466,-.971,40,30.71),(6.571,-36,40,-.923),(2.253,30.674,40,55.014)]:
            a,b,c,t=bounds
            left,right=sorted([d*a,d*c])
            s.ground('山腰岩坡',(left,b,right,t),ground,'turf',78,78)
            grass=[]
            for j in range(359):
                a1=s.r(left,right)
                b1=s.r(b,t)
                z=ground(a1,b1)
                if j%5==0:
                    q=s.r(.253,1.851)
                    s.rock('斜坡裸岩',(a1,b1,z-.151),(q,q*.816,q*s.r(.53,1.17)),s.rnd.choice(['rock','stone','wet']),7)
                if j%3==0:
                    grass.append((a1,b1,z-.034))
                if j%31==0 and abs(a1)>10.61:
                    grass.append((a1,b1,z-.014))
            s.tufts('碎草',grass,'grass',.49,14)
        for j in range(13):
            x0=(9.67+.91*sin(j*.627))*d
            y0=-1.686-.912*j
            z=ground(x0,y0)
            s.rock('伏岩',(x0,y0,z-.24),(1.293,1.157,1.498),'rock')
    for x0,y0 in [(-11.623,-15.218),(9.713,-9.317),(-7.419,35.627),(6.94,41.616),(10.513,15.721)]:
        canopy(s,x0,y0,rise(x0,y0)-.37,s.r(5.787,8.663),.387)
    hills(s,(0,14),54,14.388)
    # The distant approaches stay leafy through both open portals.
    s.ground('前谷',(-32,-54,33,-22.146),lambda x,y:-.125+.213*cos(.33*x-.101*y)+max(-y-25,0)*.168,'turf',54,33)
    s.ground('后谷',(-32,45.037,33,69),lambda x,y:-.132+.174*cos(.24*x-.114*y)+max(y-47,0)*.217,'turf',54,33)
    for d in [-1,1]:
        for k in range(3):
            u=[]
            for j in range(51):
                x=d*s.r(9.848,18.722)
                y=s.r(-12.718,38.44)
                u.append((x,y,s.r(.413,1.795)))
            brush(s,u,lambda a,b:rise(a,b)-.311,'leaf' if k!=1 else 'moss','坡肩植被'+str(d)+str(k))
        for k in range(2):
            low=[]
            for j in range(59):
                a0=d*s.r(6.794,11.041)
                b0=s.r(-20.71,-1.147)
                v=s.r(.224,.831)
                low.append((a0,b0,v))
            brush(s,low,ground,'moss' if k else 'leaf','谷口木槿'+str(d)+str(k))
        for k in range(3):
            north=[]
            for j in range(39):
                a0=d*s.r(2.886,9.949)
                b0=s.r(30.93,42.924)
                north.append((a0,b0,s.r(.221,.583)))
            brush(s,north,ground,'moss' if k==2 else 'leaf','檐下蕨'+str(d)+str(k))
        for x0,y0 in [(7.82*d,-18.13),(5.316*d,39.76),(7.282*d,-10.477),(8.53*d,34.89)]:
            canopy(s,x0,y0,ground(x0,y0)-.161,s.r(6.442,8.637),.241)
    for a,b in [(-37.401,-28.83),(49.844,57.972)]:
        for k in range(2):
            v=[(s.r(-11,14),s.r(a,b),s.r(1.31,2.744)) for j in range(23)]
            brush(s,v,lambda x,y:1.86,'leaf' if k else 'moss','谷底'+str(a)+str(k))
    s.group('揭顶 · 覆土与井缘')
    def mantle(x,y):
        return 12.945+.227*sin(.37*y)+.102*sin(.432*x)
    for a,b,c,t in [(-9.643,-1,1.942,30.768),(4.231,-1,9.647,30.766),
                    (1.937,-1,4.24,7.403),(1.937,10.635,4.24,30.766)]:
        s.ground('覆土与苔被',(a,b,c,t),mantle,'turf',21,37)
        s.floor('盖土基岩',a,b,c,t,12.663,'rock',.172)
        s.tufts('井边坡草',[(x,y,mantle(x,y)-.027) for x,y in
            [(s.r(a,c),s.r(b,t)) for j in range(int((t-b)*(c-a)*1.24))]],'grass',.411,11)
    for d in [-1,1]:
        strip=[(s.r(-9.38,9.38),s.r(-.951,.181) if d<0 else s.r(29.541,30.741),s.r(.247,.651)) for j in range(94)]
        brush(s,strip,lambda x,y:mantle(x,y)-.044,'moss','覆土蕨群'+str(d))
        s.box('土台外缘',(9.548*d,14.84,11.713),(.276,31.566,2.607),'rock')
        y=-.819 if d<0 else 30.533
        s.blocks('压顶石',(-9.678,y,11.987),(9.692,y),2,.677,.439,1.529,('rock','stone'))
        s.slab('檐上苔',[(-9.6+i*.384,y,12.94+.121*cos(i*.341)) for i in range(51)],.447,.235,'moss')
    for a,b in [(1.901,1),(4.292,-1)]:
        s.box('井口侧压石',(a,9.064,13.581),(.287,3.578,.198),'stone')
    for y in [7.365,10.684]:
        s.box('井口端石',(3.092,y,13.583),(2.251,.254,.192),'stone')


def conduits(s):
    s.group('水位线与检修踏步')
    s.floor('南检修横台',-9.15,.905,9.15,1.854,.003,'stone',2.97)
    s.floor('西侧检修缘',-9.13,1.648,-7.964,10.347,.008,'wet',2.971)
    tiles(s,(-9.001,1.791,-8.034,10.239),.026,.529,.715,('rock','wet'))
    for y in [3.162,5.581,8.99,14.925,20.998,26.88]:
        x=-9.008
        s.hoop('引水管压圈',(x,y,.209),.247,.353,.157,'iron','X',24)
        s.tube('入水口',(x-.104,y,.209),(x+.044,y,.209),.241,'char',n=28)
        for i in [-1,0,1]:
            s.box('注水格栅',(x+.063,y+i*.112,.209),(.047,.031,.438),'iron',.005)
    for d in [-1,1]:
        for k in range(5):
            s.box('侧墙水印',(9.111*d,3.00+6*k,.461),(.071,5.974,.246),'wet')
            for h in [3.009,5.415,7.909]:
                s.box('水厅侧墙石缝',(9.132*d,3+6*k,h),(.072,6,.055),'rock')
        for k in range(6):
            for u in [-1,1]:
                for j in range(3):
                    s.box('柱脚水痕',(4.71*d,k*6+.659*u,.102+.056*j),(1.296,.048,.039),'moss',.005)
    for y in [4.793,9.06,13.684,21.714,26.297]:
        s.lamp('券顶漫光',(.085,y,8.061),323 if y<15 else 174,'c0dfed',4.642,(0,y+.467,.026))
        for d in [-1,1]:
            s.lamp('水面反射',(5.514*d,y,1.864),74,'c1e6e6',2.481,(8.631*d,y,4.813))



def build(s:Stage):
    s.group('池床与条石中脊')
    s.floor('池底',-9.6,-.4,9.6,30.5,-2.84,'wet')
    for sign in [-1,1]:
        x=sign*5.38
        s.ground('池面',(x-3.9,.4,x+3.9,29.6),lambda x,y:-.30+.007*sin(3*x-y)+.003*sin(4*y+2*x),'water',38,86)
        s.box('池外壁',(sign*9.41,15,5.1),(.58,30.42,16.1),'stone')
        s.box('旧水位圈',(sign*9.106,15,-.68),(.04,30,2.01),'wet')
    s.floor('通道支基',-1.5,-.2,1.5,30.2,-.019,'wet',2.89)
    for i in range(30):
        for j in range(3):
            s.box('磨石步道',(-1+j,i+.5,-.085),(.994,.994,.17),'road' if (i+j)%4 else 'stone',.01)
    for k in [0,30]:
        s.floor('收边石台',-9.2,k-1.02,9.2,k+1.02,.008,'stone',2.9)
    dam(s)
    hillside(s)
    conduits(s)
    s.group('六榀承拱柱列')
    def vault(x,y,span,height,depth,thickness,name,material):
        pts=[]
        for j in range(33):
            t=pi*j/32
            for edge,d in [(0,1),(0,-1),(thickness,-1),(thickness,1)]:
                pts.append((x+(span/2+edge)*cos(t),y+d*depth/2,8.15+(height+edge)*sin(t)))
        s.mesh(name,pts,sides(4,33),material,bevel=.025)
    for j in range(6):
        y=j*6
        for d in [-1,1]:
            x=d*4.71
            for i in range(13):
                z=-2.93+i*.79
                s.box('方柱石段',(x,y,z+.395),(1.23,1.23,.791),'stone' if i>=4 else 'wet',.012)
            for z,w,h,mat in [(-.37,1.44,1.47,'wet'),(.352,1.36,.14,'rock'),(7.48,1.42,.235,'warm'),
                              (7.78,1.57,.38,'stone'),(8.082,1.81,.227,'warm')]:
                s.box('柱顶与脚线',(x,y,z),(w,w,h),mat,.016)
            for z in [.502,.561,.714]:
                s.box('柱脚石槽',(x,y,z),(1.268,1.268,.039),'rock',.004)
            vault(d*7.04,y,4.56,1.49,.65,.52,'侧跨券肋','stone')
            if j<5:
                s.arc('纵联拱',(x,y+3,7.55),2.42,2.89,.87,'stone',normal=(1,0,0),n=24)
        vault(0,y,8.35,3.61,1.07,.61,'主跨券肋','warm')
    s.group('揭顶 · 拱顶与光井')
    # One continuous masonry shell made from curved voussoir strips. Leave a real gap over bay two.
    for i in range(28):
        a=pi*i/28
        b=pi*(i+1)/28
        spans=[(-.33,30.33)]
        if 5<=i<10:
            spans=[(-.33,7.47),(10.55,30.33)]
        for y0,y1 in spans:
            pts=[((4.77+dr)*cos(angle),y,8.16+(3.84+dr)*sin(angle))
                 for angle in (a,b) for dr,y in [(0,y1),(0,y0),(.53,y0),(.53,y1)]]
            s.mesh('弧顶石段',pts,sides(4),'rock')
    for d in [-1,1]:
        s.box('侧廊顶',(d*6.85,15,10.19),(4.67,30.81,.55),'rock')
        s.box('纵向压梁',(d*4.7,15,9.88),(1.22,30.64,1.36),'rock')
    for y in [7.37,10.67]:
        s.box('天井边缘',(3.085,y,12.52),(2.54,.22,2.11),'stone')
    for x in [1.91,4.27]:
        low=11.718 if x<3 else 9.96
        s.box('天井竖壁',(x,9.04,(low+13.57)/2),(.16,3.23,13.57-low),'rock')
    s.group('两端开口')
    for d in [-1,1]:
        s.box('北壁',(d*5.13,30.38,5.75),(8.58,.66,12.5),'stone')
        s.box('南壁',(d*5.96,-.51,5.75),(6.63,.76,12.5),'stone')
    s.box('窄亮口上墙',(0,30.38,7.98),(1.69,.66,8.36),'stone')
    arch(s,'南门',(0,-.51,0),3.85,4.64,.82,12.06,'stone','warm',rim=.33)
    s.box('检修口门槛',(0,30.572,.016),(1.71,.731,.126),'stone',.007)
    s.daylight((1.08,-.31,3.65),3.85,.53,'fff1d5','d4e9ff',3)
    s.lamp('井口冷光',(3.25,9.26,12.18),1950,'d9eaff',2.15,(.2,10,0))
    s.lamp('检修门光',(0,31.28,2.45),1100,'dae9ff',2.4,(0,25,0))
    s.lamp('门外漫射',(0,-1.42,3.61),490,'fff1e1',3.5,(0,8.4,.21))
    patina(s)
    s.setup('南平台中心地面为零，水面低 30 厘米。西侧检修缘只从南平台进入。',[-15,-21,15,45],
        [(0,-17.9,.009),(0,-3,.009),(0,-.51,.008),(0,1.337,.01),(0,9,0),(0,17,0),(0,29.75,.007),(0,30.618,.076),(0,31.039,.008),(0,43.116,.004)],
        [('灰岩坡','land',[-14,-20,14,44]),('前庭','floor',[-5.65,-20.5,5.65,-.81]),
         ('北检修路','floor',[-2.17,30.41,2.17,44.91]),
         ('西渠','water',[-6.444,-20,-5.718,-.869]),('东渠','water',[5.718,-20,6.444,-.869]),
         ('西池','water',[-9.2,1,-1.50,29]),('东池','water',[1.5,1,9.2,29]),
         ('石脊','floor',[-1.5,0,1.5,30]),('西缘','floor',[-9.11,1.54,-7.967,10.355]),('南平台','floor',[-9.2,-1.02,9.2,1.85]),('北平台','floor',[-9.2,29,9.2,31.02]),
         ('天井','land',[2,7.47,4.2,10.55])]+[(f'柱 {i} {k}','wall',[i-.64,k-.64,i+.64,k+.64]) for i in [-4.71,4.71] for k in [0,6,12,18,24,30]],
        [('南门',(0,-.51,0),'通向宽 4.64 m 的石拱'),('南谷底',(0,-17.9,.009),'前坪两旁接明渠，进门后只沿干走道通行'),
         ('北口',(0,30.386,.076),'接窄检修巷，开口宽 1.68 m'),('检修路尽头',(0,43.116,0),'两矮墙尽头接北谷口')],
        [('采光口',(3.1,9,11.42)),('检修踏步',(-8.6,9,0)),('水位',(4.7,7,-.3))],
        [('南北门互望',(0,-1.4,1.5),(0,31.23,1.5),True),('柱后不可直视',(-7,6,1.5),(0,6,1.5),False),
         ('西侧跨水看中脊',(-8.48,9,1.49),(.24,9,1.188),True),('检修口侧壁遮住水池',(2,35,1.6),(4.419,23,1.6),False)])
    s.cameras(((0,1.239,1.57),(0,20.8,3.373),17),((0,29.25,1.56),(0,2.1,3.683),18),
              ((-8.57,8.97,1.35),(1.9,9.11,3.877),15),((-.48,-.09,2.23),(0,15.12,4.35),16),
              ((0,10.28,10.99),(0,10.38,0),27))
    s.add_cameras([('south','南门外坪',(0,-22.361,1.754),(0,-1.367,5.836),23),
        ('aerial','覆土与光井',(-2.144,-30.74,23.221),(-.124,-1.521,10.538),29),
        ('north','北检修口',(.393,41.736,1.577),(.06,30.904,2.736),24)])
    s.structure('光井蓄水厅',
        [('forecourt','南坡与分水前庭','outdoor',[-12.21,-22,-.665,12.21,-.506,13.84],'south aerial',
          '前坪夹在两道明渠之间，四座收分扶壁夹住中央圆券口。拱后出现两池之间的中脊。'),
         ('cistern','双池与石柱厅','indoor',[-9.42,-.51,-.35,9.42,30.467,12.186],'front reverse side wide overhead',
          '两排十二根方柱。南端宽台向西折入短检修道，中间石脊直达北口，光井在东侧第二跨。'),
         ('ramp','北口检修路','outdoor',[-5.447,30.386,-.25,5.446,44,5.618],'north',
          '从窄矩形门出去，外接两道护墙之间的检修石路。拱在南，直角门在北。')],
        [('南拱口','forecourt','cistern',(0,-.51,.008),'Y',4.52,3.828,1.381),
         ('北直口','cistern','ramp',(0,30.412,.079),'Y',1.603,3.638,.986)],
        [('前庭等候',(0,-6.215,.01),1.135),('南台转身',(0,1.346,.008),.781),
         ('检修踏步',(-8.454,8.977,.026),.414),('井下停驻',(0,9.371,0),.836),
         ('检修路回望',(0,34.685,0),.88)],
        [('南台到西侧检修缘',[(0,1.346,.008),(-8.454,1.346,.008),(-8.454,8.977,.026)])],
        ['揭顶 · 覆土与井缘','揭顶 · 拱顶与光井'],
        ['长轴由南门通至北检修口。侧向机位从南平台转入西侧石缘，有独立的站位。','井圈与外坡是一体结构。揭开两层可保留六榀拱肋，便于检查纵深。'])

"""七环白城二层东端。临街的回廊、中央双盆石泉和北面抬高的静室。"""
from math import cos, sin, pi, tau, ceil
from random import Random
from blocks import loop
from settlement import Kit, stairs, surface, pitched_roof, bed, books
from dressing import lathe, crock, basket, oil_lamp, table

X=186.46
Y=13.1
Z=11.538
F=Z+.684
CANOPY='揭顶 · 水庭回廊与静室'


def fount(s,x,y,z):
    s.group('第二层 · 庭泉与下池')
    # Profiles turn back inside each bowl to expose the lip and base.
    lathe(s,'下盆沉石',(x,y,z),[(1.712,-.108),(1.712,.078),(1.63,.106),(1.589,.168),
        (1.47,.201),(1.466,.393),(1.516,.416),(1.527,.524),(1.389,.541),(1.321,.504),
        (1.32,.419),(1.231,.192)],'shell',64)
    s.post('澄水',x,y,z+.174,z+.447,1.32,'water',n=64)
    lathe(s,'泉座',(x,y,z),[(.521,.084),(.49,.498),(.371,.592),(.317,.697),(.246,.723),
        (.217,1.002),(.319,1.077),(.322,1.119)],'pearl',32)
    lathe(s,'上盆',(x,y,z),[(.27,1.028),(.561,1.14),(.754,1.221),(.819,1.322),(.846,1.364),
        (.816,1.398),(.731,1.389),(.712,1.31),(.591,1.219),(.217,1.156)],'lune',48)
    s.post('上盆水',x,y,z+1.243,z+1.391,.731,'water',n=52)
    lathe(s,'泉眼',(x,y,z),[(.273,1.232),(.266,1.433),(.126,1.529),(.1,1.659),(.162,1.681),
        (.166,1.766),(.077,1.767),(.062,1.542)],'bronze',24)
    k=Kit(s,'落水与溅沫')
    for i,a in enumerate(loop(10)):
        base=None
        for j in range(17):
            t=j/16
            r=.74+.392*t
            p=(x+cos(a)*r,y+sin(a)*r,z+1.399-.967*t*t)
            if base:
                k.rod(base,p,.023+.005*sin(j+i),'water',6)
                if (i+j)%4==2:
                    k.rod((p[0]+.021,p[1]+.023,p[2]),(p[0]+.022,p[1]+.026,p[2]-.029),.012,'foam',6)
            base=p
        for d in [-1,1]:
            k.rod((x+cos(a)*1.108,y+sin(a)*1.108,z+.443),
                  (x+cos(a+.048*d)*1.139,y+sin(a+.048*d)*1.139,z+.458),.019,'foam',7)
    for i,a in enumerate(loop(6)):
        prev=(x,y,z+1.758)
        for j in range(16):
            t=(j+1)/16
            p=(x+.397*t*cos(a),y+.397*t*sin(a),z+1.758+.63*t-.997*t*t)
            k.rod(prev,p,.012,'water',6)
            prev=p
    k.finish()
    for radius in [1.778,1.92,2.291]:
        s.hoop('放射地坪嵌线',(x,y,z+.005),radius,radius+.046,.022,'storm',n=72)
    k=Kit(s,'水盆周边石花')
    for i,a in enumerate(loop(42)):
        d=2.081
        k.box((x+d*cos(a),y+d*sin(a),z+.01),(.148,.148,.024),'umber' if i%2 else 'greyroof',a+.7854)
    k.finish(.003)


def garden(s):
    from dressing import leaves
    s.group('第二层 · 药草畦与水畔长凳')
    rng=Random(36864)
    k=Kit(s,'石畦与开花草药')
    shoots=[]
    for sign in (-1,1):
        for y in [9.386,16.814]:
            x=X+4.182*sign
            k.box((x,y,Z+.131),(1.589,4.646,.269),'soil')
            for d in (-1,1):
                k.box((x+d*.803,y,Z+.153),(.161,4.814,.329),'pumice')
                k.box((x+d*.803,y,Z+.32),(.197,4.814,.079),'shell')
                k.box((x,y+d*2.345,Z+.161),(1.632,.129,.346),'pearl')
            for j in range(88):
                u=x+rng.uniform(-.681,.681);v=y+rng.uniform(-2.094,2.094)
                h=rng.uniform(.216,.734)
                k.rod((u,v,Z+.229),(u,v,Z+.23+h),.026,'olive',5,.012)
                for b in range(7):
                    shoots.append((u,v,Z+.269+h*(b/8),rng.uniform(.126,.386),rng.uniform(.024,.078)))
                if j%3==1:
                    for h0 in [.123,.169,.211]:
                        k.rod((u,v,Z+h+h0),(u,v,Z+h+h0+.043),.049,
                              'ivory' if j%2 else 'heather',6,.026)
        for y in [5.685,21.426]:
            table(s,'临廊坐凳',X+sign*3.925,y,Z,1.917,.499,.45,'cedar')
            basket(s,X+sign*5.121,y,Z,.19,.328)
        for j in [0,2,4,5]:
            x=X+sign*7.812;y=3.1+4*j
            crock(s,x,y,Z,.279,'umber')
            for p in range(62):
                shoots.append((x+rng.uniform(-.086,.086),y+rng.uniform(-.086,.086),
                              Z+rng.uniform(.421,.607),rng.uniform(.214,.379),.051))
    # Ivy at the inner edge of the gallery, clear of the walking line.
    for sign in (-1,1):
        for y in (3.22,11.12,19.12):
            x=X+sign*5.22
            for m in range(7):
                prev=(x,y,Z+4.692)
                for j in range(rng.randint(4,18)):
                    z=Z+4.651-j*.114
                    v=y+.164*sin(j*.331)+rng.uniform(-.292,.292)
                    u=x+rng.uniform(-.164,.164)-sign*.041*cos(j*.734)
                    k.rod(prev,(u,v,z),.016,'olive',6)
                    for c in range(4):
                        shoots.append((u,v+rng.uniform(-.066,.066),z,rng.uniform(.108,.27),.068))
                    prev=(u,v,z)
    k.finish(.006)
    leaves(s,'药用绿叶',shoots,'leaf')
    leaves(s,'药用灰叶',shoots[::2],'sunolive')


def roofed_walk(s,opening):
    s.group('第二层 · 两列五跨石廊与街门')
    k=Kit(s,'廊柱、柱头、券心与墙肩')
    for sign in [-1,1]:
        for offset in (5.52,8.087):
            x=X+sign*offset
            for j in range(5):
                y=5.1+4*j
                opening(k,x,y,Z,pi/2,3.421,2.244,.379,4.537,'pearl','lune',.291,18)
            for j in range(6):
                y=3.1+4*j
                for h,r,t,mat in [(.076,.426,.162,'pumice'),(.217,.369,.135,'shell'),
                     (.354,.296,.161,'pearl'),(1.968,.294,.112,'pumice'),
                     (2.096,.331,.171,'shell'),(2.249,.412,.178,'lune')]:
                    k.rod((x,y,Z+h-t*.5),(x,y,Z+h+t*.5),r,mat,12)
                # Continuous fluted half columns on both faces of each pier.
                k.rod((x,y,Z+.394),(x,y,Z+1.932),.283,'shell',12,.241)
                for a in loop(10):
                    k.rod((x+.279*cos(a),y+.279*sin(a),Z+.372),
                          (x+.236*cos(a),y+.236*sin(a),Z+1.943),.027,'lune',6)
            for h,w,t in [(4.193,.563,.18),(4.428,.638,.199)]:
                k.box((x,13.1,Z+h),(w,20.841,t),'shell')
        for q in (-1,1):
            s.box('北角方墩',(X+sign*6.843+q*1.215,25.297,Z+2.325),(.61,4.331,4.656),'pearl')
        k.box((X+sign*6.843,25.252,Z+.306),(2.915,4.351,.742),'shell')
        for j in range(2):
            u=X+sign*(4.972+j*2.217)
            k.box((u,25.235,Z+.384),(2.027,4.235,.573),'pearl')
    for j in range(-2,3):
        opening(k,X+3.217*j,3.1,Z,0,2.691,2.27,.522,4.566,'pearl','shell',.265,16)
    k.box((X,3.1,Z+4.437),(16.617,.774,.284),'pumice')
    k.finish(.009)
    for x in [X-6.804,X+6.804]:
        for y in [6.972,14.972,22.972]:
            s.post('灯索',x,y,Z+3.147,Z+4.62,.022,'bronze',n=8)
            s.post('廊灯',x,y,Z+2.884,Z+3.213,.127,'amber',n=8)
            for h in (2.842,3.231):
                s.post('铜边',x,y,Z+h,Z+h+.061,.178,'bronze',n=8)
    s.group(CANOPY)
    for sign in [-1,1]:
        pitched_roof(s,X+sign*6.801,15.276,Z+4.611,24.886,3.827,.982,
                     'bluegrey','cedar','pearl',pi/2,True)
        for y in (3.1,7.1,11.1,15.1,19.1,23.1):
            s.beam('廊梁',(X+sign*5.17,y,Z+4.331),(X+sign*8.487,y,Z+4.331),.193,.239,'cedar')
    s.box('南门压瓦',(X,3.1,Z+4.66),(17.417,1.042,.203),'greyroof')


def quiet_room(s,opening,leaves_open):
    s.group('第二层 · 静室与花窗')
    x=X;y=27.371;end=38.743;z=F
    t=5.187
    k=Kit(s,'外墙 · 门洞与木格')
    s.box('花厅基座',(x,32.232,Z+.156),(16.853,12.903,.746),'pumice')
    surface(s,'静室石地',(x-8.277,y-.429,x+8.277,end+.331),z,.251,'pumice',1.172,.819,
            ['pearl','lune','lightlime','pumice'])
    # Outside wall, window pier and empty passage share the same sill line.
    opening(k,x,y,z,0,3.162,2.174,.581,t,'pearl','shell',.334,21)
    leaves_open(k,x,y,z,pi,3.162,2.174,'cedar',.153)
    for sign in [-1,1]:
        u=x+sign*4.777
        opening(k,u,y,z+.832,0,2.476,1.639,.581,t-.832,'pearl','shell',.297,17)
        k.box((u,y,z+.416),(3.077,.611,.832),'lune')
        k.box((u,y,z+.839),(3.234,.887,.164),'shell')
        for a,b in [(1.909,3.247),(6.306,8.317)]:
            k.box((x+sign*.5*(a+b),y,z+.5*t),(b-a,.596,t),'lightlime')
        for j in range(-3,4):
            dx=.347*j
            h=2.479+max(0,1.238**2-dx**2)**.5
            k.box((u+dx,y,z+(h+.908)*.5),(.076,.112,h-.906),'cedar')
        for h in [1.641,2.479,3.124]:
            k.box((u,y,z+h),(2.457 if h<=2.48 else 2.071,.138,.093),'cedar')
        a=x+sign*8.039
        k.box((a,(y+end)*.5,z+t*.5),(.578,end-y,t),'lune')
        for v in [y+.426,30.157,33.134,36.127,end-.423]:
            k.box((a-sign*.369,v,z+t*.5),(.37,.447,t),'pearl')
        for h in [.223,4.292,4.764]:
            k.box((a-sign*.297,(y+end)*.5,z+h),(.249,end-y,.164),'shell')
        for h in [.326,4.747,4.926]:
            k.box((x+sign*5.107,y-.318,z+h),(6.508,.207,.159),'shell')
        k.box((x+sign*1.873,y-.395,z+1.143),(.217,.418,2.286),'lune')
        k.box((x+sign*1.873,y-.395,z+2.247),(.419,.598,.248),'pearl')
    # The three tall lights remain visible through the pair of open doors.
    for sign in (-1,1):
        k.box((x+sign*5.268,end,z+t*.5),(6.126,.573,t),'pearl')
    for i in [-1,0,1]:
        u=x+i*1.474
        k.box((u,end,z+.538),(1.478,.573,1.076),'pearl')
        k.box((u,end,z+1.041),(1.473,.883,.134),'lune')
        opening(k,u,end,z+1.058,0,.979,1.458,.573,t-1.058,'lune','shell',.249,14)
        for d in (-1,1):
            k.box((u+d*.181,end,z+1.94),(.038,.064,1.878),'bronze')
        k.box((u,end,z+2.19),(.996,.076,.058),'bronze')
    s.lamp('窗洞反光',(x,end-.517,z+2.031),516,'fff4d4',2.515,(x,33.,z+1.36))
    for v in [y-.367,y+.326]:
        k.box((x,v,z+4.768),(4.106,.228,.278),'lune')
    for u in range(-16,17):
        k.box((x+u*.489,y-.434,z+4.677),(.216,.214,.349),'pumice')
    k.finish(.012)
    for d in (-1,1):
        for v in [30.251,36.166]:
            s.lamp('暗部暖光',(x+d*6.924,v,z+2.829),217,'ffd7a4',1.424)
        s.lamp('窗洞反光',(x+d*4.777,y+.614,z+2.13),612,'d5eaff',2.554,
               (x+d*3.028,34.719,z+1.231))
        s.box('外墙铁挂',(x+d*2.643,y-.512,z+2.62),(.069,.487,.064),'iron')
        s.post('外门铜灯',x+d*2.643,y-.72,z+2.177,z+2.636,.14,'amber',n=8)
        for h in (2.134,2.615):
            s.post('灯座',x+d*2.643,y-.719,z+h,z+h+.059,.211,'bronze',n=8)
    s.lamp('静室受光',(x-1.027,29.646,z+4.237),814,'ffebd4',3.892,(x+1.284,34.753,z+1.148))
    s.group(CANOPY)
    pitched_roof(s,x,(y+end)/2,z+t+.078,17.297,end-y+1.634,2.893,
                 'greyroof','cedar','pearl',deep=True)
    for v in (y+.426,30.157,33.134,36.127,end-.423):
        s.box('横架下弦',(x,v,z+4.831),(16.16,.242,.391),'cedar')
        for sign in (-1,1):
            s.beam('斜撑',(x+sign*7.522,v,z+3.677),(x+sign*5.372,v,z+4.781),.19,.216,'wood')
    s.group('第二层 · 静室木作与盥洗')
    # Bed, back screen and a folded linen runner.
    bx,by=x+3.578,32.051
    bed(s,bx,by,z,2.06,2.663,'cedar','ivory')
    k=Kit(s,'静室 · 镂空床屏与墙裙')
    for j in range(-5,6):
        a=bx+j*.196;v=by+1.216
        h=1.424+.326*cos(.283*j)
        k.box((a,v,z+.5*(h+1.015)),(.081,.11,h-1.015),'cedar')
        k.box((a,v,z+h),(.214,.154,.069),'wood')
        k.rod((a,v-.073,z+h-.087),(a,v-.087,z+h-.087),.039,'bronze',8)
    k.beam((bx-1.,by+1.207,z+1.265),(bx+1.,by+1.207,z+1.265),.096,.093,'cedar')
    for d in (-1,1):
        k.box((bx,by-.696+d*.112,z+.655),(1.88,.091,.038),'bluecloth')
        k.box((bx,by-.693+d*.193,z+.647),(1.88,.049,.028),'sandwood')
    for v in [y+.39,end-.383]:
        for d in [-1,1]:
            for h in [.184,.66]:
                k.box((x+d*4.914,v,z+h),(5.688,.148,.089),'wood')
    k.finish(.007)
    table(s,'床头几',x+1.927,32.64,z,.929,.798,.596,'wood')
    oil_lamp(s,x+1.891,32.631,z+.604,.951)
    table(s,'水案',x-4.236,31.168,z,3.032,1.164,.822,'wood',True)
    table(s,'木矮凳',x-4.873,32.38,z,1.046,.441,.439,'cedar')
    books(s,(x-7.012,31.726),(x-7.012,35.574),z,6,.401)
    table(s,'备药柜',x-3.991,37.713,z,4.073,.882,.961,'cedar',True)
    for i,d in enumerate((-1.613,-.968,-.327,.31,1.057,1.671)):
        crock(s,x-3.991+d,37.711,z+.968,.183+(i%3)*.033,'lune' if i%2 else 'terra',True)
    for d in (-1,1):
        basket(s,x-4.236+d*1.846,31.168,z,.29,.548)
    oil_lamp(s,x-5.414,31.289,z+.829,1.073)
    crock(s,x-4.447,31.013,z+.831,.304,'lune')
    crock(s,x-3.236,31.328,z+.828,.162,'terra',True)
    lathe(s,'盥洗白釉盘',(x-3.563,30.978,z+.826),[(.133,.0),(.148,.013),(.145,.037),(.292,.149),
        (.314,.211),(.312,.227),(.283,.219),(.156,.092),(.09,.064)],'lune',32)
    s.post('盆中清水',x-3.563,30.978,z+.921,z+.968,.21,'water',n=28)


def precinct(s,opening,leaves_open):
    s.group('第二层 · 临街平台与四级外阶')
    surface(s,'石庭',(X-8.429,-1.099,X+8.449,26.909),Z,.322,'pumice',1.217,.936,
            ['pumice','lune','shell','pearl'])
    flight=stairs(s,'静室前阶',(X,23.657,Z),(X,25.253,F),4.112,4,'shell','pumice')
    surface(s,'门前歇脚',(X-8.317,25.248,X+8.317,27.423),F,.811,'lune',1.181,.691,['pearl','pumice','shell'])
    for d in [-1,1]:
        for n in range(2):
            x=X+d*(2.847+n*1.575)
            s.box('台前方石',(x,24.557,Z+.276),(1.574,1.694,.677),'pumice')
            s.box('花畦边石',(x,24.562,Z+.631),(1.592,1.723,.156),'shell')
            crock(s,x,24.53,F,.427,'terra')
    fount(s,X,Y,Z)
    garden(s)
    roofed_walk(s,opening)
    quiet_room(s,opening,leaves_open)
    return flight


def coverage(s,arc_path,flight,angle):
    route=[*arc_path(192.,angle,pi/2,Z), (X,0,Z),(X,3.1,Z),(X,6.419,Z),
           (X+2.461,7.271,Z),(X+2.461,19.454,Z),(X,22.051,Z),*flight,
           (X,27.371,F),(X,31.639,F),(X-1.361,31.639,F)]
    branch=[(X,22.051,Z),(X+6.784,22.051,Z),(X+6.784,4.21,Z),(X,4.21,Z)]
    s.add_cameras([
        ('cloister','药草庭与静室正面',(X-.316,4.431,Z+1.69),(X+.139,15.891,Z+1.985),21),
        ('gardenwalk','从东廊回望石泉',(X+6.5,18.949,Z+1.687),(X+.091,12.697,Z+1.621),19),
        ('quietroom','静室看向庭院',(X+1.515,37.264,F+1.727),(X-.253,27.394,F+1.326),15)])
    rooms=[('fount','二环药草庭与侧廊','outdoor',[X-8.787,2.573,Z-.356,X+8.791,27.686,F+6.671],
            'cloister gardenwalk','石泉居中，东西各有五跨廊子。绕过药畦，北面四级落在静室门前的石台上。'),
           ('quiet','临庭静室','indoor',[X-8.612,26.968,F-.446,X+8.636,39.167,F+9.091],
            'quietroom','静室的南门和两个开窗朝庭中。进门向东是宽床，向西是水案、药柜和书架。')]
    doors=[('水庭街门','ring2','fount',(X,3.1,Z),'Y',2.361,2.412,.831),
           ('静室南门','fount','quiet',(X,27.371,F),'Y',2.317,2.619,.976)]
    turns=[('泉畔',(X+2.461,Y,Z),.591),('廊下',(X+6.784,13.101,Z),.62),('静室案前',(X-1.361,31.639,F),.65)]
    back=route[-2:-4:-1]+flight[::-1]+branch
    return rooms,doors,turns,[('二层东街至静室，经东廊回街门',route+back)]


def plan():
    return [dict(points=[(x,y,z) for x,y in [(a,b),(c,b),(c,d),(a,d)]],fill=key)
           for a,b,c,d,z,key in [(X-8.544,2.948,X+8.544,27.371,Z,'court'),
            (X-8.322,27.371,X+8.322,38.881,F,'roof'),(X-8.182,3.1,X-5.497,23.864,Z,'deck'),
            (X+5.497,3.1,X+8.182,23.864,Z,'deck')]]+[
            dict(points=[(X+1.743*cos(a),Y+1.743*sin(a),Z) for a in loop(16)],fill='water')]

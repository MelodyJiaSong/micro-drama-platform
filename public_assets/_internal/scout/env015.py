"""衡木公厅 · 西窗、双排橡木柱与北端称量柜共用一条轴线。"""
from math import sin,cos,pi,hypot,atan2
from surfaces import finish, valley
from blocks import Stage,sides,loop
from dressing import boarding,table,lathe,sack,oil_lamp,canopy,hills


def bale(s,x,y,z,w,d,h,yaw):
    """布套束口与被麻绳压弯的两道褶痕。"""
    def point(u,v,r):
        return x+u*cos(yaw)-v*sin(yaw),y+v*cos(yaw)+u*sin(yaw),z+r
    def profile(a,t):
        u=.5*w*a
        seam=.82 if .336<abs(a)<.39 else 1.
        fac=(.18+.82*max(0,1-abs(a)**4)**.26)*seam
        c,b=cos(t),sin(t)
        v=.494*d*c*abs(c+1.e-8)**(-.26)*(.79+.21*fac)
        dz=.51*h*b*abs(b+1.e-8)**(-.37)*fac
        return point(u,v,dz+.036*h*sin(4*t+12*a))
    rings=[-1,-.95,-.881,-.73,-.43,-.36,-.28,-.18,0,.2,.31,.36,.42,.53,.76,.9,.961,1]
    n=24
    verts=[profile(a,t) for a in rings for t in loop(n)]
    s.mesh('麻布束袋',verts,sides(n,len(rings)),'canvas',smooth=True)
    for a in [-.36,.36]:
        p=[profile(a,t) for t in loop(n)]
        for i in range(n):s.tube('束口绳',p[i-1],p[i],.0042,'reed',n=6,bevel=0)
        s.rock('绳结',profile(a,pi/2),(.018,.027,.015),'reed',7)
    for a in [-1,1]:
        s.tube('麻袋缝边',point(w*.5*a,-d*.19,.007),point(w*.5*a,d*.19,.007),.007,'canvas',n=6)


def shingles(s,z,d):
    mats=['beam','bark','wood','bark','beam','bark','bark']
    patches={m:([],[]) for m in mats}
    for k in range(26):
        lo=.64+k*.27
        hi=min(lo+.285,7.628)
        y=-.743
        while y<20.716:
            w=s.r(.245,.397) if y>-.74 or k%2 else .174
            end=min(y+w,20.734)
            points,faces=patches[s.rnd.choice(mats)]
            start=len(points)
            lift=s.r(.103,.117)
            for h in [0,.035]:
                for xx,yy in [(lo,y),(hi,y),(hi,end),(lo,end)]:
                    points.append((d*xx,yy,z(xx)+lift+h+(.037 if xx==hi else 0)))
            faces.extend(tuple(start+i for i in (f if d>0 else reversed(f))) for f in sides(4))
            y=end+.006
    for m,(verts,faces) in patches.items():s.mesh('搭接木瓦',verts,faces,m)


def balance(s,x,y,z):
    s.group('柜面 · 双盘铜秤与砝码')
    lathe(s,'天平立柱',(x,y,z),[(.144,0),(.152,.016),(.15,.03),(.095,.05),(.062,.071),
          (.053,.126),(.031,.152),(.027,.56),(.047,.596),(.048,.616),(.027,.634),(.022,.701),
          (.045,.722),(.017,.753)],'brass',36)
    s.hoop('枢座',(x,y-.039,z+.619),.032,.051,.057,'brass','Y',24)
    s.tube('秤梁',(x-.35,y-.094,z+.621),(x+.35,y-.094,z+.621),.017,'brass',n=20)
    for d in (-1,1):
        a=x+d*.325
        b=y-.095
        s.hoop('吊环',(a,b,z+.598),.018,.028,.021,'brass','Y',22)
        s.tube('秤梁止端',(a+d*.01,b,z+.621),(a+d*.032,b,z+.621),.026,'brass',n=18)
        lathe(s,'浅铜盘',(a,b,z+.167),[(.052,0),(.133,.02),(.171,.057),(.179,.072),
              (.17,.082),(.16,.064),(.122,.032),(.051,.01)],'brass',40)
        for angle in loop(3):
            u,v=a+.164*cos(angle),b+.164*sin(angle)
            s.tube('盘链',(a,b,z+.588),(u,v,z+.236),.0042,'brass',n=7,bevel=0)
            s.hoop('耳环',(u,v,z+.239),.007,.012,.012,'brass','Y',12)
    s.tube('秤针',(x,y-.101,z+.62),(x,y-.101,z+.318),.009,'brass',.003)
    for j,(dx,dy) in enumerate([(-.832,.134),(-.743,-.106),(-.968,-.074),(1.152,-.262),(1.337,-.257)]):
        r=.057+.011*(j%3)
        lathe(s,'秤砣',(x+dx,y+dy,z),[(r,0),(r,.086),(r*.716,.11),(r*.732,.132),(r*.864,.137)],'basalt',10)
        s.hoop('砝码提钮',(x+dx,y+dy,z+.142),.018,.028,.011,'brass','Y',18)


def crate(s,x,y,z,w,d,h):
    s.box('木箱',(x,y,z+h*.48),(w-.04,d-.04,h*.936),'wood')
    for k in range(4):
        v=y-d*.5+d*.25*(k+.5)
        s.box('箱盖',(x,v,z+h-.027),(w,d*.25-.003,.054),'cedar',.003)
    for side in (-1,1):
        a=x+side*(w*.5-.046)
        for f in (-1,1):
            s.box('包角',(a,y+f*(d*.5-.021),z+h*.48),(.065,.043,h*.917),'beam')
        for v in [.093,.838]:
            s.box('箱围',(a,y,z+h*v),(.067,d,.04),'beam')
            s.box('锁条',(x,y+side*(d*.5-.023),z+h*v),(w,.052,.042),'beam')
        for v in [.11,.817]:
            s.tube('箱钉',(a,y-d/2-.018,z+h*v),(a,y-d*.5+.008,z+h*v),.011,'iron',n=10)
    s.box('扣袢',(x,y-d*.5-.011,z+h*.774),(.077,.026,h*.381),'iron')


def exterior(s):
    s.group('林地与入口石坪')
    def ground(x,y):
        return -.222+.127*cos(x*.32+y*.14)+max(0,abs(x)-9)*.057+.089*sin(y*.5)
    s.ground('晚秋原野',[-34,-36,34,49],ground,'grass',82,74)
    s.floor('前坪',-9,-12.77,9,.12,.0,'soil',.449)
    s.floor('石阶前砂地',-4.82,-8.726,4.821,.24,.017,'sand',.15)
    for d in (-1,1):
        for j in range(3):
            s.box('系缆石',(d*(2.13+j*2.274),-5.67,.166),(.81,.59,.396),'stone',.038,s.r(-.09,.09))
    for _ in range(191):
        x,y=s.r(-8.6,8.6),s.r(-12,-1.99)
        if abs(x)<1.4:continue
        r=s.r(.012,.074)
        s.rock('坪上碎石',(x,y,.012),(r,r*.72,r*.42),s.rnd.choice(['warm','rock','stone','soil']),6)
    s.tufts('草丛',[(x,y,ground(x,y)-.014) for x,y in
       [(s.r(-23,23),s.r(-25,36)) for i in range(1374)]
       if abs(x)>9.11 or y>20.8 or (y<-13 and abs(x)>2.1)],'grass',.467,10)
    for x,y,h in [(-19.746,-.224,8.7),(-16.7,11.8,8.6),(17.42,4.218,7.88),(1.07,32.4,9.352),
                  (-12.517,26.92,7.436),(11.04,27.758,7.053)]:
        canopy(s,x,y,ground(x,y),h,h*.046,'autumn','grass')
    hills(s,(0,5),46,7.83)
    valley(s,0,8,-1.113,7.35)
    s.tufts('秋草',[(x,y,ground(x,y)-.024) for x,y in
            [(s.r(-25,25),s.r(-26,37)) for i in range(3257)]
            if abs(x)>9.115 or y>20.94 or (y<-13.04 and abs(x)>2.12)],'reed',.278,8)
    for d in [-1,1]:
        for i in range(5):
            x,y=d*(24.73+s.r(-2,2)),s.r(-21,39)
            canopy(s,x,y,ground(x,y)-.25,s.r(6.143,10.857),.276,'autumn','grass')
    s.tufts('檐下草',[(d*s.r(7.494,9.151),s.r(1.154,19.794),-.162) for d in [-1,1] for _ in range(195)],'grass',.332,10)
    for side in [-1,1]:
        for k in range(58):
            t=s.r(.01,1)
            x,y=(side*s.r(3.973,5.091),s.r(-8.665,-1.247)) if k<37 else (side*s.r(.436,4.814),s.r(-9.126,-8.45))
            s.rock('碎砂地',(x,y,-.037),(.123+.21*t,.121+.23*t,.064),'sand' if k%3 else 'soil',8)
    for i in range(19):
        y=s.r(20.13,33.01)
        x=-26.453+i*2.926
        canopy(s,x,y,ground(x,y)-.27,s.r(4.989,7.283),.242,'autumn','grass')
    s.group('石基 · 前阶与门扇')
    s.floor('石砌楼床',-7.008,.041,7.008,20.038,.584,'rock',1.105)
    for d in [-1,1]:
        s.blocks('侧壁石基',(d*6.955,.013,-.339),(d*6.955,19.92),3,.374,.321,.881,('stone','rock'))
        s.blocks('正堂头石',(d*2.281,.081,-.339),(d*7.059,.081),3,.396,.321,.931,('stone','road','rock'))
    s.blocks('北面石基',(-7,19.931,-.339),(7,19.931),3,.377,.321,.848,('stone','rock'))
    for i in range(4):
        y=-1.68+i*.42
        w=2.661-.067*i
        s.floor('四级台阶',-w,y,w,y+.428,.161*(i+1),'stone',.892,.012)
        s.box('踏步压边',(0,y+.036,.161*(i+1)-.052),(w*2+.031,.113,.103),'road',.008)
    crate(s,-5.995,-.845,.003,1.282,.956,.993)
    for d in [-1,1]:
        for i in range(11):
            a=.11+i*.20
            s.box('外开栎木门',(d*(2.242+a*.277),-.197-a*.961,2.387),(.145,.198,3.362),
                  'wood' if i%4 else 'cedar',.007,d*.281)
        for z in [1.092,2.36,3.653]:
            s.box('厚门锻铁箍',(d*2.551,-1.24,z),(.179,2.274,.092),'iron',.007,d*.281)
            s.post('立轴',d*2.224,-.127,z-.131,z+.123,.082,'iron')
            for i in range(6):
                s.tube('锻钉',(d*(2.30+i*.102-.118),-.393-i*.352,z),
                           (d*(2.30+i*.102+.118),-.393-i*.352,z),.021,'iron',n=10)
        s.tube('拉环钉',(d*2.603,-1.942,2.317),(d*2.81,-1.942,2.317),.038,'iron')
        s.hoop('门环',(d*2.617,-1.942,2.21),.103,.126,.033,'iron','X',32)
        s.box('门框',(d*2.319,.02,2.428),(.264,.424,3.643),'wood')
    s.floor('硬木门槛',-2.217,-.035,2.217,.287,.688,'wood',.175,.011)


def walls(s):
    s.group('墙体 · 西侧八扇高窗')
    boarding(s,-6.916,.001,6.916,19.988,.644,.233,4.273,('wood','wood','beam','wood','wood'))
    for j in range(65):
        x=-6.913+.216*j
        mat='wood' if j%4 else 'beam'
        s.box('北壁栎板',(x,19.963,2.795),(.216,.217,4.46),mat,.005)
        if abs(x)<2.226:
            s.box('门上墙板',(x,.031,4.618),(.216,.202,.876),mat,.006)
        else:s.box('南墙栎板',(x,.032,2.806),(.216,.205,4.438),mat,.006)
    s.box('门头枋',(0,.014,4.214),(4.886,.441,.264),'wood')
    s.box('门楣通气背板',(0,-.083,4.697),(2.376,.097,.56),'beam')
    for j in range(4):
        s.box('百叶口',(0,-.146,4.496+j*.128),(2.424,.129,.068),'wood',.006)
    for i in [-1,0,1]:
        s.box('百叶梃',(i*1.176,-.157,4.671),(.111,.16,.662),'wood')
    for j in range(100):
        y=.099+.2*j
        tone='wood' if j%6 else 'beam'
        s.box('东墙栎板',(6.94,y,2.828),(.209,.20,4.391),tone,.004)
        if 1.8<y<18.13 and abs((y-1.5)%2-1)<.51:
            s.box('高窗下墙板',(-6.94,y,1.421),(.208,.20,1.582),tone,.004)
            s.box('高窗上墙板',(-6.94,y,4.671),(.208,.20,.693),tone,.004)
        else:s.box('西墙栎板',(-6.94,y,2.828),(.208,.20,4.389),tone,.004)
    for j in range(8):
        y=2.5+j*2
        for k in range(5):
            s.box('窗竖格',(-6.963,y-.504+k*.252,3.264),(.162,.04 if k in [1,2,3] else .113,2.137),'wood',.003)
        for k in range(8):
            s.box('窗横格',(-6.961,y,2.218+.3*k),(.162,1.041,.115 if k in [0,7] else .049),'wood',.003)
        # A smooth thin glazing with real transmission lets the western sun reach the aisle.
        s.box('高窗玻璃',(-7.013,y,3.258),(.009,1.019,2.097),'glass',0).visible_shadow=False
        for d in [-1,1]:
            s.box('窗下横料',(-6.943,y,3.265+d*1.108),(.349,1.252,.124),'wood',.007)
            s.box('竖框',(-6.941,y+.567*d,3.254),(.297,.124,2.173),'wood',.008)
    for z in [1.077,3.669,4.779]:
        s.box('北壁横枋',(0,19.844,z),(13.755,.23,.188),'wood')
    for d in [-1,1]:
        for z in [.839,1.943,4.727]:
            s.box('长墙枋',(d*6.847,10,z),(.248,20.21,.178),'wood')
        for y in [.111,3.412,7.412,11.412,15.412,19.886]:
            s.box('侧墙柱',(6.85*d,y,2.79),(.332,.283,4.536),'wood')
        for z in [1.077,3.669,4.779]:
            s.box('南壁横枋',(d*4.578,.032,z),(4.778,.297,.152),'wood')
    for x in (-2.881,2.881):
        s.box('北壁竖柱',(x,19.805,2.83),(.279,.265,4.417),'wood')


def framing(s):
    s.group('双列八柱 · 砂岩础与铁箍')
    for i in range(4):
        y=3.4+4*i
        for d in [-1,1]:
            x=d*3
            s.box('方石础',(x,y,.954),(.906,.897,.633),'stone',.042)
            s.box('柱底岩砧',(x,y,1.263),(.825,.793,.131),'rock',.024)
            s.post('圆木立柱',x,y,1.295,6.997,.373,'wood',r2=.325,n=32)
            for z,r in [(1.397,.371),(4.387,.35),(5.849,.34)]:
                s.hoop('锻铁箍',(x,y,z),r-.013,r+.024,.155,'iron',n=36)
                for a in loop(12):
                    s.tube('铁箍钉帽',(x+r*cos(a),y+r*sin(a),z),
                        (x+(r+.04)*cos(a),y+(r+.04)*sin(a),z),.023,'iron',n=8)
            s.box('方柱头',(x,y,5.927),(.685,.745,.334),'beam')
            s.box('承木',(x,y,6.362),(.738,.742,.236),'wood')
    s.group('揭顶 · 榀架与脊窗')
    slope=.553
    angle=atan2(slope,1)
    def z(x):return 8.92-abs(x)*slope
    def cover(label,a,b,start,end,d,mat,level,thickness):
        x=(a+b)/2
        o=s.box(label,(d*x,(start+end)/2,z(x)+level),(hypot(b-a,(b-a)*slope),end-start,thickness),mat,.008)
        o.rotation_euler.y=angle*d
        if mat=='glass':o.visible_shadow=False
    for d in (-1,1):
        s.box('柱顶纵桁',(d*3,10.044,6.171),(.362,20.368,.361),'wood')
        s.box('侧墙纵桁',(d*6.88,10.044,4.843),(.355,20.818,.296),'beam')
        for i in range(4):
            y=3.4+4*i
            s.beam('大梁斜撑',(d*3,y,4.434),(d*1.797,y,6.117),.207,.207,'wood')
            s.beam('侧跨斜撑',(d*3.11,y,4.536),(d*4.638,y,5.985),.21,.23,'wood')
            for side in [-1,1]:
                s.beam('顺檐斜撑',(d*3,y+side*.081,4.644),(d*3,y+side*1.21,6.037),.193,.21,'wood')
        for i in range(35):
            y=-.474+.613*i
            s.beam('椽条',(d*.136,y,8.689),(d*7.598,y,z(7.598)-.153),.142,.176,'wood')
        for a in [1.178,4.876,6.059]:
            s.box('木檩',(d*a,10,z(a)-.352),(.206,21.184,.201),'wood')
        cover('斜屋面',.639,7.601,-.746,20.737,d,'beam',0,.181)
        for a,b in [(-.746,1.64),(18.265,20.737)]:
            cover('山尖木瓦',0,.643,a,b,d,'beam',.014,.246)
        shingles(s,z,d)
        s.box('檐口板',(d*7.588,10.034,4.721),(.19,21.531,.327),'wood')
        for y in [-.735,20.738]:
            s.beam('封檐板',(0,y,8.953),(7.682*d,y,4.736),.184,.252,'wood')
        s.box('采光缝檐木',(d*.639,9.971,8.737),(.127,16.856,.319),'wood')
        for i in range(25):
            y=1.644+i*.665
            s.beam('天窗框',(d*.651,y,8.859),(0,y,9.195),.066,.07,'wood')
            if i<24:cover('脊窗玻璃',.032,.647,y,y+.667,d,'glass',.301,.017)
    s.box('脊瓦',(0,10.041,9.136),(.185,21.823,.21),'beam')
    for y in [.051,3.4,7.4,11.4,15.4,19.957]:
        s.box('横梁',(0,y,6.162),(8.724,.273,.286),'wood')
        s.box('王柱',(0,y,7.424),(.249,.256,2.497),'beam')
        for d in [-1,1]:
            s.beam('椽下斜梁',(d*.021,y,8.563),(d*6.918,y,4.823),.283,.272,'wood')
            s.beam('桁架腹杆',(d*3.621,y,6.174),(d*1.21,y,7.83),.144,.169,'wood')
        if y<1 or y>19:
            p=[(x,y+dy,h) for dy in [.099,-.099] for x,h in [(-7.002,4.97),(7.002,4.97),(0,8.863)]]
            s.mesh('山墙实木封板',p,sides(3),'wood')
            side=-1 if y<1 else 1
            for i in range(59):
                x=-6.815+i*.235
                h=z(x)-4.976
                if h>.038:s.box('山墙纵板',(x,y+side*.113,4.974+h*.5),(.231,.024,h),'wood',.002)
            for x in [0,2.315,-2.315]:
                h=z(x)-4.296
                s.box('山墙立柱',(x,y+side*.217,4.272+h*.5),(.231,.232,h),'wood')
            s.box('山墙肩梁',(0,y+side*.154,5.119),(13.971,.208,.231),'wood')
            for d in [-1,1]:
                s.beam('山墙斜撑',(0,y+side*.181,7.725),(d*2.294,y+side*.181,5.16),.228,.204,'wood')
    # One shared physical material for all closed glass panels, separate from the open framing.
    import bpy
    for mat in bpy.data.materials:
        if mat.get('类别')=='glass':
            b=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            b.inputs['Transmission Weight'].default_value=.896
            b.inputs['IOR'].default_value=1.454
            b.inputs['Alpha'].default_value=.181
            for name in ['Roughness','Normal']:
                for link in list(b.inputs[name].links):mat.node_tree.links.remove(link)
            b.inputs['Roughness'].default_value=.109


def fitting(s):
    s.group('侧廊 · 六组长桌与凳')
    for d in [-1,1]:
        for i,y in enumerate([5.412,9.406,13.407]):
            x=d*5.564
            table(s,'理货桌',x,y,.646,.881,2.375,.814)
            for x0 in [4.667,6.415]:
                table(s,'侧廊长凳',d*x0,y,.646,.384,2.18,.435,'wood',leg=.077)
            lathe(s,'木碗',(x,y-.52,1.462),[(.108,.005),(.12,.031),(.207,.096),(.224,.127),
              (.211,.134),(.19,.098),(.122,.056),(.10,.031)],'cedar',24)
            if d>0 or i==1:
                for j in range(2):
                    bale(s,x,y+.085+j*.485,1.544,.452,.377,.166,s.r(-.14,.14))
        for x,y in [(5.614,2.57),(6.192,2.871),(5.538,3.052),(6.211,16.772),(5.746,16.991)]:
            sack(s,d*x,y,.637,.257,s.r(.478,.831))
    s.group('北端 · 衡木柜')
    table(s,'称量台',0,18.163,.646,3.918,1.079,1.024,'wood',True,.126)
    for a in [-1,1]:
        for i in range(22):
            x=-1.744+.166*i
            s.box('柜面护板',(x,18.164+.413*a,1.126),(.162,.071,.852),'wood' if i%4 else 'beam')
        for z in [.784,1.492]:
            s.box('库台边条',(0,18.165+.468*a,z),(3.831,.092,.115),'wood')
        s.box('柜端面',(a*1.797,18.16,1.13),(.125,.835,.88),'wood')
    for i in range(5):
        s.box('库台竖梃',(-1.79+.895*i,17.69,1.142),(.082,.092,.831),'wood')
    for j in range(2):
        bale(s,.966,18.344,1.742+.136*j,.555,.441,.142,-.154*j)
    for d in [-1,1]:crate(s,d*1.518,18.291,1.67,.459,.33,.227)
    balance(s,0,18.163,1.67)
    s.group('东墙 · 两盏悬灯')
    for y in [5.412,13.407]:
        oil_lamp(s,5.524,y,2.871,1.367)
        s.hoop('悬灯提环',(5.524,y,3.397),.04,.054,.014,'iron','Y')
        s.tube('悬灯链',(5.524,y,3.437),(5.524,y,5.624),.011,'iron',n=8)
        s.box('铁钩',(5.54,y,5.568),(.258,.792,.069),'iron')
        s.lamp('东灯补光',(5.48,y,3.132),38,'ffb362',.162)
    s.daylight((-9,-4.5,3.5),6.976,.574,'ffcf8c','c7dff7',3.61)
    for y in (4,10,16):
        s.lamp('天窗漫光',(0,y,8.096),402,'d9edff',3.734,(0,y,.54))
        s.lamp('西窗反射',(-6.409,y,3.871),332,'ffd09e',3.127,(-.4,y+1.373,1.579))
    s.lamp('门外天光',(0,-2.39,4.132),612,'e6eee8',4,(.31,9,2.16))
    s.lamp('柜台反光',(.537,15.566,4.47),257,'fdd39e',2.914,(0,18.151,1.893))


def build(s:Stage):
    exterior(s)
    walls(s)
    framing(s)
    fitting(s)
    finish(s,'hall')
    from palette import material, rgb
    glass=material('glass')
    b=next(n for n in glass.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Emission Color'].default_value=(*rgb('92bedf'),1.)
    b.inputs['Emission Strength'].default_value=.389
    b.inputs['Alpha'].default_value=.415
    furniture=[]
    for d in [-1,1]:
        for k,y in enumerate([3.4,7.4,11.4,15.4]):
            furniture.append((('西' if d<0 else '东')+'柱'+str(k+1),'wall',[3*d-.45,y-.45,3*d+.45,y+.45]))
            if k<3:
                furniture.append((('西' if d<0 else '东')+'案'+str(k+1),'wall',[5.564*d-.441,y+.815,5.564*d+.441,y+3.191]))
    s.setup('公厅南门中线在前坪的投影为原点。上四步进门，室内地板高 0.644 m。',[-15,-15,15,24],
        [(0,-11.82,0),(0,-3.41,.016),(0,-1.71,.017),(0,-1.61,.16),(0,-1.292,.161),
         (0,-1.227,.322),(0,-.877,.322),(0,-.792,.483),(0,-.462,.483),(0,-.389,.644),
         (0,.129,.688),(0,.36,.644),(0,5.44,.644),(0,9.4,.644),(0,13.47,.644),(0,16.994,.644)],
        [('前坪','land',[-9,-12.77,9,0]),('木公厅','floor',[-7,0,7,20]),('石阶','floor',[-2.6,-1.69,2.6,0]),
         ('木箱','wall',[-6.676,-1.33,-5.356,-.39]),('称量柜','wall',[-1.961,17.61,1.961,18.698])]+furniture,
        [('南外坪',(0,-11.82,0),'接土路，沿中线靠近石墩之间的口子'),('双门',(0,0,.688),'共四步，东门西门同时外开')],
        [('铜秤',(0,18.163,2.293)),('东侧悬灯',(5.524,5.41,3.133)),('西窗',(-6.94,2.5,3.264)),('开门木箱',(-5.995,-.845,.993))],
        [('门槛可见秤台',(0,-1.84,1.643),(0,17.583,1.721),True),
         ('柱身遮住侧桌',(0,3.4,2.07),(-5.58,3.4,1.39),False),
         ('两柱之间看到东桌',(0,9.4,2.003),(5.54,9.4,1.861),True)])
    s.cameras(((.131,.48,2.038),(0,17.632,2.148),25),((.146,19.419,2.542),(0,.16,2.048),24),
              ((5.826,9.403,2.117),(-5.461,9.407,2.089),30),((-1.184,1.329,3.273),(.051,13.66,2.529),17),
              ((0,12.985,5.87),(0,13.633,.646),10))
    s.add_cameras([('outside','南立面',(0,-19.596,2.243),(0,-.37,4.087),32),
                   ('west','西南外观',(-19.11,-11.991,2.078),(-7.16,1.539,3.312),31),
                   ('entry','入门石阶',(1.529,-4.576,1.528),(-.325,1.746,2.074),26),
                   ('roof','西南俯看屋脊',(-22,-19,13.9),(-7.23,1.43,5.979),32),
                   ('scale','铜天平',(1.195,15.451,2.382),(0,18.012,2.047),36)])
    s.structure('衡木公厅',
        [('yard','门前石坪','outdoor',[-9.2,-13.51,-.21,9.2,.08,4.72],'outside west entry roof',
          '从临时拴系货物的石墩中间经过，四步上到大门。左方木箱靠西墙，门扇向外开。'),
         ('market','双列柱厅','indoor',[-7,.054,.624,7,20,8.979],'front reverse side wide overhead scale',
          '中央直抵北柜，柱外两侧各有三张理货桌。窗在西，悬灯在东，日光从高窗及屋脊进入。')],
        [('南向双门','yard','market',(0,.024,.688),'Y',4.257,3.321,.504)],
        [('外坪过石墩',(0,-5.64,.017),.86),('中厅让位',(0,9.4,.644),1.12),
         ('西案前',(-3.957,5.41,.644),.382),('东案前',(3.942,13.47,.644),.403),
         ('称量台前',(0,16.999,.644),.517),('柜后放砝码',(-.71,19.197,.644),.356)],
        [('穿柱列入西廊',[(0,5.411,.644),(-3.957,5.411,.644),(-3.957,16.672,.644),(0,16.672,.644)]),
         ('东案前交接',[(0,13.47,.644),(3.942,13.47,.644)]),
         ('绕到柜后',[(0,16.994,.644),(-2.545,16.994,.644),(-2.545,19.197,.644),(-.71,19.197,.644)])],
        ['揭顶 · 榀架与脊窗'],
        ['柜台两端均可绕行。石坪两列石墩之间留出入口，前阶有四步。','两盘秤各有三根吊线。秤、麻袋和灯盏可选中替换。'])

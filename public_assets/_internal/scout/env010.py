"""双窑连桥 · 北门装货坪接上层桥面，西侧二十步下到窑前。"""
from math import pi,tau,sin,cos,sqrt,asin,atan2,hypot,ceil
from blocks import Stage,sides,loop
from surfaces import brush,finish,valley
from palette import material,rgb
from dressing import lathe,coals,hills,canopy,tiles,table


def casting(s,label,rows,mat='brick',bevel=.003):
    pts=[]
    faces=[]
    for points in rows:
        i=len(pts)
        pts.extend(points)
        faces.extend(tuple(i+k for k in face) for face in sides(4))
    if pts:s.mesh(label,pts,faces,mat,bevel=bevel)


def masonry(s,label,a,b,bottom,top,depth=.312,length=.512,h=.202,face='x'):
    # Flush recessed mortar core and individually bevelled, staggered bricks on both faces.
    x0,y0=a
    dx,dy=b[0]-x0,b[1]-y0
    gap=.009
    dist=hypot(dx,dy)
    n=max(1,round((top-bottom)/h))
    dx,dy=dx/dist,dy/dist
    s.wall(label+' · 砂浆',(a[0],a[1],bottom),b,top-bottom,depth-.033,'rock',.005)
    groups={'brick':[],'red':[],'rock':[]}
    for j in range(n):
        x=0
        while x<dist-.01:
            end=min(dist,x+length*(.5 if (not x and j%2) else 1))
            if dist-end<length*.365:end=dist
            w=depth/2
            m=s.rnd.choice(['brick','red','red','red','brick','red','rock','red','brick'])
            groups[m].append([(x0+t*dx-v*dy,y0+t*dy+v*dx,bottom+(top-bottom)*z/n+dh)
                for z,dh in [(j,gap/2),(j+1,-gap/2)] for t,v in
                [(x+gap/2,-w),(end-gap/2,-w),(end-gap/2,w),(x+gap/2,w)]])
            x=end
    for mat,g in groups.items():casting(s,label,g,mat,0)


def pipe(s,x,y,z,r=.231,l=.782,axis='Z',mat='brick'):
    if axis=='Z':
        centre=x,y,z+.5*l
    else:
        centre=x,y,z+r+.014
    s.hoop('陶管',centre,r*.809,r,l,mat,axis,24,.007)
    for d in [-1,1]:
        p=list(centre)
        p["XYZ".index(axis)]+=d*(l*.5-.028)
        s.hoop('陶管箍口',p,r*.848,r+.016,.056,mat,axis,24,.004)


def kiln(s,x,y,index):
    s.group(('南' if index==1 else '北')+'窑 · 砖券、内膛与穹顶')
    s.post('圆窑台',x,y,-.057,.344,2.391,'basalt',n=60)
    s.post('耐火铺砖',x,y,.337,.473,2.304,'red',n=56)
    def ring(z0,z1,r0,r1,j,n,opening=0,thickness=.322):
        colors={'brick':[],'red':[],'rock':[],'char':[]}
        angle=asin(opening/r0) if opening else 0
        start=-pi+angle
        span=tau-2*angle
        n=max(12,round(n*span/tau))
        # Stagger the joints. In the flanks of the arch keep two trimmed end bricks.
        fractions=[0]+[(i+.5)/n for i in range(n)]+[1] if j%2 else [i/n for i in range(n+1)]
        for a,b in zip(fractions,fractions[1:]):
            edge=thickness
            def sample(r,k,low):
                v=asin(min(.999,opening/r)) if opening else 0
                t=(-pi+v)+(tau-2*v)*k+(.0019 if low else -.0019)
                return r*cos(t)+x,r*sin(t)+y
            points=[(*sample(rad,k,lo),z) for r,z in [(r0,z0+.003),(r1,z1-.003)]
                    for rad,k,lo in [(r-edge,a,1),(r,a,1),(r,b,0),(r-edge,b,0)]]
            tint=s.rnd.choice(['brick','red','brick','red','red','brick','red','rock'] if j>1 else ['rock','char'])
            colors[tint].append(points)
        for mat,pts in colors.items():casting(s,'窑身砖' if opening else '穹顶砖',pts,mat,.005)
    for j in range(20):
        z=.327+.163*j
        open_y=1.11 if z<1.738 else sqrt(max(0,1.112**2-(z-1.738)**2))
        ring(z,z+.165,2.3,2.3,j,45,open_y)
    for j in range(13):
        a=1.359*j/13
        b=1.359*(j+1)/13
        r0=2.30*cos(a)
        r1=2.30*cos(b)
        ring(3.588+1.495*sin(a),3.598+1.495*sin(b),r0,r1,j,round(r0*19.5),0,min(.338,r1*.56))
    for z in [3.001,3.489,4.319]:
        radius=2.308 if z<3.56 else 2.31*sqrt(1-((z-3.586)/1.508)**2)
        s.hoop('围窑钢带',(x,y,z),radius-.039,radius+.057,.119,'iron','Z',56,.006)
        for t in loop(16):
            s.tube('窑箍锚钉',(x+radius*cos(t),y+radius*sin(t),z),
                   (x+(radius+.093)*cos(t),y+(radius+.093)*sin(t),z),.028,'iron',n=9)
    for j in range(24):
        s.arc('窑口放射砖',(x-2.023,y,1.747),.933,1.212,.746,'brick' if j%3 else 'red',
              j*pi/24+.003,(j+1)*pi/24-.003,2,(-1,0,0),.006)
    for d in [-1,1]:
        for j in range(9):
            s.box('窑口门垛',(x-2.018,y+d*1.071,.404+j*.157),(.76,.282,.155),'brick' if j%3 else 'red',.005)
    s.box('装烧台',(x-1.888,y,.382),(1.299,2.28,.167),'rock')
    s.hoop('窑喉',(x,y,5.032),.331,.611,.386,'char',n=46)
    for j in range(8):
        s.hoop('烟气直筒',(x,y,5.261+j*.546),.339,.518,.554,'basalt',n=30)
        s.hoop('烟气节箍',(x,y,5.566+j*.546),.49,.548,.054,'iron',n=30)
    # Back wall is hot. Retain a deep open mouth large enough to read from the walkway.
    for k in range(13):
        for j in range(12):
            a=-1.572+.255*j+(k%2)*.127
            s.arc('灼热窑心',(x,y,.563+.192*k),1.873,1.94,.183,'fire',a,a+.248,4,(0,0,1),.006)
    for i in range(3):
        pipe(s,x-.764,y-.478+.44*i,.477,.181,.921,'X','red')
    coals(s,x+.777,y,.476,1.16,1.47)
    s.lamp('窑火',(x+.215,y,1.615),71,'ff5b14',.921)
    s.lamp('溢到窑外的火光',(x-1.766,y,1.23),57,'ff7723',1.074,(x-4.641,y,.145))
    for d in [-1,1]:
        for j in range(3):
            pipe(s,x-1.687+j*.491,y+d*2.642,.035,.192,.683,'Z','brick' if j%2 else 'red')
    for j in range(2):
        pipe(s,x-2.566,y+1.518+.44*j,.023,.202,.761,'X','red')
    # The fixed service ladder sits to the right of the loading mouth.
    for dx in [-.226,.226]:
        s.tube('窑梯立管',(x+dx,y-2.616,.045),(x+dx,y-2.316,3.814),.04,'iron')
    for j in range(13):
        v=y-2.616+.023*j
        s.tube('梯档',(x-.221,v,.224+.287*j),(x+.221,v,.224+.287*j),.028,'iron')
    s.group('揭顶 · 外烟囱')
    for j in range(45):
        z0=9.005+j*.261
        r=.543-.0026*j
        s.hoop('烟囱砌筑段',(x,y,z0),.304,r,.26,'red' if j%4 else 'brick',n=36)
        if j in [0,1,13,21,31,38,42,44]:
            s.hoop('烟囱箍与收口',(x,y,z0),r-.036,r+.087,.156,'char',n=36)


def fan(s,center,r,normal=(1,0,0)):
    x,y,z=center
    # The semi-circular clerestory is a real aperture. Infill only its spandrels.
    v=(0,1,0) if normal[0] else (1,0,0)
    def slot(a,h):
        return x+v[0]*a,y+v[1]*a,z+h
    for k in range(14):
        a=k*pi/14
        b=(k+1)*pi/14
        s.arc('券面砖',center,r,r+.204,.448,'red' if k%3 else 'brick',a+.002,b-.002,4,normal,.006)
        # Extrude outside the arch radius all the way to the top of the wall.
        pts=[]
        for u in [-.164,.164]:
            for t,top in [(b,0),(a,0),(a,1),(b,1)]:
                q=slot((r+.19)*cos(t),r+.204 if top else (r+.19)*sin(t))
                pts.append((q[0]+normal[0]*u,q[1]+normal[1]*u,q[2]))
        if not normal[0]: pts=pts[4:]+pts[:4]
        s.mesh('窗拱拱肩砌体',pts,sides(4),'red')
    for i in range(7):
        a=i*pi/6
        s.beam('扇形铁花',center,slot(r*cos(a),r*sin(a)),.044,.061,'iron')
    for r0 in [.56*r,.97*r]:
        s.arc('扇形分隔',center,r0-.022,r0+.026,.064,'iron',0,pi,30,normal,.002)
    s.beam('亮窗台',slot(-r-.19,0),slot(r+.19,0),.102,.251,'iron')


def wall_grid(s,x,y,bottom,w,h,n,m):
    for i in range(n+1):
        s.box('钢窗竖格',(x-w/2+w*i/n,y,bottom+h/2),(.047,.148,h),'iron',.006)
    for i in range(m+1):
        s.box('钢窗横格',(x,y,bottom+h*i/m),(w,.151,.045),'iron',.005)


def shell(s):
    s.group('烧制车间 · 青红砌体与北门厅')
    s.floor('地下基床',-10.02,-.1,10.02,28.147,-.024,'basalt',.591)
    tiles(s,(-9.916,.02,9.916,23.86),.007,1.441,1.153,('wet','basalt','rock','wet','slate'),.007)
    s.floor('入厂门厅',-9.873,23.96,9.873,28.09,3.153,'basalt',3.371)
    tiles(s,(-9.77,24.055,9.77,28.046),3.201,1.161,1.241,('wet','rock','basalt'))
    masonry(s,'东实墙',(9.938,-.114),(9.938,28.114),-.31,8.862)
    masonry(s,'西窗槛',(-9.938,-.135),(-9.938,18.55),-.354,6.54)
    masonry(s,'运坯门上墙',(-9.938,18.55),(-9.938,20.958),3.14,6.54)
    masonry(s,'门后西壁',(-9.938,20.95),(-9.938,28.146),-.287,6.54)
    for d in [-1,1]:
        y=19.751+1.207*d
        s.box('运坯门铁框',(-9.985,y,1.582),(.453,.121,3.197),'iron')
        s.box('运坯门扇',(-10.864,19.751+1.563*d,1.581),(1.212,.091,3.022),'green',.019,-.53*d)
        for z in [.397,2.593]:
            s.box('门带',(-10.874,19.751+1.564*d,z),(1.217,.136,.091),'iron',.012,-.53*d)
    s.box('运坯门顶钢梁',(-9.958,19.751,3.146),(.497,2.717,.146),'iron')
    s.floor('侧门底板',-10.251,18.491,-9.576,21.013,.061,'iron',.125)
    for k in range(6):
        y=2+k*4
        fan(s,(-9.931,y,6.545),1.641)
        for d in [-1,1]:
            s.box('拱间砌块',(-9.928,y+1.912*d,7.482),(.34,.182,1.921),'red')
        # Two brick corbels carry the window base and outer edge.
        s.box('窗台压石',(-9.964,y,6.464),(.633,3.89,.154),'basalt')
        if k != 4:
            y0=y+2
            pts=[(x,y0+d,z) for z,edge,w in [(-.058,-11.226,.357),(6.284,-10.499,.229)]
                 for x,d in [(edge,-w),(-10.004,-w),(-10.004,w),(edge,w)]]
            s.mesh('西墙斜扶壁',pts,sides(4),'red',bevel=.016)
        for z in [1.096,4.577]:
            s.box('外壁腰线',(10.134,y,z),(.226,3.96,.132),'rock')
    masonry(s,'西墙上枋',(-9.941,.031),(-9.941,24.012),8.373,8.881)
    masonry(s,'门厅西墙',(-9.941,24.012),(-9.941,28.03),6.534,8.881)
    masonry(s,'南墙',(-10,0),(10,0),-.07,8.852)
    for y in [24,28]:
        masonry(s,'北门两侧根基',(-9.963,y),(9.963,y),-.261,3.175)
        for d in [-1,1]:
            for a,b in [(3.184,4.137),(5.841,6.521),(8.223,9.91)]:
                u,v=sorted((a*d,b*d))
                masonry(s,'高窗间砖墙',(u,y),(v,y),3.166,8.882)
            for a,b in [(4.137,5.841),(6.521,8.223)]:
                u,v=sorted((a*d,b*d))
                masonry(s,'窗间根脚',(u,y),(v,y),3.153,4.316)
                masonry(s,'窗顶墙',(u,y),(v,y),6.155,8.881)
                wall_grid(s,(u+v)/2,y,4.316,v-u,1.847,4,4)
            masonry(s,'门柱',(min(2.683*d,3.184*d),y),(max(2.683*d,3.184*d),y),3.163,6.76)
        s.box('北门槛',(0,y,3.135),(5.466,.393,.192),'basalt',.009)
        fan(s,(0,y,6.73),2.653,(0,-1,0))
        wall_grid(s,0,y,6.706,5.284,.018,12,1)
        s.box('过门工字梁',(0,y,6.678),(5.83,.466,.168),'iron')
        for d in [-1,1]:
            s.box('北门钢立框',(d*2.651,y,4.986),(.097,.417,3.543),'iron')
            s.box('北门拱肩',(d*2.997,y,8.059),(.381,.321,2.698),'red')
        # Stepped profile above the entrance follows both roof pitches.
        for j in range(39):
            x=-9.68+.51*j
            low=9.585 if abs(x)<3.196 else 8.861
            top=12.56-.369*abs(x)
            if y==28 and abs(x)<.79:
                for a,b in [(low,9.998),(11.425,top)]:
                    s.box('山脊窗间砖',(x,y,(a+b)/2),(.513,.348,b-a+.036),'red',.005)
                if abs(x)<.159:
                    wall_grid(s,0,28,9.995,1.538,1.433,4,4)
                    s.box('小窗挑台',(0,28.175,9.947),(1.727,.273,.121),'basalt')
                continue
            if top>low:
                s.box('北坡山墙板',(x,y,(low+top)*.5),(.513,.348,top-low+.049),'red',.006)
    # Outside return and tie courses anchor the dock opening and both flanks.
    for x in [-9.742,-3.163,3.163,9.742]:
        s.box('高台面层砖柱',(x,28.199,6.127),(.38,.244,5.959),'red')
        s.box('柱头压石',(x,28.209,8.854),(.44,.332,.205),'rock')
        s.box('柱座',(x,28.213,3.373),(.488,.307,.361),'rock')
    for d in [-1,1]:
        s.box('首层腰线',(d*6.474,28.224,6.489),(6.933,.163,.127),'rock')
        s.box('窗台',(d*6.184,28.279,4.278),(4.581,.309,.141),'rock')
    for j in range(41):
        x=-9.962+j*.498
        h=12.568-.373*abs(x)-8.8
        if h>.022:s.box('南坡山墙',(x,0,8.818+h/2),(.5,.342,h+.059),'red')
    # The paired doors open onto the higher north loading apron.
    for d in [-1,1]:
        def door(u,w,z):
            return (d*(2.647+.384*u+.923*w),28.173+.923*u-.384*w,z)
        for u in [.005,2.545]:
            s.beam('入口钢扇边',door(u,0,3.235),door(u,0,6.596),.114,.13,'green')
        for z in [3.277,4.457,6.538]:
            s.beam('入口钢横料',door(0,0,z),door(2.553,0,z),.102,.113,'green')
        for k in range(5):
            s.beam('钢门下板',door(.107,0,3.397+.232*k),door(2.485,0,3.397+.232*k),.1,.231,'green')
        for k in range(1,6):
            u=k*.427
            s.post('门钢格',*door(u,0,4.423),6.546,.028,'iron',n=8)
        for k in range(1,5):
            z=4.392+k*.429
            s.tube('铁格横条',door(0,0,z),door(2.546,0,z),.024,'iron',n=8)
        s.tube('拉手',door(2.32,.157,4.213),door(2.32,.157,4.583),.027,'iron')
        for z in [4.213,4.583]:s.tube('拉手座',door(2.32,0,z),door(2.32,.166,z),.027,'iron')


def ironwork(s):
    s.group('铁架 · 桥面与铆钉')
    s.floor('上层钢桥',-1.252,.514,1.252,24.047,3.167,'iron',.162)
    for j in range(15):
        y=.514+1.569*j
        s.box('人行钢板',(0,y+.781,3.176),(2.488,1.559,.053),'iron' if j%4 else 'basalt',.005)
        for d in [-1,1]:
            for k in range(5):
                s.post('桥面铆钉',d*1.083,y+.08+.35*k,3.198,3.21,.019,'iron',n=8)
    for d in [-1,1]:
        for z in [2.756,3.031]:
            s.box('钢梁翼缘',(d*1.074,12.266,z),(.274,23.66,.045),'iron')
        s.box('钢梁腹板',(d*1.075,12.266,2.89),(.107,23.65,.287),'iron')
        for y in [.541,4.154,8.116,11.841,16.05,19.925,23.684]:
            x=d*1.074
            s.box('桥墩',(x,y,.236),(.562,.573,.481),'basalt',.03)
            s.box('地脚板',(x,y,.483),(.461,.479,.092),'iron')
            s.box('桥架柱',(x,y,1.608),(.216,.213,2.472),'iron',.005)
            for u in [-1,1]:
                if .43<y+.944*u<23.91:
                    s.beam('三角斜托',(x,y,1.768),(x,y+.944*u,2.757),.124,.123,'iron')
            for j in range(4):
                s.tube('腹板铆钉',(x+d*.037,y-.179+.121*j,2.884),(x+d*.086,y-.179+.121*j,2.884),.026,'iron',n=8)
        start=2.969 if d<0 else .544
        s.rail('人行桥栏',(d*1.227,start,3.201),(d*1.227,23.671,3.201),span=1.214,h=1.07,
               mat='patina',th=.061,levels=(.316,.691,.985))
    s.rail('南桥端栏',(-3.821,.554,3.201),(1.213,.554,3.201),span=1.03,h=1.083,mat='patina',th=.065,levels=(.354,.693,.985))
    s.group('下桥梯与上层平台')
    s.floor('梯头平台',-3.816,.525,-1.244,2.975,3.201,'iron',.181)
    s.rail('平台边栏',(-3.768,.574,3.198),(-3.768,2.984,3.198),span=1.238,h=1.079,mat='patina',th=.06)
    for x in [-3.67,-1.551]:
        s.box('梯托',(x,1.153,1.597),(.19,.197,3.04),'iron')
        s.beam('梯串梁',(x,2.855,3.084),(x,9.387,-.086),.144,.212,'iron')
        s.rail('梯扶手',(x,2.899,3.19),(x,9.332,.05),span=1.239,h=1.101,mat='patina',th=.063,levels=(.56,.985))
    for j in range(20):
        y=2.975+j*.32
        z=3.198-.1595*j
        s.box('钢梯踏板',(-2.621,y+.159,z-.041),(2.242,.322,.082),'iron',.006)
        s.box('踏板防滑条',(-2.611,y+.293,z-.004),(2.19,.031,.019),'rock',.004)
    # A belt with suspended rollers on the west side. Bridle chains attach to wall brackets.
    s.group('西墙送坯吊带')
    for x in [-8.116,-6.927]:
        s.box('输送槽梁',(x,11.798,4.815),(.162,21.222,.312),'iron')
    for j in range(58):
        y=1.476+.362*j
        s.tube('辊筒',(-8.043,y,4.839),(-6.972,y,4.839),.109,'iron',n=12)
    for j in range(8):
        y=1.976+j*2.796
        s.box('悬臂',(-8.225,y,6.019),(3.251,.173,.264),'iron')
        s.beam('斜撑',(-9.81,y,4.479),(-8.302,y,6.04),.132,.129,'iron')
        for x in [-8.104,-6.928]:
            for k in range(11):
                s.hoop('悬链',(x,y,4.987+k*.089),.038,.053,.027,'iron','X' if k%2 else 'Y',10,.001)
        s.box('送坯小托',(-7.49,y,4.977),(1.206,1.124,.097),'beam')
        if j%2:pipe(s,-7.51,y,5.038,.19,.428)


def delivery(s):
    s.group('运坯路与北侧装货坪')
    s.ground('山谷',[-48,-36,52,72],lambda x,y:-.462-.009*sin(x*.32)*cos(y*.56)+max(0,abs(x)-19)*.101,'turf',66,67)
    s.floor('外地面',-22.126,-7.166,21.786,48.332,-.029,'soil',.631)
    s.floor('西侧车道',-17.77,-5.136,-9.91,39.739,.014,'road',.114)
    tiles(s,(-14.861,15.091,-10.02,28.321),.023,1.118,1.09,('rock','road','stone','wet'))
    s.floor('装货坪高台',-10.063,28.035,11.727,44.314,3.146,'rock',3.687)
    tiles(s,(-10.088,28.05,11.762,44.374),3.202,1.928,1.547,('stone','wet','road','rock'))
    for x in [-10.071,11.727]:
        s.blocks('驳墙',(x,28.089,-.403),(x,44.371),9,.432,.394,1.12,('rock','stone','wet'))
    s.floor('西坎梯坪',-12.804,34.619,-9.967,37.114,3.195,'stone',3.632)
    for i in range(20):
        y=28.017+i*.331
        z=.16*(i+1)
        s.floor('石梯',-12.823,y,-10.185,y+.336,z,'stone' if i%5 else 'road',z+.136,.008)
        s.box('踏口压条',(-11.517,y+.044,z-.087),(2.649,.099,.112),'wet')
    s.rail('石梯栏',(-12.728,28.089,.16),(-12.728,34.578,3.201),span=1.347,h=1.067,mat='iron',th=.055)
    s.rail('上平台栏',(-12.73,34.63,3.191),(-12.73,37.063,3.191),span=1.251,h=1.067,mat='iron',th=.055)
    s.rail('平台后栏',(-12.73,37.063,3.191),(-10.018,37.063,3.191),span=1.25,h=1.067,mat='iron',th=.055)
    for x,y,h in [(-17.529,16.927,9.15),(13.109,36.241,9.612),(-21.982,43.052,10.763),
                  (18.129,.255,8.723),(-10.429,-9.15,6.93),(9.441,-7.251,8.074)]:
        canopy(s,x,y,-.311,h,h*.041)
    # The road recedes beyond both the upper and lower approaches.
    valley(s,1,21,.12,16.4)
    for d in [-1,1]:
        for j in range(2):
            trees=[]
            for k in range(48):
                x0=d*s.r(17.992,25.218)
                y0=s.r(-9.194,29.017)
                trees.append((x0,y0,s.r(.724,1.946)))
            brush(s,trees,lambda x,y:-.191,'leaf' if j else 'moss','窑谷林带'+str(d)+'段'+str(j))
        for i in range(3):
            canopy(s,d*(17.323+1.2*i),.564+i*6.278,-.193,7.82+i*1.48,.284)
    # Keep the edge of the service drive broken and grassy.
    for k in range(3):
        grass=[(s.r(-21.713,-16.637),s.r(-6.82,38.324),-.013) for _ in range(683)]
        grass.extend([(s.r(-11.552,-9.971),s.r(-.972,17.826),.013) for j in range(104)])
        leaf=s.tufts('车道草缝',grass,['reed','moss','herb'][k],.39,8)
        if k>0:leaf['微细叶面']=True
    s.blocks('外梯座护石',(-12.846,34.677,-.248),(-12.846,37.177),9,.151,.379,.812,('rock','stone','wet'))
    for k in range(10):
        y=28.151+.651*k
        s.blocks('石阶驳面',(-12.857,y,-.244),(-12.857,y+.644),1+k,.134,.313,.7,('rock','stone'))
    for y in [34.861,35.607,36.462,37.063]:
        s.box('梯座收边石',(-12.82,y,3.116),(.363,.712,.126),'wet')
    s.rail('西侧坎栏',(-10.076,37.149,3.203),(-10.076,44.171,3.203),span=1.261,h=1.051,mat='iron',th=.056)
    s.rail('东侧坎栏',(11.553,28.012,3.199),(11.553,44.183,3.199),span=1.362,h=1.083,mat='iron',th=.062)
    # The ramp connects the high apron to the outside road.
    s.slab('窑谷外路',[(0,44.257,3.18),(0,51.7,2.181),(-.6,59.86,1.005)],6.173,3.439,'road')
    s.group('古式车与窑场存货')
    x,y,z=6.518,31.34,3.674
    for d in [-1,1]:
        a=x+d*.815
        s.hoop('板车钢轮',(a,y,z),.437,.481,.086,'iron','X',32)
        s.hoop('木轮缘',(a,y,z),.384,.456,.103,'wood','X',32)
        for t in loop(12):
            s.tube('木辐',(a,y,z),(a,y+.427*cos(t),z+.427*sin(t)),.029,'wood',n=9)
        s.tube('轮毂',(a-.114,y,z),(a+.114,y,z),.082,'iron',n=20)
        s.beam('车辕',(x+d*.533,y-.976,z+.229),(x+d*.641,y+3.134,z-.436),.109,.118,'wood')
    s.tube('板车轴',(x-.885,y,z),(x+.885,y,z),.061,'iron')
    for i in range(6):
        a=x-.577+i*.229
        s.box('搁板',(a,y,z+.157),(.228,2.072,.112),'wood',.009).rotation_euler.x=-.157
    for i in range(4):
        pipe(s,7.83+i*.612,30.432,3.193,.278,1.193,'Y','red' if i%2 else 'brick')
    for i in range(3):
        pipe(s,-12.782+1.136*i,23.344,.019,.241,.882,'X','red')
    for i in range(4):
        pipe(s,-12.745+.57*i,24.25,.022,.259,1.116,'Z','brick')
    for y0 in [3.231,11.531,20.517]:
        x0=7.046
        table(s,'匣钵架',x0,y0,.008,3.082,1.064,1.577,'beam',True)
        for k in range(5):
            for z0 in [.209,1.584]:
                r=.158+.015*(k%3)
                pipe(s,x0+(k-2)*.574,y0,z0,r,.372+.057*k,'Z','brick')


def canopy_trusses(s):
    s.group('立柱与拉结')
    for y in [1.21,4.06,10.175,13.547,21.469,23.777]:
        for x in [-8.901,8.949]:
            s.box('屋架主柱',(x,y,4.58),(.234,.236,9.247),'iron')
            s.box('大柱脚',(x,y,.417),(.497,.493,.821),'rock')
            s.box('柱脚锚板',(x,y,.851),(.439,.441,.118),'iron')
            for z in [1.047,4.729,8.524]:s.box('柱箍',(x,y,z),(.287,.301,.116),'iron')
    s.group('揭顶 · 厂房排烟及采光')
    rise=.37
    def z(x):return 12.55-abs(x)*rise
    def sheet(d,x0,x1,y0,y1):
        if x1<=x0 or y1<=y0:return
        x=(x0+x1)/2
        o=s.box('排烟顶板',(d*x,(y0+y1)/2,z(x)),((x1-x0)*hypot(1,rise),y1-y0,.139),'beam',.014)
        o.rotation_euler.y=d*atan2(rise,1)
        o=s.box('外屋面',(d*x,(y0+y1)/2,z(x)+.104),((x1-x0)*hypot(1,rise),y1-y0,.104),'slate',.008)
        o.rotation_euler.y=d*atan2(rise,1)
    # Open around both flues. The narrow glazed sections break up the dark roof.
    for d in [-1,1]:
        sheet(d,0,2.41,-.682,28.761)
        for a,b in [(-.682,4.37),(5.739,12.126),(13.912,18.339),(19.365,28.761)]:
            sheet(d,2.407,3.491,a,b)
        for a,b in [(4.37,5.739),(12.126,13.912),(18.339,19.365)]:
            for x in [2.419,2.954,3.485]:
                s.box('顶窗中梃',(d*x,(a+b)/2,z(x)),(.062,b-a+.04,.133),'iron')
            for i in range(4):
                y=a+(b-a)*i/3
                s.beam('顶窗边框',(d*2.396,y,z(2.396)),(d*3.499,y,z(3.499)),.073,.119,'iron')
        sheet(d,3.49,4.639,-.682,28.761)
        sheet(d,5.866,10.459,-.682,28.761)
        for a,b in ([(-.682,28.761)] if d<0 else [(-.682,6.13),(7.351,15.721),(16.94,28.761)]):
            sheet(d,4.638,5.869,a,b)
        for i in range(40):
            y=-.487+.738*i
            ends=[(0,10.447)]
            if d>0 and min(abs(y-6.74),abs(y-16.331))<.601:
                ends=[(0,4.684),(5.803,10.447)]
            for a,b in ends:
                s.beam('椽条',(d*a,y,z(a)-.143),(d*b,y,z(b)-.143),.111,.156,'wood')
                s.beam('屋面密封筋',(d*a,y,z(a)+.172),(d*b,y,z(b)+.172),.046,.055,'slate')
        s.box('檐边槽钢',(d*10.37,14,8.664),(.234,29.663,.218),'iron')
        for x in [3.523,7.231,9.515]:
            s.box('木檩',(d*x,14.024,z(x)-.347),(.152,29.425,.197),'wood')
    s.box('陶脊',(0,14,12.612),(.244,29.637,.22),'rock')
    for y in (6.74,16.331):
        s.hoop('烟囱根泛水',(5.25,y,10.741),.489,.889,.327,'iron',n=28)
    for y in [.041,1.21,4.06,10.175,13.547,21.469,23.777,27.993]:
        s.box('屋架拉杆',(0,y,8.843),(18.225,.215,.225),'iron')
        s.box('悬柱',(0,y,10.559),(.192,.194,3.421),'wood')
        for d in [-1,1]:
            s.beam('人字双梁',(0,y,12.176),(d*9.323,y,8.836),.21,.263,'wood')
            s.beam('角撑',(d*5.30,y,8.857),(d*1.75,y,11.46),.165,.168,'wood')
            s.beam('边角连接',(d*8.94,y,7.45),(d*7.707,y,8.835),.121,.122,'iron')
            for x in [1.753,5.263,8.953]:
                s.box('节点钢板',(d*x,y,8.851),(.551,.246,.421),'iron')
                for x0 in [-.16,.16]:
                    s.tube('栓钉',(d*x+x0,y-.146,8.847),(d*x+x0,y+.151,8.847),.041,'basalt',n=8)
    for y in [4.06,10.175,13.547,21.469,23.777]:
        s.post('吊灯杆',0,y,6.938,8.847,.031,'iron')
        lathe(s,'灯罩',(0,y,6.738),[(.318,0),(.314,.062),(.206,.162),(.104,.243),(.104,.331)],'patina',24)
        s.post('乳白灯',0,y,6.702,6.742,.199,'amber',n=20)
        s.lamp('栈桥灯',(0,y,6.659),43,'fff0c3',.516,(0,y+.233,3.216))
    s.daylight((-9,-1.5,5.138),5.239,.563,'ffe8cf','d3e5ef',2.238)
    s.lamp('北门反射',(-5.387,35.156,9.16),1782,'fae1bc',9.112,(2.11,28.162,5.176))
    for y in [4.436,12.473,20.188]:
        s.lamp('西窗漫光',(-8.502,y,7.118),719,'d5e4fa',2.616,(-.676,y+1.184,2.368))
        s.lamp('厂房漫光',(3.238,y,8.092),609,'c2dfee',5.168,(1.941,y,.152))
    s.lamp('过厅光',(0,26.017,8.743),558,'b2d6ed',3.774,(0,25.478,3.2))


def build(s:Stage):
    delivery(s)
    shell(s)
    ironwork(s)
    kiln(s,5.25,6.74,1)
    kiln(s,5.25,16.331,2)
    canopy_trusses(s)
    finish(s,'kiln')
    # Glowing firebrick at the back rather than a flat light source.
    m=material('fire')
    graph=m.node_tree
    base=next(n for n in graph.nodes if n.type=='BSDF_PRINCIPLED')
    hot=graph.nodes.new('ShaderNodeValToRGB')
    hot.label='内膛烧结层'
    hot.location=(60,-487)
    for at,shade in zip(hot.color_ramp.elements,['671500','ff8c2b']):
        at.color=(*rgb(shade),1.)
    hot.color_ramp.elements[0].position=.228
    hot.color_ramp.elements[1].position=.663
    graph.links.new(next(n for n in graph.nodes if n.type=='TEX_NOISE').outputs[0],hot.inputs[0])
    graph.links.new(hot.outputs[0],base.inputs['Emission Color'])
    base.inputs['Emission Strength'].default_value=1.22
    upper=[(0,39.82,3.202),(0,35.72,3.202),(0,28,3.231),(0,24,3.231),
           (0,13,3.202),(0,2.036,3.202),(-1.249,2.036,3.201),(-2.621,2.036,3.201),(-2.621,2.975,3.198)]
    stair=[(-2.621,2.975+(j+.5)*.32,3.198-.1595*j) for j in range(20)]
    lower=[(-2.621,9.523,.007),(-2.621,12.75,.007),(0,12.75,.007),(1.943,12.75,.007)]
    outside=[(0,35.72,3.202),(-11.517,35.72,3.195),(-11.517,34.688,3.195)]
    outside.extend([(-11.517,28.017+(j+.5)*.331,.16*(j+1)) for j in reversed(range(20))])
    outside.extend([(-11.517,27.89,.023),(-14.055,26.198,.023),(-14.055,19.751,.023),
                    (-9.938,19.751,.061),(-6.017,19.751,.007),(-5.632,12.75,.007),(-2.621,12.75,.007)])
    s.setup('厂内窑前地面为零，装货坪、门厅与钢桥共用 3.2 米标高。西侧内外各一座二十级楼梯。',[-18,-2,13,46],
        upper+stair+lower,
        [('窑场','land',[-17.8,-1,12,45]),('运坯路','floor',[-17.77,-1,-9.91,39.739]),('装货高台','floor',[-10.06,28.035,11.72,44.314]),
         ('外石阶','wall',[-12.823,28.017,-10.185,34.637]),('梯坪','floor',[-12.804,34.619,-9.967,37.114]),
         ('车间','floor',[-9.89,0,9.89,24]),('门厅','floor',[-9.89,24,9.89,28]),('钢桥','wall',[-1.252,.514,1.252,24.047]),
         ('送坯架','wall',[-8.116,1.19,-6.927,22.409]),('钢梯','wall',[-3.74,2.974,-1.51,9.38]),
         ('南窑','wall',[2.95,4.44,7.55,9.04]),('北窑','wall',[2.95,14.031,7.55,18.631]),
         ('板车','wall',[5.65,30.371,7.38,34.451])],
        [('北装货坪',(0,39.82,3.202),'外坪可接山坡与货道，向南经门厅上钢桥。'),
         ('西门',(-9.938,19.751,.061),'运坯车道与下层地面相接，沿外梯上行可回到装货坪。'),
         ('内梯',(-2.621,2.975,3.198),'桥南端转向西侧，沿二十级钢梯下至窑前。')],
        [('装货门',(0,28,3.231)),('第一窑口',(2.849,6.74,1.443)),('第二窑口',(2.849,16.331,1.443)),('西高窗',(-9.931,14,6.545))],
        [('栈桥看穿门厅',(0,3.059,4.787),(0,32.068,4.767),True),
         ('桥下可见窑口',(-1.369,6.74,1.278),(3.171,6.74,1.478),True),
         ('桥脚遮住窑台',(-.452,8.116,1.371),(3.571,8.116,1.371),False),
         ('窑体挡住对侧',(.929,16.331,1.367),(9.519,16.331,1.367),False)])
    s.cameras(((0,1.131,4.792),(0,22.013,3.826),18),
              ((0,26.929,4.773),(0,2.74,3.424),19),
              ((-6.25,12.986,1.226),(3.177,12.228,1.757),20),
              ((-3.341,1.419,7.92),(.956,14.211,3.397),19),
              ((-.217,11.329,6.457),(-.217,11.807,3.217),10))
    s.add_cameras([('outside','北侧装货坪',(-12.512,44.716,6.038),(-1.975,28.679,7.846),20),
        ('kiln','南窑口与陶坯',(.106,5.82,1.342),(3.264,6.834,1.418),17),
        ('yard','车道、外梯和西门',(-18.656,36.527,1.856),(-9.879,28.352,4.325),17),
        ('dock','板车旁进门',(.756,33.445,4.748),(.333,27.779,5.042),22)])
    s.structure('双窑连桥',
        [('yard','装货坪与运坯路','outdoor',[-17.8,14,-.532,11.729,44.319,13],'outside yard dock',
          '北侧高台接门厅，西侧二十级石梯通向较低的车道。车道旁的小门直通窑前。'),
         ('bridge','门厅与上层钢桥','indoor',[-3.843,.231,3.152,3.168,28.091,12.63],'front reverse wide overhead',
          '门厅向南正对钢桥，东侧两座窑的窑口朝西，西侧六扇高窗下悬送坯辊道。内梯在南端。'),
         ('floor','钢梯与下层窑间','indoor',[-10,.123,-.069,10,23.987,12.518],'side kiln',
          '钢梯从南往北下。穿过桥柱之间的空档，可沿东侧的工位带分别到达两个窑门。')],
        [('装货北门','yard','bridge',(0,28,3.231),'Y',5.08,3.31,.55),
         ('桥西梯口','bridge','floor',(-1.249,2.036,3.201),'X',1.53,3.041,.49),
         ('运坯门','floor','yard',(-9.938,19.751,.061),'X',2.12,2.969,.674)],
        [('高台转运',(0,35.72,3.202),1.514),('桥上停驻',(0,13,3.202),.914),
         ('梯前转身',(-2.621,2.036,3.201),.827),('窑间分路',(-2.621,12.75,.007),.906),
         ('南窑装坯',(1.943,6.74,.007),.535),('北窑装坯',(1.943,16.331,.007),.468),
         ('西门等候',(-14.055,19.751,.023),.83)],
        [('经外梯和西门回到桥下',outside),
         ('南窑工位',[(1.943,12.75,.007),(1.943,6.74,.007)]),
         ('北窑工位',[(1.943,12.75,.007),(1.943,16.331,.007)])],
        ['揭顶 · 厂房排烟及采光','揭顶 · 外烟囱'],
        ['从装货坪进门后与桥面等高。低机位可经西门单独进入，不必穿过砖窑。',
         '揭顶可核对两座窑的内膛、钢桥和楼梯。上层只沿栏杆内侧通行，桥下过柱间再折向窑口。'])

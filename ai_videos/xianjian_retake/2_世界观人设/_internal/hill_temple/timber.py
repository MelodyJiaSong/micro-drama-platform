"""庙宇构架。3开间、面阔 11.36 m、通进深 11.54 m，门洞净宽 1.88 m。"""
from atelier import *
D=11.54;R=D/2
OUT='10 · 庙身与台地'
IN='20 · 正殿'
TOP='30 · 屋架及瓦面'
COURT='40 · 庙坪与盘道'
FLOOR=OUT+'/01 · 台基'
FRONT=OUT+'/02 · 门面'
WALLS=OUT+'/03 · 板壁'
FRAME=OUT+'/04 · 穿枋'
DECK=IN+'/01 · 方砖'
TILES=TOP+'/03 · 旧瓦'
def chip(geo,x,y,z,w,d,h,damage,r):
    # 石板非齐整八角口，顶面小崩角与下层不同。
    a=w*.5;b=d*.5;h=h*.5
    corners=[r.uniform(.005,damage)for _ in range(8)]
    q=corners
    vs=[(-a+q[0],-b),(a-q[1],-b),(a,-b+q[2]),(a,b-q[3]),(a-q[4],b),(-a+q[5],b),(-a,b-q[6]),(-a,-b+q[7])]
    first=len(geo.v)
    for i in (-1,1):
        for u,v in vs:geo.v.append((x+u,y+v,z+i*h+r.uniform(-.0015,.0015)))
    geo.join(first,8,2,caps=True)
def base():
    r=random.Random(96)
    o=Geo().box((0,5.615,-.28),(12.747,13.02,.287)).item('台基填芯','泥灰',FLOOR,3,'floor',.015)
    anchor('temple','低台基',o,(0,-.896,-.126))
    g,out=batch(FLOOR,3,'floor',.008)
    for a in range(16):
        for j in range(17):
            x=(a-7.5)*.8;y=-.916+(j+.5)*.770
            if -5.16<x<5.16 and .24<y<11.18:continue
            # 伸入墙体的一小条台板比砖低，避免灰面随机浮出砖缝。
            chip(g(r.choice(['旧石','旧石','旧石','崖石'])),x,y,-.09 if abs(x)<5.65 and -.1<y<D+.35 else -.078,.794,.764,.153,r.uniform(.012,.063),r)
    out('青灰石铺台')
    Geo().box((0,R,-.077),(11.135,11.41,.131)).item('砖下灰缝','泥灰',DECK,3,'floor')
    # 24 x 25，略不正的旧方砖，正门处不添加门槛
    g,out=batch(DECK,2,'floor',.0036)
    for u in range(24):
        for v in range(25):
            x=(u-11.5)*.46;y=.094+(v+.5)*.454
            h=r.uniform(-.003,0)
            chip(g(r.choices(['砖一','砖二','砖三','砖四'],[1,1,5,.8])[0]),x,y,-.035+h,.453,.447,.071,r.uniform(.008,.034),r)
    q=out('朱砖错色')
    anchor('shrine_hall','赭砖',q[0],(1.61,5.765,0))
    o=Geo().box((0,.081,-.044),(1.944,.212,.096)).item('石门坎','旧石',FRONT,3,'floor',.009)
    anchor('shrine_hall','内门线',o,(0,.1,.004))
    anchor('temple','外门线',o,(0,0,.004))
    g,out=batch(FLOOR,1,'inlay')
    for k in range(75):
        x,y=r.uniform(-6.39,6.39),r.choice([-.914,12.155])
        if k%2:x,y=r.choice([-6.399,6.399]),r.uniform(-.92,12.122)
        rad=r.uniform(.018,.093)
        g('苔').ball((x,y,r.uniform(-.15,-.029)),(rad,rad*.6,r.uniform(.011,.034)),r.uniform(0,tau),6,3,.23)
    out('石脚潮痕')
def plank(g,mat,orient,constant,start,end,z,top,depth,r,breakhi=0,breaklo=0):
    # 断口是真实空隙，可从另一侧看穿。
    def pt(a,b,h):
        return (a,constant+b,h)if orient=='X'else (constant-b,a,h)
    p=g(mat);first=len(p.v)
    if not (breakhi or breaklo):
        dim=(end-start,depth,top-z)if orient=='X'else(depth,end-start,top-z)
        p.box(pt((start+end)/2,0,(z+top)/2),dim)
        return
    count=4
    xy=[]
    for i in range(count+1):
        xy.append((start+(end-start)*i/count,z+r.uniform(0,breaklo)))
    for i in reversed(range(count+1)):
        xy.append((start+(end-start)*i/count,top-r.uniform(0,breakhi)))
    for d in (-depth/2,depth/2):
        for a,h in xy:p.v.append(pt(a,d,h))
    n=len(xy)
    p.f.extend([tuple(range(first,first+n)),tuple(range(first+2*n-1,first+n-1,-1))])
    for j in range(n):p.f.append((first+j,first+n+j,first+n+(j+1)%n,first+(j+1)%n))
def front():
    r=random.Random(1988)
    g,out=batch(FRONT,2,'wall',.004)
    for side in (-1,1):
        for a,b,n in [(.954,2.01,6),(4.332,5.615,8)]:
            for i in range(n):
                x=side*(a+(b-a)*(i+.5)/n)
                w=(b-a)/n-r.uniform(.0009,.0035)
                g(r.choices(['深木','原木','黄褐木'],[3,5,1])[0]).box((x,.017+r.uniform(-.005,.005),1.542),(w,.125,3.068))
        for i in range(6):
            g(r.choice(['原木','深木'])).box((side*(.5+i)*.162,.016,2.768),(.161,.125,.635))
    out('门侧板与楣上板')
    lint=Geo().box((0,-.044,2.411),(2.214,.244,.182)).item('正门额枋','横木',FRONT,3,'wall',.008)
    anchor('temple','门楣',lint,(0,-.166,2.32))
    for side,sname in [(-1,'西'),(1,'东')]:
        x=side*1.035
        g,out=batch(FRONT,3,'wall',.005)
        g('深木').box((x,0,1.507),(.19,.251,3.015))
        g('原木').box((side*1.145,-.058,1.209),(.032,.142,2.398))
        g('横木').box((0+side*.508,-.132,2.484),(1.016,.057,.033))
        g('旧石').box((x,0,.071),(.189,.265,.142))
        item=out(sname+'间门柱')[0]
        anchor('temple',sname+'门柱',item,(x,-.126,1.22))
        anchor('shrine_hall',sname+'门柱',item,(x,.126,1.22))
        # 三扇直棂窗格，下半为闭合裙板，每格有双面压条
        g,out=batch(FRONT,2,'wall',.0036)
        for j in range(3):
            x0=side*(2.012+(.5+j)*.782)
            for k in [-1,1]:
                g('深木').box((x0+k*.36,-.012,1.491),(.064,.157,2.44))
                for z,h in [(.322,.091),(.876,.056),(1.016,.075),(2.33,.056),(2.576,.072),(2.69,.055)]:
                    g('横木').box((x0,k*.057,z),(.727,.047,h))
            for h in range(5):
                g('原木').box((x0+(h-2)*.135,-.007,.649),(.134,.069,.71))
            g('原木').box((x0,-.01,.156),(.789,.137,.29))
            g('深木').box((x0,0,2.863),(.785,.152,.365))
        out(sname+'间三扇裙板')
        g,out=batch(FRONT,1,'wall',.0016)
        for j in range(3):
            x0=side*(2.012+(.5+j)*.782)
            for k in range(7):
                g(r.choice(['原木','深木'])).box((x0+(k-3)*.084,-.017,1.852),(.027,.052,1.627))
            for k in range(10):
                z=[1.131,1.232,1.385,1.575,1.765,1.955,2.123,2.237,2.401,2.492][k]
                g('横木').box((x0,-.016,z),(.699,.042,.026))
            for dx in (-.313,.313):
                for z in (.93,2.625):
                    g('铁').pole((x0+dx,-.075,z),(x0+dx,-.086,z),.011,.009,8)
        it=out(sname+'间直棂')[0]
        anchor('temple',sname+'三格窗',it,(3.185*side,-.075,1.7))
        anchor('shrine_hall',sname+'三格窗',it,(3.185*side,.04,1.7))
        g,out=batch(FRONT,1,'inlay')
        for j in range(335):
            k=int(r.random()*5)
            x=r.uniform(1.19,5.49)*side
            if 1.99<abs(x)<4.37:continue
            length=r.random()**4*.215+.005
            g(r.choice(['黄褐木','深木','原木'])).box((x,-.051,r.uniform(.2,2.91)),(r.uniform(.0015,.006),.001,length))
        out(sname+'墙木刺')
def rise(x,y):
    t=abs(y-R)/6.49
    return 5.58-2.57*t+.22*t*t+.28*(abs(x)/6.32)**9
def sides():
    r=random.Random(167)
    for s,tag in [(-1,'西'),(1,'东')]:
        x=5.57*s
        g,out=batch(WALLS,3,'wall',.003)
        for j in range(65):
            step=D/65;y=(j+.5)*step
            z=rise(x,y)-.103
            mat=r.choices(['原木','深木','黄褐木'],[6,3,1])[0]
            def new(a,b,h=0,l=0):plank(g,mat,'Y',x+r.uniform(-.005,.004),j*step+.001,(j+1)*step-.001,a,b,.158,r,h,l)
            if s==1 and 30<=j<=33:
                low=3.15+.19*abs(j-31.5);hi=4.28-.17*abs(j-31.5)
                new(.004,low,.561);new(hi,z,0,.312)
            elif s==-1 and j in (25,26,27,52,53):
                new(0,2.91,.29);new(3.17,z,0,.18)
            elif s==1 and j in (29,34):
                new(.002,3.77,.271);new(3.9,z,0,.282)
            else:new(.003,z)
        o=out(tag+'山板墙')[0]
        if s>0:
            anchor('temple','东山墙破口',o,(5.65,5.64,3.78))
            anchor('shrine_hall','东墙漏口',o,(5.49,5.64,3.78))
        else:anchor('shrine_hall','西墙漏口',o,(-5.49,4.69,3.07))
        g,out=batch(WALLS,2,'wall',.004)
        for z in (.157,2.91):g('顺木').box((x-s*.082,R,z),(.09,D,.14))
        out(tag+'墙穿带')
    g,out=batch(WALLS,3,'wall',.0036)
    for j in range(64):
        w=11.14/64;x=-5.57+w*(j+.5)
        g(r.choice(['原木','原木','深木'])).box((x,D-.035+r.uniform(-.006,.006),1.56),(w-r.uniform(.0009,.003),.138,3.12))
    g('横木').box((0,D-.139,.127),(11.08,.087,.163))
    out('北板墙')
def skeleton():
    g,out=batch(FRAME,3,'wall',.009)
    for side in (-1,1):
        for y in (0,D):
            for x in (1.872,4.479,5.522):
                q=(x*side,y,.106)
                g('旧石').spin(q,[(.195,-.106),(.195,-.031),(.166,-.015),(.17,.031),(.145,.051)],12)
                g('深木').pole((x*side,y,.106),(x*side,y,3.296),.139,.119,16)
        for y in (2.89,R,8.65):
            x=side*5.506
            g('旧石').box((x,y,.103),(.304,.298,.205))
            g('原木').pole((x,y,.197),(x,y,3.346),.131,.118,16)
    out('落地柱与础石')
    g,out=batch(FRAME,3,'overhead',.008)
    for y in (0,D):
        g('横木').box((0,y,2.963),(11.36,.262,.255))
        g('深木').box((0,y+(-.15 if y==0 else .15),3.065),(11.48,.071,.09))
    for x in (-5.5,5.5):
        g('顺木').box((x,R,3.074),(.264,11.88,.31))
    beam=out('圈枋')[0]
    anchor('temple','前檐枋',beam,(0,-.14,2.97))
    g,out=batch(TOP+'/01 · 抬梁',3,'overhead',.009)
    for x in (-5.44,-1.875,1.875,5.44):
        g('顺木').box((x,R,3.211),(.285,11.88,.344))
        for side in (-1,1):
            y=R+side*3.046
            g('深木').box((x,y,3.652),(.213,.22,.682))
            g('横木').box((x,y,3.974),(.425,.284,.099))
            g('顺木').spar((x,R+side*3.17,3.36),(x,R+side*2.34,3.992),.11,.11)
            g('顺木').spar((x,R,4.872),(x,R+side*3.17,3.864),.165,.169)
        g('顺木').box((x,R,4.01),(.239,6.437,.21))
        g('深木').box((x,R,4.541),(.243,.219,1.052))
        g('横木').box((x,R,5.10),(.38,.275,.152))
        for y,sgn in ((.019,1),(D-.019,-1)):
            g('顺木').spar((x,y,2.46),(x,y+sgn*.86,3.138),.126,.15)
            g('顺木').box((x,y-sgn*.165,3.152),(.214,.686,.124))
    head=out('大梁瓜柱与斜撑')[0]
    anchor('shrine_hall','抬梁',head,(1.875,5.77,3.04))
    g,out=batch(TOP+'/02 · 檩椽',2,'overhead',.0035)
    for j in range(-4,5):
        y=R+j*1.521;z=rise(0,y)-.319
        g('横木').pole((-5.84,y,z),(5.84,y,z),.119,.119,18)
        if j in (-3,-1,1,3):
            for x in (-5.44,-1.875,1.875,5.44):
                g('深木').box((x,y,(z+2.97)/2 if abs(j)==3 else (z+3.99)/2),(.12,.142,z-(2.97 if abs(j)==3 else 3.99)))
    for k in range(-21,22):
        x=k*.28
        for sign in (-1,1):
            for j in range(4):
                a,b=R+j*1.61*sign,R+(j+1)*1.61*sign
                g('檐椽').spar((x,a,rise(x,a)-.131),(x,b,rise(x,b)-.131),.097,.146)
    out('九道檩与方椽')
def build_frame():
    base();front();sides();skeleton()
    stamp('构架完成')

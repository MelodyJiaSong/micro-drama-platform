"""一片片搭接的阴阳瓦、瓦口、断口与脊灰。"""
from timber import *
def lost(x,y):
    return (((x+3.45)/.338)**2+((y-2.66)/.392)**2<1 or
            ((x-3.93)/.297)**2+((y-1.29)/.406)**2<1 or
            ((x+.955)/.214)**2+((y-8.54)/.280)**2<1)
def eave_fret():
    add,out=batch(TOP+'/02 · 檩椽',2,'overhead',.004)
    # 承瓦板和封檐板
    for y,sign in ((0,-1),(D,1)):
        for k in range(30):
            x=-5.55+(k+.5)*.37
            h=rise(x,y)-.162-3.043
            add('原木').box((x,y,3.045+h*.5),(.367,.136,h))
        for k in range(36):
            a,b=-6.135+k*.341,-6.135+(k+1)*.341
            yp=y+sign*.617
            add('横木').spar((a,yp,rise(a,yp)-.142),(b,yp,rise(b,yp)-.142),.117,.203)
    for s in [-1,1]:
        for k in range(-28,29):
            x=k*.214
            for j in range(26):
                a=R+s*j*.247;b=R+s*(j+1)*.247
                if lost(x,(a+b)/2):continue
                add('檐椽').spar((x,a,rise(x,a)-.050),(x,b,rise(x,b)-.050),.216,.041)
    out('檐口与断木望板')
def half(g,x,a,b,offset,convex,sgn,r):
    q=len(g.v)
    n=6
    # 滴水端比上端宽一点。一片瓦有上下两层和可见瓦口。
    tilt=r.uniform(-.005,.005)
    for y,f in ((a,1.015),(b,.958)):
        dy=y-a;upper=1 if y==a else 0
        for j in range(n+1):
            t=j/n*2-1
            X=x+t*(.068 if convex else .116)*f
            Y=y+.004*cos(t*pi)*upper
            z=rise(X,Y)+offset+tilt*t+.018*upper
            z+=(.031+.054*sqrt(max(.04,1-t*t))) if convex else .035*t*t
            g.v.append((X,Y,z))
        for j in range(n,-1,-1):
            x1,y1,z1=g.v[q+(0 if y==a else 2*n+2)+j]
            g.v.append((x1,y1,z1-.018))
    # 横截面在X Z平面先上沿从左到右，再下沿返回，法向+Y。
    if sgn==1:g.v[q:]=g.v[q+2*n+2:]+g.v[q:q+2*n+2]
    g.join(q,2*n+2,2,caps=True)
def roof():
    r=random.Random(59031)
    eave_fret()
    for sign,lab in [(-1,'前坡'),(1,'后坡')]:
        add,out=batch(TILES,2,'overhead')
        moss=Geo()
        for j in range(23):
            a=R+sign*(6.498-j*.284);b=a-sign*.356
            for k in range(-28,29):
                x=k*.214
                for curved in [False,True]:
                    X=x+(.107 if curved else 0)
                    if lost(X,(a+b)/2):continue
                    h=r.uniform(-.005,.001)
                    choice=r.choices(['灰瓦','灰褐瓦','赤褐瓦'],[3,7,1])[0]
                    half(add(choice),X,a+r.uniform(-.014,.014),b,h,curved,sign,r)
                    if j==0 and curved:
                        z=rise(X,a)+.061
                        add(choice).pole((X,a,z),(X,a+.019*sign,z),.064,.065,14)
                    if r.random()<.19+.11*sin(x+a)+.085*cos(x*1.8-a):
                        for m in range(r.randint(2,7)):
                            xx=X+r.uniform(-.05,.05);yy=r.uniform(a,b)
                            z=rise(xx,yy)+(.083 if curved else .015)
                            moss.ball((xx,yy,z),(r.uniform(.013,.062),r.uniform(.016,.105),r.uniform(.007,.032)),r.uniform(-.4,.4),6,3,.21)
        li=out(lab+'阴阳瓦')
        moss.item(lab+'斑苔','苔',TILES,1,'overhead',smooth=True)
        if sign<0:anchor('temple','缺瓦',li[0],(-3.45,2.66,rise(-3.45,2.66)))
    stamp('瓦面')
    g,out=batch(TOP+'/04 · 脊灰',3,'overhead',.009)
    # 脊灰和二坡端部略起翘的封边，瓦下承木
    for s in [-1,1]:
        for i in range(2):
            sign=2*i-1
            x=s*6.09
            for j in range(14):
                a,b=R+sign*j*.486,R+sign*(j+1)*.486
                def q(y,h):return (x,y,rise(x,y)+h+.304*max(0,(abs(y-R)-6.15)/.655)**2)
                g('细灰').spar(q(a,.103),q(b,.103),.168,.158)
                g('顺木').spar(q(a,-.066),q(b,-.066),.159,.19)
                g('旧石').spar(q(a,.015),q(b,.015),.173,.068)
                if j==13:g('细灰').ball(q(b,.073),(.092,.069,.126),(sign*.25,0,0),12)
    for j in range(33):
        x0=(j-16.5)*.377;x1=x0+.377
        def q(x,h):return (x,R,rise(x,R)+h+.208*(x/6.17)**12)
        g('灰瓦').spar(q(x0,.118),q(x1,.118),.318,.298)
        g('细灰').pole(q(x0,.266),q(x1,.266),.097,.097,12)
    ridge=out('素脊与挑头')
    anchor('temple','瓦脊',ridge[-1],(0,R,rise(0,R)+.275))
    # 东墙藤蔓仅沿板缝从滴水檐下探出
    g,out=batch(WALLS,1,'inlay',smooth=True)
    for i in range(12):
        s=r.uniform(.6,10);x=5.697;y=s;z=rise(x,y)-.244
        path=[V((x,y,z))]
        for j in range(r.randint(5,24)):
            y+=r.uniform(-.116,.104);z-=r.uniform(.045,.131)
            p=V((x+.03*cos(j*.64),y,z))
            path.append(p)
            v=V((r.uniform(.018,.063),r.choice([-1,1])*r.uniform(.051,.109),r.uniform(-.13,-.01)))
            g(r.choice(['青冈叶','黄绿叶','枯叶'])).leaf(p,v,.038,.011,.31,r.uniform(0,2.4))
        g('老根').branch(path,np.linspace(.007,.001,len(path)),5)
    out('东山残藤')

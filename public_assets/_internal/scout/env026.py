"""七环白城。对齐的扇形台地，六段沿墙坡、四道穿脊券洞、七门、住宅与山顶卫城。"""
from math import pi,tau,sin,cos,atan2,hypot,ceil,sqrt,radians,asin
from random import Random
from mathutils import Vector
from blocks import Stage,loop,sides
from settlement import (Kit,pigments,station,ring_wall,bed,hearth,stairs,surface,balustrade,
                        pitched_roof,pier)
from openings import arch,turn_arch
from dressing import table,oil_lamp,crock,basket,lathe,sack
from surfaces import finish,brush
from landscape import striations
import court26
import ridge26
import carving26 as stone
from palette import RECIPES,rgb,material

R=[240,208,176,144,112,80,48]
Z=[11.52*i for i in range(7)]
H=Z[-1]
A=[0,.439,-.517,.682,-.856,1.133,-1.28]
HA=5.756
TY=8.75
TX=-21.732
MID=-16
FLAT=224.
LIDS=['揭顶 · 近街屋架','揭顶 · 双门塔楼','揭顶 · 议事厅拱顶','揭顶 · 钟塔与楼板',
      '揭顶 · 地层以上龙骨','揭顶 · 近山','揭顶 · 街坊瓦脊与楼板',court26.CANOPY,'揭顶 · 环街廊顶']
STONES=['pearl','lune','shell','shell','pumice','lightlime']
TRACK=[(-49.71,-332,-.004),(-29.02,-307.471,-.004),(-7.899,-288,-.004),
       (0,-268,-.004),(0,-251,-.004),(0,-239,.0)]
HOME=-22.128
HY=-216.63


def xyz(r,a,z):return (r*sin(a),-r*cos(a),z)
def arc_path(r,a,b,z,span=3.625):
    n=max(1,ceil(abs(b-a)*r/span))
    return [xyz(r,a+(b-a)*j/n,z) for j in range(n+1)]


def ashlar(k,x,y,z,w,h,t,angle=0,deep=.526):
    at=station(x,y,angle)
    k.box(at(0,0,z+h/2),(w,t-.074,h),'pumice',angle)
    n=max(1,ceil(h/deep))
    rng=Random(round(x*419+y*781+z*113))
    for j in range(n):
        start=-w/2
        while start<w/2-.019:
            step=rng.uniform(1.684,2.796)*h/n
            if j%2 and start==-w/2:step*=.537
            if start+step>w/2-.29:step=w/2-start
            k.box(at(start+step/2,0,z+(j+.5)*h/n),(step-.018,t+rng.uniform(-.022,.029),h/n-.016),rng.choice(STONES),angle)
            start+=step


def ribbon(k,r,angle,end,z,h,t,mat,n=1):
    for j in range(n):
        a=angle+(end-angle)*j/n
        b=angle+(end-angle)*(j+1)/n
        k.poly(mat,[xyz(rr,ang,zz) for zz in (z,z+h) for rr,ang in [
            (r+t/2,a),(r+t/2,b),(r-t/2,b),(r-t/2,a)]],sides(4))


def opening(k,x,y,z,angle,w,rise,t,top,mat='pearl',trim='shell',rim=.237,n=13):
    """A true semicircular opening with continuous, split spandrels and separate dressed reveals."""
    radius=w*.5
    assert top>rise+radius
    at=station(x,y,angle)
    for sign in [-1,1]:
        k.box(at(sign*(radius+rim*.5),0,z+top*.5),(rim,t,top),mat,angle)
        k.box(at(sign*(radius+rim*.5),0,z+rise*.5),(rim*.951,t+.116,rise),trim,angle)
        k.box(at(sign*(radius+rim*.5),0,z+rise),(.114+rim,t+.211,.187),trim,angle)
    for j in range(n):
        a=pi*j/n
        b=pi*(j+1)/n
        def xy(h,d,v):return at(h*cos(d),v,z+rise+h*sin(d))
        k.poly(mat,[p for dy in [-t*.5,t*.5] for p in [xy(radius,b,dy),at(radius*cos(b),dy,z+top),
                                                at(radius*cos(a),dy,z+top),xy(radius,a,dy)]],sides(4))
        k.poly(trim,[xy(rr,ang,dy) for dy in [-t*.5-.072,t*.5+.072] for rr,ang in [
            (radius,a+.001),(radius,b-.001),(radius+rim,b-.001),(radius+rim,a+.001)]],sides(4))


def leaves_open(k,x,y,z,ang,w,base,tone='wood',t=.187):
    at=station(x,y,ang)
    for d in [-1,1]:
        length=w*.5
        n=ceil(length/.21)
        u=d*(length-t*.765)
        for i in range(n):
            v=length*(i+.5)/n
            h=base+sqrt(max(0,length**2-(length-v)**2))-.134
            k.box(at(u,v,z+.068+h*.5),(t,length/n-.009,h),tone,ang)
        for h in [.217,.829]:
            k.box(at(u-t*d*.577,length*.5,z+base*h),(.104,length-.083,.177),'iron',ang)
            for j in range(n):
                v=length*(j+.5)/n
                k.rod(at(u-d*t*.672,v,z+base*h),at(u-d*t*.967,v,z+base*h),.039,'bronze',6)
        k.beam(at(u,.143,z+.19*base),at(u,length-.114,z+.813*base),.187,.152,'iron')


def apron(s):
    s.group('南原 · 弯道与灌木')
    axis=[(-475,-1165),(-433,-947),(-206,-732),(-178,-593),(-110,-515),(-108,-422),(-71,-358)]
    axis.extend((x,y) for x,y,z in TRACK)
    def axis_at(y):
        if y<=axis[0][1]:return axis[0][0]
        for (a,b),(c,d) in zip(axis,axis[1:]):
            if b<=y<d:return a+(c-a)*(y-b)/(d-b)
        return 0.
    def ground(x,y):
        r=hypot(x,y)
        e=min(1.,max(0.,(r-241.)/64))
        q=min(1.,max(0.,(abs(x-axis_at(y))-22)/21))
        h=.194*sin(x*.162)+.484*cos(y*.073)+1.216*sin(x*.041+y*.038)+.71*cos(.197*y+.179*x)
        return -.218+e*q*h
    # Flatten the surface near the only marked arrival road.
    s.ground('谷地平原',(-958,-1162,925,109),ground,'pasture',336,294)
    s.slab('主路',TRACK+[xyz(224,0,.0)],8.779,.821,'pumice')
    s.slab('南行道',[(x,y,.002) for x,y in axis[:7]]+[TRACK[0],TRACK[1]],8.562,1.123,'marl')
    rng=Random(556)
    bushes=[]
    for i in range(103):
        a=rng.uniform(-1.617,1.617)
        r=rng.uniform(247,514)
        x,y,z=xyz(r,a,0)
        if abs(x-axis_at(y))<14 or abs(x)<10:continue
        u=rng.uniform(.79,3.281)
        s.rock('旷野石',(x,y,ground(x,y)-.367),(u*1.12,u*.882,u*.55),'rock',8,.27)
        for j in range(2):
            bushes.append((x+rng.uniform(-2.66,2.68),y+rng.uniform(-2.74,2.636),u*rng.uniform(.44,1.29)))
    brush(s,bushes,ground,'moss','矮柏')
    for i in range(2):
        tufts=[]
        for j in range(5143):
            x,y,z=xyz(rng.uniform(240,392),rng.uniform(-1.66,1.66),0)
            if abs(x-axis_at(y))<7:continue
            tufts.append((x,y,ground(x,y)-.016))
        s.tufts('近原风草',tufts,['reed','grass'][i],.79,5,(-.27,.145))
    # Raised field margins. They follow the same relief as the pasture and stay
    # outside the traveller's lane. The near trees also frame the street-level gate.
    k=Kit(s,'谷地 · 果园、矮石墙和行道柏')
    rng2=Random(19478)
    r2=rng2.uniform
    def tree(x,y,r,slim):
        z=ground(x,y)
        k.rod((x,y,z-1.661),(x+.211,y-.097,z+r*.751),r*.044,'bark',8,.062)
        for j in range(5 if not slim else 3):
            a=j*2.3997
            reach=(.197 if j else .058)*r*(.44 if slim else 1.)
            p=x+reach*cos(a)
            q=y+reach*sin(a)
            t=z+r*(r2(.491,.736) if j else .798)
            k.rod((x,y,z+r*.22),(p,q,t),r*.021,'bark',6,.052)
            d=r*r2(.125,.179) if slim else r*r2(.218,.317)
            h=r*r2(.361,.568) if slim else r*r2(.217,.335)
            pts=[]
            for m in range(6):
                b=m/5
                for a0 in loop(7):
                    rad=d*r2(.787,1.224)*(.061+sin(pi*b)**.743)*(1.-(.31 if slim else .141)*b)
                    pts.append((p+rad*cos(a0),q+rad*sin(a0),t+h*(2*b-1)*r2(.911,1.144)))
            k.poly(('forest','olive','sunolive','olive')[(j+int(x))%4],pts,sides(7,6))
    for sign in (-1,1):
        for n in range(19):
            y=-252.-13.269*n+r2(-3.,2.)
            x=axis_at(y)+sign*(r2(9.117,13.216) if n>4 else r2(14.261,16.179))
            if n%7!=3:tree(x,y,r2(4.636,8.134),True)
        for j in range(8):
            r=278+45*j
            a0=r2(.125,.318) if sign>0 else r2(.387,.618)
            a1=r2(.991,1.466)
            for m in range(99):
                a=a0+(a1-a0)*m/99
                b=a0+(a1-a0)*(m+1)/99
                if (m+3*j)%26 in (3,4):continue
                px,py,_=xyz(r+2.34*cos(7*a+j),sign*a,0)
                qx,qy,_=xyz(r+2.34*cos(7*b+j),sign*b,0)
                k.beam((px,py,ground(px,py)-.672),(qx,qy,ground(qx,qy)-.672),1.014,3.327,'marl')
                if m%7==j%7 and r2(0,1)<.74:tree(px+sign*2.88,py,r2(4.13,9.243),j%3==1)
                if (m-j)%34==8:
                    for u in range(8):
                        px,py,_=xyz(r+2.34*cos(7*a+j)+u*5.68,sign*a,0)
                        qx,qy,_=xyz(r+2.34*cos(7*a+j)+(u+1)*5.68,sign*a,0)
                        k.beam((px,py,ground(px,py)-.741),(qx,qy,ground(qx,qy)-.741),.864,3.183,'marl')
            if j>2:continue
            for m in range(40):
                x,y,_=xyz(r+11+11*(m%3),sign*(a0+.041*(m//3)),0)
                tree(x,y,r2(4.172,6.195),False)
    k.finish()
    # Road verge texture and wheel ruts interrupt the flat leading edge of the approach.
    k=Kit(s,'路肩 · 铺石与低草')
    for i in range(247):
        y=r2(-386,-244.68)
        sign=1 if i%2 else -1
        x=axis_at(y)+sign*r2(4.574,9.441)
        h=r2(.059,.311)
        k.rod((x,y,-.543),(x+.013,y+.021,h*.467-.124),h*1.371,'pumice' if i%3 else 'marl',6,h*.822)
    for j in range(20):
        y=-244.973-1.193*j
        k.box((0,y,-.053),(8.614,1.164,.109),'lune' if j%4 else 'pumice')
        for d in [-1,1]:
            k.box((d*4.388,y,-.145),(.386,1.169,.462),'shell')
    k.finish(.014)
    for d in (-1,1):
        t=[]
        for j in range(2112):
            y=r2(-291,-243.352)
            x=axis_at(y)+d*r2(4.717,17.488)
            t.append((x,y,ground(x,y)-.065))
        s.tufts('城道两侧',t,'grass' if d>0 else 'reed',.596,9,(-.113,.091))
    s.group(LIDS[5])
    from mathutils.noise import noise
    def rough(x,y,z):return noise(Vector((x,y,z)),noise_basis='PERLIN_ORIGINAL')
    for i,(radius,top) in enumerate([(698,54),(829,91),(989,136)]):
        verts=[];faces=[];n=886
        for j in range(29):
            f=j/28
            for p in range(n):
                a=-pi+tau*p/(n-1)
                x=cos(a);y=sin(a)
                r=radius+82*f+37*rough(11*x,11*y,14.83+i)+17*rough(21*x,21*y,i+2.291*f)
                h=top*(.794+.281*rough(5*x,5*y,3.411+i)+.167*rough(16*x,16*y,2.738+i)+
                     .067*rough(32*x,32*y,2.47*f+i)+.042*rough(72*x,72*y,3.64*f+i))
                r+=8.17*rough(26*x,26*y,4.64*f)+2.382*rough(61*x,61*y,11.318*f+i)
                verts.append(xyz(r,a,-9+h*(min(1,f/.886)-.284*max(0,f-.886)/.114)))
                if p*j:
                    q=j*n+p
                    faces.append((q-n-1,q-1,q,q-n))
        s.mesh('南麓',verts,faces,'ridgeblue',smooth=True)
    ridge26.near_mountain(s)
    # Low rock fans interlock with the backs of the houses.
    for i in range(139):
        x=rng.uniform(-394,394); y=rng.uniform(62,121)
        extent=rng.uniform(11.848,24.378)
        z=max(6.73,34*(1-abs(x)/425.381))
        s.rock('山脊崩岩',(x,y,z*.346),(extent,extent*.644,z*.84),'bedrock',11,.226)


def grade(s):
    s.group('地层 · 七层山基')

    for i,(r,z) in enumerate(zip(R,Z)):
        # The highest platform is backed by the rectangular precinct. A single continuous floor
        # supports each arc, including the level landing above each inclined road.
        pts=[*arc_path(r,-pi/2,pi/2,z-.063,2.132),(r,51.6,z-.063),(-r,51.6,z-.063)]
        s.mesh('第%d层 · 弧形台地'%(i+1),[(x,y,v) for v in (-3,z-.063) for x,y,_ in pts],sides(len(pts)),
               'shell' if i==6 else 'pumice')
        if i<6:
            # A physical wheelway, darker verge and 3 separate paving courses.
            k=Kit(s,'石环路 · 第%d层'%(i+1))
            rr=r+MID
            ribbon(k,rr,-pi/2,pi/2,z-.128,.133,7.861,'shell',ceil(pi*r/2.143))
            rng=Random(126+i)
            for track in range(5):
                v=rr+(track-2)*1.453
                n=ceil(pi*v/(1.957+.106*(track%2)))
                for j in range(n):
                    a=-pi*.5+j*pi/n
                    ribbon(k,v,a+.012/v,a+pi/n-.012/v,z-.046,.064,1.435,
                           'kerb26' if track in [0,4] else 'street26')
            # Narrow drainage channels at the verge; dry in the current instance.
            for d in (-1,1):
                for offset,width,hgt,mat in [(3.746,.17,.058,'ashlar'),(3.891,.117,.103,'lune')]:
                    ribbon(k,rr+d*offset,-pi/2,pi/2,z-.074,hgt,width,mat,ceil(pi*rr/1.161))
            k.finish()
    # Ground continuity behind the northern terraces and a broken edge against the mountain.
    for d in [-1,1]:
        for j in range(24):
            x=14+d*(49.3+j*7.388)
            h=H*(1-abs(x)/296)
            s.rock('后墙山石',(x,56.218,h*.484),(12.381,11.134,h*.952),'bedrock',9,.21)


def ramp(s,i):
    r=R[i]-25.265
    z,h=Z[i],Z[i+1]
    end=A[i+1]
    sign=1 if end>0 else -1
    run=48.8 if i==5 else 61.44
    a=end-sign*run/r
    s.group('第%d环 · 登坡与女墙'%(i+1))
    approach=arc_path(R[i]-16,A[i],a,z+.017)
    lead=xyz(r,a,z)
    steps=ceil(run/1.626)
    pts=[xyz(r,a+(end-a)*j/steps,z+(h-z)*j/steps) for j in range(steps+1)]
    cap=xyz(r,end,h)
    leave=xyz(R[i+1]-3,end,h)
    s.slab('缓坡',pts,6.628,.436,'kerb26')
    k=Kit(s,'斜坡拱肩与防坠矮墙')
    for j in range(steps):
        t=a+(end-a)*j/steps;u=a+(end-a)*(j+1)/steps
        v=z+(h-z)*j/steps;w=z+(h-z)*(j+1)/steps
        k.poly('pearl',[xyz(rr,ang,zz) for rr in (r-3.178,r+3.178) for ang,zz in [
                (t,z-.143),(u,z-.143),(u,w-.035),(t,v-.035)]],sides(4))
        for l in (-1,1):
            # Outer side opens at the low end. The inner side opens at the high end.
            if (l>0 and j<3) or (l<0 and j>=steps-3):continue
            for dh,th,width,mat in [(.414,.918,.439,'pearl'),(.941,.164,.582,'shell')]:
                k.beam(xyz(r+3.06*l,t,v+dh),xyz(r+3.06*l,u,w+dh),width,th,mat)
            if not j%2:
                k.box(xyz(r+3.06*l,t,v+.451),(.666,.621,1.175),'shell',t)
                k.box(xyz(r+3.06*l,t,v+1.059),(.729,.771,.141),'pumice',t)
        if not j%3:
            k.box(xyz(r+3.229,t,(z+v)*.5-.044),(.857,.476,v-z+.208),'pearl',t)
    stone.ramp_detail(s,k,xyz,opening,i,r,a,end,z,h,steps,sign)
    ridge26.high_arcade(s,k,xyz,opening,i,r,a,end,z,h)
    k.finish()
    length=r-(R[i+1]-2.577)
    at=station(*xyz(r,end,h)[:2],end)
    s.box('过门台',at(0,(length+3.264)*.5,h-.453),(7.757,length-3.204,.892),'pearl',.02,end)
    s.box('转角平台',at(sign*1.757,0,h-.452),(3.546,6.651,.905),'pearl',.02,end)
    s.box('端台石垛',at(sign*1.777,.124,z+(h-z)/2-.176),(3.537,6.401,h-z+.211),'lune',.014,end)
    # At the tangent to the arc the landing reaches the pitch exactly. Trim the upstream
    # overlap to avoid a floating last riser on the approach.
    return [*approach,lead,*pts[1:],leave],pts


def gate(s,i):
    r=R[i]
    z=Z[i]
    a=A[i]
    width=9.184 if i==0 else 6.138
    rim=.838 if not i else .597
    outside=width/2+rim
    begin=asin(outside/r)
    full=14.175 if not i else 9.173
    rise=5.567 if i==0 else 3.483
    thick=4.152 if not i else 3.727
    x,y,_=xyz(r,a,z)
    at=station(x,y,a)
    s.group('第%d城门 · 门洞与楼堞'%(i+1))
    k=Kit(s,'第%d座门 · 内券与外券'%(i+1))
    opening(k,x,y,z,a,width,rise,thick,full,'lune','shell',rim,23)
    leaves_open(k,x,y,z,a,width,rise,'wood' if i==0 else 'bronze',.277)
    k.box(at(0,0,z-.191),(2*outside,thick+1.579,.386),'shell',a)
    for sign in [-1,1]:
        if sign<0:k.box(at(0,0,z+full-.176),(2*outside+.618,thick+.634,.347),'pumice',a)
        k.box(at(0,sign*thick*.45,z+full+.261),(outside*2+.334,.55,.623),'shell',a)
        for j in range(-3,4):
            u=outside*j/3.555
            k.box(at(u,sign*thick*.45,z+full+.939),(outside/3.057,.589,.762),'lune',a)
            k.box(at(u,sign*thick*.45,z+full+1.339),(outside/3.057+.1,.714,.134),'shell',a)
        k.box(at(sign*(outside+.817),0,z+full*.5),(1.736,thick+.438,full),'pearl',a)
        for h in [1.461,full-.578]:
            k.box(at(sign*(outside+.816),0,z+h),(2.057,thick+.692,.337),'shell',a)
    if not i:
        for j in range(-5,6):
            k.box(at(.865*j,-thick/2-.274,z+12.511),(.324,.792,1.881),'pumice')
            k.box(at(.865*j,-thick/2-.238,z+13.311),(.541,.824,.42),'shell')
        k.box(at(0,-thick/2-.332,z+11.429),(11.2,.867,.224),'pearl')
    k.finish(.014)
    for d in [-1,1]:
        u,v,zz=at(d*(width/2+.308),-thick*.5-.685,z+3.371)
        s.beam('托灯铁架',at(d*(width/2+.291),-thick*.5,z+2.923),(u,v,zz-.225),.128,.164,'iron')
        s.post('门灯',u,v,zz-.292,zz+.292,.216,'amber',n=8)
        for m in [-1,1]:
            s.tube('灯帽',(u,v,zz+.306*m),(u,v,zz+.541*m),.312,'iron',r2=.116,n=8)
        s.lamp('铁灯笼',(u,v,zz),162,'ffce8f',.847)
    # Faceted multi-course curtain. Bottom of each upper gate is level with the landing, not hollow.
    s.group('第%d环 · 角堡、扶壁和内街'%(i+1))
    bottom=z-.351 if not i else Z[i-1]-.284
    parapet=10.278 if i==0 else z+1.064
    if i:
        ring_wall(s,'门下石基',0,0,r,bottom,z-bottom-.061,2.178,a-begin-.008,a+begin+.008,'lune',9)
    k=Kit(s,'环廊墙 · 第%d层'%(i+1))
    for u,v in [(-pi/2,a-begin),(a+begin,pi/2)]:
        if i==6:
            if v<=0:parts=[(u,v)]
            elif u>=0:parts=[(max(u,.172),v)]
            else:parts=[(u,-.172),(.172,v)]
        else:parts=[(u,v)]
        for start,end in parts:
            n=max(3,ceil(r*(end-start)/2.456))
            t=(end-start)/n
            ribbon(k,r,start,end,bottom,parapet-bottom,2.386,'pearl',n)
            for zz,height,depth,mat in [(bottom+.378,.539,2.689,'pumice'),
                    (parapet-1.402,.265,2.62,'shell'),(parapet-.74,.292,2.817,'lune'),
                    (parapet-.229,.264,2.673,'shell')]:
                ribbon(k,r,start,end,zz,height,depth,mat,n)
            for j in range(n):
                b=start+t*j
                if not j%5:
                    for offset,w,h,d,m in [(.721,1.349,parapet-bottom-.989,1.654,'lune'),
                        (.168,1.791,1.229,1.881,'pumice'),(parapet-bottom-1.152,1.586,.477,1.732,'shell')]:
                        k.box(xyz(r+1.355,b,bottom+offset+h/2),(w,d,h),m,b)
                    if i==0 and abs(b)>.116:
                        # A narrow staggered slit in each buttress relieves the long front curtain.
                        k.box(xyz(r+2.201,b,bottom+6.317),(.186,.021,1.397),'storm',b)
                if i==0 and any(abs(b+t*.5-u)*r<1.998 for u in SALLIES):continue
                w=r*t*.491
                k.box(xyz(r+.725,b+t*.5,parapet+.411),(w,.787,.961),'shell',b+t*.5)
                k.box(xyz(r+.725,b+t*.5,parapet+.882),(w+.116,.879,.126),'lune',b+t*.5)
                if i==0:
                    k.box(xyz(r+.884,b+t*.5,parapet+1.183),(w*.78,.611,.496),'pearl',b+t*.5)
                    k.box(xyz(r-.867,b+t*.5,parapet+.316),(w,.461,.691),'lune',b+t*.5)
            if not i:
                ribbon(k,r+.909,start,end,parapet-.026,.579,.672,'shell',n)
                ribbon(k,r-.971,start,end,parapet-.026,.444,.389,'pearl',n)
    # Continue the defences up to the rock face at the back.
    for d in [-1,1]:
        k.box((d*r,25.71,(parapet+bottom)*.5),(2.387,51.542,parapet-bottom),'pearl')
        k.box((d*r,25.71,parapet),(2.771,51.366,.376),'shell')
        for j in range(23):
            k.box((d*(r+.686),1.133+j*2.217,parapet+.546),(.788,1.234,.817),'lune')
    k.finish()
    if i==0:
        # Inner gatehouse walkway links the two square towers. Doors to the street remain open below.
        for sign in [-1,1]:
            tx=sign*9.146
            k=Kit(s,'岗楼 · 石墩与箭缝')
            ashlar(k,tx,-240.023,-.578,6.831,15.152,6.881,0,.821)
            for h in [1.72,9.731,13.986]:
                k.box((tx,-240,h),(7.234,7.31,.426),'lune')
            for h in (4.91,8.506,12.091):
                for d in [-1,1]:
                    k.box((tx+1.343*d,-243.52,h),(.279,.096,1.688),'storm')
                    k.box((tx+1.343*d,-243.59,h-.872),(.492,.424,.176),'pearl')
            for q in range(4):
                yaw=q*pi*.5
                loc=station(tx,-240,yaw)
                for j in [-1,0,1]:
                    u,v,_=loc(1.953*j,-3.017,14.461)
                    opening(k,u,v,14.461,yaw,1.394,2.159,.645,3.613,'lune','shell',.282,11)
                k.box(loc(2.942,-2.942,16.051),(.794,.823,3.669),'lune',yaw)
            k.box((tx,-240,14.572),(7.389,7.491,.591),'shell')
            k.finish(.008)
            s.group(LIDS[1])
            k=Kit(s,'角楼 · 坡顶')
            for q in range(4):
                yaw=q*pi*.5
                loc=station(tx,-240,yaw)
                k.poly('storm',[loc(xx,yy,zz+rise) for rise in [0,.23] for xx,yy,zz in [
                    (-3.637,-3.637,17.98),(3.637,-3.637,17.98),(.388,-.388,21.59),(-.388,-.388,21.59)]],sides(4))
                k.beam(loc(-3.643,-3.643,18.169),loc(-.32,-.32,21.944),.122,.174,'pearl')
            k.box((tx,-240,21.81),(.933,.933,.367),'shell')
            k.rod((tx,-240,21.811),(tx,-240,23.682),.194,'bronze',8,.035)
            k.finish(.009)
            s.group('第1环 · 角堡、扶壁和内街')
    return (x,y,z)


def sentry(s):
    s.group('东段 · 第一墙内梯')
    # Straight flight fits between the masonry and the line of houses.
    # Align the flight to the chord, clear the curvature, then fan out over the wall.
    p=(18.483,-233.493,0)
    q=(39.84,-231.226,10.278)
    s.floor('内梯街脚',15.438,-235.224,19.063,-226.662,.009,'pumice',.324)
    ladder=stairs(s,'墙头内梯',p,q,2.156,59,'pumice','shell','iron')
    s.box('内梯转台',(41.195,-233.585,10.048),(2.873,6.907,.461),'pearl',.01,.043)
    for x in (40.411,41.886):
        s.post('挑台高柱',x,-232.167,0,10.273,.334,'lune',n=10)
        s.post('挑台高柱',x,-235.022,0,10.273,.334,'lune',n=10)
    # A patrol apron along the inside of the wall with a clear connection from the stair.
    k=Kit(s,'巡墙 · 挑廊')
    ribbon(k,238.013,.167,.427,9.988,.311,3.279,'shell',37)
    for j in range(16):
        a=.167+.26*j/15
        k.box(xyz(237.228,a,9.28),(.876,4.462,.825),'lune',a)
        if j<2:continue
        k.box(xyz(236.596,a,10.776),(.268,.268,.997),'shell',a)
        if j>=3:k.rod(xyz(236.596,a-.26/15,11.238),xyz(236.596,a,11.238),.098,'lune')
    k.finish(.011)
    return [xyz(224,.07011,.017),(16.79,-231.742,.009),(16.79,-233.673,.009),*ladder,(41.091,-231.104,10.278),
            (41.091,-233.916,10.278),*arc_path(237.684,.174,.397,10.299)]


SALLIES=[-.242,-.546,-.887,-1.194,-1.486,.248,.571,.919,1.252,1.507]


def outworks(s):
    """The open-backed watch bays extend the first tier's actual patrol deck."""
    for j,b in enumerate(SALLIES):
        x,y,_=xyz(240.,b,0)
        at=station(x,y,b)
        s.group('第一墙 · 挑楼与斜撑')
        k=Kit(s,'外挑哨廊 %02d'%(j+1))
        z=10.278
        k.box(at(0,-2.638,4.96),(6.293,4.346,10.423),'pearl',b)
        for offset,w,d in [(.487,6.973,4.822),(1.702,6.708,4.63),(7.995,6.49,4.576),(9.581,7.137,4.94)]:
            k.box(at(0,-2.647,offset),(w,d,.347),'lune',b)
        for t in (-1,1):
            k.box(at(t*2.845,-4.729,4.999),(.721,.725,10.23),'lune',b)
            for g in range(5):
                k.box(at(t*2.857,-4.834,1.084+g*1.746),(.797,.832,.479),'pumice',b)
            for zz in (3.697,6.658):
                k.box(at(t*1.264,-4.837,zz),(.171,.128,1.58),'storm',b)
                k.box(at(t*1.264,-4.924,zz-.816),(.346,.394,.137),'shell',b)
        for q in range(-3,4):
            k.beam(at(q*.969,-4.492,8.693),at(q*.969,-5.489,10.162),.399,.532,'shell')
        k.box(at(0,-2.953,z-.142),(7.316,5.636,.299),'shell',b)
        h=3.237+.314*(j%3)
        k.box(at(0,-5.213,z+.438),(6.724,.628,.875),'lune',b)
        for sign in (-1,1):
            k.box(at(sign*3.083,-2.908,z+.438),(.59,4.879,.875),'lune',b)
            for q in range(2):
                u,v,_=at(sign*3.083,-1.681-q*2.296,z)
                opening(k,u,v,z+.843,b+sign*pi/2,1.79,1.321,.573,h,'pearl','shell',.259,12)
        for q in (-1,0,1):
            u,v,_=at(q*2.014,-5.207,z)
            opening(k,u,v,z+.843,b,1.507,1.324,.584,h,'pearl','lune',.262,12)
        for e in (-1,1):
            k.box(at(e*3.094,-5.107,z+1.979),(.741,.797,3.957),'shell',b)
        k.finish(.012)
        s.group(LIDS[1])
        k=Kit(s,'小楼 · 坡顶 %02d'%(j+1))
        top=z+.832+h
        k.box(at(0,-2.795,top),(7.34,5.767,.371),'lune',b)
        tip=top+(3.491 if j%3==2 else 2.277)
        ring=[(-3.708,-5.723),(3.708,-5.723),(3.708,.089),(-3.708,.089)]
        for p,q in zip(ring,ring[1:]+ring[:1]):
            k.poly('bluegrey',[at(*t,u+w) for w in [0,.231] for t,u in [(p,top),(q,top),((0,-2.82),tip)]],sides(3))
            k.beam(at(*p,top+.231),at(0,-2.82,tip+.251),.119,.116,'lune')
        k.rod(at(0,-2.82,tip-.107),at(0,-2.82,tip+1.584),.168,'bronze',8,.043)
        k.finish()
    # Upper galleries. Leave both landing turnouts and the openings in the spine clear.
    for i in range(1,6):
        z=Z[i-1]; r=R[i]; rr=r+1.388
        s.group('内街 · 石壁券廊 %d'%(i+1))
        k=Kit(s,'连续支券、墙龛与退台')
        n=round(pi*r/5.138)
        for j in range(n):
            angle=-pi/2+pi*(j+.5)/n
            if abs(angle-A[i])*r<13 or abs(rr*sin(angle))<22.6:continue
            if i==1 and -.374<angle<.466:continue
            if .299<abs(angle)<.378 and j%3==1:continue
            w=pi*rr/n
            height=7.391+.366*(i%2)
            x,y,_=xyz(rr,angle,z)
            opening(k,x,y,z-.102,angle,w-.861,3.593,.687,height,'lune','shell',.45,10)
            k.box(xyz(rr+.045,angle,z+height-.084),(w+.016,1.034,.374),'pearl',angle)
            k.box(xyz(rr+.194,angle,z+.361),(w,.661,.818),'pumice',angle)
            for d in [-1,1]:
                b=angle+.5*d*pi/n
                k.box(xyz(rr+.157,b,z+4.297),(.706,1.197,8.656),'pearl',b)
                k.box(xyz(rr+.172,b,z+4.635),(.856,1.417,.347),'lune',b)
            if (j+2*i)%5==1:
                k.box(xyz(rr+.118,angle,z+3.19),(1.336,.381,3.461),'storm',angle)
                for d in (-1,1):
                    k.box(xyz(rr+.329,angle+.691*d/rr,z+3.216),(.157,.238,3.57),'lune',angle)
                k.box(xyz(rr+.303,angle,z+1.471),(1.873,.756,.262),'shell',angle)
        k.finish()


def house(k,roof,at,angle,z,w,d,i):
    """A continuous four-wall dwelling with a real entry, recessed window, interior floor,
    furnished rear sleeping bay, pitched slate roof and optional attic balcony."""
    n=i%5
    wall=STONES[i%len(STONES)]
    h=3.535+.31*cos(i*2.016)+(3.183+.433*(1+sin(i*3.389)) if n in [1,3,4] else .227)
    top=h+z
    ground=3.315 if n in [1,3,4] else h
    a,b=w*.5,d*.5
    rise=1.623+.247*n+.728*(.5+.5*sin(1.411*i))
    door=-a*.333
    def box(x,y,l,wid,dep,H,mat):k.box(at(x,y,l),(wid,dep,H),mat,angle)
    def panel(a1,b1,y):
        if b1-a1>.05:box((a1+b1)*.5,y,z+ground/2,b1-a1,.416,ground,wall)
    box(0,0,z-.237,w+.191,d+.151,.521,'pumice')
    ridge26.rear(k,at,angle,z,a,b,h,wall,ground,i,opening)
    for side in [-1,1]:
        box(a*side,0,z+h/2,.461,d+.352,h,wall)
        box(a*side,-b,z+h/2,.615,.575,h,'lune')
    panel(-a,door-1.113,-b)
    panel(door+1.113,a*.48-.879,-b)
    panel(a*.48+.879,a,-b)
    # Through window and open or latched door. Upper rooms are unloaded with roof in the cutaway.
    x,y,_=at(door,-b,z)
    opening(k,x,y,z,angle,1.748,1.613,.403,ground,wall,'pearl',.241,8)
    if i%4==0:leaves_open(k,x,y,z,angle,1.748,1.613,'wood',.133)
    else:
        box(door,-b+.231,z+1.21,1.819,.097,2.456,'wood')
        for Ht in [.354,1.722]:box(door,-b+.158,z+Ht,1.684,.077,.071,'iron')
        box(door+.621,-b+.121,z+.945,.097,.101,.096,'bronze')
    box(door,-b-.382,z+.041,2.163,.818,.123,'pearl')
    u=a*.48
    stone.eaves(k,at,angle,z,a,b,h,i)
    box(u,-b,z+.436,1.773,.427,.896,wall)
    box(u,-b,z+(2.41+ground)*.5,1.764,.427,ground-2.41,wall)
    box(u,-b-.132,z+.882,2.061,.769,.168,'shell')
    for q in [-1,0,1]:
        box(u+q*.822,-b-.162,z+1.642,.127,.218,1.453,'wood')
    for j in [1.516,2.408]:box(u,-b-.169,z+j,1.785,.237,.133,'wood')
    if n in [1,3,4]:
        # The attic floor has an actual ladder well. No deck slices across the usable opening.
        ax=.381
        ay=b-1.05
        u0=ax-.615;u1=ax+.615;v0=ay-.743;v1=ay+.743
        for p,q,r0,r1 in [(-a+.085,u0,-b+.118,b-.118),(u1,a-.085,-b+.118,b-.118),
                          (u0,u1,-b+.118,v0),(u0,u1,v1,b-.118)]:
            roof.box(at((p+q)*.5,(r0+r1)*.5,z+3.124),(q-p,r1-r0,.251),'wood',angle)
        for e in (-1,1):
            x=ax+e*.433
            k.beam(at(x,ay-.869,z+.012),at(x,ay+.669,z+3.981),.081,.13,'cedar')
            k.box(at(ax+e*.697,ay,z+2.945),(.138,1.767,.129),'cedar',angle)
        for j in range(12):
            f=(j+1)*.0678
            box(ax,ay-.869+f*1.538,z+f*3.969,.847,.113,.084,'cedar')
        for sign in (-1,1):
            roof.box(at(a*sign*.624,b-.957,z+3.695),(1.635,.945,.876),'wood',angle)
            roof.box(at(a*sign*.624,b-.957,z+4.14),(1.717,1.032,.07),'cedar',angle)
        stone.upper_storey(k,at,angle,z,a,b,h,ground,wall,i)
        if i%3==0:
            box(0,-b-.544,z+3.237,w+.111,1.017,.211,'wood')
            box(0,-b-.972,z+4.034,w,.178,.154,'cedar')
            for m in range(9):box(a*(m/4-1),-b-.972,z+3.647,.118,.136,.791,'cedar')
    for m in range(3):
        box(-a+1.331,b-1.8,z+.224+m*.209,1.67,2.393,.193,'wood' if not m else ('ivory' if m==1 else 'bluecloth'))
    box(a-1.371,-b+1.474,z+.823,1.87,1.04,.116,'wood')
    for e in [-1,1]:box(a-1.371+e*.673,-b+1.474,z+.411,.114,.847,.848,'cedar')
    box(a-1.361,b-.791,z+.468,1.987,.929,.916,'wood')
    box(a-1.456,-b+2.644,z+.22,.716,.617,.413,'wood')
    slate=['storm','slate','bluegrey','greyroof'][i%4]
    # A few rainwashed roof edges, flues and hips break up the rhythm of the streets.
    for e in [-1,1]:
        roof.beam(at(0,e*(b+.52),top),at(0,0,top+rise),w+.922,.207,slate)
        roof.beam(at(-a-.447,e*(b+.527),top),at(a+.447,e*(b+.527),top),.196,.232,'pumice')
        for g in range(1,4):
            f=g/4
            roof.beam(at(-a-.451,e*(1-f)*(b+.517),top+rise*f+.112),at(a+.451,e*(1-f)*(b+.517),top+rise*f+.112),.075,.057,slate)
        roof.poly(wall,[at(a*e+dx,y,t) for dx in [-.203,.203] for y,t in [
            (-b-.212,top-.066),(b+.212,top-.066),(0,top+rise-.09)]],sides(3))
    roof.box(at(0,0,top+rise+.059),(w+1.071,.286,.271),'lune',angle)
    if i%4 in (0,3):
        # Small shade on the street-facing casement with slender knee braces.
        tone=['saffron','canopy','bluecloth','auburn'][i//3%4]
        width=2.345
        for e in (-1,1):
            x=u+e*1.027
            k.beam(at(x,-b-.147,z+1.792),at(x,-b-1.29,z+2.302),.065,.094,'cedar')
            k.beam(at(x,-b-.146,z+2.652),at(x,-b-1.366,z+2.271),.074,.092,'cedar')
        k.beam(at(u-width/2,-b-1.309,z+2.307),at(u+width/2,-b-1.309,z+2.307),.07,.07,'wood')
        for j in range(7):
            x=u+width*((j+.5)/7-.5)
            q=tone if j not in (1,5) else 'ivory'
            k.beam(at(x,-b-.098,z+2.743),at(x,-b-1.402,z+2.337),width/7+.001,.046,q)
            box(x,-b-1.395,z+2.251,width/7-.005,.059,.197,q)
        if i%4==3:
            box(u,-b-.616,z+.769,2.246,.836,.093,'cedar')
            for e in (-1,1):box(u+e*.919,-b-.704,z+.363,.124,.562,.804,'wood')
            for j in range(4):
                xx=u+(.5-j)*.389
                box(xx,-b-.777,z+.896,.348,.339,.175,'wood')
                k.rod(at(xx,-b-.777,z+.947),at(xx+.044,-b-.774,z+1.098),.159,
                      ['terra','sunolive','saffron','auburn'][j],7,.083)
    if n in (2,4):
        box(-a+.473,-b-.271,z+2.247,.168,.712,.094,'iron')
        box(-a+.473,-b-.613,z+1.97,.29,.291,.409,'amber')
        for sign in (-1,1):
            box(-a+.473,-b-.614,z+1.969+sign*.22,.367,.379,.058,'bronze')
    # The ends of the rake and low projecting heads help read the volumes in high views.
    for side in (-1,1):
        for sign in (-1,1):
            roof.beam(at(sign*(a+.387),side*(b+.546),top+.141),
                      at(sign*(a+.387),0,top+rise+.184),.107,.164,'lune')
        if n==1 or i%7==2:
            x0=side*(a+.212)
            roof.box(at(x0,0,top+rise*.318),(.141,.959,.628),'storm',angle)
            for h0 in (-.322,0,.322):
                roof.box(at(x0+side*.078,0,top+rise*.318+h0),(.152,1.079,.106),'lune',angle)
    if i%3!=1:
        roof.box(at(.587*a,.324*b,top+rise*.492),(.743,.786,rise+2.219),'pearl',angle)
        roof.box(at(.587*a,.324*b,top+rise+1.103),(.948,.985,.272),'pumice',angle)


def town(s):
    rng=Random(2398)
    count=0
    footprints=[]
    for i in range(6):
        r,z=R[i],Z[i]
        rr=r-7.417
        n=round(pi*rr/11.236)
        step=pi/n
        s.group('第%d环 · 街坊'%(i+1))
        k=Kit(s,'第%d街 · 住户与铺面'%(i+1))
        roof=Kit(s,'第%d街 · 烟道和灰瓦'%(i+1))
        vines=Kit(s,'街角挂藤')
        for j in range(n):
            a=-pi*.5+step*(j+.5)
            if abs(a-A[i])*rr<15.8 or abs(rr*sin(a))<19.275 and i>1:continue
            if i==0 and 0<a<.456:continue
            if i==0 and -.144<a<0:continue
            if i and i<5 and not j%17:continue
            x,y,_=xyz(rr,a,z)
            width=min(step*(rr-5)-1.362,rng.uniform(6.756,9.724))
            depth=rng.uniform(6.781,8.388)
            at=station(x,y,a+pi)
            house(k,roof,at,a+pi,z,width,depth,count)
            if count%9==5:
                corner=station(*at(-width*.386,-depth*.5-.264,z)[:2],a+pi)
                stone.tendrils(vines,corner,-.071,z+3.315,count,.529,1.784)
            count+=1
            footprints.append(dict(fill='roof',points=[at(d*width/2,e*depth/2,z)
                            for d,e in [(-1,-1),(1,-1),(1,1),(-1,1)]]))
        # Rear terraces continue to the slope where the city touches the cliff.
        for d in [-1,1]:
            for j in range(3):
                at=station(d*rr,6.22+j*11.87,d*pi*1.5)
                house(k,roof,at,d*pi*1.5,z,8.271,7.631,count)
                count+=1
                footprints.append(dict(fill='roof',points=[at(u*4.132,v*3.82,z)
                                  for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]))
        k.finish()
        vines.finish(0,True)
        s.group(LIDS[6])
        roof.finish()
    return footprints,count


def market(s):
    # A close-up street at the foot of the second wall. Roofs face the road;
    # the inner wall has a narrow double order of blind arches ahead of the inclined approach.
    s.group('首环 · 市街与石槽')
    k=Kit(s,'首街 · 扶壁和窄券')
    for j in range(-15,6):
        a=.022*j
        r=209.944
        u,v,_=xyz(r,a,0)
        # Shallow recess within a projecting apse, sharing the main wall as its back.
        opening(k,u,v,-.076,a,3.669,3.48,.793,8.131,'lune','shell',.496,15)
        k.box(xyz(r+.016,a+.011,1.761),(.99,1.316,3.68),'pearl',a+.011)
        k.box(xyz(r+.007,a+.011,3.522),(1.31,1.476,.346),'shell',a+.011)
    k.finish(.012)
    stone.street_cart(s,xyz,-.044,219.577,.233)
    stone.street_cart(s,xyz,Z[2]-.044,154.196,-.513)
    # Shops set on either side of the open stair, all with exposed solid beams and gutters.
    for i in range(5):
        a=.202+i*.046
        x,y,_=xyz(232.656,a,0)
        if x<45.637:continue
        # The patrol deck is on the exterior side. Leave the passage below it clear.
        k=Kit(s,'铺面%d · 首街'%(i+1))
        roof=Kit(s,'铺面%d · 砖顶'%(i+1))
        at=station(x,y,a+pi)
        house(k,roof,at,a+pi,0,8.326,6.172,i+8)
        for u in [-3.585,3.585]:
            k.rod(at(u,-3.31,.043),at(u,-3.31,3.517),.059,'bronze')
            k.beam(at(u,-3.51,2.666),at(u,-3.51,3.279),.162,.231,'bronze')
        k.finish(.008)
        for q in range(2):
            u,v,z=at(-2.845-q*.65,-3.793,.014)
            crock(s,u,v,z,.286,'umber')
        s.group(LIDS[6]);roof.finish(.007)
        s.group('首环 · 市街与石槽')
    for j in range(3):
        u=-37.486-j*6.986
        v=-sqrt(224*224-u*u)+5.873
        table(s,'街边长座',u,v,.0,2.693,.49,.418,'cedar')
        basket(s,u+1.72,v,.0,.31,.54)
        crock(s,u-1.891,v,0,.257,'umber')
    # A small fenced yard directly behind the foreground house.
    for d in [-1,1]:
        s.rail('庭院木门侧栏',(HOME+5.714*d,-219.451,0),(HOME+5.714*d,-211.583,0),1.282,.987,'wood',.091)


def dwelling(s):
    s.group('首环 · 拱窗人家')
    x,y=HOME,HY
    b=y-4.2
    a=x-4.793
    end=y+4.195
    z=.058
    top=4.184
    surface(s,'陶砖地面',(a-.25,b-.144,x+4.99,end+.227),z,.262,'brick',.59,.449,['terra','terra','brick','umber'])
    k=Kit(s,'居室 · 石墙与拱窗')
    for sign in [-1,1]:
        ashlar(k,x+sign*3.063,b,0,3.606,top,.532)
    opening(k,x,b,z,0,2.013,1.966,.538,top-z,'pearl','shell',.271,19)
    leaves_open(k,x,b,z,0,2.013,1.966,'wood',.122)
    ashlar(k,x,end,0,9.887,top,.497)
    for side in [-1,1]:
        u=x+4.793*side
        w=y+1.42 if side<0 else y-1.283
        for v,end1 in [(b,w-1.084),(w+1.084,end)]:
            ashlar(k,u,(v+end1)*.5,0,end1-v,top,.549,pi/2)
        k.box((u,w,.574),(.611,2.18,1.148),'lune')
        opening(k,u,w,1.148,pi/2,1.662,1.32,.557,top-1.148,'pearl','shell',.254,17)
        k.box((u,w,1.156),(.921,2.293,.148),'lune')
        for i in range(5):
            v=w+(i-2)*.315
            k.rod((u,v,1.112),(u,v,2.468+sqrt(.831**2-(v-w)**2)),.019,'iron')
        for h in [1.637,2.141,2.639]:k.box((u,w,h),(.039,1.74,.036),'iron')
        s.lamp('窗内天光',(u-side*.378,w,2.17),244,'d1e3ef',1.843,(x,y+.146,.547))
    k.finish(.013)
    # A folded linen panel clear of the small hearth and of the window opening.
    verts=[];faces=[]
    for j in range(16):
        for i in range(22):
            v=i/21
            verts.append((a+.417+.094*cos(19.172*v)+.034*sin(j),y+2.131+.861*v-.176*sin(j*.254),.238+j*.217))
            if i*j:
                p=j*22+i;faces.append((p-23,p-22,p,p-1))
    s.mesh('亚麻帘',verts,faces,'ivory',smooth=True)
    s.tube('帘杆',(a+.454,y-.017,3.573),(a+.454,y+3.331,3.573),.049,'wood')
    # Open fireplace against west wall. Front oriented east.
    for sign in (-1,1):
        s.box('炉柱',(a+.626,y-1.446+1.048*sign,z+.533),(.867,.374,1.07),'pumice')
    s.box('壁炉石',(a+.788,y-1.446,z+1.267),(1.04,2.696,.438),'lune',.042)
    s.box('烟道',(a+.55,y-1.445,2.802),(.671,1.737,2.822),'shell',.024)
    s.box('灰坑',(a+.762,y-1.45,z+.106),(1.181,2.309,.217),'storm')
    from dressing import coals
    coals(s,a+.873,y-1.44,z+.245,.371,.595)
    s.lamp('炉石余光',(a+1.261,y-1.457,.717),83,'ff9754',.56)
    table(s,'橡木条案',x,y,z,1.289,2.351,.791,'wood')
    for d in [-1,1]:
        table(s,'小方凳',x+1.119*d,y,z,.674,.711,.438,'cedar')
        if d>0:crock(s,x+.328,y+.614,z+.836,.176,'umber')
    bed(s,x-.446,y+2.764,z,1.842,2.397,'wood','bluecloth')
    table(s,'床头凳',x+1.417,y+3.216,z,.87,.62,.524,'wood')
    oil_lamp(s,x+1.427,y+3.129,z+.555,.983)
    for i in range(3):
        crock(s,x+3.963,y+.846+i*.784,z,.258+i*.061,'umber')
    for j in range(2):
        sack(s,x-3.218+j*.677,y+3.523,z,.284,.825)
    s.lamp('门内漫反射',(x,b+1.241,2.611),237,'f5e0b8',1.961,(x,y+.77,1.17))
    s.lamp('墙面反射',(x+.158,y+.198,3.589),184,'ffdfa4',3.532)
    s.group(LIDS[0])
    pitched_roof(s,x,y,4.219,10.699,9.463,2.661,'storm','beam','pearl',0,True)
    for j in range(6):
        v=b+.423+j*1.492
        s.box('吊顶枋',(x,v,3.941),(9.75,.228,.286),'wood')
    s.box('烟口',(a+.511,y-1.466,5.826),(.766,1.408,3.619),'pumice')
    s.box('帽沿',(a+.511,y-1.466,7.593),(.966,1.626,.219),'shell')


def spine(s):
    # The projected white-rock outcrop stands on tiers III–VII. Across four streets there is
    # actual negative space beneath its high deck. Both ends of every tunnel are dressed.
    s.group('白岩 · 穿山街与台基')
    rng=Random(7952)
    def width(y):return 6.52+.0484*(y+178)+.861*sin(.094*y)
    for j in range(2,6):
        mid=-(R[j]+MID)
        z=Z[j]
        w=width(mid)
        k=Kit(s,'第%d穿山券门'%(j-1))
        opening(k,0,mid,z-.094,pi/2,8.935,4.439,w*2,11.358,'pumice','shell',.734,28)
        for d in [-1,1]:
            for u in [-1,1]:
                k.box((d*(w+.133),mid+4.995*u,z+2.162),(.763,.884,4.338),'lune')
                k.box((d*(w+.126),mid+4.995*u,z+4.372),(1.241,1.329,.336),'pearl')
                p=(d*(w+.778),mid+4.849*u,z+2.425)
                k.rod(p,(p[0],p[1],p[2]+.617),.154,'amber')
                k.box((p[0],p[1],p[2]+.658),(.476,.376,.11),'iron')
                s.lamp('山街门灯',(p[0],p[1],p[2]+.237),142,'ffbd76',.543)
        ivy=Kit(s,'穿山石门常春藤')
        stone.stone_gate(s,k,ivy,mid,z,w,rng)
        ivy.finish(0,True)
        s.lamp('穿山路反射',(0,mid,z+6.399),664,'d1d9e7',5.682,(0,mid,z+1.622))
        k.finish(.014)
    s.group(LIDS[4])
    for n in range(5):
        y1=-178.736 if not n else -(R[n+1]+MID)+5.098
        y2=-44.29 if n==4 else -(R[n+2]+MID)-5.098
        base=Z[1+n]-.487
        if n==4:base=Z[5]-.479
        for j in range(12):
            t=j/12
            a=y1+(y2-y1)*t
            b=a+(y2-y1)/12
            v=Vector((0,1,0))
            s.mesh('台脊支壁',[(d*(width(y)-.381),y,h) for h in [base,H-.148]
                  for d,y in [(-1,a),(1,a),(1,b),(-1,b)]],sides(4),'bedrock')
        for side in [-1,1]:
            for j in range(18):
                v=y1+(y2-y1)*(j+.5)/18
                dh=H-base
                z=base+.472*dh
                reach=min(3.579,v-y1+.041,y2-v+.041)
                u=width(v)
                s.rock('岩脊片石',(side*(u-.518),v,z),
                   (rng.uniform(1.218,3.554),max(.237,reach*.732),.437*dh),'chalk' if j%3 else 'bedrock',11,.178)
    for j in range(2,6):
        y=-(R[j]+MID)
        z=Z[j]+11.167
        if z<H-.151:
            s.box('拱顶原岩',(0,y,(H+z-.117)*.5),(2*width(y)-.409,10.576,H-z-.117),'bedrock')
        for d in [-1,1]:
            if z<H-.193:
                s.rock('岩脊片石',(d*(width(y)-.597),y,.5*(z+H)),(1.993,6.211,.423*(H-z)),'chalk',10,.207)
    # A usable parapeted deck above the four crossings.
    s.group('上庭 · 南望石台')
    k=Kit(s,'石台 · 矮栏与台面')
    def plan(y):return min(11.435,width(y)-1.145,6.657+.46*max(0,-y-44))
    for i in range(74):
        a=-179+i*134.8/74
        b=-179+(i+1)*134.8/74
        k.poly('shell' if i%4 else 'pearl',[(sign*plan(y),y,z) for z in [H-.597,H] for sign,y in
               [(-1,a),(1,a),(1,b),(-1,b)]],sides(4))
        for d in [-1,1]:
            w=d*(plan(a)-.294)
            u=d*(plan(b)-.294)
            k.beam((w,a,H+.397),(u,b,H+.397),.411,.792,'pearl')
            k.beam((w,a,H+.851),(u,b,H+.851),.533,.132,'shell')
            if not i%3:k.box((w,a,H+.523),(.683,.683,1.091),'shell')
    k.box((0,-178.673,H+.53),(plan(-179)*2,.547,1.087),'pearl')
    k.finish(.017)


def white_tree(s):
    # The irregular bare silhouette is cut from branching, tapered sections. No flat tree cards.
    x,y=-6.376,-15.537
    s.group('上庭 · 白木与环池')
    s.post('池基',x,y,H-.238,H+.372,4.53,'pumice',n=64)
    s.post('低静水',x,y,H+.341,H+.434,4.183,'water',n=64)
    s.post('栽植石环',x,y,H+.417,H+.602,1.816,'shell',n=48)
    s.post('树根土',x,y,H+.563,H+.629,1.589,'soil',n=48)
    for r in [1.779,4.215,4.533]:ring_wall(s,'环池细边',x,y,r,H+.253,.364,.135,0,tau,'lune',72)
    rng=Random(899)
    k=Kit(s,'白木 · 枯枝')
    def bough(p,v,rad,t):
        q=p+v
        k.rod(p,q,rad,'bleach',9,rad*.689)
        if not t:return
        a=atan2(v.y,v.x)+2.2
        length=v.length
        for j in range(2 if t<5 else 3):
            b=a+2.797*j+rng.uniform(-.4,.337)
            f=.62 if j==0 else .334
            g=Vector((cos(b),sin(b),rng.uniform(-.398,.89)))
            d=(v.normalized()*f+g*(1-f)+Vector((0,0,.133))).normalized()
            bough(q,d*length*rng.uniform(.646,.849),rad*(.719 if not j else .526),t-1)
    root=Vector((x,y,H+.434))
    for i in range(7):
        p=root+Vector((1.468*cos(i*2.413),1.37*sin(i*2.413),.179))
        k.rod(root+Vector((0,0,1.415)),p,.336,'bleach',8,.081)
    k.rod(root,root+Vector((.216,.14,2.218)),.708,'bleach',12,.497)
    bough(root+Vector((.216,.14,2.091)),Vector((-.49,.18,2.839)),.498,6)
    for j in range(4):
        a=.579+j*1.798
        bough(root+Vector((.184,.113,1.711+j*.391)),Vector((2.348*cos(a),1.962*sin(a),1.424)),.241,4)
    k.finish()


def bell(s):
    s.group('钟楼 · 石室与内阶')
    x,y=TX,TY
    z=H
    # Slim square belfry with 256 treads. The lower arch, upper bell openings and lanterns are all open.
    def curve(a,r,h):return (x+r*sin(a),y-r*cos(a),h)
    s.post('梯心',x,y,H-.155,H+45.649,1.217,'pumice',n=24)
    k=Kit(s,'钟楼 · 梯道')
    path=[(x,y-5.368,H),(x,y-2.997,H)]
    for i in range(256):
        a=tau*i/32
        b=(i+1)*tau/32
        h=H+(i+1)*.177
        k.poly('lune',[curve(ang,r,zz) for zz in (h-.293,h)
              for r,ang in [(4.064,a),(4.064,b),(1.101,b),(1.101,a)]],sides(4))
        k.rod(curve(a,1.607,h+.838),curve(b,1.607,h+1.015),.053,'bronze')
        if i%3==0:k.rod(curve(a+.08,1.607,h-.092),curve(a+.08,1.607,h+.941),.045,'iron')
        path.append(curve(.5*(a+b),2.997,h))
    top=H+45.312
    k.box((x+2.336,y,top-.148),(4.749,9.342,.297),'pearl')
    k.box((x-2.361,y+3.711,top-.148),(4.75,1.943,.297),'pearl')
    path.extend([curve(i*tau/32,2.997,top) for i in range(13)])
    k.finish(.007)
    for d in [-1,1]:
        s.box('门框侧壁',(x+d*3.116,y-4.966,z+3.015),(3.808,1.086,6.03),'pearl')
    arch(s,'望塔入口',(x,y-4.978,H),2.558,2.034,1.13,6.037,'lune','shell',.282,13)
    for a in [pi/2,pi,3*pi/2]:
        at=station(x,y,a)
        s.box('塔座',at(0,-4.972,H+3.017),(11.028,1.089,6.033),'pearl',.017,a)
    s.group(LIDS[3])
    k=Kit(s,'高塔 · 窄窗与束柱')
    for q in range(4):
        a=q*pi/2
        at=station(x,y,a)
        for j in range(5):
            zz=H+6.012+7.86*j
            k.box(at(0,-4.981,zz+.651),(10.978,1.092,1.302),'pearl',a)
            for d in [-1,1]:
                k.box(at(d*3.47,-4.981,zz+4.544),(4.171,1.092,6.628),'lune',a)
            u,v,_=at(0,-4.981,zz)
            opening(k,u,v,zz+1.29,a,2.052,3.507,1.109,6.576,'pearl','shell',.382,15)
            k.box(at(0,-5.263,zz+7.592),(11.39,1.066,.443),'shell',a)
            if j%2==q%2:s.lamp('塔内透光',at(0,-4.124,zz+3.077),136,'c2d8f2',2.351,at(0,0,zz+1.126))
        for sign in [-1,1]:
            k.box(at(sign*4.731,-5.289,H+22.65),(1.097,.766,45.309),'shell',a)
            k.box(at(sign*4.731,-5.757,H+22.65),(.337,.373,45.309),'pumice',a)
        k.box(at(0,-4.953,top),(11.717,1.433,.691),'shell',a)
        for j in range(3):
            u,v,_=at((j-1)*3.351,-4.914,top)
            opening(k,u,v,top,a,2.534,5.261,.781,7.712,'pearl','shell',.411,17)
            k.box(at((j-1)*3.351,-4.844,top+.531),(2.683,.424,1.049),'lune',a)
        k.box(at(4.905,-4.905,top+3.831),(1.416,1.412,7.735),'shell',a)
        # A steep four-sided lantern roof above the bell openings.
        k.poly('lune',[at(dx,dy,h+top+e) for e in [-.29,0] for dx,dy,h in [
            (-5.88,-5.88,7.807),(5.88,-5.88,7.807),(.241,-.241,18.372),(-.241,-.241,18.372)]],sides(4))
        k.beam(at(-5.88,-5.88,top+7.83),at(-.221,-.221,top+18.393),.341,.311,'shell')
    k.box((x,y,top+7.741),(11.937,11.937,.438),'pearl')
    k.rod((x,y,top+18.315),(x,y,top+21.331),.367,'gilt',9,.014)
    k.finish(.009)
    lathe(s,'铜钟',(x,y,top+2.914),[(1.368,0),(1.418,.147),(1.038,.483),(.834,1.217),(.742,1.684),(.389,1.914),(.107,2.077)],'bronze',32)
    s.post('钟索',x,y,top+4.893,top+7.579,.115,'bronze')
    s.group('钟楼 · 石室与内阶')
    s.lamp('入口反光',(x,y-3.482,H+2.945),286,'eef4ff',1.82)
    return path


def keep(s):
    s.group('卫城 · 石庭、花池与长台')
    surface(s,'卫城地面',(-33.716,-28.857,33.716,38.086),H,.295,'pumice',2.131,1.584,
            ['shell','shell','pumice','pearl','lune'])
    for d in (-1,1):
        for j in range(4):
            x=d*(15.126+5.337*j)
            table(s,'石座',x,-19.933,H,3.756,.582,.461,'pearl')
        s.floor('树庭草坪',14.084*d-4.876,-36.325,14.084*d+4.876,-25.54,H+.012,'meadow',.165)
        s.box('草坪石边',(d*14.114,-25.571,H+.026),(9.83,.191,.132),'shell')
        s.box('草坪石边',(d*9.242,-30.903,H+.026),(.181,10.824,.139),'shell')
    white_tree(s)
    s.group('柱厅 · 东西廊和前厅')
    x=HA
    a=x-17.066
    b=x+17.066
    y=1.956
    end=35.703
    z=H+.031
    side=6.262
    top=14.532
    s.floor('大厅垫层',a,1.286,b,35.842,z-.013,'pumice',.372)
    k=Kit(s,'柱厅 · 交错石板')
    for i in range(24):
        for j in range(24):
            u=x+(j-11.5)*1.421
            v=y+(i+.5)*1.413
            k.box((u,v,z-.069),(1.401,1.394,.137),'pearl' if (j+i)%2 else 'ash')
    k.finish(.006)
    for r in [4.218,4.513,5.371]:
        for d in [-1,1]:
            s.box('地面嵌铜',(x+d*r,18.537,z+.008),(.067,32.778,.019),'gilt')
    k=Kit(s,'长厅 · 铜门和四侧高窗')
    stone.crest(s,k,x,y,z)
    # A central portico and six wall bays. All openings are through the wall.
    for j in range(-3,4):
        u=x+j*4.831
        if j:
            k.box((u,y,z+1.714),(4.841,1.079,3.432),'pearl')
            opening(k,u,y,z+3.425,0,3.471,6.018,1.077,top-3.426,'pearl','shell',.685,19)
            for v in [-1.092,0,1.092]:
                k.rod((u+v,y,z+3.424),(u+v,y,z+9.443+sqrt(1.735**2-v*v)),.083,'bronze')
            k.box((u,y,z+3.44),(3.849,1.517,.381),'lune')
            k.box((u,y,z+8.929),(3.698,.158,.144),'bronze')
        else:
            opening(k,x,y,z,0,4.059,6.124,1.362,top,'pearl','lune',.392,25)
            leaves_open(k,x,y,z,0,4.059,6.124,'bronze',.221)
            for q in [-1,1]:
                k.box((x+2.426*q,y-.753,z+4.427),(.682,.827,8.891),'lune')
                k.box((x+2.426*q,y-.791,z+8.831),(.963,1.116,.589),'shell')
                k.beam((x+q*2.796,y-.998,z+9.267),(x,y-.998,z+10.676),.602,.384,'lune')
        for sign in [-1,1]:
            k.box((u+sign*2.389,y-.558,z+6.531),(.427,.563,13.314),'pumice')
        for h in [12.519,13.615,14.336]:
            k.box((u,y-.599,z+h),(4.832,.841,.296),'shell')
    for sign in [-1,1]:
        u=x+17.066*sign
        for j in range(6):
            v=y+(end-y)*(j+.5)/6
            k.box((u,v,z+2.734),(1.133,5.636,5.498),'pearl')
            opening(k,u,v,z+5.462,pi/2,3.885,4.115,1.113,top-5.46,'pearl','shell',.877,19)
            k.box((u,v,z+5.464),(1.537,4.449,.211),'lune')
            for q in [-1.171,0,1.171]:k.rod((u,v+q,z+5.541),(u,v+q,z+9.571+sqrt(1.94**2-q*q)),.087,'pearl')
            k.box((u,v,z+8.362),(.162,4.127,.152),'pearl')
            s.lamp('高窗天光',(u-.62*sign,v,z+8.354),813,'d9eefc',3.978,(x+3.728*sign,v+1.018,z+1.521))
    k.box((x,end,z+8.898),(35.243,1.176,17.792),'pearl')
    for u in [-1,1]:
        k.box((x+u*16.937,y,z+top/2),(.877,1.243,top),'pearl')
        k.box((x+u*16.927,end,z+top/2),(.941,1.248,top),'lune')
    k.finish(.017)
    s.arc('北壁高龛',(x,end-.663,z+5.328),4.185,4.829,.592,'lune',0,pi,33)
    s.arc('嵌銅',(x,end-.964,z+5.328),4.448,4.551,.073,'bronze',0,pi,33)
    for d in [-1,1]:
        s.box('龛脚',(x+d*4.533,end-.658,z+2.715),(.615,.652,5.41),'shell')
    for d in [-1,1]:
        u=x+side*d
        for j in range(7):
            v=2.979+j*5.228
            pier(s,u,v,z,8.163,.666,'ash','lune',16)
            for h,r in [(1.116,.749),(7.133,.763),(8.003,.904)]:
                s.hoop('柱身铜箍',(u,v,z+h),r-.074,r,.137,'bronze')
            for ang in loop(12):
                q=u+.661*cos(ang)
                t=v+.661*sin(ang)
                s.post('柱身凹槽',q,t,z+1.353,z+6.689,.041,'ashlar',n=6)
            s.box('柱上承石',(u,v,z+8.242),(1.931,1.969,.494),'shell')
            if j%2:
                p=(u-1.271*d,v,z+4.631)
                s.beam('青铜托', (u,v,z+3.633),(p[0],v,z+4.204),.211,.229,'bronze')
                s.post('烛灯',p[0],p[1],p[2]-.423,p[2]+.423,.237,'amber',n=10)
                s.lamp('柱间烛光',p,286,'ffc886',.774)
        s.group(LIDS[2])
        k=Kit(s,'柱间半圆连续券')
        for j in range(6):
            v=2.979+(j+.5)*5.228
            opening(k,u,v,z+8.479,pi/2,4.132,1.134,1.332,5.571,'pearl','pumice',.551,20)
        k.box((u,18.864,z+13.711),(1.677,33.736,.477),'lune')
        k.finish(.013)
        pitched_roof(s,x+11.718*d,18.682,z+14.666,35.421,11.872,2.039,'greyroof','lune','shell',pi/2)
        s.group('柱厅 · 东西廊和前厅')
    s.group(LIDS[2])
    # Barrel vault with radial coffering above the nave. End walls are separate layers.
    for j in range(7):
        v=2.617+j*5.433
        s.arc('半筒拱肋',(x,v,z+13.76),5.759,6.374,.425,'lune',0,pi,36,normal=(0,-1,0))
        s.arc('铜边',(x,v-.193,z+13.76),5.832,5.974,.094,'bronze',0,pi,36)
        if j<6:s.arc('拱顶填板',(x,v+2.716,z+13.76),6.168,6.547,5.437,'pumice',0,pi,36)
    for zz in [13.712,14.539]:
        s.box('长厅屋身',(x+6.287,18.71,z+zz),(1.373,34.401,.882),'pearl')
        s.box('长厅屋身',(x-6.287,18.71,z+zz),(1.373,34.401,.882),'pearl')
    for d in [-1,1]:
        s.box('上窗石墙',(x+6.444*d,18.826,z+16.881),(.92,34.125,5.491),'pearl')
    for v in [y,end]:
        s.box('拱端封墙',(x,v,z+17.574),(13.618,.876,6.127),'lune')
        k=Kit(s,'廊心石花窗')
        for j in range(-3,4):
            u=x+1.697*j
            side1=1 if v>30 else -1
            k.box((u,v+side1*.473,z+17.301),(1.042,.088,3.128),'storm')
            k.box((u,v+side1*.547,z+17.399),(.113,.132,3.186),'shell')
            k.box((u,v+side1*.547,z+18.777),(1.128,.132,.146),'shell')
        k.finish()
    pitched_roof(s,x,18.581,z+20.679,35.719,14.89,2.887,'storm','lune','shell',pi/2)
    s.group('柱厅 · 东西廊和前厅')
    step=stairs(s,'长桌阶',(x,27.847,z),(x,29.586,z+.525),10.14,3,'lune','shell')
    surface(s,'长桌台',(x-5.148,29.58,x+5.148,35.328),z+.525,.562,'lune',.937,.817)
    table(s,'长议席',x,32.157,z+.525,7.267,1.672,.952,'wood',True,.199)
    for j in range(-2,3):
        u=x+1.271*j
        table(s,'议椅',u,33.779,z+.525,.812,.742,.516,'cedar')
        s.box('檀木椅背',(u,34.036,z+1.516),(.774,.125,1.021),'wood')
        if j%2==0:oil_lamp(s,u,32.226,z+1.496,1.331)
    for v in [8.649,19.573,28.636]:
        s.lamp('拱内漫射',(x,v,z+13.575),1084,'fff2d6',7.61)
    s.lamp('上席亮度',(x-.773,30.343,z+7.482),1022,'ffe5b8',4.631,(x,33.62,z+2.121))
    return step


def survey(s,entrances,roads,steps,watch,tower,buildings,amount,flight,lanes):
    # Coordinates are metre measurements on the assembled set. Preserve the circumferential
    # class of route even where the stair or bridge is diagonal relative to world axes.
    path=TRACK[:]
    for run,pad in roads:path.extend(run)
    x=HA
    z=H+.031
    path.extend([xyz(32.,A[-1],H),(TX,-6.717,H),(x,-6.717,H),(x,2.146,z),(x,10,z),
                *steps,(x,30.556,z+.525)])
    street=[*arc_path(224.,0,asin(HOME/224.),.017),(HOME,-218.359,.058),
             (HOME-2.251,-218.359,.058),(HOME-2.251,-215.24,.058)]
    stone=[(x,-6.717,H),(x,-15.243,H),(0,-24.239,H),(0,-49.67,H),(0,-151.936,H),(0,-175.864,H)]
    bellpath=[(TX,-6.717,H),*tower]
    way=[('七环外道',(-29.02,-307.471,0),'朝北进城，穿过南门。')]
    labels=['第一门','第二门','第三门','第四门','第五门','第六门','卫城门']
    for j,pt in enumerate(entrances):
        note=('进入环街，顺路向'+('东' if j%2==0 else '西')+'上坡。') if j<6 else '上层树庭，西侧登塔，东向进厅。'
        way.append((labels[j],pt,note))
    way+=[('铜门',(x,1.956,z),'沿中路经过六开间，最后三级石阶上达议席。')]
    anchors=[('双塔门',entrances[0]),('首街住宅',(HOME,HY,.056)),('墙头东岗',watch[-1]),
          ('石脊矮栏',(0,-171,H)),('第一个穿岩口',(-8,-160,Z[2])),
          ('四环门',entrances[3]),('六环门',entrances[5]),('庭中白木',(-6.376,-15.537,H+.987)),
          ('东院水池',(court26.X,court26.Y,court26.Z)),('东院北屋',(court26.X,27.371,court26.F)),
          ('钟楼',(TX,TY,H+45.3)),('厅中议席',(x,32.157,z+1.37))]
    s.setup('台地半圆的圆心为原点，主门朝南，北为 +Y，第一层街面高程为零。上城每次抬升 11.52 m，层间坡沿城墙折返。',
        [-256,-346,256,56],path,[('平原','land',[-256,-346,256,56])],way,anchors,[
        ('第一门通街',(0,-254,1.59),(0,-222,1.897),True),
        ('门塔背光',(-9.221,-246.04,2.314),(-9.221,-229,2.314),False),
        ('第三街穿岩',(-24,-160,Z[2]+1.711),(23,-160,Z[2]+1.711),True),
        ('石脊底侧不透',(-21,-153.637,Z[2]+2.07),(21,-153.637,Z[2]+2.07),False),
        ('街门看室内',(HOME,-223.8,1.364),(HOME,-217.398,1.434),True),
        ('铜门到高案',(x,-5.037,H+1.729),(x,31,H+1.743),True)])
    s.cameras(((-79.72,-565,101),(-7.631,-179,59.039),32),
          ((9.31,-143.551,H+42),(16.918,-217,18.715),17),
          ((-441.561,-368.612,103.345),(-16.417,-91.984,57.845),32),
          ((-249.62,-668.366,68.632),(-45.277,-92.42,67.876),28),
          ((148.37,-364.514,566.414),(10.584,-116.0831,65.6296),29.7))
    def rampview(index,start,offset,height,target,offset1,h1):
        def at(step,dz,dr):
            p=Vector(roads[index][1][step])
            unit=Vector((p.x,p.y,0)).normalized()
            return tuple(p+unit*dr+Vector((0,0,dz)))
        return at(start,height,offset),at(target,h1,offset1)
    eye,aim=rampview(2,-19,1.295,1.841,-7,-.488,2.721)
    fifth0,fifth1=rampview(4,-10,1.594,2.43,-25,3.754,1.103)
    sixth0,sixth1=rampview(5,-18,1.676,2.268,-7,-.965,2.573)
    s.add_cameras([
          ('gateway','仰看双塔门',(-2.096,-265.432,1.769),(0,-240.72,8.936),19.5),
          ('street','下城内街',xyz(223.663,.178,1.721),xyz(223.631,.293,3.464),21),
          ('home','入户起居',(HOME+.194,-219.821,1.717),(HOME-1.091,-214.897,1.571),14),
          ('window','床脚回望',(HOME-1.738,-214.286,1.608),(HOME-.366,-220.631,1.39),16),
          ('crest','树庭朝北',(-.282,-43.361,H+2.468),(-1.0683,1.7396,H+17.9991),15),
          ('hall','长厅向北',(x+.041,4.684,z+1.863),(x,29.148,z+5.126),17),
          ('backhall','从议席回望',(x+.341,30.849,z+2.328),(x,3.815,z+4.388),17),
          ('climb','登第四门',eye,aim,23),
          ('second','二层西行',xyz(191.686,.357,13.32),xyz(192.179,.233,14.353),21),
          ('tunnel','穿山街东口',(26.711,-125.858,Z[3]+1.794),(0,-128,Z[3]+3.906),23),
          ('fifth','五环回望',fifth0,fifth1,19),
          ('sixth','内城西坡',sixth0,sixth1,21),
          ('sentry','城头回望',xyz(237.717,.213,11.993),(12.8659,-239.3072,14.6497),21),
          ('bell','钟室望南',(TX+3.36,TY+3.54,H+47.424),(TX+.14,TY-4.97,H+47.34),14)])
    garden,openings,positions,gardenway=court26.coverage(s,arc_path,flight,A[1])
    for c in s.scene.objects:
        if c.type=='CAMERA':c.data.clip_end=2748
    rooms=[('plain','城前原野','outdoor',[-618,-1171,-7,728,-237,628],'front wide side overhead gateway',
           '绕过东南草地沿白色来路到达双塔门。两楼之间的通道向内开。')]
    names=['下市与双塔','第二层巷','三层岩街','四层门街','五层街坊','六层内城']
    gates=[]
    turns=[('门外白路',(0,-268,0),.762)]
    for i,((run,cl),name) in enumerate(zip(roads,names)):
        k='ring'+str(i+1)
        angles=['street','second','climb','tunnel','fifth','sixth'][i]
        r=R[i]
        rooms.append((k,name,'outdoor',[-r-7,-r-5,Z[i]-.293,r+7,52.1,Z[i]+19.661],angles,
           '第%d层环街与沿墙坡道。'% (i+1)+('双塔门内可登东段墙岗，西侧另有一间近摄住宅。' if not i else
            ('街在岩脊下面通过，转入沿墙坡。' if i>1 else '接第一段坡，另经西面拱门登第三层。'))))
        axis='Y'
        gates.append((labels[i],'ring'+str(i) if i else 'plain',k,entrances[i],axis,3.826,3.657,4.517,A[i]))
        turns.append((names[i]+' · 歇脚',run[0],.738))
    rooms.extend([
        ('home','一环南门住家','indoor',[HOME-5.174,HY-4.518,-.131,HOME+5.174,HY+4.621,7.89],'home window',
         '前门朝南，案凳在中央，床靠北墙，西面有炉，东西各留拱窗。'),
        ('wall','城头东岗','transition',[14.268,-242,-.181,97,-210,18.777],'sentry',
         '从内街向外转，上五十九级内梯，由挑廊到第一门以东的外墙。'),
        ('yard','树庭与长台','outdoor',[-52,-180,H-.298,52,51.191,H+37.634],'crest reverse',
         '环池在中轴偏西，石庭边有一条挑出城墙的南望长台。向北是厅门和钟楼。'),
        ('bell','西钟楼','transition',[TX-5.702,TY-5.759,H-.112,TX+5.702,TY+5.701,H+67.562],'bell',
         '塔身内八圈石梯，四面条窗交错，到上部钟室可环看城中。'),
        ('hall','上庭长厅','indoor',[x-17.693,1.246,H-.22,x+17.731,36.442,H+24.52],'hall backhall',
         '正面七道拱口。进门经过两排柱列，北端三级石座承托长议桌。')])
    gates.extend([
        ('卫城门','ring6','yard',entrances[6],'Y',3.464,3.503,4.167,A[6]),
        ('宅门','ring1','home',(HOME,-220.83,.061),'Y',1.299,2.179,.718),
        ('东梯脚','ring1','wall',(17.824,-233.564,.009),'X',1.727,2.161,.718),
        ('钟楼小门','yard','bell',(TX,TY-4.978,H),'Y',1.462,2.341,1.13),
        ('铜门','yard','hall',(x,1.956,z),'Y',2.882,4.386,1.531)])
    turns.extend([('东岗',watch[-1],.471),('屋里',street[-1],.59),('庭西',(TX,-6.717,H),.87),('望城',stone[-1],.813),
                  ('听钟',tower[-5],.547),('柱厅正中',(x,17.553,z),1.073),('议席前',(x,30.556,z+.525),.628)])
    s.structure('七环白城',rooms+garden,gates+openings,turns+positions,[('一环街屋',street),('墙头东岗',watch),('南望长台',stone),('登西塔',bellpath),*gardenway,*(data[0] for data in lanes)],LIDS,
        ['低城主街穿城，前景宅可走入。另有 %d 户基础街坊和首街五间铺面，设有室内底板、门窗、卧铺与桌几，二层屋带梯口，供中远景。'%amount,
         '第二道城门向东绕过住宅，沿回廊进药草庭。四级浅阶接到静室南门，室内可望见石泉。',
         '二环与四环各有一条可通行的石柱廊。坡道近顶处还设横跨道路的石券，穿券后转入上层城门。',
         '主路连续走过七座城门，四条穿山横街均有净空。错门位置、塔梯级数、街区户数是为拍摄制定的设计值。',
         '树庭到南端垛沿、内门至钟室和第一门东梯均可独立取景。场地为静态，门、树、水与钟未制作运动。'])
    s.layout['districts']=[dict(name='平原及首城',rooms=['plain','ring1','wall','home']),
        dict(name='第二层至第六层',rooms=['ring2','ring3','ring4','ring5','ring6']),
        dict(name='卫城',rooms=['yard','bell','hall']),dict(name='二环东院',rooms=['fount','quiet'])]
    F=[]
    for n,(r,z0) in enumerate(zip(R,Z)):
        F.append(dict(points=[*arc_path(r,-pi/2,pi/2,z0,5.1),(r,51,z0),(-r,51,z0)],fill='court' if n%2 else 'stone'))
        F.append(dict(points=arc_path(r,-pi/2,pi/2,z0,4.71),fill='wall',width=2.64))
        if n<6:
            F.extend([dict(points=arc_path(r-16,-pi/2,pi/2,z0,5.42),fill='road',width=6.813),
                     dict(points=roads[n][1],fill='ramp',width=6.628)])
    F+=buildings+court26.plan()+[data[1] for data in lanes]
    F.append(dict(points=[(-5.58,-178,H),(5.58,-178,H),(12.233,-42,H),(-12.233,-42,H)],fill='ridge'))
    for px,py,w,d,a in [(HOME,HY,9.587,8.4,0),(x,18.831,34.132,33.747,0),(TX,TY,10.963,10.963,0),
              (-9.146,-240,6.831,6.881,0),(9.146,-240,6.831,6.881,0)]:
        F.append(dict(fill='roof',points=[(px+u*w*.5,py+v*d*.5,H if py>-75 else 0)
              for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]))
    for pt,ang in zip(entrances,A):
        at=station(pt[0],pt[1],ang)
        F.append(dict(points=[at(6.271*dx,3.412*dy,pt[2]) for dx,dy in [(-1,-1),(1,-1),(1,1),(-1,1)]],fill='wall'))
    for a in SALLIES:
        at=station(*xyz(240,a,0)[:2],a)
        F.append(dict(fill='wall',points=[at(p,q,10.278) for p,q in [(-3.51,-5.65),(3.51,-5.65),(3.51,0),(-3.51,0)]]))
    s.layout['footprints']=[{**f,'points':[[round(v,3) for v in p] for p in f['points']]} for f in F]



def finish_land(s):
    """Aerial falloff and weather streaks on real solids, independent of cameras."""
    import bpy
    from surfaces import Graph
    for m in tuple(bpy.data.materials):
        token=m.get('类别')
        if not token or not m.node_tree:continue
        g=Graph(m.node_tree)
        bsdf=next((node for node in m.node_tree.nodes if node.type=='BSDF_PRINCIPLED'),None)
        if not bsdf or not bsdf.inputs['Base Color'].is_linked:continue
        key=token
        high=token in {'highrock','bedrock','ridgeblue','chalk'}
        masonry=token in {'shell','lune','pearl','pumice','lightlime','street26','kerb26'}
        if not high and not masonry and key not in {'pasture','meadow','greyroof','bluegrey','storm'}:continue
        c=bsdf.inputs['Base Color'].links[0].from_socket
        geo=g.node('NewGeometry',-844,974,'石料坐标').outputs['Position']
        if key=='pasture':
            n=g.noise(geo,(.052,.063,.54),.161,-332,1259,'大田色差')
            f=g.linear(.366,.589,0,.581,n,137,1263,'农田草色')
            c=g.tint(c,'46613c',f,461,819,'田块青绿','MIX')
            n=g.noise(geo,(3.496,.177,2.344),.364,147,1673,'犁沟方向')
            f=g.linear(.344,.617,.01,.218,n,599,1606,'植被斑驳')
            c=g.tint(c,'b5ac70',f,926,841,'谷地变色','MIX')
        if masonry and token!='shell':
            c=stone.masonry(g,bsdf,geo,c,token)
        if high or masonry:
            v=g.noise(geo,(.68,.78,2.43) if high else (1.21,1.39,.227),.151 if high else 1.187,-453,974,'山脊层理' if high else '窗台雨痕')
            t=g.linear(.432,.736,0,.731 if high else .321,v,33,1081,'冲刷')
            c=g.tint(c,'41473f' if high else '706552',t,263,716,'天然附着层')
        if high:
            n=g.noise(geo,(.297,.481,1.433),.128,-247,1471,'斜脉')
            t=g.linear(.501,.673,0,.357,n,219,1483,'变质')
            c=g.tint(c,'aba799',t,638,821,'亮色岩层','MIX')
            if key!='chalk':
                n=g.noise(geo,(.09,.069,.231),.412,-48,1688,'岩层植被')
                t=g.linear(.49,.659,0,.737,n,392,1658,'斜坡暗部')
                c=g.tint(c,'243328',t,793,938,'山隙叶色','MIX')
                n=g.noise(geo,(.317,.293,.436),.211,-329,2042,'岩缝石纹')
                t=g.linear(.382,.538,.089,.39,n,373,2071,'林缘')
                c=g.tint(c,'484c49',t,974,1101,'岩壁深色')
        depth=g.node('CameraData',748,142,'空气层').outputs['View Distance']
        t=g.linear(63. if high else 294.,690 if high else 1256.,.0,.282 if high else .113,depth,969,178,'远山')
        c=g.tint(c,'82949c',t,1329,674,'远山青','MIX')
        bsdf.location=(1686,198)
        next(n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL').location=(2078,189)
        g.link(c,bsdf.inputs['Base Color'])
        bsdf.inputs['Emission Color'].default_value=(*rgb('9ab8c9'),1)
        v=g.linear(51 if high else 247,800. if high else 1314,0,.082 if high else .056,depth,1194,-47,'薄霭')
        g.link(v,bsdf.inputs['Emission Strength'])


def promontory(s):
    # Exposed shoulder ahead of the foremost tunnel. Broken side planes rise from the lower street.
    rng=Random(673)
    s.group(LIDS[4])
    for side in [-1,1]:
        vs=[];fs=[];n=39
        for j in range(37):
            f=j/36
            front=-186.037+6.723*f
            for i in range(n):
                u=i/(n-1)
                v=front+u*(-165.238-front)
                w=6.38+(1-f)*5.51+1.132*sin(.74*v+f*5.71)+.573*cos(i*.51+f*9.77)+rng.uniform(-.213,.213)
                h=11.418+(H-11.762)*f+.192*sin(i*.976+j*.842)
                vs.append((side*w,v,h))
                if i*j:
                    p=j*n+i
                    face=(p-n-1,p-n,p,p-1)
                    fs.append(face if side==1 else face[::-1])
        s.mesh('主脊外侧',vs,fs,'chalk',smooth=True)
    v=[];f=[];n=42
    for j in range(49):
        t=j/48
        for i in range(n):
            a=i/(n-1)
            width=8.74+(1-t)*4.72
            x=(2*a-1)*width
            y=-185.842+7.872*t+2.387*(2*a-1)**2+1.31*cos(.63*x+5.84*t)+.78*cos(1.278*x+7.15*t)+rng.uniform(-.296,.296)
            z=11.235+(H-11.671)*t+.139*sin(i*.413+j*.796)
            v.append((x,y,z))
            if i*j:
                p=j*n+i
                f.append((p-n-1,p-n,p,p-1))
    s.mesh('主脊南壁',v,f,'chalk',smooth=True)
    for j in range(17):
        y=-178.1+j*.649
        w=8.012+.473*sin(j*.559)
        s.box('岩脊内核',(0,y,.5*(H+11.334)),(w*2,.91,H-11.847),'bedrock',.05)
    for side in [-1,1]:
        for i in range(4):
            mid=-(R[i+2]+MID)
            rear=mid+5.199
            front=mid+26.753 if i<3 else -45.082
            if front<=rear:continue
            v=[];faces=[];n=32
            for j in range(25):
                t=j/24
                for l in range(n):
                    y=rear+(front-rear)*(l/(n-1))
                    w=6.79+.0484*(y+178)+.754*cos(.388*y+t*3.47)+1.072*sin(.946*y+t*4.972)+rng.uniform(-.334,.334)
                    h=Z[2+i]-.181+t*(H-Z[2+i]-.157)+.231*cos(.42*l+t*15.23)
                    v.append((side*w,y,h))
                    if l*j:
                        p=j*n+l
                        face=(p-n-1,p-n,p,p-1)
                        faces.append(face if side>0 else face[::-1])
            s.mesh('层侧白岩',v,faces,'chalk',smooth=True)


def orchard(s):
    s.group('街畔 · 灰陶盆、油橄榄和窄冠柏')
    rng=Random(7419)
    ru=rng.uniform
    k=Kit(s,'行道柏 · 树杈与陶盆')
    detail=Kit(s,'枝梢')
    def topiary(u,v,z,h,t,planter=True):
        b=.546 if planter else .038
        leaf='forest' if t%3 else 'olive'
        k.rod((u,v,z-.095),(u,v,z+h*.883),.104 if planter else .186,'bark',8,.047)
        if planter:
            for lo,hi,a,c,mat in [(-.054,.108,.359,.416,'terra'),(.087,.508,.381,.473,'umber'),
                                 (.48,.567,.515,.515,'terra'),(.543,.574,.463,.463,'soil')]:
                k.rod((u,v,z+lo),(u,v,z+hi),a,mat,12,c)
        slant=ru(-.127,.127)
        radius=ru(.476,.739) if planter else ru(.749,.936)
        base=z+b+.407
        length=h-b-.41
        pts=[]
        n=12
        for j in range(13):
            f=j/12
            for a in loop(n):
                r=radius*(.343+.73*sin(pi*f**.741)**.662)*(1-.311*f) if j<12 else .026
                r*=ru(.76,1.184)
                pts.append((u+r*cos(a)+f*slant,v+r*sin(a),base+length*f+ru(-.125,.124)))
        k.poly(leaf,pts,sides(n,13))
        stone.pine_sprays(detail,u,v,base,radius,length,slant,round(u*292+v*192))
        for j in range(12):
            a=j*2.399
            f=ru(.096,.786)
            r=radius*ru(.79,1.28)*(1-.44*f)
            center=(u+f*slant+r*cos(a)*.81,v+r*sin(a)*.81,base+f*length)
            low=(u+f*slant+r*cos(a)*.521,v+r*sin(a)*.521,base+f*length-.063)
            high=(u+f*slant+r*cos(a),v+r*sin(a),base+f*length+ru(.18,.296)*length)
            # A terminal shoot has several tufted sprays at its tip.
            m=leaf if j%3 else 'sunolive'
            k.rod(low,center,.112,m,6,.181)
            k.rod(center,high,r*.477,m,7,.032)
            for j1 in range(6):
                x,y,w=high
                ang=a+ru(-1.072,1.072)
                pt=Vector((x+ru(-.14,.14),y+ru(-.14,.14),w-ru(.074,.576)))
                up=pt+Vector((cos(ang)*.164,sin(ang)*.164,ru(.134,.34)))
                ran=Vector((-sin(ang),cos(ang),0))*ru(.043,.123)
                detail.poly(m,[pt,pt+ran+Vector((0,0,.12)),up,pt-ran+Vector((0,0,.107))],[(0,1,2),(2,3,0)])
    # Place each planter in a gap between the houses. No pot is on a threshold.
    for i in range(6):
        rr=R[i]-12.242
        z=Z[i]
        n=round(pi*(R[i]-7.417)/11.236)
        for j in range(1,n):
            a=-pi/2+pi*j/n
            if abs(a-A[i])*rr<15.721 or i and abs(rr*sin(a))<22.171 or i==0 and -.21<a<.485:continue
            if j%7==4:continue
            u,v,_=xyz(rr,a,z)
            topiary(u,v,z,ru(3.122,6.71)+.891*(j%4==2),i+j)
    for j in range(4):
        u,v,_=xyz(228.451,.225+j*.046,0)
        topiary(u,v,0,ru(3.562,5.684),j)
    for j,(u,v) in enumerate([(5.648,-216.798),(-38.93,-212.971),(-32.47,-213.322)]):
        topiary(u,v,-.056,6.93+j*.28,j,False)
    for d in [-1,1]:
        for j in range(4):
            topiary(d*(11.067+j*1.918),-33.074,H+.027,ru(2.319,4.414),j+d,False)
        for j in range(6):
            topiary(d*27.714,(-13.58 if j==0 else -9+j*7.93),H+.027,ru(4.472,8.631),j+d)
    k.finish()
    detail.finish(0,True)
    # Grass borders, shrubs and bright flowering shoots around the white tree.
    s.group('卫城 · 花木与草缘')
    pts=[]
    for sign in [-1,1]:
        for j in range(362):
            pts.append((sign*ru(9.42,18.63),ru(-36.248,-25.947),H-.011))
    s.tufts('细草',pts,'grass',.226,7,(.061,.057))
    brush(s,[(d*(10.218+j*.937),-26.161,ru(.323,.734)) for j in range(9) for d in [-1,1]],
          lambda x,y:H+.015,'olive','短篱')
    # Ascending arcades below the first ramp, including the inward curve visible at eye height.
    k=Kit(s,'首坡的拱肩')
    for j in range(9,24):
        a=.15223+(j+.5)*.01132
        if a>.42:continue
        z=(a-.15223)*11.52/(.439-.15223)
        r=218.275
        p,q,_=xyz(r,a,0)
        if z<3.391:continue
        opening(k,p,q,-.071,a,1.949,1.529,.366,z-.107,'pumice','lune',.257,9)
        k.box(xyz(r-.183,a,z*.5-.32),(2.43,.116,z-.176),'ashlar',a)
    k.finish(.011)


def interiors(s):
    from settlement import books
    # Household elements are freestanding and keep the tested route and central table clear.
    s.group('起居 · 床褥、书架与灯具')
    x,y=HOME,HY
    z=.058
    books(s,(x+2.085,y+3.781),(x+4.107,y+3.781),z,5,.398)
    k=Kit(s,'居室 · 退台细线与织物')
    for h in [.173,3.241,3.366]:
        for v in [y+3.882]:
            k.box((x,v,h),(9.115,.138,.072),'cedar')
    for u in [-1.612,.72]:
        k.box((x+u,y+3.834,z+1.672),(.105,.107,3.122),'wood')
    # Framed handwoven hanging behind the bed.
    for j in range(21):
        u=x-.446+(j-10)*.108
        v=y+3.744+.031*cos(j*1.453)
        k.box((u,v,z+2.377),(.113,.032,1.573),'bluecloth' if j not in [0,2,18,20] else 'ivory')
        for a in [-1,1]:
            k.box((u,v-.027,z+2.336+a*.044*(10-abs(j-10))),(.119,.037,.066),'ivory')
            k.box((u,v-.018,z+2.374+a*.666),(.116,.029,.063),'sandwood')
    k.rod((x-1.877,y+3.708,z+3.152),(x+.892,y+3.708,z+3.152),.068,'wood')
    # Sheet and turned-down blanket strips, with a closed travelling trunk on the north wall.
    k.box((x-.446,y+2.337,z+.66),(1.862,.098,.016),'ivory')
    k.box((x-.446,y+2.214,z+.66),(1.862,.063,.019),'ivory')
    k.box((x-3.051,y+2.581,z+.358),(1.703,.869,.712),'cedar')
    k.box((x-3.051,y+2.581,z+.773),(1.751,.917,.153),'wood')
    for d in [-1,1]:
        k.box((x-3.051+d*.594,y+2.581,z+.433),(.095,.934,.799),'iron')
    k.finish(.007)
    oil_lamp(s,x-.163,y-.616,.897,1.05)
    basket(s,x+3.648,y-2.771,z,.434,.521)
    s.group('长厅 · 青石嵌饰、侧席与墙龛')
    z=H+.031
    x=HA
    k=Kit(s,'长厅 · 嵌铜线与地坪')
    # Repeated diamond and star bands outside the main longitudinal route.
    for side in [-1,1]:
        for j in range(14):
            u=x+side*3.943;v=3.896+j*1.724
            for dx,dy in [(1,1),(-1,-1),(-1,1),(1,-1)]:
                k.beam((u+dx*.211,v,z+.019),(u,v+dy*.636,z+.019),.092,.037,'storm')
            k.box((u,v,z+.028),(.211,.211,.031),'bronze',.7854)
        for j in range(5):
            v=5.467+j*5.229
            for p in [0,1]:
                u=x+side*(8.017+p*2.443)
                k.box((u,v,z+.519),(.684,3.726,.133),'cedar')
                k.box((u+side*.323,v,z+.936),(.158,3.746,.693),'wood')
                k.box((u+side*.323,v,z+1.311),(.214,3.824,.119),'gilt')
                for d in [-1,1]:
                    k.box((u,v+d*1.513,z+.262),(.529,.197,.535),'wood')
                    k.box((u,v+d*1.719,z+.755),(.674,.146,.583),'cedar')
        for i in range(5):
            u=x+side*(5.167+i*2.339)
            k.box((u,35.011,z+7.163),(1.817,.487,14.327),'pumice' if i%2 else 'lune')
            k.box((u,34.71,z+7.494),(1.388,.168,11.449),'bluegrey')
            for sign in [-1,1]:
                k.box((u+sign*.673,34.567,z+7.494),(.077,.144,11.449),'bronze')
            for h in [1.886,13.113]:
                k.box((u,34.576,z+h),(1.373,.141,.094),'gilt')
    for i in range(51):
        u=(i-25)*.149
        hg=5.371+sqrt(max(0,3.979**2-u*u))
        k.box((x+u,34.783,z+hg*.5),(.161,.138,hg),'storm' if i%5 else 'bluegrey')
    for i in range(24):
        t=tau*i/24
        h=3.019 if i%4==0 else 1.917 if not i%2 else 1.631
        def pt(a,r,q=0.):return (x+r*cos(a),34.559+q,z+5.39+r*sin(a))
        k.poly('gilt' if i%2 else 'bronze',[pt(t-.113,.384),pt(t,h),pt(t+.113,.384),pt(t+.014,.121,-.097)],
               [(0,1,2),(0,2,3),(0,3,1),(1,3,2)])
    k.rod((x,34.628,z+5.384),(x,34.459,z+5.384),.463,'gilt',24,.324)
    k.finish(.009)
    # Both orders are freestanding. They frame the entrance on reverse angles.
    for u in [-1,1]:
        for j in range(3):
            v=6.562+j*10.325
            ring_wall(s,'花盆沿',x+u*13.447,v,.741,z+.624,.139,.122,0,tau,'lune',19)
            s.post('陶盆',x+u*13.447,v,z,z+.651,.679,'terra',n=18)
    brush(s,[(x+d*13.447,6.562+j*10.325,1.043) for j in range(3) for d in [-1,1]],
          lambda x,y:z+.593,'olive','高窗下的月桂')
    # A safety rail around the stairwell, clear of the final landing.
    s.group('钟室 · 钟舌与扶栏')
    top=H+45.312
    s.post('钟舌',TX,TY,top+2.374,top+3.367,.146,'iron',n=12)
    s.rock('钟舌端',(TX,TY,top+2.356),(.204,.204,.28),'bronze',12,.073)
    for zz,r in [(2.973,1.396),(3.034,1.439),(3.448,1.114),(4.16,.873)]:
        s.hoop('铸铜细棱',(TX,TY,top+zz),r-.042,r,.067,'gilt')
    k=Kit(s,'钟室 · 内梯手栏')
    for j in range(6):
        y=TY-.336+j*.657
        k.rod((TX+.096,y,top),(TX+.096,y,top+1.042),.052,'bronze')
    k.rod((TX+.096,TY-.336,top+1.04),(TX+.096,TY+2.948,top+1.04),.077,'wood')
    k.finish()


def build(s:Stage):
    pigments()
    RECIPES.update({
        'street26':('槌凿铺路石','6e6a63','c1b8a5',.593,.754,0,.029),
        'kerb26':('推车道缘石','999083','d7cdbc',.38,.823,0,.022),
        'saffron':('赭黄粗布','835627','d6a44a',.318,.884,0,.013),
        'canopy':('灰绿篷布','2a4441','68948b',.318,.847,0,.011),
        'auburn':('绛红织物','5e241f','ba5e41',.211,.888,0,.011),
        'sunolive':('受光柏叶','36492b','778650',.211,.943,0,.017),
        'olive':('油橄榄叶','273b22','658246',.262,.958,0,.017),
        'heather':('石南花','522f4d','b38ca0',.346,.731,0,.004),
        'lune':('淡灰石','9f9d8f','e9e8de',.769,.843,0,.018),
        'pumice':('浅灰地石','827e72','b9baa8',.871,.827,0,.021),
        'lightlime':('石灰浆','a8a192','e8e6d6',.662,.773,0,.012),
        'greyroof':('浅灰瓦','4b4f51','818585',.463,.653,0,.024),
        'bluegrey':('淡青砖瓦','39484d','6a757a',.599,.68,0,.026),
        'bleach':('枯枝','746e62','c8c2ac',.237,.931,0,.02),
        'terra':('赭石砖','824c35','bf8358',.316,.777,0,.016),
        'marl':('城外土路','695e4b','c3aa80',1.75,.921,0,.029),
        'pasture':('春草','2b4026','8e8546',9.48,.946,0,.087),
        'meadow':('池边草','224129','708248',.84,.885,0,.037),
        'highrock':('高崖','414546','777b75',6.162,.903,0,.127),
        'bedrock':('山体片岩','3b3e3a','8e8e7e',4.14,.946,0,.153),
        'ridgeblue':('远峰','546169','a8b3b1',14.76,.933,0,.127),
        'chalk':('浅白崖','727366','b6af9b',1.621,.909,0,.111)})
    apron(s);grade(s)
    entrances=[gate(s,i) for i in range(7)]
    roads=[ramp(s,i) for i in range(6)]
    watch=sentry(s)
    outworks(s)
    lanes=[stone.gallery(s,i+1,Z[i],R[i+1],first,last,count,xyz,arc_path,opening,LIDS[-1])
           for i,first,last,count in [(1,.138,.384,10),(3,.167,.551,10)]]
    buildings,amount=town(s)
    ridge26.terraces(s,xyz,R,Z,A)
    market(s);dwelling(s)
    spine(s)
    steps=keep(s)
    tower=bell(s)
    promontory(s);orchard(s);interiors(s)
    flight=court26.precinct(s,opening,leaves_open)
    striations(s,{'旷野石','山脊崩岩','岩脊片石','后墙山石'},.082)
    finish(s,'summit')
    finish_land(s)
    from surfaces import sky
    sky(s,'b6d0d9','6592ae')
    s.daylight((6.493,-4.176,4.367),4.38,.558,'ffeecc','bedcf7',3.357)
    survey(s,entrances,roads,steps,watch,tower,buildings,amount,flight,lanes)

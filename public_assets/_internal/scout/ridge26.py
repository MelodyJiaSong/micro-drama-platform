"""七环白城 · 城外向山面、后窗、坡门和街坊林木。"""
from math import cos, sin, pi, tau, exp
from mathutils import Vector
from mathutils.noise import noise
from random import Random
from blocks import sides, loop
from settlement import Kit, station
from carving26 import tendrils


def rear(k,at,angle,z,a,b,h,wall,base,i,opening):
    """Keep the 1.23 m loft well and the bench tops clear. Both floors have daylight."""
    tiers=[(0,base)] if h==base else [(0,base),(base,h)]
    def block(u,dy,v,w,t,H,token):
        k.box(at(u,b+dy,z+v),(w,t,H),token,angle)
    for j,(floor,head) in enumerate(tiers):
        sill=floor+(1.158 if j==0 else 1.091)
        span=1.169 if j else .993
        jamb=.186
        rise=1.052 if j else .973
        gap=span*.5+jamb
        xs=[-.563*a,.566*a]
        if j==0 and i%5 in (0,2,4):xs=[xs[(i//5)%2]]
        prev=-a
        block(0,0,(floor+sill)*.5,2*a,.472,sill-floor,wall)
        for u in xs:
            block((prev+u-gap)*.5,0,(sill+head)*.5,u-gap-prev,.472,head-sill,wall)
            x,y,_=at(u,b,0)
            opening(k,x,y,z+sill,angle,span,rise,.473,head-sill,wall,'shell',jamb,7)
            block(u,.098,sill-.056,span+.578,.837,.182,'pumice')
            block(u,.19,sill+.329,span,.037,.054,'iron')
            for sign in [-1,1]:
                v=u+sign*.208
                block(v,.19,sill+rise*.669,.041,.042,1.369,'iron')
                if j and (i%4 or u>0):
                    c=u+sign*(gap+.253)
                    block(c,.367,sill+rise*.526,.504,.083,rise*1.063,'cedar' if i%3 else 'storm')
                    for t in [.134,.857]:
                        block(c,.422,sill+t*rise,.497,.046,.068,'iron')
            prev=u+gap
        block((a+prev)*.5,0,(sill+head)*.5,a-prev,.472,head-sill,wall)
    if len(tiers)>1:
        block(0,.204,base,2*a,.328,.176,'lune')
    block(0,.238,h-.317,2*a+.331,.308,.209,'pumice')
    for j in range(8):
        block(a*(2*j-7)*.133,.349,h-.137,.219,.591,.293,'wood')


def shadow_tree(k,x,y,z,h,rng,kind=0):
    # Clustered, skewed crowns on high and low ground. Trunks reach into the rock.
    rand=rng.uniform
    drift=rand(-.084,.084)
    k.rod((x,y,z-h*.31),(x+h*drift,y,z+h*.823),.027*h,'bark',6,.009*h)
    n=8
    for p in range(3 if kind else 5):
        bearing=p*2.398
        offset=(rand(.032,.096) if kind else rand(.083,.184))*h if p else 0
        u=x+cos(bearing)*offset
        v=y+sin(bearing)*offset
        bottom=rand(.128,.28) if kind else rand(.273,.46)
        top=rand(.682,.954) if p else 1.
        width=rand(.078,.126) if kind else rand(.155,.255)
        k.rod((x,y,z+h*.18),(u+drift*h*.83,v,z+h*top*.787),.019*h,'bark',5,.006*h)
        verts=[]
        for m in range(6):
            t=m/5
            a=bottom+(top-bottom)*t
            for l in loop(n):
                d=width*h*(.083+.921*sin(pi*t**.718)**.721)*rand(.649,1.293)
                verts.append((u+h*drift*a+cos(l)*d,v+sin(l)*d,z+h*(a+rand(-.043,.049))))
        k.poly(rng.choice(['forest','olive','forest','olive','sunolive']),verts,sides(n,6))


def terraces(s,xyz,R,Z,A):
    # Occasional groups break the distant roofline. The narrow strip behind the houses
    # excludes gates, the spur, the first wall walk, the court and the market.
    s.group('环城绿荫 · 后巷与石脊')
    k=Kit(s,'街树与树池')
    rng=Random(32067)
    for i in range(1,6):
        z=Z[i]
        n=round(pi*(R[i]-7.417)/11.236)
        for j in range(1,n):
            a=-pi/2+pi*j/n
            r=R[i]-2.338
            if abs(a-A[i])*r<17.813 or abs(r*sin(a))<20.614:continue
            if rng.random()>.68:continue
            x,y,_=xyz(r,a,z)
            tall=rng.random()>.33
            h=rng.uniform(7.783,13.892) if tall else rng.uniform(5.991,8.715)
            k.box((x,y,z+.154),(1.402,1.262,.472),'shell',a)
            k.box((x,y,z+.394),(1.241,1.127,.12),'soil',a)
            shadow_tree(k,x,y,z+.234,h,rng,tall)
    for d in (-1,1):
        for i in range(9):
            x=d*rng.uniform(34,199)
            y=rng.uniform(41.97,48.184)
            q=next((m for m in range(5,-1,-1) if R[m]-3>abs(x)),0)
            if abs(x)<51.28 or 174<x<203:continue
            shadow_tree(k,x,y,Z[q],rng.uniform(7.481,15.73),rng,1)
    k.finish()


def rock_forest(s,v,n):
    rng=Random(7679)
    k=Kit(s,'崖林 · 远景树丛')
    fine=Kit(s,'崖林 · 林缘灌丛')
    # Use the same vertices as the first ridge, including its faults, for root placement.
    for j in range(1,43):
        for i in range(2,n-1):
            x,y,z=v[j*n+i]
            if abs(x)>497 or z<4.71 or y<60.5:continue
            f=noise(Vector((.027*x,.029*y,.053*z)),noise_basis='PERLIN_ORIGINAL')
            if f<-.086+.294*(j/43)**2 or rng.random()>.539:continue
            h=rng.uniform(4.011,11.219)*(1.18-.51*j/43)
            shadow_tree(k if i%4==j%4 else fine,x,y,z-.179*h,h,rng,1)
    for i in range(1160):
        j=rng.randrange(4,24)
        x,y,z=v[j*n+rng.randrange(20,n-21)]
        if z<1.715 or y<64.381 or x>509 or x<-518:continue
        if x>144 and x<234:
            # The quiet room is tucked directly below these trees.
            h=rng.uniform(9.137,18.32)
        elif rng.random()>.34:continue
        else:h=rng.uniform(4.89,9.234)
        shadow_tree(fine,x,y,z-.117*h,h,rng,i%3==1)
    k.finish()
    fine.finish(0,True)


def near_mountain(s):
    # Long tilted overthrusts, with a distinct profile to each band. Several
    # different wavelengths keep the distant silhouettes from marching in rows.
    def rough(x,y,z):
        return noise(Vector((x,y,z)),noise_basis='PERLIN_ORIGINAL')
    def crest(x,q):
        u=x+42.883*q
        mass=(.914*exp(-((u+136)/174)**2)+.713*exp(-((u-83)/136)**2)+
             .673*exp(-((u+384)/121)**2)+.521*exp(-((u-345)/145)**2))
        v=1.+.147*rough(.0143*u,3.63,q*2.37)+.068*rough(.0476*u,2.35,q+.556)
        return (37+(107+78*q)*mass)*v
    for band in [0,1,2]:
        v=[];faces=[];n=516
        rng=Random(5921+band)
        for j in range(57):
            t=j/56
            f=min(1,t/.873)
            for i in range(n):
                x=-732+1464*i/(n-1)
                u=x+44*band-28*t
                r=rough(.0219*u,6.513*t,4.579*band)
                q=rough(.0583*u,13.297*t,1.314*band+.88)
                g=rough(.132*u,27.196*t,3.528*band+.79)
                xx=x+3.27*r+1.624*q+.873*g+rng.uniform(-.68,.68)
                y=54+band*123+(151+band*27)*t**1.236
                y+=18.73*r+9.271*q+3.634*g+rng.uniform(-1.34,1.34)
                z=-9+crest(x,band)*(f-.183*max(0,t-.873)/.127)
                z+=6.438*r+3.854*q+1.477*g+rng.uniform(-.938,.929)
                v.append((xx,max(47.139,y),z))
                if i*j:
                    p=j*n+i
                    faces.append((p-n-1,p-n,p,p-1))
        s.mesh('背山断崖',v,faces,['bedrock','highrock','ridgeblue'][band],smooth=True)
        if not band:rock_forest(s,v,n)


def high_arcade(s,k,xyz,opening,i,r,a,end,z,h):
    """Wall-side arches extend over the cantilevered edge, leaving the turning apron open."""
    vine=Kit(s,'过街券 · 垂藤')
    shrub=Kit(s,'内侧台面柏树')
    rng=Random(892+i)
    t=(end-a)/(13 if i==5 else 16)
    for j in range((13 if i==5 else 16)-2):
        angle=a+(j+.5)*t
        x,y,_=xyz(r-3.673,angle,z)
        at=station(x,y,angle)
        step=(h-z)*t/(end-a)
        floor=z+j*step-.386
        w=abs(t)*(r-3.674)
        top=max(5.539+floor,h+1.291)
        crown=top-floor
        # Tie the arcade to the wall with the same rise and open alternate upper bays.
        width=w-1.18
        rise=crown-width*.5-1.028
        opening(k,x,y,floor,angle,width,rise,.721,crown,'lune','shell',.594,12)
        for d in (-1,1):
            k.box(at(d*(w*.5-.299),-.037,floor+rise*.493),
                  (.492,.908,rise*1.073),'pearl',angle)
            k.box(at(d*(w*.5-.299),0,floor+rise),(.684,1.106,.271),'shell',angle)
        if j%4!=2:
            k.box(at(0,1.281,(floor+top-.447)*.5),
                  (w-.151,.517,top-floor-.447),'pumice',angle)
        for delta,depth,tall,tone in [(-.331,1.085,.172,'pumice'),(-.142,1.163,.211,'shell')]:
            k.box(at(0,0,top+delta),(w+.051,depth,tall),tone,angle)
        k.box(at(0,1.099,top-.297),(w-.039,2.308,.556),'lune',angle)
        k.box(at(0,.221,top+.062),(w,.779,.203),'shell',angle)
        if i in (2,5) or (j+i)%3==0:
            tendrils(vine,at,-.577,top+.037,452+i*44+j,1.699,rng.uniform(1.77,4.013))
        if (j-i)%3==0:
            x,y,_=at(.173,1.047,top)
            k.box(at(.173,1.09,top+.058),(1.419,1.204,.224),'soil',angle)
            shadow_tree(shrub,x,y,top+.041,rng.uniform(2.768,5.193),rng,1)
        if j in (5,9,11):
            k.box(at(0,-.189,floor+1.245),(width+.153,1.095,1.946),'shell',angle)
            k.box(at(0,-.188,floor+2.204),(width+.261,1.215,.164),'pumice',angle)
            k.box(at(0,-.214,floor+2.287),(width-.139,.736,.119),'soil',angle)
            for l in [-1,0,1]:
                x,y,_=at(l*.489,-.161,0)
                shadow_tree(shrub,x,y,floor+2.251,rng.uniform(.54,1.518),rng,0)
    vine.finish(0,True)
    shrub.finish()

"""金穗丘城。环形木栅、南门双哨、马圈与居所、山顶金穗厅在一套坡面上。"""
from math import pi, tau, sin, cos, atan2, hypot, sqrt, ceil
from mathutils import Vector
from blocks import Stage, sides, loop
from dressing import lathe, crock, table, oil_lamp, sack, basket, boarding, coals
from settlement import Kit, station, pigments, surface, stairs, bed
from palette import RECIPES, material, rgb
from surfaces import finish, brush
from landscape import striations

Z1=3.24
Z2=6.12
ZM=9.18
Z=12.24
R=57
LIDS=['揭顶 · 哨楼','揭顶 · 街坊','揭顶 · 西宅','揭顶 · 马廊','揭顶 · 长厅与南廊']
SLOPE=[(-81,0),(-33,0),(-20,Z1),(-8,Z1),(6,Z2),(11,Z2),(17,ZM),(19,ZM),(25,Z),(62,Z)]
ROAD=[(0,y,z) for y,z in SLOPE[:6]]
HOMES=[
 # Across-slope cottages facing the lanes. No units on the two steep rises.
 (-26,-39,0,7.3,7.8,.19),(-35.1,-36.45,0,6.39,6.44,.721),
 (-40.1,-14.275,Z1,8.341,8.146,-.109),(-29.35,-14.609,Z1,8.54,8.433,.07),
 (-18.842,-14.184,Z1,7.2,8.69,.064),(-9.923,-14.271,Z1,6.838,7.99,-.126),
 (10.464,-14.057,Z1,7.112,9.37,.039),(20.128,-13.627,Z1,8.3,8.318,-.11),
 (30.311,-14.393,Z1,8.45,8.66,.06),(40.571,-14.152,Z1,7.88,7.855,-.225),
 (-44.183,3.745,Z2,8.34,7.83,.424),(-31.683,5.184,Z2,8.36,8.27,.079),
 (-20.391,5.307,Z2,9.24,8.589,-.04),(-10.316,5.221,Z2,7.61,8.75,.084),
 (11.132,5.056,Z2,8.386,8.99,-.157),(23.077,4.978,Z2,8.84,8.518,-.043),
 (34.483,4.053,Z2,9.113,8.966,.223),(45.391,4.014,Z2,7.342,7.619,-.112),
 (-41.436,18.211,ZM,8.26,7.896,.559),(-29.283,17.656,ZM,8.592,8.075,.208),
 (-17.842,17.568,ZM,9.254,8.728,-.068),(16.715,17.794,ZM,8.31,8.86,.049),
 (29.452,17.995,ZM,9.23,8.41,-.277),(41.117,17.626,ZM,8.444,8.376,-.388),
 (-35.311,32.682,Z,7.54,8.025,.794),(-23.146,32.877,Z,8.55,9.35,.37),
 (24.392,33.216,Z,8.25,10.57,-.515),(35.697,32.278,Z,7.453,8.712,-.855),
 (-20.143,44.374,Z,7.524,8.514,.929),(20.375,44.184,Z,7.332,8.425,-1.01)]


def level(y):
    for (a,v),(b,w) in zip(SLOPE,SLOPE[1:]):
        if y<=b:return v+(w-v)*(y-a)/(b-a)
    return Z


def base(x,y):
    # Plateau under the houses, smoothed in the streets. Keep the surveyed route continuous.
    r=hypot(x,y)
    q=level(y)
    if -22.72<y<-8 and abs(x)>5.33:q=Z1
    if -2.854<y<11 and abs(x)>5.21:q=Z2
    if 10.01<y<23.63 and abs(x)>7.1:q=ZM
    if y<-30.5 and abs(x)>7.5:q=0
    if r<57.54:
        # Blend the edge streets into a broad rampart. Keep the last two metres level under the stockade.
        u=max(0,min(1,(r-52.7)/3.95))
        return q*(1-u)+level(y)*u-.074
    u=max(0.,min(1.,(r-57.54)/26.4))
    land=-4.46-1.879*sin(x/46)*sin(y/39)+.32*cos((x-y)*.123)
    z=(q-.074)*(1-u)+land*u-.827*max(0,1-abs(r-61.8)/2.06)
    if y<0 and abs(x)<11.45:
        # Smoothly meet the crown of the causeway at either edge; the ditch passes beneath the bridge.
        t=max(0,min(1,(abs(x)-2.3)/9.15))
        top=-.098+min(0,.102*(y+81))-.945*max(0,1-abs(y+61.8)/2.191)
        z=z*t+top*(1-t)
    return z


def rangeback(s):
    s.group('远景 · 雪岭与盆地')
    from math import exp
    from mathutils.noise import noise
    def nf(a,b,c):return noise(Vector((a,b,c)),noise_basis='PERLIN_ORIGINAL')
    # Compute elevations at actual positions to let the watershed change with range.
    # Rock spurs on the foreground slopes cut across the outline of the main divide.
    for band,r0,span,n,steps,m in [(0,112.,248.,631,46,'fell'),(1,205.,371.,987,59,'range'),
                                    (2,292.,593.,1439,89,'peak'),(3,571.,526.,1153,69,'snowshadow24')]:
        vs=[];fs=[[],[]]
        for i in range(n):
            a=tau*i/n
            c,d=cos(a),sin(a)
            def massif(theta,reach):
                return exp((cos(a-theta)-1)/reach**2)
            if band==3:
                amp=72+123*massif(1.421,.254)+68*massif(2.56,.22)+89*massif(.194,.161)
                amp+=72*massif(-2.099,.291)+39*massif(-.53,.249)
            elif band==2:
                amp=48+114*massif(2.106,.339)+59*massif(1.768,.141)+77*massif(2.921,.208)
                amp+=91*massif(.676,.233)+77*massif(-.56,.326)+53*massif(-1.666,.28)
            elif band:
                amp=24+37*massif(.748,.42)+26*massif(-.044,.192)+36*massif(2.641,.39)
            else:
                amp=11+7.9*massif(1.336,.32)+6*massif(-2.652,.473)
            offset=nf(c*4.765,d*4.765,band*7.331)*.133
            for j in range(steps):
                t=j/(steps-1)
                u=r0+span*t
                x=u*c; y=u*d
                domain=17.738+13.44*band
                u1=x+18.3*nf(x/81,y/81,domain)
                v1=y+24.8*nf(x/103,y/103,domain+2.1)
                # Broad folds, grain of the weathering, and local hollows.
                p=nf(u1/134,v1/164,domain+4.17)
                q=nf(u1/71,v1/93,domain+5.382)
                r=nf(x/41.1,y/32.68,domain+7.172)
                b=nf(x/20.34,y/19.87,domain+9.083)
                d1=nf(x/12.362,y/8.130,domain+1.322)
                fall=exp(-((t-.513-offset)/.253)**2)
                swell=exp(-((t-.351+.72*offset)/.238)**2)
                shoulder=exp(-((t-.742-p*.072)/.127)**2)
                if band>1:
                    # A knife edge can run across contours without extruding an entire cliff.
                    seam=1-abs(.813*p+.77*q+.312*r)
                    mask=max(.0,min(1,(t-.014)/.207,(1.037-t)/.176))
                    high=amp*(.471*fall+.209*swell+.219*shoulder)
                    folds=.862+.312*p+.335*q+.19*r+.094*b+.052*d1+.187*seam*seam
                    z=-14+mask*(high*max(.369,folds)+6.18*r+3.738*b+1.863*d1)
                else:
                    mask=max(.0,min(1,t/.187,(1.-t)/.19))
                    z=-7.9+mask*((amp+6.2)*(.604*fall+.493*swell+.319*shoulder)*
                            max(.317,.916+.64*p+.316*q+.268*r+.091*b)+1.16*b+.524*d1)
                vs.append((x,y,z))
                if j>0:
                    v=i*steps+j-1
                    w=(i+1)%n*steps+j-1
                    snow=band>1 and z>93+11*p-11*r+5*b+4.47*d1
                    fs[int(bool(snow))].append((v,v+1,w+1,w))
        for faces,mat in zip(fs,[m,'snow']):
            if not faces:continue
            inds=sorted(set(i for face in faces for i in face))
            ids={i:j for j,i in enumerate(inds)}
            s.mesh('雪线、高山与缓丘',[vs[i] for i in inds],[tuple(ids[i] for i in fc) for fc in faces],mat,smooth=True)
    s.group('山丘 · 环坡和沟')
    # Cardinal grid shares exact y levels across the full width of the settlement.
    verts=[]
    faces=[]
    line=[*range(-213,-96,5),*range(-95,96),*range(96,214,5)]
    n=len(line)
    for j,y in enumerate(line):
        for i,x in enumerate(line):
            zz=base(x,y)
            fac=.011 if hypot(x,y)<58 or y<0 and abs(x)<8.624 else .098
            verts.append((x,y,zz+s.r(-fac,fac)))
            if i*j:
                p=j*n+i
                faces.append((p-n-1,p-n,p,p-1))
    # Several quieter routes of worn earth roll over the terraces.
    indices=[[],[]]
    for face in faces:
        x,y,z=verts[face[0]]
        inner= (abs(x)<50 and (abs(x)<5.16 and -50<y<10 or
            (y>-49 and y<-33 and -19<x<33) or
            (-2.7<y<10 and abs(x)>34 and sin(x*.68)+cos(y*.85)>1.13) or
            any(abs(y-q)<1.263+.55*sin(.43*x) for q in (-21.23,-1.79,11.379,25.82))))
        indices[int(inner)].append(face)
    for sub,mat in zip(indices,('meadow','loam')):
        used=sorted({i for f in sub for i in f})
        remap={i:j for j,i in enumerate(used)}
        s.mesh('牧草与坡面',[verts[i] for i in used],[tuple(remap[i] for i in f) for f in sub],mat,smooth=True)
    blade=[]
    dry=[]
    for j in range(12954):
        a=s.r(0,tau)
        r=s.r(6,108)
        x,y=r*cos(a),r*sin(a)
        if any(abs(y-q)<1.3 for q in (-21.138,-2.03,11.791,26.47)) or abs(x)<5.217 or (abs(x)<14 and y>11) or 5<x<30 and -49<y<-32:continue
        if y<-32 and -28<x<-5 and (y>-49 or -54<y and -18.42<x<-6):continue
        if any(abs(x-h[0])<h[3]*.57 and abs(y-h[1])<h[4]*.57 for h in HOMES):continue
        (blade if j%3 else dry).append((x,y,base(x,y)-.021))
    s.tufts('细麦草',blade,'straw',.52,9,(-.188,.017))
    s.tufts('背光草',dry,'grass',.551,9,(-.154,.051))
    for i in range(165):
        t=s.r(-pi,pi)
        r=s.r(59,90)
        x,y=r*cos(t),r*sin(t)
        if abs(x)<7.059:continue
        q=s.r(.38,1.952)
        s.rock('坡石',(x,y,base(x,y)),(q,q*.768,q*.529),'stone',7,.265)


def walls(s):
    for band in range(12):
        s.group('城防 · 环栅 %02d'%(band+1))
        k=Kit(s,'高栅与石脚')
        n=1176
        for i in range(98*band,98*(band+1)):
            a=i*tau/n
            x,y=R*cos(a),R*sin(a)
            if abs(x)<7.114 and y<0:continue
            h=level(y)
            H=h+3.232+s.r(-.097,.17)
            mm=s.rnd.choice(('wood','beam','wood','cedar'))
            k.rod((x,y,h+.473),(x,y,H),.161,mm,8,.151)
            k.rod((x,y,H),(x+.004,y+.005,H+.388),.151,mm,8,.016)
            if i%4==0:
                at=station(x,y,a)
                for j in range(4):
                    for g in range(2):
                        k.box(at(0,(g-.5)*.602+(j%2)*.282,h-.408+j*.331),(.889+j*-.058,.601,.328),s.rnd.choice(['stone','ashlar','slab']),a)
                for f in [1.299,2.699]:
                    k.box(at(-.182,0,h+f),(.107,1.264,.17),'wood',a)
                if i%12==0:
                    k.beam(at(-.926,0,h),at(-.18,0,h+2.46),.167,.182,'beam')
        k.finish()
    s.group('城防 · 峡口干沟与入城道')
    s.slab('门外街基',[(6.03,-149,-5.941),(3.37,-126,-4.567),(0,-115,-3.468),(0,-81,0),(0,-64.07,0)],5.79,1.42,'soil')
    s.slab('沟内接马道',[(0,-59.584,.012),(0,-55,.0)],5.791,.824,'soil')
    for x in [-1.539,1.564]:
        s.slab('车辙',[(x,-113,-3.242),(x,-81,.017),(x,-64.373,.016)],.158,.063,'grit')
    s.box('桥东接护',(5.65,-59.048,-.34),(5.448,1.933,1.103),'ashlar')
    s.box('桥西接护',(-5.65,-59.048,-.34),(5.448,1.933,1.103),'ashlar')
    s.slab('过沟平桥',[(0,-64.629,.017),(0,-59.396,.017)],5.633,.503,'stone')
    for d in [-1,1]:
        s.box('沟桥缘石',(d*2.708,-62.034,.227),(.429,5.417,.546),'ashlar')
        for j in range(3):
            s.box('挡墩',(d*2.708,-64.47+2.52*j,.43),(.567,.574,.933),'stone',.029)
    s.slab('城内碎石坡',[(0,-55,0),*ROAD[1:],(0,11,Z2)],6.103,.281,'grit')
    s.slab('马街', [(-22,-47.948,0),(28,-47.948,0)],2.923,.192,'grit')
    s.slab('北行支路',[(-15.214,-48,0),(-15.214,-44.12,0)],2.344,.119,'grit')
    # The east branch crosses the channel on slabs. Short inclined ways feed two upper lanes.
    for z,street,junction,reach in [(Z1,-21.138,-18.87,42.6),(Z2,-2.03,7.159,45.2),(ZM,11.791,17.991,42.5),(Z,26.47,26.47,39.6)]:
        for d in [-1,1]:
            line=[(0,junction,level(junction)+.015),(4.589*d,junction,z+.023)]
            if abs(junction-street)>.35:line.append((5.759*d,street,z+.018))
            if abs(junction-street)>1.9:
                # Cover the outside of both bends with the same retaining stone as the upper stair.
                s.box('横街转角托石',(5.443*d,(street+junction)/2,z-1.576),(2.643,abs(junction-street)+1.29,3.163),'ashlar',.032)
                s.box('横街转角铺面',(5.443*d,(street+junction)/2,z-.006),(2.617,abs(junction-street)+1.28,.087),'grit',.017)
            line.append((reach*d,street,z+.029))
            s.slab('支巷与入户台基',line,1.553,3.171 if z in (Z2,ZM) else .604,'grit')
            if d==1 and z<=Z2:
                s.floor('支巷过渠板',2.851,junction-.839,4.028,junction+.842,z+.057,'slab',.091)
    outside=Kit(s,'路边碎石')
    for i in range(1771):
        y=s.r(-81,10.995)
        x=s.rnd.choice([-1,1])*s.r(.48,2.932)
        g=s.r(.043,.192)
        outside.box((x,y,level(y)+s.r(-.017,-.004)),(g*1.192,.667*g,s.r(.027,.053)),s.rnd.choice(['stone','sand','road','grit']),s.r(-2,2))
    outside.finish(.002)
    # The trough runs to a catch basin east of the gate, with a paved crossing.
    s.slab('暗色渠床',[(3.41,-51,-.029),*[(3.41,y,z-.029) for _,y,z in ROAD[1:]],(3.41,10,Z2-.029)],.62,.134,'wet')
    s.slab('小水流',[(3.41,-51,-.003),*[(3.41,y,z-.003) for _,y,z in ROAD[1:]],(3.41,10,Z2-.003)],.497,.013,'shallows')
    for x in [3.089,3.735]:
        for p,q in [(-51,-49.74),(-46.177,-19.782),(-17.967,6.252),(8.071,10)]:
            u=[p,*[y for y,z in SLOPE if p<y<q],q]
            s.slab('水槽边',[(x,y,level(y)+.136) for y in u],.174,.228,'stone')
    s.floor('过水盖板',2.853,-49.74,4.018,-46.178,.045,'slab',.047)
    for d in [-1,1]:
        s.wall('滴水槽',(3.41+d*.51,-52.314,-.19),(3.41+d*.51,-50.981,-.19),.43,.17,'ashlar')
    s.floor('接水沟',2.911,-52.329,3.908,-50.942,-.016,'shallows')
    s.wall('沟尾',(2.855,-52.412,-.176),(3.988,-52.412,-.176),.411,.169,'stone')


def planks(k,at,a,b,top,bottom,t=.16,tone='wood',gap=.008,step=.212):
    du=b[0]-a[0]
    dv=b[1]-a[1]
    yaw=atan2(dv,du)
    start=at(*a,bottom)
    end=at(*b,bottom)
    heading=atan2(end[1]-start[1],end[0]-start[0])
    n=max(1,round(hypot(du,dv)/step))
    for i in range(n):
        f=(i+.5)/n
        p=at(a[0]+du*f,a[1]+dv*f,(bottom+top)/2)
        k.box(p,(hypot(du,dv)/n-gap,t,top-bottom),tone if i%7 else 'cedar',heading)


def tat(k,at,w,d,z,r,m,grand=False,lite=False):
    # X across, long ridge follows local Y. Woven eaves, six laid courses and raised crossed barges.
    w=w*.5
    d=d*.5
    b=.126 if not grand else .271
    k.beam(at(0,-d-.124,z+r+.12),at(0,d+.124,z+r+.12),2*b,2*b,'cedar' if not grand else 'gilt')
    for i in [-1,1]:
        k.beam(at(w*i,-d,z),at(w*i,d,z),1.3*b,1.7*b,'beam')
        for g in range(6):
            a=g/6
            c=(g+1)/6
            k.beam(at(i*w*(1-a),0,z+r*a+.133),at(i*w*(1-c),0,z+r*c+.214),2*d,.277 if not grand else .47,m)
            k.beam(at(i*w*(1-a),-d,z+r*a+.16),at(i*w*(1-a),d,z+r*a+.16),
                   .098,.26 if not grand else .442,'reed' if not grand else 'straw')
        # Exposed straw laps and the pegs of the binder poles.
        for layer in range(6):
            t=layer/6
            q=z+r*t+.319
            for j in range(9 if lite else 24):
                u=-d+(j+.5)*2*d/(9 if lite else 24)
                a0=t+.006*sin(34.64*u+11*t)
                leng=.31+.32*(.5+.5*cos(2.349*u+9*t))
                k.beam(at(w*i*(1-a0),u,q-.003),at(w*i*(1-t)-i*.217,u+.029*sin(u),q+.007+r*.217/w),
                        .038*leng,.064 if grand else .049,'straw' if j%4==1 else 'reed')
            if not lite:
                k.beam(at(w*i*(1-t),-d,z+r*t+.346),at(w*i*(1-t),d,z+r*t+.346),.039,.062,'sandwood')
        for j in range(4 if lite else 13 if not grand else 27):
            v=d*(2*(j+.5)/(4 if lite else 13 if not grand else 27)-1)
            k.beam(at(w*i,v,z-.089),at(0,v,z+r-.019),b,b*1.2,'beam')
        if not lite:
            for j in range(109 if not grand else 290):
                v=d*(2*(j+.5)/(109 if not grand else 290)-1)
                depth=.061*(2+sin(72*v)+.67*cos(199*v))
                k.beam(at(w*i+i*depth,v,z+.12-depth),at(.019*i,v,z+r+.383),.048,.055,
                        'straw' if j%4 else 'reed')
        for q in [-1,1]:
            u=d*q
            k.beam(at(w*i,u,z+.126),at(0,u,z+r+.37),b*1.423,b*2.14,'wood')
            k.beam(at(w*i,u+q*b*.728,z+.126),at(0,u+q*b*.728,z+r+.369),
                   .042,b*.52,'gilt' if grand else 'sandwood')
            line=[at(-i*b*(.1+9.18*t/9),u+q*b*(.57*i),z+r+.357+b*(5.84*t/9+4.93*(t/9)**3))
                  for t in range(10)]
            k.strip(line,b*1.088,b*2.268,'wood')
            k.rod(line[-2],line[-1],b*.76,'gilt' if grand else 'bronze',9,b*.31)
            if grand:
                for j in range(21):
                    t=(j+.5)/21
                    x=w*i*t
                    p=z+r+.095-(r+.219)*t
                    k.beam(at(x-.108,u+q*b*.779,p-.207),at(x+.108,u+q*b*.779,p+.087),.042,.073,'gilt')


def gable(k,at,u,y,z,h,depth=.142,tone='wood',orn=False):
    k.poly(tone,[at(v,y+t,z+w) for t in [-depth,depth] for v,w in
          [(-u,-.061),(u,-.061),(0,h)]],sides(3))
    d=-1 if y<0 else 1
    for n in range(-7,8):
        v=n*u/8
        a=y+d*(depth+.039)
        k.beam(at(v,a,z-.085),at(v,a,z+h*(1-abs(v)/u)),.11,.12,'beam')
    for sign in [-1,1]:
        k.beam(at(sign*u,y+d*depth,z-.016),at(0,y+d*depth,z+h),.256,.247,'cedar')
    k.beam(at(u,y+d*depth,z),at(-u,y+d*depth,z),.347,.366,'beam')
    if orn:
        for v in [-.041,.0,.041]:
            for f in [-1,1]:
                x=[-u*.841+u*1.682*j/107 for j in range(108)]
                k.strip([at(t,y+d*(depth+.192),z+v+.52+f*.247*sin(t*2.733)) for t in x],.031,.046,'gilt')


def house(s,i,x,y,z,w,d,yaw,near=False):
    a=w/2
    b=d/2
    at=station(x,y,yaw)
    h=3.559 if near else 3.214+.413*sin(i)+(.991 if i in {4,8,11,15,17,20,23,28} else 0.)
    peak=a*(.751+.167*cos(i*1.143))
    s.group('西街 · 檐下住家' if near else '山街 · 第%02d户'%i)
    k=Kit(s,'住家 · 板墙与石脚')
    k.box((x,y,z-.568),(w+.259,d+.268,1.052),'ashlar',yaw)
    k.box((x,y,z-.073),(w+.131,d+.15,.146),'wood',yaw)
    if near:
        boarding(s,x-a+.014,y-b+.026,x+a-.014,y+b-.019,z+.022,.26,4)
    for sign in [-1,1]:
        for j in range(5):
            v=b*(j/2-1)
            k.box(at(sign*a,v,z+h/2),(.261,.258,h+.08),'beam',yaw)
            if j<4:planks(k,at,(a*sign,v),(a*sign,v+b/2),z+h,z+.009,.173)
        k.beam(at(a*sign,-b-.26,z+h-.14),at(a*sign,b+.23,z+h-.14),.341,.316,'beam')
        for xx in [-a,-.919,.919,a]:
            k.box(at(xx,sign*b,z+h/2),(.223,.256,h+.135),'beam',yaw)
        k.box(at(0,sign*b,z+h-.183),(w+.477,.283,.35),'wood',yaw)
        for j in range(2):
            k.box(at(.797*sign*(-1 if j else 1),sign*b-.147,z+.401),(.163,.163,.812),'stone',yaw)
        gable(k,at,a+.093,b*sign,z+h,peak+.191)
    if near:
        planks(k,at,(-a,b),(a,b),z+h,z)
    else:
        # Real back windows. Leave the family-sized back wall solid behind the bed and chest.
        lower=1.344 if i%2 else 1.261
        above=lower+.874
        for lo,hi in [(-a,-.876),(.876,a)]:
            planks(k,at,(lo,b),(hi,b),z+h,z)
        planks(k,at,(-.876,b),(.876,b),z+lower,z)
        planks(k,at,(-.876,b),(.876,b),z+h,z+above)
        for j in range(5):
            u=(j-2)*.411
            k.box(at(u,b,z+lower+.427),(.067,.207,.92),'cedar',yaw)
        for t in [lower,above]:
            k.box(at(0,b+.064,z+t),(2.074,.421,.09),'wood',yaw)
        for sign in [-1,1]:
            k.beam(at(.987*sign,b+.131,z+h-.35),at((a-.28)*sign,b+.129,z+.427),.186,.179,'cedar')
            if i%3:
                planks(k,at,(.963*sign,b+.157),(1.716*sign,b+.157),z+above-.014,z+lower+.018,.08,'cedar')
                for yy in [lower+.124,above-.123]:
                    k.box(at(1.342*sign,b+.208,z+yy),(.804,.047,.072),'iron',yaw)
            for j in range(4):
                for e in range(2):
                    k.box(at(sign*a*(j+.499)/4,b+.006,z-.166+.3*e),(a*.25-.014,.321,.292),
                          'ashlar' if (j+e)%2 else 'ash',yaw)
        # Local posts and pegs support an exposed gable vent relief, visible from the upper square.
        h2=peak*.382
        for u in (-1,0,1):
            k.box(at(u*.284,b+.131,z+h+h2),(.211,.117,h2*.842),'char',yaw)
        for sign in [-1,1]:
            k.beam(at(.772*sign,b+.178,z+h+.091),at(.076*sign,b+.177,z+h+h2*1.637),.114,.11,'sandwood')
            k.beam(at(.841*sign,b+.138,z+h+.064),at(-.003*sign,b+.137,z+h+.057),.139,.112,'cedar')
    planks(k,at,(-a,-b),(-.931,-b),z+h,z)
    planks(k,at,(.937,-b),(1.421,-b),z+h,z)
    planks(k,at,(3.056,-b),(a,-b),z+h,z)
    planks(k,at,(1.421,-b),(3.056,-b),z+.966,z)
    planks(k,at,(1.421,-b),(3.056,-b),z+h,z+2.107)
    planks(k,at,(-.923,-b),(.923,-b),z+h,z+2.343)
    for j in range(4):
        k.box(at(1.421+1.635*j/3,-b,z+1.541),(.086,.174,1.164),'cedar',yaw)
    for t in [.976,2.098]:
        k.box(at(2.241,-b,z+t),(1.922,.321,.119),'wood',yaw)
    for xi in [-1,1]:
        k.beam(at(xi*.898,-b-.126,z+2.276),at(xi*.898,-b-.126,z+.087),.166,.168,'cedar')
    k.box(at(0,-b,z+2.36),(2.277,.256,.226),'wood',yaw)
    k.box(at(0,-b-.261,z-.083),(2.206,.746,.22),'stone',yaw)
    for j in range(3):
        k.beam(at(-a+.161,-b-.132,z+.287+j*.227),at(-1.054,-b-.132,z+.287+j*.227),.132,.207,'beam')
    # Split shingles on the cornice and pegged corner joints.
    for j in range(14):
        u=a*(2*(j+.5)/14-1)
        k.box(at(u,-b-.351,z+h-.231),(.091,.431,.163),'cedar',yaw)
        k.rod(at(u,-b-.556,z+h-.232),at(u,-b-.579,z+h-.232),.031,'bronze',6)
    if near or i%3==0:
        # Timber door parked along the left cheek.
        planks(k,at,(-.931,-b+.107),(-.931,-b+1.734),z+2.249,z+.065,.093,'cedar')
        for t in [.395,1.78]:
            k.box(at(-.861,-b+.938,z+t),(.038,1.527,.116),'iron',yaw)
    else:
        planks(k,at,(-.856,-b),(.856,-b),z+2.251,z+.037,.122,'cedar')
        for t in [.395,1.78]:
            k.box(at(0,-b-.076,z+t),(1.567,.043,.119),'iron',yaw)
    k.box(at(2.194,-b-.432,z+.514),(1.643,.454,.133),'wood',yaw)
    for v in [1.57,2.836]:k.box(at(v,-b-.432,z+.233),(.132,.39,.51),'beam',yaw)
    if not near:
        k.box(at(-a+1.121,b-1.584,z+.219),(1.62,2.313,.424),'wood',yaw)
        k.box(at(-a+1.121,b-1.584,z+.482),(1.455,2.114,.156),'bluecloth',yaw)
        k.box(at(2.104,-b+1.227,z+.77),(1.81,1.302,.106),'wood',yaw)
        for x0 in [1.32,2.875]:
            for v in [.76,1.672]:k.box(at(x0,-b+v,z+.368),(.126,.126,.744),'wood',yaw)
        if i%3:
            k.box(at(0,b-.642,z+.378),(1.94,.886,.741),'cedar',yaw)
    k.finish(.009 if near else 0)
    if near:
        v=y-b
        bed(s,x-a+1.295,v+3.943,z+.021,1.718,2.539,'wood','bookred')
        table(s,'进门木桌',x+2.528,v+1.387,z+.022,1.692,1.158,.772,'cedar')
        crock(s,x+2.512,v+1.343,z+.808,.213,'umber')
        crock(s,x+2.817,v+1.092,z+.806,.109,'bluecloth')
        oil_lamp(s,x+1.938,v+1.691,z+.801)
        table(s,'矮凳',x+2.723,v+2.219,z+.02,1.329,.344,.464)
        table(s,'衣柜',x+2.534,v+7.918,z+.023,2.429,.931,1.556,'wood',True)
        for j in range(3):
            s.box('衣柜板',(x+2.534,v+7.483,z+.383+.414*j),(2.171,.152,.382),'cedar')
            s.hoop('抽拉铜环',(x+2.534,v+7.391,z+.344+.414*j),.061,.078,.027,'bronze','Y',14)
        for i in range(4):
            sack(s,x+3.425,v+4.266+.525*i,z+.023,.21,.537+.086*i)
        s.lamp('窗边反光',(x+2.31,v+.184,z+1.86),127,'fff3dc',1.46,(x+.12,v+2.483,z+.698))
        s.lamp('槛内补光',(x+.137,v+1.383,z+2.211),156,'ffe1bd',1.334,(x-2.488,v+3.423,z+.752))
        s.lamp('壁面漫反射',(x+.891,v+5.713,z+2.84),138,'ffe2c0',2.664)
        basket(s,x+3.361,v+.485,z+.025,.298,.486)
    s.group(LIDS[2] if near else LIDS[1])
    k=Kit(s,'茅顶与交叉护木 · %02d'%i)
    tat(k,at,w+.951,d+1.05,z+h-.117,peak+.349,('pale','silverreed','pale','weave','peat','silverreed','weave','pale','pale','peat','weave')[i%11], False,not near)
    # A second ridge vent or stone flue on dwellings with an internal cooking hearth.
    if not near:
        # Two eave courses and raised lashings vary by roof without moving a doorway.
        r=peak+.349
        for sd in [-1,1]:
            for j in range(11):
                v=(b+.47)*(j/5-1)
                if not j%2:
                    k.beam(at(sd*(a+.484),v,z+h+.283),at(0,v,z+h+r+.312),.091,.092,'sandwood' if i%2 else 'weave')
                k.rod(at(sd*(a+.427),v,z+h+.09),at(sd*(a+.577),v,z+h-.046),.04,'straw',6)
            for j in range(3):
                f=.17+.269*j
                k.rod(at(sd*(a+.48)*(1-f),-b-.545,z+h+r*f+.237),
                      at(sd*(a+.48)*(1-f),b+.545,z+h+r*f+.237),.058,'cedar' if i%3 else 'reed',7)
    if not near and i%5 in (0,1,2):
        u=a*(.276 if i%2 else -.324)
        v=b*(.58 if i%3 else -.427)
        high=z+h+peak+.747
        for j in range(7):
            k.box(at(u,v,high-1.998+.312*j),(.695+.032*(j%2),.775,.311),'ashlar' if j%3 else 'ash',yaw)
        k.box(at(u,v,high+.128),(.886,.966,.207),'stone',yaw)
        for t in [-1,1]:
            k.box(at(u+t*.273,v,high+.449),(.164,.691,.467),'ashlar',yaw)
        k.box(at(u,v,high+.732),(.818,.842,.12),'slate',yaw)
    elif not near and i%5==3:
        q=z+h+peak+.311
        k.box(at(0,.011,q),(.907,2.855,.417),'beam',yaw)
        for t in [-1,1]:
            for p in [-.941,0,.941]:
                k.box(at(t*.374,p,q+.478),(.111,.114,.557),'wood',yaw)
            k.beam(at(0,0,q+1.017),at(t*.759,0,q+.612),3.171,.176,'silverreed')
    k.finish(.006 if near else 0)


def watch(s):
    h=4.5
    for d in [-1,1]:
        x=d*5.71
        y=-56.862
        s.group('城防 · '+('西哨' if d<0 else '东哨'))
        s.box('石砌台基',(x,y,.461),(5.19,5.144,1.68),'stone',.017)
        s.blocks('错缝岩台',(x-2.546,y-2.564,-.12),(x+2.55,y-2.564,-.12),4,.273,.357,1.21,('stone','ashlar','slab'))
        at=station(x,y)
        k=Kit(s,'岗楼木板、窗洞及撑杆')
        for u in [-2.23,2.23]:
            for v in [-2.239,2.239]:
                k.box(at(u,v,4.002),(.374,.379,6.071),'beam')
            k.box(at(u,0,2.864),(.309,4.527,3.289),'wood')
            for a,b in [(-2.126,-.141),(.141,2.126)]:
                planks(k,at,(a,u),(b,u),4.395,1.186,.226)
            for z,t in [(1.876,1.38),(3.922,1.089)]:k.box(at(0,u,z),(.612,.192,t),'wood')
            k.box(at(0,1.869*u/2.23,3.057),(.43,.021,1.31),'char')
            for v in [-2.243,0,2.243]:
                if not (u*d<0 and v==0):
                    k.box(at(u,v,5.924),(.159,.196,2.911),'wood')
                if u*d<0 and v==0:continue
                k.beam(at(u*.967,v,4.273),at(1.311*u,v,5.014),.158,.17,'wood')
            k.box(at(u,0,7.102),(.263,5.108,.265),'wood')
            k.box(at(0,u,7.102),(5.053,.285,.255),'wood')
            for v in [-1,1]:
                k.box(at(v*1.17,u,5.932),(.172,.196,2.946),'wood')
            gable(k,at,2.422,u,7.122,1.679)
        k.finish(.006)
        s.floor('哨楼木板',x-2.479,y-2.469,x+2.479,y+2.469,h,'cedar',.282)
        for q in [-1,1]:
            s.rail('侧窗栏',(x+2.246*q,y-2.238,h),(x+2.246*q,y+2.238,h),1.125,.942,'wood',.089) if q==d else None
            if q==1:s.rail('前栏',(x-2.246,y-2.241,h),(x+2.246,y-2.241,h),1.125,.936,'wood',.082)
            s.rail('后栏',(x+2.246*q,y+2.241,h),(x+1.054*q,y+2.241,h),.612,.936,'wood',.081)
        if d==1:
            s.rail('后栏',(x+1.056,y+2.241,h),(x-1.056,y+2.241,h),.722,.936,'wood')
        s.group(LIDS[0])
        k=Kit(s,'哨塔护檐')
        tat(k,at,5.904,5.663,7.083,1.906,'pale')
        k.finish(.006)
    s.group('城防 · 城门与高架过桥')
    for q in [-1,1]:
        s.rail('楼间栏',(-3.59,-56.862+q*1.16,h),(3.59,-56.862+q*1.16,h),1.42,1.04,'wood')
        s.box('楼间横梁',(0,-56.862+q*1.022,h-.33),(7.49,.334,.474),'wood')
        for d in [-1,1]:
            s.box('门下立柱',(d*3.073,-56.862+q*1.495,2.114),(.364,.36,4.234),'wood')
            s.box('铁箍',(d*3.073,-56.862+q*1.495,2.039),(.398,.394,.192),'iron')
            s.beam('木斜撑',(d*3.07,-56.862+q*1.083,3.031),(d*1.847,-56.862+q*1.083,4.193),.17,.174,'beam')
    # Independent rail ties and iron straps on the real timber posts.
    k=Kit(s,'木桥立柱、斜撑与铁件')
    for sign in (-1,1):
        y=-56.862+sign*1.16
        for j in range(6):
            x=-3.59+7.18*j/5
            k.box((x,y,5.018),(.162,.184,1.171),'wood')
            for zz in (4.687,5.368):
                k.box((x,y,zz),(.189,.193,.124),'iron')
                k.rod((x,y-sign*.104,zz),(x,y+sign*.104,zz),.036,'bronze',8)
            if j:
                k.beam((x-1.412,y,4.637),(x-.027,y,5.403),.066,.091,'wood')
        k.box((0,y,5.571),(7.496,.164,.125),'cedar')
        for j in range(34):
            x=-3.449+j*.209
            k.box((x,y-sign*.587,4.496),(.205,1.351,.021),'cedar')
    for d in (-1,1):
        x=d*5.71
        for sign in (-1,1):
            for tie in (4.723,5.369,6.92):
                k.box((x+sign*2.23,-59.101,tie),(.404,.434,.187),'iron')
                k.rod((x+sign*2.23,-59.287,tie),(x+sign*2.23,-59.353,tie),.043,'bronze',8)
            k.box((x+sign*2.258,-58.828,6.669),(.397,.653,.146),'cedar')
        s.lamp('岗楼栏下反光',(x,-58.857,6.141),137,'ffe3bf',1.742,(x,-56.393,4.942))
    # Raised edge lamps mark the gap without narrowing the bridge.
    for d in (-1,1):
        for q in (-1,1):
            x=5.71*d+q*1.376;y=-59.396
            k.beam((x,-59.022,3.491),(x,y,3.294),.089,.107,'iron')
            k.rod((x,y,3.362),(x,y,3.058),.038,'bronze')
            k.rod((x,y,3.118),(x,y,2.771),.119,'amber')
            for z in (2.736,3.102):
                k.rod((x,y,z),(x,y,z+.072),.174,'iron',8,.108)
            for a in loop(5):
                k.rod((x+.132*cos(a),y+.132*sin(a),2.754),(x+.132*cos(a),y+.132*sin(a),3.138),
                      .014,'iron',6)
        for q in (-1,1):
            for t in (1.421,2.144,3.816,4.304):
                u=d*5.71+2.194*q
                k.box((u,-59.146,t),(.613,.204,.146),'cedar')
                for f in [-1,1]:k.rod((u+.153*f,-59.187,t),(u+.153*f,-59.281,t),.04,'bronze',8)
        k.box((5.71*d,-59.194,1.259),(5.121,.428,.236),'beam')
    k.finish(.005)
    s.floor('高架过桥',-3.482,-58.183,3.482,-55.556,h,'wood',.207)
    for q in [-1,1]:
        s.box('开启的门板',(q*2.874,-56.761,1.902),(.283,2.825,3.795),'cedar')
        for z in [.433,1.833,3.297]:
            s.box('锻铁带',(q*2.736,-56.761,z),(.044,2.768,.184),'iron')
            for j in range(7):s.tube('铁钉',(q*2.704,-57.942+j*.387,z),(q*2.759,-57.942+j*.387,z),.051,'iron',n=8)
    # Run east-west inside the wall, ending in a shared rear landing.
    s.floor('哨塔梯口',-6.998,-54.917,-4.432,-51.142,h,'cedar',.244)
    s.rail('板后栏',(-4.56,-51.236,h),(-4.56,-54.505,h),1.194,1.012,'wood')
    s.rail('板侧栏',(-4.56,-51.236,h),(-6.902,-51.236,h),1.194,1.012,'wood')
    s.floor('首级接步石',-17.493,-53.449,-15.74,-51.741,0,'ashlar',.244)
    up=stairs(s,'值守木级',(-15.788,-52.592,0),(-6.992,-52.592,h),1.843,26,'cedar','wood','wood')
    for v in [-53.48,-51.693]:s.post('梯台柱',-4.647,v,-.135,h,.176,'wood',n=10)
    return up


def pasture(s):
    s.group('东街 · 牧场与长厩')
    s.floor('干土',5.732,-47.126,30.119,-33.82,.008,'soil',.206)
    s.floor('厩地',6.734,-40.334,29.319,-33.964,.051,'grit',.25)
    for p,q in [((6.031,-40.222),(6.031,-46.11)),((6.031,-46.11),(9.172,-46.11)),
            ((12.76,-46.11),(29.892,-46.11)),((29.892,-46.11),(29.892,-40.257)),
            ((6.031,-40.222),(7,-40.222)),((29.892,-40.257),(29,-40.257))]:
        s.rail('栏圈',(*p,.007),(*q,.007),1.978,1.266,'wood',.126,(.396,.828,1.194))
    for u in [9.172,12.76]:s.post('马桩',u,-46.11,-.135,1.566,.151,'beam',n=10)
    k=Kit(s,'侧墙')
    at=station(18,-37.31,pi/2)
    planks(k,at,(2.991,-10.992),(2.991,10.992),3.39,.021)
    for sign in [-1,1]:
        planks(k,at,(-2.832,sign*10.951),(2.996,sign*10.951),3.39,.032)
        gable(k,at,3.12,sign*10.959,3.326,2.22)
    k.finish(.005)
    for j in range(7):
        u=7+j*22/6
        for y in [-40.213,-34.334]:
            s.box('柱墩',(u,y,.224),(.454,.462,.484),'stone')
            s.post('厩柱',u,y,.427,3.547,.184,'wood',n=8)
            s.hoop('锻环',(u,y,2.673),.184,.213,.137,'iron',n=12)
            for d in [-1,1]:
                if not (j==0 and d<0 or j==6 and d>0):
                    s.beam('柱头撑',(u,y,2.513),(u+d*.953,y,3.343),.14,.163,'wood')
        s.beam('横搭',(u,-40.452,3.307),(u,-34.141,3.307),.231,.312,'beam')
        if 0<j<6:
            s.rail('隔栏',(u,-37.897,.076),(u,-34.36,.076),1.174,1.471,'wood',.133,(.473,.861,1.232))
            s.hoop('拴环',(u,-40.433,1.52),.114,.151,.046,'iron','Y')
            s.tube('拴环承钩',(u,-40.31,1.656),(u,-40.484,1.656),.049,'iron')
        if j==6:continue
        v=u+1.834
        for q in [-1,1]:
            s.box('槽腿',(v+q*1.202,-35.056,.299),(.172,.642,.511),'beam')
            s.box('槽身',(v,-35.056+q*.346,.719),(3.074,.091,.391),'wood')
            s.box('封边',(v+q*1.489,-35.056,.719),(.096,.752,.388),'cedar')
        s.box('食槽',(v,-35.056,.501),(3.066,.713,.172),'wood')
        if j%2==0:
            pile=[(v+s.r(-1.232,1.256),s.r(-35.275,-34.843),.561) for _ in range(99)]
            s.tufts('干草',pile,'straw',.412,5,(-.181,.163))
    for j in range(4):
        u=24.340+1.157*j
        sack(s,u,-38.347,.053,.321,.942)
        s.rock('草堆',(u,-36.836,.39),(.85,1.05,.55),'reed',10,.163)
    for j in range(3):basket(s,8.071,-38.884+.725*j,.062,.274,.519)
    s.lamp('暗檐余光',(17.694,-37.165,2.931),316,'ffdeb3',4.868,(17.676,-35.043,.836))
    s.group(LIDS[3])
    kit=Kit(s,'长厩茅顶')
    tat(kit,at,7.61,23.36,3.303,2.52,'pale')
    kit.finish(.004)


def terrace(s):
    s.group('上街 · 两段石阶与廊前平台')
    first=stairs(s,'广阶下段',(0,11,Z2),(0,17,ZM),7.123,18,'slab','stone')
    landing=surface(s,'歇脚坪',(-3.73,17,3.73,19),ZM,.573,'ashlar')
    second=stairs(s,'广阶上段',(0,19,ZM),(0,25,Z),7.123,18,'slab','stone')
    surface(s,'殿前石坪',(-12.718,25,12.718,31),Z,.372,'ashlar',1.718,.943,('ash','ashlar','slab'))
    for d in [-1,1]:
        for y,z in [(11,Z2),(17,ZM),(19,ZM),(25,Z)]:
            s.box('阶端基石',(d*3.731,y,z+.463),(.615,.639,1.114),'ashlar')
            s.box('平盖',(d*3.731,y,z+1.078),(.716,.737,.206),'stone')
        x,y=d*4.536,26.643
        lathe(s,'台上火盆座',(x,y,Z),[(.39,.021),(.52,.16),(.387,.309),(.314,1.014),(.514,1.162)],'stone',8)
        lathe(s,'铜火盆',(x,y,Z+1.138),[(.316,.03),(.752,.378),(.784,.569),(.643,.55),(.418,.181)],'bronze',16)
        coals(s,x,y,Z+1.571,.604,.619)
        for j in range(4):
            s.wall('前坪砌面',(d*3.915,24.911,Z-2.965+j*.722),(d*12.71,24.911,Z-2.965+j*.722),.713,.315,'ashlar' if j%2 else 'stone')
        s.rail('侧护栏',(d*12.351,25.251,Z),(d*12.351,32.347,Z),1.572,1.063,'wood',.131,(.532,.982))
        s.rail('前护栏',(d*5.872,25.251,Z),(d*12.348,25.251,Z),1.319,1.063,'wood',.131,(.532,.982))
        s.wall('平台过巷压边',(d*3.664,17,ZM-.421),(d*3.664,19,ZM-.421),.426,.354,'stone')
    return first,second


def braid(k,at,x,y,z,h,r):
    for j in range(2):
        v=[at(x+r*cos(2*t*pi+j*pi),y+r*sin(2*t*pi+j*pi),z+h*t) for t in [g/30 for g in range(31)]]
        k.strip(v,.041,.036,'gilt')


def post(s,x,y,z,h,d=.39):
    lathe(s,'立柱磉墩',(x,y,z),[(d*1.37,.021),(d*1.44,.166),(d*1.317,.277),
        (d*1.036,.421),(d*1.009,.648),(d*1.116,.724)],'ashlar',12)
    s.post('厅柱',x,y,z+.609,z+h-.454,d,'wood',r2=.841*d,n=14)
    k=Kit(s,'柱箍与木雕')
    at=station(x,y)
    for v in [.765,2.67,h-1.451,h-.764]:
        a=d*(1-.154*v/h)
        k.rod(at(0,0,z+v),at(0,0,z+v+.188),a+.043,'bronze',14)
        for j in [0,.156]:k.rod(at(0,0,z+v+j),at(0,0,z+v+j+.031),a+.069,'gilt',14)
    braid(k,at,0,0,z+.962,1.607,d*1.029)
    for i in [-1,1]:
        k.beam(at(0,0,z+h-1.262),at(1.063*i,0,z+h-.319),.224,.313,'cedar')
    for j in range(3):k.box(at(0,0,z+h-.637+.168*j),(d*(2.07+j*.61),d*(2.07+j*.676),.186),'wood')
    k.finish(.007)


def facade(s):
    s.group('金穗厅 · 正门、南廊与侧窗')
    k=Kit(s,'长厅厚木墙')
    at=station(0,42)
    k.box((0,42,Z-.192),(18.922,22.877,.384),'ashlar')
    for d in [-1,1]:
        planks(k,at,(2.338*d,-11),(9*d,-11),Z+5.916,Z,.276,'wood',.003,.324)
        k.box(at(2.361*d,-11,Z+2.232),(.421,.443,4.473),'cedar')
        k.box(at(2.332*d,-10.846,Z+3.68),(.484,.632,.227),'gilt')
        for j in range(5):
            v=-11+j*4.4
            for l,r,a,b in [(0,4.4,0,1.449),(0,.83,1.449,4.484),(3.57,4.4,1.449,4.484),(0,4.4,4.484,5.94)]:
                planks(k,at,(9*d,v+l),(9*d,v+r),Z+b,Z+a,.245,'wood',.003,.312)
            for h in [1.451,4.477]:
                k.box(at(9*d,v+2.2,Z+h),(.451,3.124,.251),'cedar')
            for t in range(4):
                k.box(at(9*d,v+.852+t*.891,Z+2.958),(.316,.117,3.142),'wood')
            for t in range(3):
                for f in [-1,1]:
                    k.beam(at(d*9,v+1.302+t*.891+f*.432,Z+3.651),
                         at(9*d,v+1.302+t*.891,Z+4.5),.083,.093,'gilt')
            k.box(at(9*d,v,Z+2.953),(.453,.48,6.093),'beam')
        for f in [-1,1]:k.box(at(d*9,f*11,Z+3.036),(.592,.594,6.199),'wood')
    planks(k,at,(-9,11),(9,11),Z+5.966,Z,.331)
    planks(k,at,(-2.399,-11),(2.399,-11),Z+5.932,Z+4.341,.329)
    k.box(at(0,-11,Z+4.471),(5.523,.616,.389),'beam')
    for d in [-1,1]:
        u=d*2.367
        for i in range(7):
            k.box(at(u,-10.857+.303*i,Z+2.138),(.19,.298,4.207),'cedar' if i%3 else 'wood')
        for z in [.477,2.136,3.809]:
            k.box(at(u-.103*d,-9.973,Z+z),(.071,2.018,.136),'bronze')
            for i in range(6):k.rod(at(u-.142*d,-10.796+.344*i,Z+z),at(u-.184*d,-10.796+.344*i,Z+z),.048,'gilt')
    k.finish(.007)
    boarding(s,-8.836,31.083,8.821,52.899,Z+.035,.362,5.68)
    for x in [-8.186,-3.321,3.321,8.186]:
        post(s,x,28.259,Z,5.978,.453)
    for d in [-1,1]:
        s.rail('正廊短栏',(d*3.58,28.184,Z),(d*8.073,28.184,Z),1.532,1.118,'cedar',.136,(.41,1.02))
        s.rail('折角短栏',(d*8.18,28.184,Z),(d*8.18,31,Z),1.532,1.118,'cedar',.136,(.41,1.02))
        for j in range(5):post(s,d*4.652,33.113+4.286*j,Z+.027,7.356,.381)
        for y in [34.143,38.386,42.837,47.215,51.61]:
            if d<0 or y in [38.386,47.215]:
                s.lamp('高窗柔光',(d*8.53,y,Z+3.779),212 if d<0 else 126,'fff1db' if d<0 else 'd8e6ff',
                    2.582,(d*.8,y+.553,Z+.465))
    s.lamp('廊口漫反射',(0,31.546,Z+4.116),372,'ffe1ad',3.446,(0,36.218,Z+1.216))
    s.group(LIDS[4])
    roof=Kit(s,'厅屋架与地衣色茅顶')
    tat(roof,station(0,40.677),21.008,27.63,Z+5.851,4.719,'goldthatch',True)
    for y in [-11,11]:
        gable(roof,at,9.216,y,Z+5.802,4.677,.207,'wood',True)
    gable(roof,at,9.033,-13.771,Z+5.787,4.653,.238,'wood',True)
    for i in range(6):
        y=31.041+4.276*i
        roof.box((0,y,Z+6.555),(15.955,.39,.395),'beam')
        roof.box((0,y,Z+8.517),(.332,.352,3.962),'wood')
        for d in [-1,1]:
            roof.beam((d*4.524,y,Z+6.317),(.0,y,Z+9.863),.257,.341,'wood')
            roof.beam((d*9.035,y,Z+5.647),(.0,y,Z+10.083),.293,.48,'beam')
    for d in [-1,1]:
        roof.box((d*4.656,41.9,Z+7.187),(.687,21.813,.524),'beam')
        roof.box((d*8.196,40.383,Z+5.813),(.627,25.513,.579),'wood')
        roof.box((d*4.631,41.9,Z+6.967),(.702,21.89,.113),'gilt')
    for x in [-5.671,.0,5.671]:
        w=2.371 if x else 3.215
        pts=[(x+w*cos(t*pi/28),28.231,Z+4.392+1.316*sin(t*pi/28)) for t in range(29)]
        roof.strip(pts,.328,.359,'cedar')
        roof.strip([(a,b-.173,c-.034) for a,b,c in pts],.082,.056,'gilt')
    roof.finish(.008)


def conclave(s):
    s.group('金穗厅 · 会席、火塘和背屏')
    for d in [-1,1]:
        for y in [36.0,40.396,44.79]:
            table(s,'长案',d*6.587,y,Z+.034,1.127,3.865,.81,'cedar',leg=.135)
            for u in [5.461,7.729]:table(s,'长凳',d*u,y,Z+.034,.392,3.691,.466,'wood')
            for j in range(4):
                crock(s,d*6.881,y-1.29+.846*j,Z+.857,.102,'umber')
            oil_lamp(s,d*6.427,y,Z+.854,.85)
            s.lamp('桌灯',(d*6.439,y,Z+1.198),9,'ffbd68',.213)
        s.box('火塘边石',(d*1.081,40.793,Z+.237),(.31,7.23,.417),'ashlar')
        for j in range(14):
            s.box('火塘面砖',(d*1.086,37.48+.511*j,Z+.442),(.374,.502,.134),'stone')
        s.box('火塘端石',(0,40.793+3.503*d,Z+.251),(2.074,.324,.469),'ashlar')
    s.floor('碳床',-1,37.283,1,44.245,Z+.157,'char')
    for j in range(8):
        y=37.781+j*.86
        coals(s,0,y,Z+.156,.924,.504)
        s.beam('燃木',(-.681,y-.2,Z+.32),(.687,y+.219,Z+.314),.169,.186,'char')
        s.lamp('炉光',(0,y,Z+.601),52,'ff9634',.436)
    for j in range(3):
        y=48.731+.466*j
        s.floor('议席踏步',-3.706,y,3.706,52.687,Z+.032+.171*(j+1),'wood',.211)
        s.box('铜梯边',(0,y,Z+.032+.171*(j+1)-.038),(7.458,.043,.075),'bronze',.004)
    s.box('木台芯',(0,51.213,Z+.231),(7.246,2.911,.471),'beam')
    table(s,'高背座',0,51.364,Z+.546,1.513,1.276,.516,'wood',leg=.159)
    s.box('背板',(0,51.904,Z+1.932),(1.512,.212,2.292),'cedar')
    s.box('红麻坐垫',(0,51.252,Z+1.142),(1.268,.914,.151),'bookred',.051)
    for d in [-1,1]:
        s.post('扶手后柱',d*.781,51.84,Z+.941,Z+3.337,.12,'wood',n=10)
        s.rock('木头杖首',(d*.781,51.841,Z+3.338),(.157,.159,.214),'gilt',12,.077)
        s.box('扶手',(d*.754,51.297,Z+1.431),(.176,1.186,.154),'cedar',.032)
        s.box('撑木',(d*.754,50.752,Z+1.034),(.147,.154,.756),'wood')
    for i in range(3):
        x=(i-1)*3.131
        vs=[]
        fs=[]
        for h in range(17):
            for j in range(49):
                v=(j-24)/24
                vs.append((x+1.285*v,52.619+.066*sin(j*.839+.168*h),Z+5.61-.251*h-.214*(1-v*v)))
                if h*j:
                    p=49*h+j
                    fs.append((p-50,p-49,p,p-1))
        s.mesh('褶皱素幔',vs,fs,'bookred',smooth=True)
        s.beam('帷杆',(x-1.412,52.589,Z+5.52),(x+1.424,52.589,Z+5.52),.139,.119,'gilt')
    s.lamp('议席',(0,49.669,Z+5.568),599,'ffc87e',3.539,(0,51.191,Z+2.035))
    s.lamp('梁下漫光',(-1.379,39.736,Z+6.331),948,'fff0d7',5.168,(.9,41.135,Z+.312))


def map_and_route(s,up,first,second):
    home=-15.214
    hx=-39.874
    through=[*ROAD,*first[1:],*second,(0,27.414,Z),(0,31.13,Z+.032),(0,35.316,Z+.032),
        (-2.748,35.316,Z+.032),(-2.748,47.542,Z+.032),(0,47.542,Z+.032),
        (0,48.731,Z+.203),(0,49.197,Z+.374),(0,49.663,Z+.545),(0,50.191,Z+.545)]
    s.setup('城栅圆心的南门街面标高投影为原点，北为 +Y。门街 0，南哨 4.50，上街 6.12，长厅台面 12.24。',[-64,-82,64,61],
        through,[('谷地','land',[-64,-82,64,61]),('高台','stone',[-12.724,25,12.724,52.96]),
          ('金顶议厅','floor',[-9,31,9,53]),('阶前引路','road',[-3.018,-81,3.018,11]),
          ('前阶','floor',[-3.8,11,3.8,25]),('圈场','court',[6.031,-46.11,29.892,-40.22]),
          ('东厩','floor',[7,-40.22,29,-34.3]),('西屋','floor',[home-4.2,hx-4.25,home+4.2,hx+4.25]),
          ('双哨桥','floor',[-8.184,-59.206,8.181,-54.444])],
        [('谷口',(0,-78,0),'沿碎石路进入木栅。'),('南门',(0,-56.862,0),'两扇木板门分向左右。'),
         ('下街',(0,-47.948,0),'西侧民宅，东侧栏圈，西南通门楼。'),('歇脚坪',(0,18,ZM),'上下两段各十八级。'),
         ('殿门',(0,31,Z+.028),'入厅后沿火塘左侧走。')],
        [('西哨',(-5.71,-56.862,4.5)),('民宅',(home,hx,.017)),('长厩',(18,-38.94,.056)),
         ('引水槽',(3.41,-24,.014+level(-24))),('第一段石阶',(0,14,7.65)),('金檐',(0,28.237,Z+5.75)),
         ('火塘',(0,40.44,Z+.416)),('高座',(0,51.46,Z+1.524))],
        [('门下可见马街',(0,-65,1.61),(0,-45.418,1.676),True),
         ('哨塔石脚挡住山路',(-5.594,-60.896,1.043),(-5.534,-53.521,1.128),False),
         ('西宅门口看得进屋',(home,-46.11,1.561),(home,hx,1.485),True),
         ('房墙背后不通视',(home-2.621,-46.419,1.659),(home-2.647,-41.765,1.67),False),
         ('廊前确实看入议事厅',(0,26.681,Z+1.72),(0,45.392,Z+1.274),True)])
    s.cameras(((.302,-124.108,15.109),(0,-5.466,7.397),32),
              ((.707,26.921,Z+2.976),(0,-41.285,2.73),21),
              ((107.374,-44.692,19.531),(11.446,-4.529,10.913),27),
              ((-1.792,-52.311,2.314),(5.432,-32.612,3.07),17),
              ((-31.136,-57.344,158.04),(0,-1.441,5.58),21))
    s.add_cameras([
        ('gate','石桥上看双哨',(5.113,-71.412,1.687),(-.621,-56.938,3.722),22),
        ('stable','南街看马圈',(7.432,-45.23,1.74),(15.957,-37.497,1.687),17),
        ('lane','民居门前',(-11.613,-49.625,1.462),(-15.382,-43.489,1.951),16),
        ('home','从木宅看出',(home+.993,-37.174,1.556),(home+.121,-43.181,1.186),17),
        ('steps','广阶仰拍',(.617,17.284,ZM+1.724),(0,29.093,Z+4.983),14),
        ('hall','长厅向北',(-.146,32.496,Z+1.734),(.079,49.376,Z+2.122),18),
        ('return','高台朝南',(1.028,50.142,Z+2.309),(-.12,32.626,Z+2.429),18),
        ('loft','火塘与长桌',(3.538,34.823,Z+5.831),(-.771,40.396,Z+1.337),17),
        ('watch','岗内看桥',(-4.718,-57.148,6.137),(.788,-60.525,5.736),19)])
    for c in s.scene.objects:
        if c.type=='CAMERA':c.data.clip_end=1871
    s.structure('金穗丘城',
        [('basin','城外草甸与南门','outdoor',[-158,-159,-14,146,108,168],'front side overhead gate',
          '沟上石板引到双楼下，尖木栅立在石脚上，开着的门扇厚 28 cm。'),
         ('street','下街、两层横街与水道','outdoor',[-48,-55.346,-.156,48,11.134,13.477],'wide lane',
          '住宅沿坡分组，最靠东的排水槽有石板盖住一段供横穿。前院能经木梯接到西哨。'),
         ('tower','门上哨所与过桥','transition',[-8.56,-59.75,-.132,8.537,-50.835,10.9],'watch',
          '西楼后面二十六级木梯上楼，塔间走道从门顶跨过，能走到东岗。'),
         ('paddock','马圈与长厩','transition',[5.661,-46.538,-.179,30.25,-33.48,6.462],'stable',
          '敞廊朝南，六开间，深处依次是隔间、横槽与草堆。'),
         ('house','西街住家','indoor',[home-4.423,-44.583,-.134,home+4.434,-35.35,7.71],'home',
          '从门内向外看，三格窗下的起居桌在左，卧榻在右，面前有矮檐和小院。'),
         ('plinth','两段广阶和石坪','outdoor',[-13.055,10.671,5.921,13.055,31.278,20.94],'steps reverse',
          '从上街再升高 6.12 m，经过中间石坪，上到金顶前廊。'),
         ('hall','金穗厅','indoor',[-9.34,30.74,Z-.118,9.38,53.19,Z+11.1],'hall return loft',
          '两列各五根主柱，内有长方火塘，六张长席分靠两壁，北端三级议座。')],
        [('双楼内口','basin','street',(0,-55.18,0),'Y',4.843,3.291,.524),
         ('西楼回转台','street','tower',(-5.71,-52.592,4.5),'X',1.654,2.13,.641),
         ('马圈缺口','street','paddock',(10.87,-46.11,.013),'Y',2.876,2.331,.377),
         ('住宅敞门','street','house',(home,-44.124,.022),'Y',1.286,2.104,.491),
         ('石阶起处','street','plinth',(0,10.89,Z2),'Y',6.711,2.281,.162),
         ('长厅正门','plinth','hall',(0,31,Z+.026),'Y',4.074,3.711,.623)],
        [('过沟',(0,-62.11,.018),.718),('街口',(0,-47.948,0),.761),
         ('西哨值班',(-5.71,-56.862,4.5),.612),('东哨值班',(5.549,-56.862,4.5),.647),
         ('圈场',(10.87,-42.733,.009),.73),('檐下',(12.309,-38.791,.051),.68),
         ('木屋起居',(home,hx,.022),.771),('殿前停步',(0,27.414,Z),.748),
         ('火塘左侧',(-2.748,41.367,Z+.033),.701),('厅后转身',(0,47.542,Z+.032),.617)],
        [('绕到哨楼',[(0,-47.948,0),(-17.111,-47.948,0),(-17.111,-52.592,0),*up,(-5.71,-52.592,4.5),
                      (-5.71,-56.862,4.5),(5.549,-56.862,4.5)]),
         ('到马厩',[(0,-47.948,0),(10.87,-47.948,0),(10.87,-42.733,.009),(12.309,-42.733,.01),
                   (12.309,-38.791,.051),(12.309,-36.281,.051)]),
         ('进木宅',[(0,-47.948,0),(home,-47.948,0),(home,-43.817,.022),(home,hx,.022),(home,-37.293,.023)]),
         ('跨渠入东街',[(0,-18.87,Z1),(4.589,-18.87,Z1),(5.759,-21.138,Z1),(30.179,-21.138,Z1)]),
         ('上街西行',[(0,17.991,ZM),(-4.589,17.991,ZM),(-5.759,11.791,ZM),(-29.572,11.791,ZM)]),
         ('靠东席',[(0,35.316,Z+.034),(2.737,35.316,Z+.034),(2.737,47.541,Z+.034),(5.876,47.541,Z+.035)]),
         ('檐下到草堆',[(0,-47.948,0),(10.87,-47.948,0),(10.87,-42.733,.009),(12.309,-42.733,.01),
                      (12.309,-39.386,.051),(23.613,-39.386,.051)])],
         LIDS,['民宅样板间在门内西侧。其余三十户保留独立实体板墙、门窗、木楼面、屋架和基础家具，按背景街坊使用。',
               '全程为步行预演，马匹转向和驮载尺度未测。烟气、引水、旗帜和火焰运动没有绑定。'])
    s.layout['districts']=[dict(name='草甸与城防',rooms=['basin','tower']),dict(name='住宅和马市',rooms=['street','house','paddock']),
        dict(name='高阶与议席',rooms=['plinth','hall'])]
    rails=[(R*cos(t),R*sin(t),level(R*sin(t))) for t in [-pi/2+.079+(tau-.158)*j/126 for j in range(127)]]
    s.layout['footprints']=[dict(points=rails,fill='wall',width=1.178),
        dict(fill='road',points=[(-21.88,-47.948,0),(27.95,-47.948,0)],width=2.86),
        dict(fill='water',points=[(3.59,-51,0),(3.59,10,Z2)],width=.754)]
    for z,street,junction,reach in [(Z1,-21.138,-18.87,42.6),(Z2,-2.03,7.159,45.2),(ZM,11.791,17.991,42.5),(Z,26.47,26.47,39.6)]:
        for d in [-1,1]:
            s.layout['footprints'].append(dict(points=[(0,junction,level(junction)),(4.589*d,junction,z),(5.759*d,street,z),(reach*d,street,z)],fill='road',width=1.776))
    for x,y,z,w,d,a in HOMES:
        at=station(x,y,a)
        s.layout['footprints'].append(dict(points=[at(i*w/2,j*d/2,z) for i,j in
             [(-1,-1),(1,-1),(1,1),(-1,1)]],fill='roof'))


def hamlet(s):
    """Cross fences, individual yards, grass tufts, water tubs and small drying frames."""
    s.group('街院 · 牧栏与木作')
    k=Kit(s,'院界立桩及圆横杆')
    def fence(x,y,u,v,z,h,mat='wood'):
        n=max(1,ceil(hypot(u-x,v-y)/1.89))
        for j in range(n+1):
            t=j/n
            p=x*(1-t)+u*t
            q=y*(1-t)+v*t
            k.rod((p,q,z-.251),(p,q,z+h+s.r(.014,.142)),.088,mat,7,.068)
        for j in [.317,.739]:
            k.rod((x,y,z+j*h),(u,v,z+j*h),.057,'cedar',8)
    for a,b in [(-24.663,-44.281),(-10.354,-41.591),(-18.901,-44.927),(-30.172,-41.664)]:
        fence(a,b,a+min(3.22,abs(a+16.712)),b,0,1.056)
    for p,q in [((-10.282,-44.612),(-10.282,-33.828)),((-20.466,-44.641),(-20.466,-34.583)),
           ((-10.713,-45.956),(-13.917,-45.956)),((-20.936,-45.947),(-16.97,-45.947)),
           ((-30.163,-36.336),(-30.161,-31.226)),((30.91,-44.646),(30.91,-32.841))]:
        fence(*p,*q,0,1.096)
    for d in [-1,1]:
        for j in range(2):
            fence(6.64*d,-33.419+j*4.1,10.64*d,-33.419+j*4.1,level(-33.419+j*4.1),1.126)
        for u,v in [(35.2,-19.41),(26.36,-19.635),(15.752,-19.397),(5.811,-19.531)]:
            fence(u*d,v,(u+2.68)*d,v,Z1,.941)
        for y,a,z in [(8.671,8.071,Z2),(24.659,9.626,Z),(29.717,13.91,Z)]:
            fence(a*d,y,(a+6.631)*d,y,z,1.073)
    k.finish()
    s.group('街院 · 家什与垒石')
    for i,(x,y,z,w,d,a) in enumerate(HOMES):
        at=station(x,y,a)
        if i%2==0:
            for p in range(5):
                u=-w*.366+.293*p
                pt=at(u,-d*.5-.513,z+.119)
                s.tube('劈柴',pt,at(u+.162,-d*.5-.202,z+.723+s.r(.081,.457)),.122,'wood',n=7)
        if i%3:
            u,v,_=at(w*.282,-d*.5-1.171,z)
            if z==ZM and v<12.648:continue
            if z==Z1 and v<-20.071:continue
            if z==Z2 and v<-.91:continue
            lathe(s,'汲水桶',(u,v,z),[(.307,0),(.311,.033),(.399,.606),(.398,.643),(.353,.643),(.281,.113)],'wood',12)
            s.hoop('箍带',(u,v,z+.511),.369,.401,.074,'iron',n=12)
    for i,(x,y) in enumerate([(-10.658,-44.987),(-17.778,-44.79),(7.549,-41.102),(27.431,-42.104)]):
        for j in range(3):sack(s,x+.47*j,y,.013,.234,.567+.181*sin(j*1.883))
    for d in [-1,1]:
        spots=[]
        for j in range(683):
            x=d*s.r(4.44,20.17)
            y=s.r(-70.692,-59.536)
            spots.append((x,y,base(x,y)-.089))
        s.tufts('漂动秋草',spots,'reed',.612,8,(-.146,.067))
        for i in range(39):
            x=d*s.r(3.593,18.639)
            y=s.r(-79,-60.384)
            radius=s.r(.181,.663)
            s.rock('坡石',(x,y,base(x,y)+.081),(radius,radius*.761,radius*.421),'ashlar',8,.286)
    s.group('街院 · 低矮的野蔷薇与沙棘')
    patches=[]
    for i in range(83):
        t=s.r(-pi,pi)
        r=s.r(61,88)
        x,y=r*cos(t),r*sin(t)
        if abs(x)<6.34:continue
        v=s.r(.42,1.288)
        for j in range(3+i%5):
            patches.append((x+s.r(-1.69,1.691),y+s.r(-1.456,1.756),v*s.r(.727,1.373)))
    for x,y in [(-8.97,-34.82),(-11.721,-28.494),(19.32,-28.647),(33.87,-37.973),(-34.065,-24.029),(-21.981,-31.681),(6.915,-24.734),(-41.684,31.21),(37.375,25.461),(-48.003,-6.768),(24.721,42.255),(-8.299,6.784)]:
        for j in range(8):
            patches.append((x+s.r(-1.348,1.387),y+s.r(-1.19,1.129),s.r(.526,1.397)))
    brush(s,patches,base,'moss','野蔷薇')
    s.group('街院 · 成排护坡')
    for d in [-1,1]:
        for y,z,n in [(-22.236,Z1,2),(-2.932,Z2,5),(10.847,ZM,6),(23.873,Z,2)]:
            k=Kit(s,'不等宽护坡石')
            for j in range(n):
                x=7.656-j%2*.629
                end=43.014
                while x<end:
                    w=s.r(.836,1.61)
                    k.box((d*(x+w/2),y+s.r(-.042,.04),z-j*.497-.257),(w-.033,.54,.483),
                       s.rnd.choice(('stone','ash','slab','ashlar')))
                    x+=w
            k.finish(.013)


def provisions(s):
    from random import Random
    rng=Random(24194)
    ru=rng.uniform
    # Broken lower stonework protects exposed end grain. Each wall stops at the entrance.
    for i,(x,y,z,w,d,a) in enumerate([(-15.214,-39.874,0,8.464,8.5,0),*HOMES]):
        near=i==0
        at=station(x,y,a)
        b=d/2
        h=w/2
        s.group('山街 · 西宅外石脚' if near else '山街 · 第%02d户'%i)
        k=Kit(s,'错缝石脚与铰窗')
        def row(x0,y0,x1,y1,layer):
            L=hypot(x1-x0,y1-y0)
            start=0
            while start<L-.003:
                length=ru(.388,.765)
                if not start and layer%2:length*=.563
                if start+length>L-.226:length=L-start
                t=(start+length/2)/L
                x=x0+(x1-x0)*t
                y=y0+(y1-y0)*t
                k.box(at(x,y,z-.193+.266*layer),(length-.013,.362+ru(-.033,.038),.252),
                      rng.choice(['stone','ashlar','ash','slab']),a+atan2(y1-y0,x1-x0))
                start+=length
        for j in range(4 if near else 3):
            for sign in (-1,1):
                row(sign*1.064,-b-.104,sign*(h+.172),-b-.104,j)
                row(sign*(h+.042),-b,h*sign,b,j)
            if near:row(-h,b+.047,h,b+.047,j)
        if near or not i%3:
            # The sill is unbroken, but two hinged shutters rest against the outside boarding.
            for sign in [-1,1]:
                offset=2.233+sign*.933
                for j in range(4):
                    q=(j+.5)*.161
                    k.box(at(offset+q*sign*cos(.833),-b-.184-q*sin(.833),z+1.527),
                          (.151,.091,1.031),'cedar',a-sign*.833)
                for t in (-1,1):
                    k.beam(at(offset,-b-.217,z+1.517+t*.347),
                           at(offset+sign*.439,-b-.676,z+1.517+t*.347),.083,.101,'wood')
            for sign in [-1,1]:
                k.box(at(sign*.972,-b-.233,z+2.354),(.334,.148,.384),'sandwood',a)
                k.rod(at(sign*.972,-b-.335,z+2.364),at(sign*.972,-b-.371,z+2.364),.082,'bronze',10)
        k.finish(.011 if near else 0)
    # Low dry-stone shoulders and a raised edge on the outside of the timber stockade.
    s.group('城防 · 木栅外石座与墩脚')
    k=Kit(s,'木栅压脚与斜撑')
    n=361
    for j in range(n):
        a=tau*(j+.5)/n
        x,y=R*cos(a),R*sin(a)
        if abs(x)<8.516 and y<0:continue
        z=level(y)
        at=station(x,y,a)
        for t in range(6):
            v=.184*(t%2)
            k.box(at(.167-.033*t,v,z-1.357+.429*t),(1.764-.126*t,1.011,.423),
                  rng.choice(('ashlar','ash','slab','stone')),a)
        if not j%7:
            k.rod(at(.481,.061,z+.516),at(.241,.061,z+3.251),.142,'beam',8,.112)
            k.beam(at(.965,.061,z+.216),at(.257,.061,z+2.613),.175,.187,'wood')
    k.finish()
    s.group('南门 · 风化马道与护坡')
    # Keep the surveyed central road and channel free. Shoulders sit under the existing road edge.
    k=Kit(s,'马街石脚与车辙')
    pts=[]
    for j in range(2104):
        sign=-1 if j%2 else 1
        y=ru(-82,8.34)
        if -65<y<-53.681 or -50.184<y<-45.771 or abs(y+18.717)<1.821 or abs(y-6.983)<1.911:continue
        x=sign*ru(3.237 if sign<0 or y<-52. else 4.041,5.01)
        h=base(x,y)
        if j%3:
            pts.append((x,y,h-.059))
        else:
            q=ru(.038,.231)
            k.rod((x,y,h-.245),(x+ru(-.089,.09),y,h+q*.686),q*1.27,'slab' if j%4 else 'stone',7,q*.923)
    for sign in [-1,1]:
        for j in range(82):
            y=-46.101+j*.674
            if 1.057>abs(y+18.712) or abs(y-7.118)<1.38:continue
            x=(3.939 if sign>0 else -3.188)+sign*ru(-.098,.116)
            k.box((x,y,level(y)-.081),(.373,ru(.577,.741),ru(.223,.399)),'ashlar',ru(-.094,.158))
    for sign in [-1,1]:
        for j in range(37):
            x=sign*ru(4.67,26.123)
            y=ru(-49.4,-46.613)
            if abs(x+15.221)<1.609 or abs(x-10.831)<1.515:continue
            k.box((x,y,-.018),(ru(.052,.275),ru(.05,.176),.057),'slab',ru(0,pi))
    k.finish(.009)
    s.tufts('路旁草茬',pts,'straw',.463,8,(-.095,.041))
    # Brush and grain strips follow the contour, separated by narrow runs of bare earth.
    for d in (-1,1):
        patch=[]
        for j in range(4261):
            r=ru(60.24,123.465)
            a=ru(-.861,.915)
            x=r*sin(a)
            y=d*r*cos(a)
            if abs(x)<4.8 or abs(cos(.0521*x)+.46*sin(y*.161))<.327:continue
            patch.append((x,y,base(x,y)-.106))
        s.tufts('外坡风草',patch,'rush24',.921,9,(-.318,.245))
    s.group('住家 · 床榻与入口细木作')
    x=-15.214
    y=-39.874
    b=4.25
    k=Kit(s,'床边木屏和榻脚毯')
    # A two-panel carved screen against the wall frames the entrance from inside.
    for j in range(11):
        p=x-2.483+(j-5)*.234
        k.box((p,y-b+.149,1.809),(.232,.187,3.239),'cedar' if j%2 else 'wood')
        k.box((p,y-b+.259,1.957),(.248,.086,1.868),'ochre24' if j not in (1,9) else 'ribbon24')
        for t in (1.163,2.476,2.625):
            k.box((p,y-b+.334,t),(.227,.09,.062),'ribbon24')
    for d in (-1,1):
        k.box((x-2.487+d*1.328,y-b+.236,1.803),(.184,.231,3.582),'beam')
        k.box((x-2.484,y-b+.24,1.93+d*1.134),(2.791,.293,.174),'cedar')
        for j in range(6):
            p=x-2.484+d*(-.956+.323*j)
            k.beam((p,y-b+.361,1.461),(p+.141,y-b+.361,1.831),.057,.071,'ribbon24')
            k.beam((p+.141,y-b+.361,1.831),(p+.281,y-b+.361,1.461),.057,.071,'ribbon24')
    k.box((x-.406,y-.619,.034),(2.927,3.772,.019),'weave')
    for d in [-1,1]:
        for jj in range(3):
            k.box((x-.406,y-.619+d*(1.499+.115*jj),.049),(2.902,.069,.011),
                  'bluecloth' if jj!=1 else 'ochre24')
            k.box((x-.406+d*(1.168+.096*jj),y-.619,.051),(.038,3.779,.012),'ochre24')
    for j in range(25):
        p=x+1.125+j*.092
        k.rod((p,y-b+.115,2.503),(p,y-b+.145,2.183+.055*cos(j*1.131)),.039,
              'ribbon24' if j%3 else 'ochre24',6)
    for xx,v,u in [(x+3.438,y+1.481,.56),(x-3.441,y+2.551,.62),(x-1.734,y+2.919,.423)]:
        k.box((xx,v,u/2+.023),(1.195,.678,u),'wood')
        k.box((xx,v,u+.041),(1.27,.716,.076),'cedar')
        for sign in [-1,1]:k.box((xx+sign*.388,v,u/2+.078),(.08,.743,u+.115),'iron')
    k.finish(.006)
    oil_lamp(s,x-3.397,y+2.59,.704,.863)
    s.lamp('榻旁灯',(x-3.397,y+2.554,1.139),49,'ffb15a',.391)
    s.lamp('木屏反射',(x-1.996,y-2.414,2.038),83,'ffdfa2',1.362,(x-2.529,y-b,1.6))
    # Grain baskets and ledge in front of the nearest porch.
    for j in range(3):
        basket(s,x-2.681-j*.513,y-b-.913,.016,.229,.612-.093*j)
    k=Kit(s,'扎绳和门楣样式')
    for j in range(9):
        a=x-1.119+j*.28
        for e in [-1,1]:
            k.beam((a,y-b-.248,2.634),(a+e*.14,y-b-.246,2.517),.059,.054,'sandwood')
    for d in [-1,1]:
        for j in range(6):
            k.rod((x+d*.916,y-b-.132,1.823+.028*j),(x+d*.916,y-b-.132,1.847+.028*j),.182,'weave',11)
    k.finish(.005)
    # Braided trim, vertical screens, small oil lamps and warm woven runners in the upper hall.
    s.group('长厅 · 编带、壁毯和侧席')
    k=Kit(s,'长厅 · 梁下挂绳与靠背')
    for d in (-1,1):
        for t in (-1,1):
            x0=d*(3.137+1.086*t)
            k.box((x0,52.368,Z+3.251),(.094,.062,4.126),'ribbon24')
        for j in range(8):
            y=34.511+j*1.962
            for sgn in (-1,1):
                px=d*(2.856+.612*sgn)
                k.box((px,y,Z+.059),(.116,1.971,.041),'ribbon24')
                for t in (-1,1):
                    k.beam((px,y,Z+.083),(px+d*.212*sgn,y+.353*t,Z+.084),.067,.022,'weave')
            k.box((d*2.856,y,Z+.052),(1.166,1.967,.033),'ochre24')
        for j in range(5):
            y=33.113+4.286*j
            k.box((d*4.657,y,Z+5.571),(.987,.884,.134),'gilt')
            for t in (-1,1):
                k.beam((d*4.658,y,Z+4.638),(d*4.648,y+1.314*t,Z+6.51),.247,.269,'cedar')
                k.beam((d*4.502,y,Z+4.682),(d*4.502,y+1.212*t,Z+6.445),.067,.081,'gilt')
            if j==4:continue
            k.rod((d*4.651,y+2.11,Z+3.691),(d*4.651,y+2.11,Z+6.927),.029,'iron',7)
            k.rod((d*4.651,y+2.11,Z+3.041),(d*4.651,y+2.11,Z+3.706),.163,'amber',8,.228)
            for h in (3.014,3.729):k.rod((d*4.651,y+2.11,Z+h-.043),(d*4.651,y+2.11,Z+h+.034),.242,'bronze',8)
            s.lamp('垂灯',(d*4.475,y+2.124,Z+3.231),48,'ffcb7c',.478)
        for e in (-1,1):
            for j in range(2):
                x0=d*2.141+e*(.718+j*.223)
                k.box((x0,51.031,Z+1.736),(.223,.246,2.397),'cedar')
                k.box((x0,51.031,Z+2.946),(.261,.289,.158),'gilt')
        k.box((d*2.141,51.447,Z+1.927),(.969,.113,1.774),'wood')
        k.box((d*2.141,51.126,Z+1.073),(1.206,.993,.141),'cedar')
        k.box((d*2.141,51.096,Z+1.169),(1.091,.914,.099),'ochre24')
    k.finish(.009)
    s.group(LIDS[4])
    k=Kit(s,'交织脊饰与门廊透雕')
    k.box((0,26.981,Z+6.045),(16.451,.479,.153),'cedar')
    k.box((0,26.981,Z+6.461),(16.451,.479,.157),'beam')
    for j in range(56):
        x=-8.121+j*16.242/56
        for d in [-1,1]:
            k.beam((x,26.812,Z+6.098),(x+.151,26.808,Z+6.329+.079*d),.079,.084,'ribbon24')
            k.beam((x+.151,26.808,Z+6.329+.079*d),(x+.29,26.812,Z+6.098),.079,.084,'gilt')
    k.finish(.01)


def joinery(s):
    """Beam carving, mullioned side lights and street dressing below the hall."""
    from random import Random
    s.group('金穗厅 · 侧窗透格与内门边')
    k=Kit(s,'侧窗菱格、压条与木扣')
    for d in [-1,1]:
        for j in range(5):
            v=33.2+j*4.4
            for t in range(3):
                y=v+(t-1)*.891
                for q in range(4):
                    p=Z+1.597+q*.536
                    h=.535
                    for sign in [-1,1]:
                        x=d*8.911
                        k.beam((x,y-sign*.421,p),(x,y+sign*.421,p+h),.032,.031,
                               'cedar' if j%2==0 else 'sandwood')
                        k.rod((x-d*.029,y,p+.269),(x+d*.029,y,p+.269),.041,'gilt',6)
                    k.box((x,y,p),(.046,.861,.037),'wood')
            for t in [-1,1]:
                for q in [1.637,4.263]:
                    k.box((8.838*d,v+1.36*t,Z+q),(.147,.247,.244),'bronze')
        for q in [1.682,2.429,3.105,3.82]:
            x=2.394*d
            k.box((x,31.271,Z+q),(.447,.165,.079),'sandwood')
    k.finish(.004)
    s.group(LIDS[4])
    k=Kit(s,'屋架、斜撑与交错麦穗纹')
    for j in range(6):
        y=31.041+j*4.276
        if j==0 or j==5:continue
        # Wood and metal interlace on both faces of every transverse beam.
        for side in (-1,1):
            k.box((0,y+side*.214,Z+6.559),(8.86,.113,.541),'cedar')
            for t in (-1,1):k.box((0,y+side*.273,Z+6.555+t*.232),(8.803,.063,.052),'gilt')
            for i in range(120):
                def vine(t,sign):
                    x=(t/120-.5)*8.666
                    return x,y+side*(.296+.017*sign*cos(pi*t/6)),Z+6.556+sign*.158*sin(pi*t/6)
                for sign in (-1,1):
                    k.beam(vine(i,sign),vine(i+1,sign),.041,.047,'ribbon24' if sign>0 else 'sandwood')
                if i%6==3:
                    k.rod((vine(i,1)[0],y+side*.228,Z+6.55),(vine(i,1)[0],y+side*.307,Z+6.55),.078,'gilt',8)
        for side in (-1,1):
            k.beam((side*4.653,y,Z+5.066),(side*3.114,y,Z+6.526),.246,.216,'wood')
            for sign in (-1,1):
                k.beam((side*4.641,y+.165*sign,Z+5.076),(side*3.136,y+.15*sign,Z+6.532),.049,.102,'bronze')
    k.finish(.005)
    # Dry seed grass and small boulders outside the main farm yards.
    rng=Random(4073)
    q=rng.uniform
    s.group('山外 · 畦埂、干草与散石')
    for n in range(2):
        points=[]
        for j in range(225):
            angle=q(0,tau)
            r=q(59,105)
            x,y=cos(angle)*r,sin(angle)*r
            if abs(x)<6.7 and y<0:continue
            clusters=rng.randint(10,24)
            for _ in range(clusters):
                u=x+q(-3.747,3.651)
                v=y+q(-.81,.77)
                if abs(u)<5.3 and v<0:continue
                points.append((u,v,base(u,v)-.062))
        s.tufts('风动干草' if n else '坡地低草',points,'reed' if n else 'grass',.521,8,(-.159,.061))
    for j in range(18):
        x=-9.578-j*.44
        h=q(.213,.413)
        s.rock('坡石',(x,-68.688+.41*cos(j),base(x,-68.688)-.044),(h*1.241,h*.917,h),'ash',8,.221)
    # Tethering posts, off the human-size aisle, to break up the depth of the open yard.
    s.group('马厩 · 围栏、拴柱与檐下杂物')
    k=Kit(s,'系绳桩与绳结')
    for x in [7.166,13.842,18.02,23.4,28.791]:
        k.rod((x,-41.869,-.123),(x,-41.869,1.176),.116,'cedar',9)
        k.rod((x,-41.869,1.16),(x,-41.869,1.227),.139,'iron',9)
        for j in range(3):
            last=None
            for i in range(19):
                t=i*tau/18
                a0=(x+.12*cos(t),-41.869+.12*sin(t),.74+.03*j+.004*t)
                if last:k.rod(last,a0,.018,'weave',6)
                last=a0
    k.finish(.008)
    s.lamp('马厩入口反光',(14.789,-43.743,3.484),632,'ffe5c1',6.782,(17,-37.341,.931))


def season(s):
    """Local tonal variation in the grass, weathered vertical fibres in the board walls."""
    import bpy
    from surfaces import Graph,sky
    for m in tuple(bpy.data.materials):
        key=m.get('类别')
        if not key or not m.node_tree:continue
        high=key in {'range','peak','snow','snowshadow24','fell'}
        land=key in {'meadow','loam','grit','road'}
        flute=key in {'wood','cedar','beam'}
        reed=key in {'pale','peat','silverreed','weave','rush24','goldthatch'}
        if not (high or land or flute or reed):continue
        bs=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if not bs or not bs.inputs['Base Color'].is_linked:continue
        c=bs.inputs['Base Color'].links[0].from_socket
        g=Graph(m.node_tree)
        p=g.node('NewGeometry',-648,1441,'山地与地层').outputs['Position']
        n=g.noise(p,(.52,.53,1.631) if high else (4.16,.96,.394) if flute else (.229,.037,1.21) if land
                    else (.354,7.7,.727),.386 if high else .538 if land else 3.831,-371,1471,'纵纹')
        q=g.linear(.374,.688,0,.422 if land else .319,n,94,1492,'风化')
        c=g.tint(c,'374459' if high else '72512e' if land else '50250d' if reed else '28190a',q,313,729,'石层与木纹')
        if key in {'snow','peak','snowshadow24','range'}:
            # Snow gathers in sheltered channels and breaks up at steep outcrops.
            # Even the high rock has a visible grain rather than a solid white cap.
            def mathnode(op,a,b,x,y,label):
                form=g.node('Math',x,y,label)
                form.operation=op
                for i,field in enumerate((a,b)):
                    if isinstance(field,(float,int)):form.inputs[i].default_value=field
                    else:g.link(field,form.inputs[i])
                return form.outputs[0]
            lev=g.axis(p,'Z',-553,2404)
            norm=g.node('NewGeometry',-753,2895,'雪坡方向').outputs['Normal']
            slope=g.axis(norm,'Z',-467,2858)
            rock=g.noise(p,(.389,.537,1.134),.139,-352,2172,'断岩')
            rockmask=g.linear(.317,.627,.09,.871,rock,96,2185,'岩灰')
            c=g.tint(c,'454c57',rockmask,411,1663,'干石层理')
            slope_mask=g.linear(.233,.874,0,.962,slope,-49,2952,'避风坡')
            cliff=g.noise(p,(.337,.446,.217),.164,-353,2561,'斑雪')
            depth=g.linear(.264,.671,-23.67,15.1,cliff,88,2547,'雪层变化')
            alt=mathnode('ADD',lev,depth,392,2437,'雪线起伏')
            amount=g.linear(54.6,99.3,0,.913,alt,672,2414,'海拔')
            exposed=mathnode('MULTIPLY',amount,slope_mask,936,2700,'凹部积雪')
            c=g.tint(c,'dce1dc',exposed,1104,1673,'坡面积雪','MIX')
            bump=g.node('Bump',784,-114,'褶皱细节')
            bump.inputs['Strength'].default_value=.619
            bump.inputs['Distance'].default_value=.47
            g.link(rock,bump.inputs['Height'])
            if bs.inputs['Normal'].is_linked:
                g.link(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
            g.link(bump.outputs['Normal'],bs.inputs['Normal'])
        if land or reed or flute:
            n=g.noise(p,(1.265,1.176,.884) if land else (1.415,.435,4.613) if reed else (1.212,1.267,2.916),
                      2.211 if land else 4.721,-314,1837,'细小石粒和纤维')
            q=g.linear(.341,.723,.002,.379 if land else .299,n,107,1824,'细纹')
            c=g.tint(c,'535246' if land else '633815',q,548,883,'细小磨损')
            bump=g.node('Bump',794,-118,'颗粒起伏')
            bump.inputs['Strength'].default_value=.429
            bump.inputs['Distance'].default_value=.042 if land else .014
            g.link(n,bump.inputs['Height'])
            if bs.inputs['Normal'].is_linked:
                g.link(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
            g.link(bump.outputs['Normal'],bs.inputs['Normal'])
        if high or land:
            dist=g.node('CameraData',733,241,'山前空气').outputs['View Distance']
            v=g.linear(172 if high else 116,1080,.0,.468 if high and key!='snow' else .126,dist,922,363,'远山蓝')
            c=g.tint(c,'9baec5' if high else 'bbaca2',v,1269,791,'天光散射','MIX')
            bs.inputs['Emission Color'].default_value=(*rgb('bcd3f2'),1)
            q=g.linear(133,905,0,.219 if high else .055,dist,1210,143,'山间雾')
            g.link(q,bs.inputs['Emission Strength'])
        g.link(c,bs.inputs['Base Color'])
        bs.location=(1593,201)
        next(n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL').location=(1942,201)
    sky(s,'bfd2df','497baa')


def build(s:Stage):
    pigments()
    RECIPES.update({
       'snow':('冰碛灰','636876','ccd2ce',1.322,.812,0,.046),
       'snowshadow24':('雪岭暗面','484e58','81898d',3.37,.833,0,.116),
       'ochre24':('旧墙毯','6e3226','9b462e',.213,.883,0,.012),
       'ribbon24':('亚麻挑花','b0985a','f2ce83',.428,.917,0,.003),
       'rush24':('新茅草','7a5732','d69b49',.22,.959,0,.033),
       'meadow':('旱季草原','303d29','aa8b48',11.357,.944,0,.071),
       'pale':('麦秸灰顶','665342','b99864',.137,.883,0,.035),
       'peat':('落雨黑茅','352922','746147',.18,.93,0,.046),
       'silverreed':('陈年灰芦','524734','99917d',.168,.967,0,.031),
       'loam':('人行间道','51432f','8f744d',1.17,.937,0,.082),
       'straw':('秋草','a98443','e9c075',.129,.961,0,.028),
       'goldthatch':('稠密金穗','c78225','fff081',.174,.922,0,.033),
       'grit':('风化山路','806449','b59e78',.416,.749,0,.031),
       'fell':('近坡','373f32','8a814f',10.177,.943,0,.077),
       'range':('青山','444e48','6c8487',2.73,.836,0,.067),
       'peak':('远山','3a4658','737777',3.718,.927,0,.124)})
    rangeback(s)
    walls(s)
    up=watch(s)
    for i,h in enumerate(HOMES):house(s,i+1,*h)
    house(s,0,-15.214,-39.874,0,8.464,8.5,0,True)
    pasture(s)
    first,second=terrace(s)
    facade(s)
    conclave(s)
    hamlet(s)
    provisions(s)
    joinery(s)
    striations(s,{'坡石','草堆'},.066)
    finish(s,'steppe')
    season(s)
    s.daylight((-5.182,-4.751,4.728),5.32,.784,'ffedce','c3dbf7',2.218)
    map_and_route(s,up,first,second)

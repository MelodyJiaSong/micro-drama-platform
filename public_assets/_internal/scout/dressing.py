"""Reusable geometry at hand scale. All geometry uses real metres, with placement left to each site."""
from math import cos,sin,pi,sqrt,tau
from blocks import loop,sides


def lathe(s,label,center,profile,mat='brick',n=28):
    verts=[(cos(t)*r,sin(t)*r,h) for r,h in profile for t in loop(n)]
    return s.mesh(label,verts,sides(n,len(profile)),mat,center,smooth=True)


def crock(s,x,y,z,r=.16,mat='brick',lid=False):
    lathe(s,'陶罐',(x,y,z),[(a*r,b*r) for a,b in [(.65,0),(.68,.04),(.96,.58),(1,1.08),
          (.94,1.34),(.67,1.55),(.65,1.69),(.73,1.71),(.71,1.8),(.58,1.8),(.55,1.57),(.77,1.2),(.7,.22)]],mat)
    if lid:
        lathe(s,'罐盖',(x,y,z+r*1.8),[(u*r,v*r) for u,v in [(.725,0),(.76,.062),(.64,.135),(.16,.2),(.1,.34),(.19,.45)]],'wood')


def basket(s,x,y,z,r=.26,h=.43):
    s.post('编篓底',x,y,z,z+.025,r*.795,'reed',n=24)
    n=max(5,round(h/.031))
    for j in range(n):
        size=r*(.78+.22*(j/n)**.7)
        s.hoop('藤编圈',(x,y,z+(j+.5)*h/n),size-.02,size,h/n+.002,'cedar' if j%3 else 'reed',n=24)
    for a in loop(14):
        s.tube('篓竖筋',(x+.76*r*cos(a),y+.76*r*sin(a),z+.005),
               (x+.96*r*cos(a),y+.96*r*sin(a),z+h),.009,'reed',n=6,bevel=0)
    s.hoop('篓口',(x,y,z+h),r-.024,r+.011,.025,'reed',n=24)


def table(s,label,x,y,z,w,d,h,mat='wood',shelf=False,leg=.091):
    boards=max(2,round(d/.207))
    for j in range(boards):
        s.box(label+' · 拼板',(x,y-d*.5+d*(j+.5)/boards,z+h-.039),(w,d/boards-.002,.078),mat,.006)
    for i in [-1,1]:
        a=x+i*(w/2-.157)
        s.box(label+' · 端枨',(a,y,z+h-.129),(leg,d-.082,.106),'beam')
        s.box(label+' · 穿带',(a,y,z+.178),(.065,d-.102,.082),mat)
        s.box(label+' · 横枨',(x,y+i*(d/2-.105),z+h-.118),(w-.32,.061,.124),mat)
        for j in [-1,1]:
            b=y+j*(d/2-.108)
            s.box(label+' · 脚',(a,b,z+(h-.068)/2),(leg,leg,h-.068),mat,.008)
            s.tube('榫销',(a-.06,b,z+.19),(a+.06,b,z+.19),.014,'cedar',n=8)
    if shelf:
        s.floor(label+' · 底板',x-w/2+.205,y-d/2+.112,x+w/2-.205,y+d/2-.112,z+.198,'wood',.04)


def oil_lamp(s,x,y,z,scale=1.):
    def profile(ring):
        return [(u*scale,v*scale) for u,v in ring]
    lathe(s,'灯盏',(x,y,z),profile([(.091,0),(.099,.015),(.063,.037),(.051,.045),
          (.074,.088),(.076,.10),(.059,.115),(.049,.122)]),'brass',20)
    lathe(s,'灯芯罩',(x,y,z),profile([(.041,.103),(.056,.157),(.053,.184),(.034,.223),
          (.025,.29),(.033,.33),(.026,.337)]),'amber',20)
    lathe(s,'灯口',(x,y,z),profile([(.033,.323),(.043,.331),(.042,.351),(.021,.369)]),'brass',20)
    for i in [-1,1]:
        s.tube('灯架',(x+i*.087*scale,y,z+.08*scale),(x+i*.047*scale,y,z+.341*scale),.005*scale,'brass',n=8)
    s.lamp('灯盏暖光',(x,y,z+.23*scale),13*scale,'ffb155',.114*scale)


def leaves(s,label,shoots,mat='leaf'):
    # Each leaf has its own midrib; small bends break the flat cutout silhouette.
    verts=[]
    faces=[]
    for x,y,z,l,w in shoots:
        t=s.r(0,tau)
        v=s.r(-.4,.75)
        a,b=cos(t),sin(t)
        i=len(verts)
        for u,p,k in [(0,0,0),(.43,1,.09),(.5,0,.18),(.43,-1,.09),(1,0,0)]:
            verts.append((x+u*l*a-p*w*b,y+u*l*b+p*w*a,z+(u*v+k)*l))
        faces.extend([(i,i+2,i+1),(i,i+3,i+2),(i+1,i+2,i+4),(i+2,i+3,i+4)])
    if verts:
        obj=s.mesh(label,verts,faces,mat)
        if label=='新茶':obj['微细叶面']=True


def canopy(s,x,y,z,h,r=.25,tone='leaf',bloom='herb',drift=(.21,.03)):
    top=(x+drift[0],y+drift[1],z+.62*h)
    s.tube('老干',(x,y,z-.16),top,r,'bark',r*.55,n=10,bevel=0)
    dark=[]
    light=[]
    for t in loop(9):
        pitch=s.r(.035,.35)*h
        root=(x+drift[0]*.85,y+drift[1]*.85,z+h*s.r(.32,.6))
        end=(top[0]+cos(t)*pitch,top[1]+sin(t)*pitch,z+.67*h+s.r(.22,.94)*h*(.38-pitch/h))
        s.tube('桠',root,end,r*.42,'bark',r*.10,n=7,bevel=0)
        for i in range(7):
            angle=t+s.r(-1.56,1.56)
            reach=s.r(.045,.16)*h
            a=(end[0]+cos(angle)*reach,end[1]+sin(angle)*reach,end[2]+h*s.r(.01,.18))
            s.tube('细枝',end,a,r*.09,'bark',.009,n=5,bevel=0)
            for k in range(38):
                u=s.r(0,tau)
                radius=sqrt(s.r(.004,1))*h*.063
                q=(a[0]+radius*cos(u),a[1]+radius*sin(u),a[2]+s.r(-.22,.26),s.r(.079,.21),s.r(.035,.087))
                (light if k%3==0 else dark).append(q)
    leaves(s,'背阴枝叶',dark,tone)
    leaves(s,'透光新梢',light,bloom)


def braced(s,label,edges,top,h=.68,th=.125,axis='X'):
    for d in [-1,1]:
        x,y=edges
        s.beam(label,(x,y,top-h),(x+(d*h if axis=='X' else 0),y+(d*h if axis=='Y' else 0),top),th,th,'wood')


def tiles(s,rect,z,across=.68,deep=.54,choices=('stone','road'),gap=.009):
    x0,y0,x1,y1=rect
    n=max(1,round((y1-y0)/deep))
    for row in range(n):
        x=x0
        a=y0+(y1-y0)*row/n
        b=y0+(y1-y0)*(row+1)/n
        while x<x1-.02:
            w=across*s.r(.7,1.29)*(.51 if x==x0 and row%2 else 1)
            if x+w>x1-across*.36:w=x1-x
            s.floor('错缝面石',x+gap/2,a+gap/2,x+w-gap/2,b-gap/2,z+s.r(-.002,.002),
                    s.rnd.choice(choices),.057,.006)
            x+=w


def fieldstone(s,label,a,b,rows,t=.36,rise=.18,length=.47,mats=('rock','stone','road')):
    """Irregular convex block ends, broken corners and a continuous inset rubble core."""
    from math import atan2,hypot
    dist=hypot(b[0]-a[0],b[1]-a[1])
    yaw=atan2(b[1]-a[1],b[0]-a[0])
    bottom=a[2] if len(a)==3 else 0
    s.wall(label+' · 芯',a,b,rise*rows-.008,t*.78,'rock',.004)
    for j in range(rows):
        u=0
        while u<dist-.005:
            w=length*s.r(.61,1.5)*(.59 if j%2 and u==0 else 1)
            if u+w>dist-.47*length:w=dist-u
            d=t*s.r(.92,1.12)
            h=rise*s.r(.89,1.02)
            r=min(.086,w*.19,d*.21)
            x,y=a[0]+(u+.5*w)*cos(yaw),a[1]+(u+.5*w)*sin(yaw)
            w0=w/2
            d0=d/2
            ring=[(-w0+r,-d0),(w0-r,-d0),(w0,-d0+r),(w0,d0-r),
                  (w0-r,d0),(-w0+r,d0),(-w0,d0-r),(-w0,-d0+r)]
            verts=[(xx*scale*s.r(.94,1.035),yy*scale*s.r(.91,1.08),z*h+s.r(-.009,.009))
                   for z,scale in [(0,.81),(.18,1),(.8,1),(1,.85)] for xx,yy in ring]
            block=s.mesh(label,verts,sides(8,4),s.rnd.choice(mats),(x,y,bottom+j*rise),bevel=.006)
            block.rotation_euler.z=yaw
            u+=w


def paving(s,x,y,z,w,d,mat='road'):
    pts=[(-.35,-.47),(.25,-.50),(.48,-.24),(.49,.27),(.28,.5),(-.32,.47),(-.49,.27),(-.45,-.31)]
    pts=[(w*(a+s.r(-.07,.07)),d*(b+s.r(-.052,.052))) for a,b in pts]
    verts=[(a*scale,b*scale,k) for k,scale in [(-.14,.86),(-.04,1),(0,.94)] for a,b in pts]
    result=s.mesh('步石',verts,sides(8,3),mat,(x,y,z),bevel=.01)
    result.rotation_euler.z=s.r(-.13,.13)


def hills(s,center,radius=32,h=8):
    # Closed annular ridges surround the set. Irregular height, continuous at the seam.
    cx,cy=center
    for i,mat in enumerate(['moss','leaf','slate','rock']):
        verts=[]
        faces=[]
        n=210
        for k in range(10):
            for j,t in enumerate(loop(n)):
                a=t+.759*i
                ridge=h*(.62+.34*i+.201*cos(6*a)+.11*sin(11*a+i)
                         +.068*sin(17*a-i)+.045*cos(32*a)+.019*sin(59*a))
                dist=radius*(.55+.456*i+.061*k+.028*sin(12*a)+.032*sin(7*a+k*.13))
                z=-3.3+ridge*max(0,1-abs((k-6.2)/5.8)**1.37)+s.r(-.22,.19)
                verts.append((cx+dist*cos(t),cy+dist*sin(t),z))
                if k:
                    faces.append(((k-1)*n+j,k*n+j,k*n+(j+1)%n,(k-1)*n+(j+1)%n))
        s.mesh('远山连脊',verts,faces,mat,smooth=True)


def hedge(s,line,mat='moss',radius=.55):
    # Branching evergreen hedge, clipped to a rounded crown, with a loose fringe of leaves.
    pts=[]
    new=[]
    n=16
    for j,(x,y,z) in enumerate(line):
        contour=radius*(.8 if j==0 or j==len(line)-1 else 1)
        for a in loop(n):
            u=s.r(.9,1.11)
            dx=cos(a)*contour*u
            dz=sin(a)*contour*u
            pts.append((x+s.r(-.057,.057),y+dx,z+dz))
            if j%2 or dz<-.076:continue
            for _ in range(4):
                new.append((x+s.r(-.13,.13),y+dx+s.r(-.04,.04),z+dz+s.r(-.02,.02),
                            s.r(.079,.151),s.r(.025,.061)))
    s.mesh('茶垄',pts,sides(n,len(line)),mat,smooth=True)
    leaves(s,'新茶',new,'herb')


def coals(s,x,y,z,w,d):
    for j in range(7):
        u=x+(j-3)*w*.121
        s.tube('炭化柴',(u+s.r(-.02,.02),y-d*.46,z+.035),(u+s.r(-.085,.085),y+d*.46,z+.087),
            s.r(.032,.057),'char',r2=.063,n=8)
    for _ in range(67):
        r=s.r(.011,.047)
        s.rock('炽炭',(x+s.r(-.46,.46)*w,y+s.r(-.42,.42)*d,z+s.r(.025,.131)),(r,r*1.34,r*s.r(.55,1.45)),
               s.rnd.choice(['red','char','fire','fire']),5)
    for j in range(13):
        u,v=x+s.r(-.28,.28)*w,y+s.r(-.35,.26)*d
        a=s.r(.083,.251)
        r=s.r(.018,.052)
        pts=[(u+r*m*cos(t)+dx,v+r*m*sin(t),z+.077+h*a)
             for m,h,dx in [(1,0,0),(.61,.44,.019),(.36,.69,.004),(.045,1,-.027)] for t in loop(7)]
        s.mesh('余焰',pts,sides(7,4),'fire',smooth=True)


def boarding(s,x0,y0,x1,y1,z,w=.226,length=3.8,tones=('wood','wood','wood','cedar')):
    """Whole- and half-length floorboards stagger their joints across neighbouring courses."""
    n=round((x1-x0)/w)
    w=(x1-x0)/n
    for i in range(n):
        x=x0+i*w
        y=y0
        while y<y1-.01:
            end=y+length*s.r(.87,1.07)*(.54 if y==y0 and i%2 else 1)
            if end>y1-length*.28:end=y1
            s.floor('企口地板',x+.0017,y+.002,x+w-.0017,end-.002,z+s.r(-.001,.001),s.rnd.choice(tones),.06,.003)
            y=end


def mail(s,x,y,z,l=.57,r=.112,axis='Y',mat='canvas'):
    """Tied roll, its axis parallel to the wall. z is the shelf surface."""
    from mathutils import Vector
    from blocks import align
    origin=Vector((x,y,z+r))
    u=Vector((1,0,0)) if axis=='X' else Vector((0,1,0))
    h,q=align(origin,origin+u)
    n=28
    rings=[(-.493,.83),(-.476,.96),(-.352,1),(-.255,.894),(-.206,.991),
           (0,1.04),(.215,1),(.26,.9),(.34,1),(.474,.958),(.492,.86)]
    pts=[(cos(t)*r*b*s.r(.934,1.035),sin(t)*r*b*s.r(.944,1.035),l*a+s.r(-.006,.006))
         for a,b in rings for t in loop(n)]
    s.mesh('布包',pts,sides(n,len(rings)),mat,origin,q,smooth=True)
    for d in [-1,1]:
        p=origin+u*d*l*.26
        s.hoop('扎绳',p,r*.877,r*.982,.019,'reed',axis,22)
        for j in range(3):
            s.hoop('包头卷边',origin+u*d*l*.497,(.174+.184*j)*r,(.251+.184*j)*r,.012,mat,axis,24)


def sack(s,x,y,z,r=.27,h=.697):
    rings=[(0,.61),(.062,.888),(.284,1.02),(.526,.971),(.748,.83),(.863,.5),(.897,.19),(.933,.245),(1,.404)]
    n=32
    verts=[]
    for a,b in rings:
        for t in loop(n):
            radial=r*b*(1+s.r(-.033,.03)+(.014+.055*a)*cos(t*9))
            verts.append((cos(t)*radial+r*.077*a*a,sin(t)*radial*.912,h*a+s.r(-.029,.03)*a*a))
    s.mesh('粗麻袋',verts,sides(n,len(rings)),'canvas',(x,y,z),smooth=True)
    for dz in [0,.014]:
        s.hoop('麻绳',(x+r*.061,y,z+h*.89+dz),r*.175,r*.296,.018,'reed',n=22)


def snowline(s,cx,cy,r,h):
    """Distant ridge and a broken snow line on the same geometry."""
    for layer,mat in enumerate(['basalt','slate']):
        n=470
        verts=[]
        faces=[[],[]]
        for j in range(17):
            v=j/16
            for i,t in enumerate(loop(n)):
                angle=t+layer*.456
                peak=1+.21*cos(13*angle)+.123*sin(35*angle)+.056*cos(64*angle)-.17*sin(5*angle)
                a=r*(1.27+.22*v+.14*layer+.014*cos(55*t)+.016*sin(17*t+v))
                z=h*(peak*(.21+.79*v)+.025*sin(113*angle+v)+s.r(-.022,.024))*(.69+.41*layer)-3.3
                verts.append((cx+a*cos(t),cy+a*sin(t),z))
                if j:
                    k=(i+1)%n
                    snow=z>h*(.663-.07*cos(12*angle)+.043*sin(65*t))
                    faces[int(snow)].append(((j-1)*n+i,j*n+i,j*n+k,(j-1)*n+k))
        for group,tint in zip(faces,[mat,'snow']):
            if group:
                used=sorted({k for f in group for k in f})
                idx={k:i for i,k in enumerate(used)}
                s.mesh('雪岭' if tint=='snow' else '裸岩山脊',[verts[k] for k in used],
                  [tuple(idx[k] for k in f) for f in group],tint)


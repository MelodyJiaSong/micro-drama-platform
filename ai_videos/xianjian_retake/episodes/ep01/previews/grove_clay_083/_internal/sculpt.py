from targets import *
from random import Random
def rock(n=6,depth=.56):
    a=np.arange(n)*tau/n
    s=np.cos(a);q=np.sin(a)
    levels=[(-.25,.76,0.),(.04,1.,.02),(.68,.754,.22),(.92,.35,.33),(.99,.02,.21)]
    ps=np.array([np.stack((np.cos(a+theta)*r,depth*(h+.073*np.sin(a*2.375)),np.sin(a+theta)*r),1) for h,r,theta in levels])
    a,i=surface(ps,None,True)
    return polygon(a[:,:3],i)
def forest(b):
    R=Random(35);rand=R.uniform
    b.add(polygon([[-39,0,-38],[39,0,-38],[39,0,32],[-39,0,32]],[[0,3,1],[1,3,2]],Y),.578,SOIL)
    stone=rock()
    def tree(x,z,r,h):
        col=rand(.32,.47)
        if z<-6.:col+=.105
        if z>-3:col=.373
        origin=V(x,-.08,z)
        vec=V(rand(-1.23,1.23),h,rand(-.84,.84))
        ps=np.array([origin,origin+.052*vec,origin+.145*vec,origin+.35*vec,origin+.68*vec,origin+vec])
        b.tube(ps,r*V(1.66,1.16,1.,.828,.621,.358),col,TREES,9)
        if z>-6.:
            for i in range(5):
                d=rot(Ry(i*72+rand(-9,9)),X)
                dist=rand(1.856,3.312)
                b.tube([origin+Y*r*1.522,origin+d*r*1.16+Y*.17,origin+d*r*dist],[r*.621,r*.398,.026],col,TREES,5)
        for i in range(2):
            q=ps[3+i]
            y=rot(Ry(rand(0,360)),V(rand(1.266,2.471),rand(1.512,2.712),0))
            end=q+y
            b.tube([q,q+y*.561-Y*.31,end],[r*.64,r*.41,.04],col,TREES,7)
            b.add(stone,rand(.35,.524),TREES,T(end)@Ry(rand(0,360))@S(2.31,1.721,1.842))
    for x,z,r in [(-7.13,-2.314,.476),(-4.508,-3.16,.651),(-2.367,-4.826,.287),(.324,-4.741,.374),(2.257,-4.104,.261),(5.817,-2.987,.745),(7.502,-3.614,.394)]:
        tree(x,z,r,rand(7.832,10.837))
    for row in range(3):
        for i in range(17):
            tree(-14.+i*1.824+rand(-.62,.62),-6.761-row*3.71+rand(-.826,1.),rand(.167,.69),rand(6.72,12.23))
    for i in range(95):
        x,z=rand(-12.,12.),rand(-5.451,-2.512)
        r=rand(.167,.752)
        b.add(stone,rand(.356,.542),TREES,T(x,-.052,z)@Ry(rand(-180,180))@S(r,r*rand(.56,1.61),r))
    tuft=combine(*[transformed(leafshape(.19,.068,.04,4),Ry(i*52.)@Rx(23.+9.*i)@S(rand(.175,.48))) for i in range(7)])
    for i in range(203):
        x,z=rand(-10,10),rand(-3.789,-2.007)
        b.add(tuft,rand(.36,.49),TREES,T(x,0,z)@Ry(rand(0,360))@S(rand(.353,1.39)))
    for i in range(101):
        x=rand(-8.5,9.7);z=rand(-2.64,2.701)
        if abs(z)<1.65 and rand(0,1)<.83:continue
        b.add(stone,rand(.404,.568),TREES,T(x,-.007,z)@Ry(rand(-180,180))@S(rand(.041,.218),rand(.036,.095),rand(.056,.135)))
    # A few tiny chips help judge planted boots and travel distance.
    for i in range(83):
        x=rand(-7.,8.6);z=rand(-2.2,2.754)
        b.add(polygon([[-.027,.001,0],[.033,.001,-.012],[.021,.001,.026]],[[0,1,2]],Y),.414,TREES,T(x,0,z)@Ry(i*11.27))
def polyorb(n=8,k=6):
    v,i=orb(n,k)
    return polygon(v[:,:3],i)
def monster(b,index):
    name='item'+str(index)
    b.use(name)
    nearBlack=.165;charcoal=.229
    if index==0:
        b.add(polyorb(11,8),.419,SHELL,S(.329,.313,.348))
        b.add(polyorb(8,4),.142,SHELL,T(0,.021,.238)@S(.263,.166,.117))
        for i in range(8):
            m=Rz(i*45+22.5)@T(0,.183,-.063)@Rx(-18.)
            b.ring([(0.,.122),(.111,.103),(.177+.008*(i%2),.0005)],.329 if i%2 else .473,SHELL,5,M=m)
        for s in [-1,1]:
            b.add(cube(),.96,LIT,T(s*.098,.047,.341)@Rz(s*22.)@Ry(s*9.)@S(.064,.018,.009))
    else:
        pts=[[0,.435,-.094],[-.352,.066,0],[0,.057,.379],[.352,.066,0],[0,.068,-.326],[0,-.278,0]]
        shell=polygon(pts,[[0,1,2],[0,2,3],[0,3,4],[0,4,1],[5,2,1],[5,3,2],[5,4,3],[5,1,4]])
        b.add(shell,.23,SHELL)
        b.add(cube(),.146,SHELL,T(0,.023,.214)@S(.22,.084,.118))
        b.add(cube(),.94,LIT,T(0,.051,.36)@S(.164,.019,.008))
        for s in (-1,1):
            m=Rz(-s*27.)@T(.141*s,.133,-.064)@Rx(-26.)
            b.ring([(0,.112),(.09,.137),(.382,.003)],.196,SHELL,4,M=m)
            b.ring([(0,.074),(.105,.101),(.296,.005)],.295,SHELL,4,M=Rz(-s*87.)@T(0,.201,-.019)@Rx(-26.))
    for s in (-1,1):
        b.use(name+'leg'+str(s))
        b.tube([[0,0,0],[.081*s,-.061,-.064],[.117*s,-.157,.042],[.113*s,-.177,.156]],[.082,.065,.081,.017],nearBlack,SHELL,6)
        b.use(name+'claw'+str(s))
        b.tube([[0,0,0],[s*.118,-.024,.05],[s*.16,-.103,.128],[s*.139,-.11,.269]],[.057,.08,.059,.004],charcoal,SHELL,6)
    b.use(0)
def move_small(b,index,t,p):
    x,y,z,yaw,pitch,roll,act,sz=p
    dead=smooth(11.64,12.059,t) if index==0 else smooth(18.38,18.79,t)
    f=1.-dead
    bounce=1.+f*(.037*sin(7.45*t)*(.91-act)-.13*smooth(.41,.297,y))
    m=T(x,y,z)@S(sz/sqrt(bounce),sz*bounce*(1.-.25*dead),sz)@Ry(yaw)@Rx(pitch)@Rz(roll)
    name='item'+str(index)
    b[name]=m
    for s in (-1,1):
        angle=s*f*sin(12.52*t)
        b[name+'leg'+str(s)]=m@T(.101*s,-.154,.023)@Rx(-act*62.+angle*16.)@Rz(s*18.*(1.-act))
        b[name+'claw'+str(s)]=m@T(.153*s,-.071,.026)@Ry(-s*32.*act)@Rx(-39.*act+angle*14.)
    return m

def keeper(b):
    b.use('king')
    b.add(polyorb(10,7),.174,SHELL,S(.568,.682,.61))
    b.add(polyorb(9,6),.286,SHELL,T(-.083,.011,.0)@S(.529,.51,.539))
    b.use('heart')
    b.add(polyorb(8,5),.95,CLAY,T(-.456,.065,.0)@S(.235,.257,.258))
    b.add(polyorb(5,5),.156,SHELL,T(-.644,.06,.002)@S(.051,.108,.091))
    b.add(cube(),.921,LIT,T(-.686,.072,.001)@S(.016,.07,.015))
    # Wedge-shaped armour hangs off individual hinges around the core.
    points=[[.062,-.081,-.001],[-.126,.099,-.205],[.035,.302,-.226],[.25,.767,0],[.035,.302,.226],[-.126,.099,.205],[-.234,.26,.0],[.151,.145,0]]
    panel=polygon(points,[[0,1,6],[1,2,6],[2,3,6],[3,4,6],[4,5,6],[5,0,6],[1,0,7],[2,1,7],[3,2,7],[4,3,7],[5,4,7],[0,5,7]])
    for i in range(10):
        b.use('plate'+str(i))
        b.add(panel,[.218,.348,.256][i%3],SHELL)
        b.tube([[.0,.024,0.],[-.234,.26,.0],[.25,.767,0]],[.012,.021,.004],.383,JOINT,5)
    for i in range(4):
        b.use('horn'+str(i))
        b.tube([[0,0,0],[.053,.242,.012],[.139,.482,.0],[.106,.663,-.02],[-.058,.8,-.051]],[.126,.135,.112,.053,.004],.227,SHELL,6)
    for i in range(4):
        b.use('upperRoot'+str(i))
        b.ring([(-.036,.106),(.188,.142),(.352,.085)],.211,SHELL,7)
        b.use('lowerRoot'+str(i))
        b.ring([(-.04,.079),(.096,.105),(.31,.143),(.372,.04)],.162,SHELL,6)
        b.use('knuckle'+str(i))
        b.add(polyorb(6,4),.27,SHELL,S(.136))
        b.use('toes'+str(i))
        b.add(rock(5,.712),.178,SHELL,T(0,-.044,0)@S(.255,.24,.157))
    b.use(0)


def keeper_rig(b,t,q):
    x,y,z,pitch,opening,yaw,jump=q
    dead=smooth(40.61,41.406,t)
    awake=smooth(18.497,18.889,t)
    fall=smooth(40.384,41.147,t)
    norm=1.-dead
    c=V(x,y,z)
    scale=V(1.,.738+.262*smooth(.603,1.09,y-jump),1.)*mix(1.,.653,dead)
    m=T(c)@Ry(yaw)@Rz(pitch)@S(*scale)*1.
    if awake==0:m=T(0,-18,0)
    b['king']=m
    k=window(t,38.743,39.211,40.193,40.598)
    b['heart']=m@T(-.233*k,0,.053*k)@S(1.,1.+.23*k,1.+.16*k)
    for i in range(10):
        a=360.*i/10
        flex=4.*sin(4.45*t+1.64*i)*norm
        split=window(t,38.29,39.064,40.197,40.46)
        op=opening
        if t<38.16 and i not in [0,1,9]:op*=.37
        angle=111.-67.*op+flex-67.*split
        origin=m@Rx(a)@T(-.235,.497,0.)
        h=origin@Rz(angle)@S(-.983,1.,.867)
        # Armour detaches only after the horizontal cut.
        dt=max(0.,t-40.24-.031*(i%4))
        k=smooth(0.,.738+.031*(i%5),dt)
        if dt>0:
            dx=cos(i*2.154+.614)*(.75+.174*(i%3))
            dz=sin(i*2.154+.614)*(.963+.137*(i%3))
            goal=V(4.674+dx,.076+.03*(i%2),-.149+dz)
            h[:3,3]=mix(h[:3,3],goal,k)+Y*(.36+.11*(i%4))*sin(pi*k)
            # Stable settling transform, with the last part of the tumble parallel to the ground.
            tt=smooth(.14,.909,k)
            h=h@Rz(k*281.)@Rx(k*161.+sin(pi*k)*54.)
            m1=Ry(i*137.1)@Rz(88.)@S(.413,.878,.819)
            h[:3,:3]=mix(h[:3,:3],m1[:3,:3],tt)
        b['plate'+str(i)]=h
    for i in range(4):
        s=1 if i%2 else -1
        h=(i//2)
        wind=window(t,30.85,31.853,31.928,32.209)
        angle=-39.+23.*h+wind*43.+sin(t*4.2+i)*5.*norm+22.*opening
        b['horn'+str(i)]=m@T(.131+.186*h,.437,.19*s)@Rx(s*(17+14*h+23*opening))@Rz(angle)@S(.92,1.03-.21*h+.23*wind,.99)
    # Four jointed leg chains stay planted between hops.
    lock=max(window(t,20.03,20.264,26.42,26.781),window(t,30.346,30.757,37.598,37.911))
    bias=4.13 if t>30. else 3.98
    for i in range(4):
        s=1 if i%2 else -1
        f=1 if i//2 else -1
        aa=pt(m,[.311*f,-.26,.221*s])
        centre=V(mix(x,bias,lock),jump+.057,mix(z,-.086,lock))
        if not awake:centre[1]=-19
        end=centre+V(f*(.577+.261*max(0.,1.046-y)),0.,s*.562)*mix(1.,.47,dead)
        elbow=mix(aa,end,.465)+V(f*.272,.11+.061*sin(i*1.61+7.*t)*norm,.247*s)*norm
        b['upperRoot'+str(i)]=along(aa,elbow,Y,.352)
        b['lowerRoot'+str(i)]=along(elbow,end,Y,.358)
        b['toes'+str(i)]=T(end)@Ry(s*f*-46.)
        b['knuckle'+str(i)]=T(elbow)
    return m


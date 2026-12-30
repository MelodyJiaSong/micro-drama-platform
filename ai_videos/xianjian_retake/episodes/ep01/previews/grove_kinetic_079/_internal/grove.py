from geo import *
import random

def terrain(x,z):
    d=np.maximum(-z-1.58,abs(x)-6.25)
    u=np.clip(d*.5,0.,1.)
    return -.039+.04*np.minimum(5,np.maximum(0,d))**1.4+u*(.099+.114*np.sin(2.09*x+1.27*z)+.12*np.sin(1.558*x-1.92*z)+.25*np.cos(z*1.1-x*.57))+.013*np.sin(x*3.-z*1.41)*np.sin(z*3.4)
def stone(rng,k):
    ring=[]
    n=6+k%4
    off=np.arange(n)*tau/n+rng.uniform(-.23,.23)
    a=off+np.array([rng.uniform(-.13,.13) for i in range(n)])
    b=np.array([rng.uniform(.79,1.15) for i in range(n)])
    for y,r in [(-.64,.72),(-.06,1.),(.38,.88),(.63,.54),(.76,.08)]:
        v=b*r*np.array([rng.uniform(.86,1.08) for i in range(n)])
        ring.append(np.stack((np.cos(a)*v,y+np.array([rng.uniform(-.135,.11) for i in range(n)]),np.sin(a)*v),1))
    m=surface(np.array(ring),None,True)
    v,idx=m;v=v[idx].copy();p=v[:,:3].reshape(-1,3,3)
    fn=units(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))
    v[:,3:6]=units(.3*v[:,3:6]+.7*np.repeat(fn,3,axis=0))
    return v,np.arange(len(v))
def canopy():
    R=np.random.default_rng(840)
    mesh=[]
    for i in range(30):
        ang=R.uniform(-pi,pi); radius=R.uniform(.06,1.03)
        offset=V(cos(ang)*radius,R.uniform(-.31,.37),sin(ang)*radius)
        h=R.uniform(.285,.63)
        mesh.append(transformed(leafshape(.089,.53,.164,5),T(offset)@Ry(R.uniform(-180,180))@Rx(R.uniform(51,148))@S(h)))
    return combine(*mesh)
def dryleaf():
    x=np.array([0,-.4,-.27,-.56,-.24,-.25,-.078,0,.13,.29,.25,.56,.23,.36])
    y=np.array([0,.19,.21,.50,.41,.78,.61,1.,.615,.789,.45,.525,.205,.175])
    z=np.abs(x)*.32+.16*(y-.41)**2
    p=np.vstack([np.array([0,.33,-.065]),np.stack((x,y,z),-1)])
    m=polygon(p,[[0,i+1,1+(i+1)%len(x)] for i in range(len(x))])
    return m
def lamp(b,P,K=1.,tilt=0):
    def part(rows,c,mat=ROCK,n=8):
        b.ring(rows,c,mat,n,M=m,phase=pi/n)
    m=T(P)@Ry(tilt)@S(K)
    a='52605c';dark='283838';ed='9b946c'
    part([(0,.294),(.12,.29),(.16,.208),(.18,.151),(.5,.092),(.709,.146),(.75,.206),(.80,.263),(.83,.26)],a)
    part([(.15,.197),(.17,.211),(.18,.16)],dark)
    part([(.763,.242),(.792,.263)],ed)
    part([(.822,.165),(1.143,.164)],'ffac4a',GLOW,n=6)
    for i in range(6):
        u=m@Ry(i*60)@T(.178,0,0)
        b.ring([(.816,.035),(1.162,.041)],dark,ROCK,5,M=u)
    part([(1.13,.23),(1.16,.282),(1.19,.353),(1.21,.356),(1.22,.30),(1.258,.22),(1.34,.104),(1.37,.052)],'475455',ROCK,6)
    part([(1.186,.357),(1.213,.359)],'8b8a5d',ROCK,6)
    part([(1.345,.082),(1.383,.065),(1.42,.088),(1.49,.03),(1.54,.004)],'56675d')
    part([(.517,.105),(.595,.122)],'ab3921',ROBE)
    b.tube([[0,.54,.11],[.035,.39,.16],[-.04,.3,.23],[-.08,.18,.28]],[.045,.041,.032,.025],'bf3b22',ROBE,h=Z,f=.16,M=m)
def forest_sanctum(b,x,y,z,sz):
    m=T(x,y,z)@Ry(18)@S(sz)
    for j in range(3):
        k=1.-.13*j
        mm=m@T(0,1.92*j,0)@S(k,1.,k)
        b.ring([(0,1.2),(1.48,1.18)],'593e32',BARK,4,M=mm,phase=pi/4)
        for i in range(4):
            for a in [-.68,0.,.68]:
                b.ring([(0,.078),(1.51,.071)],'51322a',BARK,6,M=mm@Ry(i*90)@T(a,0,.863))
        b.ring([(1.33,1.33),(1.47,1.6),(1.64,2.41),(1.72,2.42),(1.78,1.82),(2.13,.82),(2.27,.3)],'243945',ROCK,4,M=mm,phase=pi/4)
        for a in range(4):
            b.tube([[.15,2.25,0.],[.88,2.04,0.],[1.65,1.83,0.],[2.20,1.83,0.],[2.55,2.04,0.]],[.1,.093,.083,.079,.033],'374441',ROCK,7,M=mm@Ry(45+90*a))
    b.ring([(5.67,.21),(6.105,.17),(6.62,.052),(6.8,.098),(7.3,.01)],'1c2b2f',ROCK,8,M=m)

def build_forest(b):
    R=random.Random(2647);u=R.uniform;pick=R.choice
    def tint(c,a=.8,h=1.15):return rgb(c)*u(a,h)
    def splat(mesh,arr,cs,mat=0,j=0.):
        if len(arr)>0:b.spread(mesh,arr,cs,mat,extra=j)
    b.use(0)
    b.ell(O,(75,75,75),'709993',SKY,24,16)
    x,z=np.meshgrid(np.linspace(-20.,20.,154),np.linspace(-24.,14.,144))
    y=terrain(x,z)+.0242*np.clip(1.56-np.abs(z),0.,1.)
    b.add(surface(np.stack([x,y,z],-1)),'626b59',GROUND)
    stones=[stone(R,i) for i in range(7)]
    for k,msh in enumerate(stones):
        mats=[];cols=[]
        for i in range(84):
            x,z=u(-9.,9.),u(-8.,4.)
            a=u(.075,.43) if abs(z)>1.5 else u(.015,.081)
            if abs(z)>2.98:a*=u(1.47,3.28)
            if abs(x)<2.35 and z<0:a*=.172
            elif abs(x)<4.6 and z<0:a*=.68
            if z>1.5 and abs(x)<6.2:a=min(.085,.21*a)
            if abs(x)<4.5 and abs(z)<.7:continue
            mats.append(T(x,terrain(x,z),z)@Ry(u(-180,180))@S(a*1.1,a*u(.57,1.72),a))
            cols.append(tint(pick(['394f4d','435052','54675b','283f44','556358'])))
        for i in range(53):
            x,z=u(-8.,8.),u(-2.1,2.08)
            r=u(.029,.167)
            mats.append(T(x,-.035,z)@Ry(u(0,360))@S(r,.023,r*.68))
            cols.append(tint('767464'))
        for i in range(10):
            x,z=u(-18,18),u(-25,-9)
            if abs(x)<3:x+=5.8
            mats.append(T(x,0,z)@Ry(u(-60,50))@S(u(1.1,2.8),u(1.,5.2),u(.8,2.42)))
            cols.append(tint('274752'))
        splat(msh,mats,cols,ROCK)
    for ix in range(-6,7):
        w=u(.6,1.18)
        x=ix*1.15+u(-.12,.12)
        for j in [-1,0,1]:
            z=j*.87+u(-.17,.17)
            mesh=pick(stones)
            b.add(mesh,tint(pick(['76786b','686e65','747369','627069']),.92,1.06),GROUND,T(x,-.049,z)@Ry(u(-35,35))@S(w,.066,u(.53,.92)))
    forest_sanctum(b,-.64,1.05,-14.3,.87)
    for xx,zz,k,a in [(-4.26,-1.92,1.09,48),(3.68,-2.45,1.36,12),(5.91,-4.7,1.01,19),(-6.1,-5.16,1.38,12),(.05,-7.1,.86,47),(-1.73,-7.15,.97,27),(-5.9,2.75,1.24,26),(6.25,2.88,1.12,75)]:
        lamp(b,(xx,terrain(xx,zz)-.05,zz),k,a)
    clusters=[]
    def tree(x,z,r,high=False,lean=0.):
        y=terrain(x,z)-.17
        h=u(8.5,14.)
        t=np.array([0,.55,1.1,2.6,4.38,5.81,7.3,h])
        drift=u(-.16,.16)
        a=np.array([x, y,z])+np.column_stack((np.sin(t*1.27)*r*.25+t*lean,t,np.cos(t*1.14)*r*.19+t*drift))
        c=tint(pick(['233a3c','2c3a3c','3f4140','4b3e35','2b3a40','413531']),.78,1.16)
        b.tube(a,np.array([1.88,1.29,1.,.94,.92,.74,.41,.18])*r,c,BARK,14 if high else 8)
        if high:
            for k in range(9):
                d=u(0,tau)
                e=V(cos(d),0,sin(d));side=cross(e,Y)
                ps=[]
                for i,l in enumerate([.36,.81,1.54,2.08,3.1,4.18]):
                    v=a[0]+e*l*r+side*sin(1.6*i+d)*r*.35
                    v[1]=terrain(*v[[0,2]])+r*[1.94,1.1,.52,.27,.06,-.12][i]
                    if abs(v[2])<1.76 and abs(v[0])<5.:v[1]-=.42
                    ps.append(v)
                b.tube(ps,r*np.array([.22,.41,.32,.213,.117,.018]),c*u(.81,1.23),BARK,8)
            for k in range(7):
                ang=u(0,tau)
                strand=[]
                for k2 in range(7):
                    theta=ang+k2*.091
                    strand.append(a[k2]+V(cos(theta),0,sin(theta))*r*[1.3,1.21,.962,.894,.9,.71,.42][k2])
                b.tube(strand,r*np.array([.31,.15,.1,.076,.058,.053,.005]),c*u(.66,1.16),BARK,5)
        for k in range(4 if high else 2):
            start=R.choice([3,4,4,5,6]);pos=a[start]
            yaw=u(-pi,pi);d=V(cos(yaw),0,sin(yaw));e=cross(d,Y)
            w=u(1.16,2.52)
            ps=[pos,pos+d*w*.55+Y*u(.28,.91),pos+d*w+Y*u(.5,1.41)+e*.14,pos+d*w*1.48+Y*u(1.,2.4)+e*.47]
            b.tube(ps,r*V(.63,.428,.252,.04),c,BARK,7)
            for p in ps[2:]:clusters.append((p,u(.9,1.93)))
            if high:
                for h2 in [1,-1]:
                    p=ps[2]+e*h2*u(.55,1.33)+d*w*.45+Y*u(.19,1.21)
                    b.tube([ps[1],ps[2],p],[r*.22,r*.18,.018],c,BARK,6)
                    clusters.append((p,u(.51,1.18)))
    for x,z,r,lean in [(-5.64,-2.7,.72,-.18),(-3.31,-3.67,.51,-.04),(4.82,-3.79,.86,.19),(2.63,-4.32,.35,.08),(1.9,-6.7,.24,-.12),(-2.4,-6.35,.31,.095),(-7.9,1.76,.81,.13),(7.95,.34,.6,.22),(-6.42,3.2,.73,-.23),(6.48,3.2,.56,.14),(-3.71,-7.51,.62,.14)]:
        tree(x,z,r,True,lean)
    for i in range(65):
        x,z=u(-17,17),u(-19,-5.22)
        if abs(x)<1.68 and z>-15:continue
        tree(x,z,u(.14,.62),False,u(-.19,.19))
    for i in range(19):
        x,z=pick([-1,1])*u(7.,15),u(-4,7.)
        tree(x,z,u(.2,.63),False,u(-.17,.17))
    for key in [0,1]:
        mats=[];cols=[]
        for p,r in clusters:
            if p[1]>8.5 or p[2]<-13.3:continue
            if abs(p[0])<3.3 and p[2]>-2.:continue
            c=tint(pick(['184842','295d40','437342','74843c','306340','526f36','266055']) if key==0 else pick(['3d783b','7d9b42','5a8c44','446c2c','669343']))
            if p[2]>-4 and p[1]<5.9 and u(0,1)<.31:c=tint('b55821')
            if key==0:
                mats.append(T(p)@Ry(u(0,360))@S(.73*r,u(.41,.71)*r,r*.69));cols.append(c*.75)
            else:
                for k in range(27):
                    d=V(u(-1,1),u(-.45,.38),u(-1,1))
                    mats.append(T(p+unit(d)*r*V(.85,.4,.94))@Ry(u(0,360))@Rx(u(58,119))@S(u(.24,.62)))
                    cols.append(c*u(.7,1.3))
        if key==0:splat(canopy(),mats,np.array(cols)*.85,LEAF)
        else:splat(leafshape(.23,.226,.08,4),mats,cols,LEAF,.57)
    for k in range(5):
        mats=[];cols=[]
        for i in range(470):
            x=u(-8.6,8.6);z=pick([-1,1])*u(1.37,5.6)
            y=terrain(x,z)
            if abs(z)<1.66 and R.random()<.77:continue
            a=u(.12,.51)*min(1.,.45+abs(z)*.141)
            if z>0 and abs(x)<5.5:a*=.27
            c=tint(pick(['4d702f','7a9333','246248','6f8c39','95a042','327755','3b6931']))
            for j in range(R.randint(4,10)):
                h=max(.03,a*u(.34,1.28))
                m=T(x+u(-.07,.07),y-.053,z+u(-.068,.068))@Ry(u(0,360))@Rx(u(-12.,55.))@S(h*u(.72,1.24),h,h)
                mats.append(m);cols.append(c*u(.74,1.24))
        splat(leafshape(.11+.045*k,.065+.016*k,.1,5),mats,cols,GRASS,.5)
    mats=[];cols=[]
    for k in range(107):
        x=u(-8.,8.);z=pick([-1,1])*u(1.79,4.25)
        root=T(x,terrain(x,z)-.026,z)@Ry(u(-180,180))@S(u(.42,1.32)*(.38 if z>1. and abs(x)<5.5 else 1.))
        c=tint(pick(['50782e','46743c','669445','2d7355','58863b','768e27','367052']))
        for j in range(4):
            base=root@Ry(j*90+u(-27,27))@Rx(u(27,66))
            path=bez([0.,0.,0.],[.04,.32,.03],[.0,.65,.192],[.0,.81,.43],10)
            b.tube(path,np.linspace(.009,.003,len(path)),c*1.22,GRASS,4,M=base)
            for ii in range(2,len(path)):
                for sign in [1,-1]:
                    arr=base@T(path[ii])@Rx(ii*5)@Rz(u(43,67)*sign)@S((.64-ii*.063)*.55)
                    mats.append(arr);cols.append(c*u(.79,1.25))
    splat(leafshape(.15,.19,.19,4),mats,cols,LEAF,.08)
    mats=[];cols=[]
    for k in range(1080):
        x=u(-7.9,7.9);z=u(-3.42,3.42)
        if abs(z)<1.06 and u(0,1)<.63:continue
        y=max(terrain(x,z)+.02,-.002) if abs(z)<1.5 else terrain(x,z)+.027
        size=u(.035,.127)
        mats.append(T(x,y,z)@Ry(u(-180,180))@Rx(u(77.,104.))@S(size))
        cols.append(tint(pick(['ed8827','c5451d','f4b52a','903e17','996327','954411','af7528','d94917','777231'])))
    splat(dryleaf(),mats,cols,PLAIN,0.)
    fine_grove(b)
    for seq,anchors in enumerate([[(-5.63,3.95,-2.65),(-3.31,3.29,-3.5),(-.47,2.85,-6.91),(2.65,3.42,-4.29),(4.65,3.75,-3.32)]]):
        for a,d in zip(anchors,anchors[1:]):
            a,d=V(*a),V(*d)
            sag=u(.42,.71)
            def node(t): return mix(a,d,t)-Y*4*sag*t*(1.-t)
            b.tube([node(i/12.) for i in range(13)],.019,'6b4d29',PLAIN,5)
            for t in [.2,.47,.72]:
                v=node(t)
                m=T(v)@Rz(u(-11,11))
                b.ring([(-.06,.032),(.027,.03)],'b32e1a',ROBE,7,M=m)
                for s in [1,-1]:
                    b.tube([O,V(.013*s,-.076,.009),V(.03*s,-.17,.04),V(.041*s,-.24,.114),V(.063*s,-u(.3,.48),.137)],[.03,.036,.036,.03,.024],pick(['b63818','db481b','a42b1c']),ROBE,6,Z,.08,M=m)
    return b


def fine_grove(b):
    rng=random.Random(97);u=rng.uniform;pick=rng.choice
    for i in range(21):
        m=T(-.42,.02+i*.072,-3.31-i*.468)
        b.ring([(-.19,1.),(.0,1.),(.017,.965)],'556355' if i%3 else '626756',ROCK,4,M=m@S(2.69,1.,.492),phase=pi/4)
    g=T(-.55,.79,-8.65)@S(.98)
    for s in [-1,1]:
        h=g@T(s*1.72,0,0)
        b.ring([(-.28,.184),(3.45,.162)],'903121',BARK,12,M=h)
        b.ring([(-.29,.251),(.25,.238),(.31,.198),(.44,.193)],'304342',ROCK,8,M=h)
        b.ring([(2.47,.179),(2.61,.182),(2.68,.29),(2.78,.275)],'c4934c',METAL,8,M=h)
        b.ring([(3.,.28),(3.18,.329),(3.27,.42)],'803626',BARK,8,M=h)
        b.ring([(1.322,.029),(3.31,.029)],'664c31',BARK,6,M=g@T(s*2.24,0,0))
        b.ring([(.97,.095),(1.05,.202),(1.18,.259),(1.46,.252),(1.6,.152)],'ff8037',GLOW,9,M=g@T(s*2.24,0,0))
    for y,r,c in [(2.65,.11,'9d3f26'),(3.33,.198,'873823'),(3.55,.122,'263636'),(3.715,.06,'274946')]:
        p=[V(x,y+x*x*.036,0) for x in np.linspace(-2.55,2.55,13)]
        b.tube(p,r,c,BARK,7,h=Z,f=1.5,M=g)
    b.ring([(2.43,.28),(3.53,.28)],'383934',ROCK,4,M=g@S(1.35,1,1),phase=pi/4)
    for k in range(2):
        cols=[];trees=[]
        for i in range(143):
            x,z=u(-17.5,17.5),u(-19.5,-5.)
            if abs(x)<2.1 and z>-15:continue
            r=u(.045,.132);m=T(x,terrain(x,z)-.15,z)@Rz(u(-12,12))@Rx(u(-6,6))@S(r,1,r)
            trees.append(m);cols.append(rgb(pick(['1d4741','356642','295544','2a5531']))*u(.65,1.1))
        rows=[]
        for i in range(11):
            y=1.04*i;r=1.-.035*i
            rows.extend([(y,r),(y+.048,1.11*r),(y+.078,1.035*r)])
        b.spread(lathe(rows,6),trees,cols,BARK)
    for i in range(2):
        mats=[];colors=[]
        for j in range(68):
            x=u(-8.,8.);z=u(-6.43,-1.85)
            if abs(x)<1.47:continue
            top=V(x,terrain(x,z)+u(.43,1.21),z)
            for a in range(69):
                m=top+V(u(-.56,.56),u(-.36,.27),u(-.59,.59))
                h=u(.055,.31)
                mats.append(T(m)@Ry(u(-180,180))@Rx(u(27,137))@S(h))
                colors.append(rgb(pick(['538b37','768f35','7c9634','2d7244'] if not i else ['39654c','254742','3d7849']))*u(.63,1.34))
        b.spread(leafshape(.23,.28,.13,5),mats,np.array(colors)*.69,LEAF,extra=.14)
    for k in range(3):
        mats=[];colors=[]
        for ax,ay,az,flip in [(-6.,4.1,-2.7,1),(-4.,3.13,-4.,1),(3.,3.3,-3.91,-1),(5.3,4.2,-1.64,-1),(-6.81,4.2,.24,1),(6.,4.1,1.15,-1),(3.,4.62,-6.,-1),(-4.,4.48,-6.4,1)][0 if k==0 else 1:]:
            q=V(ax,ay,az)+V(u(-.35,.35),u(-.32,.55),u(-.47,.61))
            d=V(flip*u(1.57,3.4),u(-.23,.72),u(-.38,.57))
            if k==0:b.tube([q,q+d*.42-Y*.25,q+d*.75,q+d],[.13,.083,.056,.014],'342c26',BARK,7)
            for m in range(10):
                t=u(.09,1.);m0=q+d*t-Y*.13;m1=m0+V(flip*u(.21,.82),u(-.6,.47),u(-.72,.62))
                b.tube([m0,(m0+m1)*.5+Y*.06,m1],[.026,.015,.002],'463528',BARK,4)
                for j in range(47):
                    v=mix(m0,m1,u(.35,1.33))+V(u(-.24,.27),u(-.15,.126),u(-.25,.24))
                    h=u(.107,.256)
                    col=pick(['b93c15','ca5510','e19220','e97314','913914'] if k!=0 else ['6d7f26','b39625','a48518'])
                    mats.append(T(v)@Ry(u(-180,180))@Rx(u(56,161))@S(h))
                    colors.append(rgb(col)*u(.75,1.2))
        b.spread(dryleaf(),mats,colors,LEAF,extra=.45)
    mats=[];cols=[]
    for i in range(244):
        x,z=u(-6.1,6.2),u(-3.14,-1.42)
        p=V(x,terrain(x,z),z)
        for _ in range(rng.randint(2,5)):
            c=pick(['fff5be','fed568','fb7846','f3c94a'])
            m=p+V(u(-.12,.12),u(.14,.44),u(-.12,.12))
            mats.append(T(m)@Ry(u(0,360))@Rx(u(0,53))@S(u(.011,.031),u(.023,.045),u(.011,.029)))
            cols.append(rgb(c)*u(.6,1.1))
    b.spread(orb(6,4),mats,cols,PLAIN)


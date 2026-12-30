"""World-space strokes. Blade, heel, wind and impact particles all use the fight clock."""
from fight import *
from grove import dryleaf
from functools import lru_cache

corners=np.array([[-1,-1],[1,-1],[1,1],[-1,1]])
@lru_cache(2048)
def quadidx(n):return ((np.arange(n)*4)[:,None]+np.array([[0,1,2,2,3,0]])).astype('i4').ravel()
def sprites(batch,centres,radius,colour,alpha,kind=SPRITE):
    ps=np.asarray(centres).reshape(-1,3)
    n=len(ps)
    if n==0:return
    q=np.zeros((n,4,8))
    q[:,:,:3]=ps[:,None]
    q[:,:,3:5]=corners*np.asarray(radius).reshape(-1,1,1)
    q[:,:,6:]=(corners+1.)*.5
    c=np.broadcast_to(color(colour),(n,3))
    a=np.broadcast_to(alpha,(n,))
    batch.add((q.reshape(-1,8),quadidx(n)),np.repeat(c,4,axis=0),kind,alpha=np.repeat(a,4),extra=1.)
def stripfx(fx,edge1,edge2,colour,alpha,kind=FX):
    p=np.stack((edge1,edge2),1)
    n=np.broadcast_to(Z,p.shape)
    f=np.broadcast_to(alpha,(len(p),))
    fx.add(surface(p,n),colour,kind,alpha=np.repeat(f,2))
def wire(fx,ps,side,r,colour,alpha,wing=None):
    ps=np.asarray(ps)
    q=units(np.cross(np.gradient(ps,axis=0),side)) if wing is None else wing
    off=q*np.broadcast_to(r,(len(ps),))[:,None]
    stripfx(fx,ps-off,ps+off,colour,alpha)

def glimmer(fx,c,dim,a,cam,col=(1.9,1.64,1.2),turn=.0):
    if a<.003:return
    sprites(fx,c,dim*1.22,col,.58*a)
    sprites(fx,c,dim*.29,(1.8,2.1,1.67),.94*a)
    forward=unit(cam[0]-c)
    x=unit(cross(Y,forward));y=cross(forward,x)
    for k in range(2):
        ang=turn+pi*.5*k
        d=x*cos(ang)+y*sin(ang)
        v=np.asarray([c-d*dim*(1.36-k*.66),c,c+d*dim*(1.36-k*.66)])
        wire(fx,v,forward,np.array([0,.043*dim,0]),col,a*np.array([.01,1.,.01]))
@lru_cache(2000)
def seeds(k,n,m=10):
    return np.random.default_rng(9515+k).random((m,n))
@lru_cache(32768)
def blade_pair(i):
    q=blade_at(i/480.)
    return np.stack((q[:3,3],q[:3,1]))
def stroke_history(ts):
    ix=ts*480.;f=np.floor(ix).astype(int)
    a=np.array([blade_pair(i) for i in f])
    b=np.array([blade_pair(i+1) for i in f])
    h=mix(a,b,(ix-f)[:,None,None])
    return h[:,0],units(h[:,1])
def window(t,st,full,tail,end):
    return smooth(st,full,t)*smooth(end,tail,t)
sweeps=[
  (2.696,2.918,3.107,3.245,.114,.67),
  (3.311,3.47,3.847,4.183,.134,.55),
  (4.343,4.55,4.773,5.122,.159,.78),
  (5.519,5.769,6.031,6.309,.163,1.1),
  (6.219,6.692,6.945,7.143,.116,.67),
  (7.311,7.517,7.682,7.973,.088,.41),
  (8.041,8.334,8.629,8.852,.093,.6),
  (9.626,9.967,10.029,10.246,.072,.32),
  (11.353,11.532,11.791,12.037,.119,.35),
  (12.224,12.475,12.811,13.215,.153,.66),
  (13.494,13.795,14.036,14.386,.182,1.27),
  (15.927,16.193,16.293,16.573,.091,.35)]
def silk(t,m,alpha,plus,p,v):
    cam=v['cam']
    sword=m.bones['sword']
    tip=pt(sword,[0,TIP,0])
    shine=.11+.68*pulse(t,13.76,.33)+.26*pulse(t,13.244,.5)
    strength=0.
    for st,full,tail,en,dt,w in sweeps:
        if not st<t<en:continue
        strength=window(t,st,full,tail,en)*w
        u=np.linspace(0.,1.,41)
        ts=t-u*dt
        origins,axes=stroke_history(ts)
        top=origins+axes*TIP
        dist=np.linalg.norm(np.diff(top,axis=0),axis=1).sum()
        strength*=smooth(.04,.76,dist)
        if strength<.003:continue
        bend=1.-.132*u**2
        outer=origins+axes*(TIP+.028-.029*u)[:,None]
        hilt=origins+axes*(.198+.364*u**1.5)[:,None]
        # A translucent cyan wash, a separate white brush edge and two breaking filaments.
        stripfx(plus,hilt,outer,(.059,.63,1.19),.355*strength*bend,TRAIL)
        stripfx(alpha,mix(hilt,outer,.58),outer,(.117,.58,.865),.18*strength*(1.-u)**.6)
        for i,(radius,size,speed) in enumerate([(1.191,.014,1.),(1.225,.0047,.65),(.938,.0055,.354),(.764,.0025,.29)]):
            wav=.024*np.sin(u*5.2+1.6*i)*u
            d=origins+axes*(radius+wav-(.009+.029*i)*u*u)[:,None]
            r=(.012+np.sin(pi*(.23+.77*u))**.85)*size*(.68+.39*strength)
            a=(1.-u)**.54*speed*strength
            if i==1:a*=smooth(.41,1.1,dist)
            stripfx(plus,d-axes*r[:,None],d+axes*r[:,None],(1.,1.94,2.12) if i==0 else (.26,1.16,1.64),a)
        strength=max(.05,strength)
        n=26
        phase,s,skew,z,sz=seeds(15,n,5)
        f=(t*3.7+phase)%1.
        ox,ax=stroke_history(t-.271*f)
        pts=ox+ax*(.47+.736*s)[:,None]+np.stack((.17*(skew-.5)*f,.22*f*f,.23*f*(z-.5)),1)
        sprites(plus,pts,(.009+.049*sz)*np.sqrt(1.-f),(.66,1.41,1.83),.88*strength*(1.-f))
        break
    v['light'][3]=.155+.28*strength+.36*shine
    power=shine+strength*.74
    sprites(plus,tip,.118+.193*power,(.35,.96,1.35),.51*power)
    if shine>.18:
        q=np.linspace(.185,TIP,13)
        nodes=np.array([pt(sword,[0,h,0]) for h in q])
        sprites(plus,nodes,.092+.033*shine,(.153,.577,1.01),(.116+.225*shine)*shine)
        for k in range(2):
            f=q*8.-t*13.3+k*pi
            path=np.stack((.058*np.sin(f),q,.067*np.cos(f)),-1)@sword[:3,:3].T+sword[:3,3]
            wire(plus,path,cam[0]-path,.0035,(.8,1.13,1.54),.56*shine*np.sin((q-.185)*pi))
    for st,dur,a in [(2.92,.29,.79),(5.356,.422,.77),(8.638,.359,.79),(9.863,.554,1.08),(13.085,.611,.99),(16.179,.55,.91)]:
        u=(t-st)/dur
        if 0.<u<1.:
            c=pt(sword,[.019,.168+u*.99,.023])
            glimmer(plus,c,.163,a*sin(u*pi),cam,(.86,1.41,1.86),.235+u*.4)
    if 7.56<t<7.995:
        u=np.linspace(0.,1.,23)
        pts=np.array([kick_at(tt) for tt in t-u*.119])
        f=window(t,7.56,7.69,7.777,7.978)
        wire(plus,pts,cam[0]-pts,.11*(1.-u*.59),(.55,.75,.96),.21*f*(1.-u))
        for s in [-1,1]:
            wire(plus,pts+Y*.088*s,cam[0]-pts,.008*(1.-u),(.9,1.,1.),.68*f*(1.-u))


def impact(t,alpha,plus,v):
    cam=v['cam']
    for i,(start,o) in enumerate(CONTACTS):
        dt=t-start
        if not -.018<dt<.71:continue
        size=[.87,.71,.95,.86,.84,1.34][i]
        side=(1,1,1,-1,-1,-1)[i]
        # Sparks start on steel and follow the point of contact while two guards are locked.
        c=o.copy()
        if i==0 and t<3.42:c=place(t,.578)
        if i==3 and t<7.276:c=place(t,.638)
        c+=unit(cam[0]-c)*.103
        decay=max(0,dt)
        brightness=smooth(-.018,.013,dt)*exp(-decay*15.)*size
        v['burst']+=brightness*(.398 if i in (2,5) else .183)
        v['light'][:2]=V(brightness*1.62,float(i in (0,3,4,5)))
        h=pulse(dt,.025,.044)
        hue=V(1.79,1.055,.321) if i!=4 else V(1.05,.94,.67)
        if i==5:hue=V(1.29,1.67,.74)
        glimmer(plus,c,.442*size,h*1.192,cam,hue,-.59 if i in (0,1,3) else .729)
        sprites(plus,c,(.47+.346*exp(-decay*7.))*size,hue,.736*brightness)
        if i in (0,3):
            a=window(dt,.002,.045,.178,.293)
            glimmer(plus,c,.219,a*(.76+.19*sin(75.*dt)),cam,(2.295,1.25,.413),.55+dt*1.9)
        if dt<0.:continue
        n=60 if i in (5,2) else 37
        ang,mag,z,wide,ring,hue2,lag,fall,life=seeds(25+i,n,9)
        ang=ang*tau
        delay=lag**2*(.184 if i in (0,3) else .049)
        tick=np.maximum(0.,dt-delay)
        rate=(1.77+5.62*mag)*size
        direction=np.stack((np.cos(ang)+(.04 if i in (0,3) else .34*side),np.sin(ang)+.11,(z-.46)*1.39),1)
        vel=direction*rate[:,None]
        loc=o+Z*.109
        soft=1.-np.clip(tick/(.131+life*.467),0.,1.)
        power=soft*(dt>=delay)
        r=(.004+.016*wide)*np.sqrt(power)*size
        grav=.54*(3.28+5.9*fall)
        def node(dt):
            d=(1.-np.exp(-dt*4.7))/4.7
            return loc+vel*d[:,None]-Y*(grav*dt*dt)[:,None]
        p=node(tick)
        end=node(np.maximum(0,tick-.009-.044*ring))
        q=units(np.cross(p-end,cam[0]-p))
        z0=mix(p,end,.39)
        pts=np.stack((p,z0-q*r[:,None],end,z0+q*r[:,None]),1)
        cl=hue*mix(.47,1.35,hue2[:,None]);cl[:,2]*=mix(.032,1.,wide)
        mesh=np.zeros((n,4,8));mesh[:,:,:3]=pts;mesh[:,:,3:6]=Z
        plus.add((mesh.reshape(-1,8),quadidx(n)),np.repeat(cl,4,axis=0),FX,alpha=np.repeat(power*1.46,4))
        sprites(plus,p,r*5.,cl,power*.52)
        if dt<.365:
            age=sat(dt/.365)
            radius=(.143+(.88 if i!=5 else 1.19)*(1.-(1.-age)**2))*size
            for j in range(3):
                phase=j*2.091+.45*i+dt*.97
                u=np.linspace(0.,1.,23)
                a=u*1.91+phase
                d=np.stack((np.cos(a),np.sin(a),np.sin(a)*.54),axis=1)
                if i==4:d[:,0]*=.497
                pts=o+Z*.163+d*radius
                k=np.sin(u*pi)
                wire(plus,pts,cam[0]-pts,.019*k*(1.-age)*size,hue,(1.-age)**2*k*.695)

@lru_cache(1)
def dry():return dryleaf()
@lru_cache(1)
def cluster():return leafshape(.083,.241,.088,5)
def flurry(m,pts,sz,ax,ay,az,cols,leaf=True):
    if len(pts)==0:return
    x,y,z=np.asarray(ax),np.asarray(ay),np.asarray(az)
    sx,cx=np.sin(x),np.cos(x)
    sy,cy=np.sin(y),np.cos(y)
    sa,ca=np.sin(z),np.cos(z)
    n=len(pts)
    mats=np.zeros((n,4,4))
    mats[:,0,:3]=np.stack((cy*ca,cy*(-sa),sy),1)
    mats[:,1,:3]=np.stack((sx*sy*ca+cx*sa,-sx*sy*sa+cx*ca,-sx*cy),1)
    mats[:,2,:3]=np.stack((-cx*sy*ca+sx*sa,cx*sy*sa+sx*ca,cx*cy),1)
    mats[:,:3,:3]*=np.maximum(.00002,sz)[:,None,None]
    mats[:,:3,3]=pts
    mats[:,3,3]=1.
    m.spread(dry() if leaf else cluster(),mats,cols,ROBE,b=m.bones.id('leaves'))

def disperse(t,m,alpha,plus,v):
    for i,(st,pos,drift) in enumerate([(5.975,V(2.065,.687,.69),1.),(14.008,V(-2.075,1.022,.103),-1.)]):
        dt=t-st
        if not 0.<dt<2.1:continue
        amount=1. if i else .75
        n=144 if i else 88
        u,r,speed,delay,phi,sz,z,spin,col,height=seeds(272+i,n)
        a=u*tau
        age=np.maximum(0.,dt-delay*.16)
        life=age/(.77+1.26*spin)
        pop=np.clip(19.*age,0.,1.)*np.clip(4.-life*4.,0.,1.)
        d=(.95-np.exp(-age*(2.1+2.*r)))*(.395+speed*1.248)
        fall=.35+height*.59
        p=pos+np.stack((d*(np.cos(a)+drift*.58)+.084*np.sin(age*7+phi*6.)+.365*drift*age,d*(np.sin(a)+.689)+.079*np.cos(age*5+phi*6.)-.61*age**1.59*fall,d*(z-.42)*1.79),1)*amount
        p[:,1]=np.maximum(.025,p[:,1])
        palette=['ff5624','ffa51b','de271a','ffa12b','ffb33e'] if not i else ['219456','75b625','91cf1c','d7d514','35c573']
        colours=np.array([rgb(h) for h in palette])[(col*4.99).astype(int)]
        shape=(.044+.169*sz**1.68)*pop*amount
        flurry(m,p,shape,3.*phi+age*(3.+6.72*speed),a+age*(4.+6.*phi),phi*7.+age*(1.+spin*8.),colours,not i)
        fire=V(.44,1.34,.735) if i else V(1.68,.544,.064)
        sprites(plus,p,.048+.089*sz,fire,np.maximum(0.,pop*(1.12-life)*(.167+.887*col)))
        c=pos+V(.8*drift*dt,-.68*dt,0.)
        a=smooth(.0,.139,dt)*smooth(.754,.213,dt)
        sprites(plus,c,.98*amount,fire,.65*a)
        # Several fast strands scatter and slow before the individual leaves settle.
        if dt<.94:
            for j in range(6):
                u=np.linspace(0.,1.,26)
                age=np.maximum(0,dt-u*.283)
                w=1.-np.exp(-3.1*age)
                ang=age*5.68+1.049*j
                path=pos+np.stack((np.cos(ang)*w+.793*w*drift,w*(.686+.198*j)-.594*age**2,np.sin(ang)*w*.69),1)*amount
                shape=np.sin(pi*u)*a
                wire(plus,path,v['cam'][0]-path,.0197*shape,fire,.762*shape)


def wind(t,m,alpha,plus,v,a):
    if not 10.433<t<12.79:return
    cam=v['cam']
    spring=V(.33,1.32,.525)
    core=V(.83,1.45,.613)
    center=a[:3]
    hot=center+V(.294,.117,.109)
    charge=window(t,10.494,11.396,11.611,11.819)
    # A vertical updraft raises the little forest spirit. Broken ellipses keep the eyes clear.
    if charge>.0001:
        v['light'][0]=.168*charge
        v['light'][1]=1.
        for j in range(7):
            u=np.linspace(0.,1.,43)
            angle=5.113*u+2.79*j-t*(8.264-.28*j)
            a0=.135*j-.355
            rad0=(.745-j*.036+.156*np.sin(3.92*u+j))*(.52+.48*charge)
            rise=(u-.5)*.423
            pos=center+np.stack((np.cos(angle)*rad0,rise+a0,np.sin(angle)*rad0),1)
            pos[:,1]=np.maximum(.018,pos[:,1])
            k=np.sin(u*pi)**1.42
            r=(.019 if j%2 else .0094)*k
            wire(plus,pos,cam[0]-pos,r,spring,(.69-.048*j)*k*charge)
            wire(plus,pos,cam[0]-pos,r*3.41,V(.154,.823,.559),.14*k*charge)
        r,phase,h,sx,sy,sz,spin,vis,col=seeds(81,47,9)
        q=(phase+t*.71)%1.
        angle=spin*tau+t*(5.6+sx*2.3)
        rad0=.607+.522*r-.253*q
        ps=center+np.stack((rad0*np.cos(angle),1.611*q-.689,rad0*np.sin(angle)),1)
        ps[:,1]=np.maximum(.052,ps[:,1])
        s=.126*np.sin(q*pi)**.6*charge*vis
        flurry(m,ps,s,angle+sy*3.,angle+.51*sz,spin*7.+t*6.,mix(V(.39,.75,.09),V(.81,1.,.32),col[:,None]),False)
        sprites(plus,ps,.041+.103*vis,spring,vis*charge*.82*np.sin(q*pi))
        k=window(t,10.991,11.571,11.641,11.812)
        sprites(plus,hot,.42+.154*k,spring,.684*k)
        glimmer(plus,hot,.206,k*.496,cam,core,-.6+t*.52)
    # These two tilted, cupped arcs travel in the horizontal plane above the dodging fighter.
    for j in range(2):
        st=11.618+.067*j
        dt=t-st
        if not 0.<dt<1.03:continue
        life=window(dt,0.,.085,.821,1.03)
        origin=V(-2.139,.999+.018*j,-.043)
        dx=(7.52 if j==0 else 7.31)*dt
        lift=.565*smooth(.0,.481,dt)+.265*max(0.,dt-.446)
        c=origin+V(dx,lift,-.097*dt)
        rad0=(.987 if not j else .731)*smooth(.0,.155,dt)
        u=np.linspace(-1.,1.,83)
        angle=u*1.356
        skew=.173 if not j else -.209
        tilt=np.stack((np.cos(angle),np.sin(angle)*skew,np.sin(angle)),1)
        width=(.163 if not j else .108)*np.maximum(0.,1.-u*u)**.77*life
        pts=c+tilt*rad0-X*rad0
        # A long tail is transparent, and the luminous advancing edge is a separate strip.
        fade=np.maximum(0.,1.-u*u)**.38*life
        stripfx(alpha,pts-width[:,None]*tilt*1.23,pts,(.137,.73,.443),.89*fade)
        stripfx(plus,pts-width[:,None]*tilt,pts,(.42,1.49,.74),.636*fade)
        wire(plus,pts,cam[0]-pts,.017*fade,core,fade*1.8)
        wire(plus,pts+.043*tilt,cam[0]-pts,.0047*fade,spring,.86*fade)
        stripfx(plus,pts-width[:,None]*X*3.53,pts-width[:,None]*tilt,(.069,.57,.273),.35*fade)
        glimmer(plus,c,.238,.92*life,cam,core,-.119+j*.379)
        sprites(plus,pts[::6],.251,spring,.257*fade[::6])
        r,q,phase,sz,lag,depth,scatter,vis=seeds(319+j,76,8)
        age=(q+dt*1.31)%1.
        ang=(phase-.5)*2.62
        p=c+np.stack((rad0*(np.cos(ang)-1.)-age*1.27,np.sin(ang)*skew*rad0+.46*(depth-.5)*age,np.sin(ang)*rad0),1)
        p[:,1]-=age*.137
        sprites(plus,p,.008+.051*r,core,1.42*(1.-age)*life)
        for k in range(5):
            s=(k/2.-1.)*rad0
            x=np.linspace(0.,1.,13)
            ps=c+np.stack((-.178-.75*x-.5*s*s,.033*np.sin(x*5.+k*1.31)+skew*s+0*x,s+.014*np.sin(x*4.)),1)
            wire(plus,ps,cam[0]-ps,.0037*np.sin(x*pi),spring,life*.741*np.sin(x*pi))
    if 12.<t<12.237:
        v['glow']=V(-2.139+7.52*(t-11.618),1.52,-.09)
        v['light'][3]=.95*pulse(t,12.046,.091)

def breath(t,m,alpha,plus,v):
    # Ground events are tied to the feet, including the preparatory sliding step.
    events=[
       (1.939,2.26,-.45,.68),(2.653,2.14,-.4,.87),(2.94,-2.78,.07,.47),
       (3.173,-.985,.15,.88),(3.589,-2.67,.21,.59),(4.024,2.32,-.27,.63),
       (4.402,-.12,.198,.339),(5.34,2.523,.58,.54),(5.166,1.74,-.827,.345),(5.37,1.703,-.798,.63),
       (5.816,.968,.19,.596),(6.434,-2.04,-.305,.85),(6.603,-2.05,-.26,.47),
       (7.125,.85,.09,.384),(8.265,.82,.19,.51),(8.414,-2.292,-.137,.91),
       (8.781,-2.47,-.21,.28),(10.815,-2.53,-.24,.65),(12.208,1.145,.07,1.18),
       (12.826,-2.37,-.12,.36),(13.634,-2.35,-.092,.67),(14.193,-1.324,.126,1.34),(14.453,-.539,-.173,.52)]
    for i,(st,x,z,k) in enumerate(events):
        dt=t-st
        if not 0<dt<1.185:continue
        n=24 if k>.75 else 12
        turn,r,height,age,depth,sz,spiral,fade,col,q=seeds(411+i,n)
        angle=turn*tau
        cols=mix(V(.16,.145,.06),V(.894,.452,.1),col[:,None])
        a=np.maximum(dt-age*.071,0.)
        span=k*(.492+.566*fade)
        f=np.clip(1.-a/span,0.,1.)
        h=(.137+height*.51)*k*(4.*f*(1.-f))
        h*=1./(1.+2.76*dt)
        dx=V(x,.026,z)
        rad0=(.14+(1.-np.exp(-3.*a))*(.23+r*.89))*k
        ps=dx+np.stack((rad0*np.cos(angle),h,rad0*np.sin(angle)),1)
        s=(.027+.092*sz)*np.clip(f*3.,0.,1.)*np.clip(a*37.,0.,1.)*k
        flurry(m,ps,s,angle+a*8.,spiral*3.7+a*6.2,a*13.+q*tau,cols)
        if dt<.741:
            dust=dx+np.stack((rad0*np.cos(angle),h*.43+dt*.148,rad0*np.sin(angle)),1)
            sprites(alpha,dust,.124+.24*dt+.145*height,(.839,.686,.402),.174*smooth(0.,.055,dt)*k**.682*f,MIST)
        if k>.76 and dt<.393:
            u=np.linspace(0.,1.,46)
            ring=.158+(1.-exp(-dt*5.))*k*1.056
            for kk in (0,1):
                a=u*2.71+pi*kk+i*.239
                direction=np.stack((np.cos(a),a*0,np.sin(a)),1)
                p=V(x,.037,z)+direction*ring
                f=(1.-dt/.393)*np.sin(u*pi)
                stripfx(plus,p,p+direction*.066*f[:,None],(.98,.746,.433),f*.323)


def forest_air(t,m,alpha,plus,v):
    # Stable phase offsets across cuts. Pollen is much finer than the colored foreground foliage.
    x,y,z,dx,r,s,phase,f,h,spin=seeds(2,291)
    q=(y+t*(.026+.045*r))%1.
    p=np.stack((-5.+x*10.+.27*np.sin(t+phase*7.),q*4.544,-4.91+6.67*z+.24*np.cos(2.55*t+h*5.)),1)
    size=.007+.021*dx**3
    a=(.084+.55*f)*(.63+.37*np.sin(3.13*t+phase*tau))*np.sin(q*pi)**.5
    sprites(plus,p,size,(1.61,1.217,.63),a)
    sprites(plus,p,size*3.1,(1.31,.96,.364),a*.161)
    x,y,z,dx,r,s,phase,f,h,spin=seeds(13,49)
    q=(y-t*(.065+.084*r))%1.
    p=np.stack((-4.571+x*9.1+np.sin(t*(.762+dx)+phase*7.)*.427+.15*np.sin(t*4.+s*tau),q*5.671+.061*np.sin(3.91*t+spin*5.),-3.682+4.861*z+.18*np.cos(t*2.1+h*7.)),1)
    shape=(.030+.109*f)*np.clip(q*9.,0.,1.)*np.clip((1.-q)*9.,0.,1.)
    shape*=np.where((p[:,2]>-.31)&(np.abs(p[:,0])<2.15),.66,1.)
    co=mix(V(.7,.173,.053),V(.996,.677,.052),h[:,None])
    flurry(m,p,shape,t*(1.1+f)+dx*tau,t*2.+s*6.,phase*tau+2.213*t,co)

opening=curve([(-.1,-.874,2.06,.784,-43.,-53.,-85.),(.292,-.542,1.741,.736,-14.,17.,-23.),
               (.538,-.258,1.626,.689,23.,28.,-77.),(.862,.062,1.478,.525,-16.,-37.,-145.),
               (1.146,.491,1.481,.281,-55.,-51.,-212.),(1.55,.711,1.211,-.151,37.,-79.,-284.),
               (2.,1.31,.816,-.438,93.,-12.,-219.),(2.85,1.887,.102,-.845,160.,-34.,-308.)])
closing=curve([(14.2,-2.764,.576,.16,48.,22.,163.),(14.78,-2.64,2.698,.19,54.,-41.,251.),
               (15.58,-1.83,2.573,.35,-33.,-37.,313.),(16.044,-1.87,2.165,.427,-63.,51.,364.),
               (16.374,-1.714,1.825,.55,-22.,-22.,463.),(16.695,-1.877,1.625,.612,-57.,-8.,421.),
               (16.952,-2.094,1.508,.584,-34.,-31.,344.),(17.108,-2.038,1.388,.609,-47.,11.,324.),
               (17.23,-1.991,1.319,.601,-54.,-11.,321.)])
@lru_cache(1)
def maple():
    mesh=dry()
    p=mesh[0][:,:3]
    col=mix(V(1.05,.118,.016),V(1.23,.573,.033),np.minimum(1.,np.abs(p[:,0:1])+.67*p[:,1:2]))
    nerve=[strip([[0,-.231,-.039],[.002,.001,.031],[0,.33,-.038],[0,1.,.059]],V(.014,.011,.013,.001),6)]
    for s in (-1,1):
        for x,y in [(.36,.174),(.56,.504),(.27,.773)]:
            nerve.append(strip([[0,.33,-.038],[x*s,y,x*.32+.16*(y-.41)**2+.011]],[.011,.001],4))
    return mesh,col,combine(*nerve)
def leaf_story(t,m,plus,v):
    if t<2.84:
        q=opening(t)
        scale=.132*smooth(2.84,2.46,t)
    elif t>14.21:
        q=closing(t)
        scale=.168*smooth(14.212,14.517,t)
        goal=pt(m.bones['sword'],[0,.703,0])
        goal+=Y*.018
        q[:3]=mix(q[:3],goal,smooth(17.066,17.245,t))
        if t>17.19:
            dt=t-17.19
            q[3]+=sin(dt*21.)*exp(-dt*6.5)*15.+4.*sin(dt*7.1)
            q[5]+=sin(dt*16.)*exp(-dt*4.3)*9.
        glimmer(plus,goal+Z*.048,.115,.85*pulse(t,17.244,.08),v['cam'],(1.59,1.23,.68),.61)
    else:return
    mesh,col,veins=maple()
    M=T(q[:3])@Rz(q[5])@Ry(q[4])@Rx(q[3])@S(max(.00001,scale))
    m.add(mesh,col,ROBE,M,b='leaves')
    m.add(veins,'ffce66',METAL,M,b='leaves')
    sprites(plus,pt(M,[0,.436,0]),scale*1.21,(1.,.42,.072),.22)

def effect(t,m,alpha,plus,p,ma,mb,a,b,v):
    forest_air(t,m,alpha,plus,v)
    apex(t,m,plus,v)
    breath(t,m,alpha,plus,v)
    silk(t,m,alpha,plus,p,v)
    wind(t,m,alpha,plus,v,a)
    impact(t,alpha,plus,v)
    disperse(t,m,alpha,plus,v)
    leaf_story(t,m,plus,v)
    for k,(obj,r,eye) in enumerate([(ma,a[7],(1.45,.41,.028)),(mb,b[7],(.28,1.154,1.1))]):
        if r<.01:continue
        strength=.252+.123*sin(5.*t+1.41)
        if not k:strength+=.774*pulse(t,2.28,.108)+.514*pulse(t,11.421,.361)
        for s in (-1,1):
            center=pt(obj,[.102*s,.058,.367])
            sprites(plus,center,.124*r,eye,strength)
            if strength>.5:
                glimmer(plus,center,.131*r,(strength-.5)*.8,v['cam'],eye,.143)


def apex(t,m,plus,v):
    """Leaves lifted by the jump move in the same slowed time as the actor."""
    if not 12.277<t<14.265:return
    s=window(t,12.277,12.706,13.826,14.265)
    # Anticipation, suspended crest and acceleration under the stroke.
    f=t-12.304
    u=.688*(1.-exp(-4.39*f))+.161*f+1.33*max(0.,t-13.55)**2.
    k,rad0,z,spin,w,dy,vis,fill,col,rate=seeds(617,52)
    ang=k*tau+.76*u
    r=(.94+1.057*rad0)
    pos=np.stack((.811-u+r*np.cos(ang),.161+(2.79+.717*dy)*np.sin(u*1.43)-(.216+.812*w),.156+.95*r*np.sin(ang)),1)
    scale=(.033+.153*vis)*s
    # Leave open the central stage around the eyes, fingertips and cutting edge.
    kz=np.clip((pos[:,2]-.012)*2.83,0.,1.)
    kx=np.clip((1.14-abs(pos[:,0]+.079))*3.94,0.,1.)
    scale*=1.-.954*kz*kx
    pal=mix(V(1.08,.277,.038),V(1.16,.83,.172),col[:,None])
    flurry(m,pos,scale,spin*tau+u*5.,4.823*u+fill*4.,ang+3.5*u,pal)
    sprites(plus,pos,.053+.065*vis,(.759,.58,.326),.112*s*vis)
    charge=window(t,12.57,13.36,13.793,13.965)
    if charge>0.:
        sword=m.bones['sword']
        n=43
        r,k,l,phi,sz,heat,vis=seeds(806,n,7)
        age=(t*1.513+r)%1.
        y=.161+.953*l+.274*age
        d=(.17+.319*phi)*(1.-age)
        pts=np.stack((d*np.sin(k*tau+3.5*age),y,d*np.cos(k*tau+3.5*age)),1)
        pts=pts@sword[:3,:3].T+sword[:3,3]
        sprites(plus,pts,.018+.041*sz,(.417,1.104,1.51),.734*charge*np.sin(age*pi))

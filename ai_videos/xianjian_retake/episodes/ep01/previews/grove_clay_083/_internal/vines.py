from targets import *

# The segments of the vine are driven by a control polygon from the shoulder to the free tip.
# Last three coordinates for each pose locate the tip, optionally constrained to the steel.
whip=track([
(20.21,4.92,1.13,1.03,4.54,.12,1.35,3.31,.165,1.174),
(20.516,4.787,2.139,.974,5.28,1.298,1.25,4.463,.645,1.212),
(20.893,3.631,2.62,.789,4.877,2.83,.81,5.181,1.989,.527),
(21.084,3.091,2.593,.708,2.854,2.776,.56,3.365,2.614,.329),
(21.198,3.246,1.326,.469,1.195,2.503,.324,1.359,2.435,.265),
(21.293,2.547,1.119,.429,1.167,1.708,.23,.265,1.758,.117),
(21.403,2.549,.983,.29,1.274,1.303,.286,-.036,1.766,.27),
(21.568,2.759,1.718,.606,.657,2.561,.432,.355,2.321,.289),
(21.896,3.34,1.973,.861,2.69,2.957,1.16,1.824,1.396,1.893),
(22.163,4.817,1.703,.853,3.053,.854,2.416,2.491,.801,2.229),
(22.411,4.117,1.232,.937,2.683,1.446,2.494,1.609,1.337,2.18),
(22.641,2.122,1.349,1.21,.378,1.309,1.843,-.769,1.346,1.613),
(22.779,2.073,1.363,.75,.238,1.368,.399,-1.438,1.343,.274),
(22.885,2.119,1.413,-.38,.165,1.31,-.59,-1.132,1.211,-1.066),
(23.157,2.961,1.096,-1.19,1.616,.693,-1.934,1.193,.681,-1.651),
(23.39,2.973,.948,-.774,1.961,.249,-1.744,.931,.301,-1.729),
(23.632,2.101,.533,.118,.741,.231,-.695,-.454,.191,-1.011),
(23.844,2.487,.411,.457,.389,.118,-.062,-.97,.246,.016),
(24.062,2.639,.41,.855,1.369,.119,.996,-.243,.315,1.576),
(24.204,2.923,1.209,1.179,1.888,.107,1.628,1.431,.667,1.601),
(24.473,3.435,2.729,.985,3.278,2.715,1.551,2.432,1.892,1.174),
(24.673,3.128,2.795,.529,2.586,3.056,.409,2.287,2.697,.132),
(24.867,2.381,1.202,.174,1.473,2.294,-.121,.362,1.948,-.08),
(25.03,2.677,.828,.241,1.289,.097,-.072,-.074,.05,-.163),
(25.113,2.457,.574,.351,.861,.046,.081,-.126,.046,-.156),
(25.331,2.698,1.011,.261,2.239,.11,.056,.724,.209,-.15),
(25.488,3.149,1.483,.436,2.756,.095,.418,1.987,.097,-.071),
(25.771,4.391,1.791,.448,3.664,.638,1.235,3.411,.138,1.041),
(26.067,4.931,1.457,.794,4.986,.319,1.14,4.153,.223,1.102),
(38.194,5.338,1.026,.874,5.418,.107,1.242,4.648,.158,1.071),
(38.454,5.64,1.026,.783,5.776,1.74,1.126,4.933,2.007,1.131),
(38.623,4.197,1.913,.87,4.615,2.461,.904,4.251,2.312,1.189),
(38.826,3.196,1.608,.936,2.873,1.881,1.415,2.232,1.759,1.482),
(39.019,3.105,1.291,.682,2.203,1.578,.467,1.069,1.598,.286),
(39.128,3.222,1.326,.451,2.507,1.475,-.198,1.143,1.344,-.432),
(39.443,3.935,1.006,-.043,3.147,.586,-1.065,2.699,.651,-1.37),
(39.764,4.164,.893,.409,4.482,.248,-.196,3.948,.118,-.984),
(40.178,4.683,1.042,.655,4.868,.106,.869,4.103,.102,1.133)])
def vine_path(t,m,q):
    s=pt(m,[-.095,.138,.482])
    c=q[:3];arm=q[6]
    u=t*4.383
    idle=np.array([c+V(.792,.562+.223*sin(u),.7),c+V(1.364,-.224+.126*cos(u),1.064),V(c[0]+.41+.194*sin(u),arm+.137+.066*sin(u),1.17+c[2])])
    k=max(window(t,20.219,20.653,25.827,26.183),window(t,38.08,38.548,39.857,40.329))
    g=whip(t).reshape(3,3)
    if 21.214<t<21.513:
        g[2]=mix(g[2],at(t,.77),window(t,21.214,21.285,21.364,21.513))
    a,b,d=mix(idle,g,k)
    stop=smooth(40.389,41.53,t)
    a=mix(a,V(5.738,.067,.633),stop)
    b=mix(b,V(5.467,.051,1.041),stop)
    d=mix(d,V(4.301,.035,1.178),stop)
    path=bez(s,a,b,d,31)
    wave=sin(u*1.444)*.068*np.sin(np.linspace(0.,pi,31))
    path+=np.outer(wave,Y)*(1.-stop)*(1.-k)
    path[:,1]=np.maximum(.037,path[:,1])
    return path
def ribbon(batch,a,b,colour,alpha,kind=VEIL):
    nodes=np.stack((a,b),1)
    batch.add(surface(nodes,np.broadcast_to(Z,nodes.shape)),colour,kind,alpha=np.repeat(np.broadcast_to(alpha,(len(a),)),2))
def stroke(batch,path,cam,width,colour,alpha):
    side=units(np.cross(np.gradient(path,axis=0),cam[0]-path))
    offset=side*np.broadcast_to(width,(len(path),))[:,None]
    ribbon(batch,path-offset,path+offset,colour,alpha)

def lash(solid,fx,t,m,q,cam):
    pts=vine_path(t,m,q)
    u=np.linspace(0,1,len(pts))
    solid.tube(pts,.069*(1.-.713*u**.762),.156,SHELL,9)
    solid.spread(orb(8,5),[T(pts[k])@S(.083-.038*u[k]) for k in range(1,29,4)],.265,SHELL)
    solid.tube(pts[-4:],[.035,.066,.073,.018],.169,SHELL,6)
    if any(a<t<b for a,b in [(21.079,21.559),(22.48,23.096),(23.42,24.206),(24.697,25.113),(38.648,39.378)]):
        p=boss(t-.049)
        s=T(p[:3])@Ry(p[5])@Rz(p[3])
        last=vine_path(t-.049,s,p)
        ribbon(fx,pts,last,.268,.163*u**.74)
    # One much shorter feeler on the far side. It does not attack.
    s=pt(m,[.1,.235,-.531])
    offset=V(.783,.704+.18*sin(4.75*t),-.326)
    end=V(q[0]+.759*sin(3.91*t),.231+q[6],q[2]-.883)
    p=bez(s,s+offset,s+offset-X*.366-Y*.718,end,17)
    p[:,1]=np.maximum(.036,p[:,1])
    k=smooth(40.43,41.258,t)
    p=mix(p,bez(s,V(5.494,.142,-.399),V(6.03,.055,-.803),V(5.311,.04,-1.244),17),k)
    solid.tube(p,np.linspace(.051,.01,len(p)),.218,SHELL,7)


@lru_cache(512)
def rand(i,n):
    return np.random.default_rng(521+i).random((7,n))
def wind(solid,fx,t,p,cam):
    if not 31.5<t<42.501:return
    if t>32.649:
        for step,sg in [(near,1.),(far,-1.)]:
            start=step(32.595)[:3];goal=step(min(t,34.76))[:3]
            origin=step(32.595)[3]
            shape=rot(Ry(origin),Z)*.065
            nodes=np.linspace(start,goal,24)+shape
            nodes[:,1]=.003
            w=np.sin(np.linspace(0.,pi,24))**.29
            ribbon(fx,nodes+.063*Z,nodes-.063*Z,.128,w*.61*smooth(32.615,32.872,t))
    if t>35.914:return
    age=window(t,31.559,32.189,35.048,35.751)
    launch=window(t,31.752,32.278,35.227,35.717)
    k=smooth(32.034,32.629,t)
    collision=at(min(35.046,t),.641)
    impulse=.689+.241*pulse(t,32.663,.212)+.364*pulse(t,34.236,.199)
    width=(.577+.239*impulse)*launch
    y=Y*1.36
    center=mix(V(3.869,0,-.128),V(collision[0]+width*.861,0,collision[2]),k)
    center[0]+=.147*sin(t*14.)*age*smooth(35.477,35.749,t)+.558*smooth(35.168,35.818,t)
    for j in range(9):
        u=np.linspace(0.,1.,48)
        sy=(.036+.257*j+.497*u)*age
        r=(.27+.819*sy/2.486+.058*np.sin(t*13.3+j)+.109*age)*width
        a=6.295*u-t*(11.2+j*.38)+j*2.134
        d=np.stack((np.cos(a),np.zeros_like(a),np.sin(a)),1)
        pts=center+sy[:,None]*Y+d*r[:,None]+X*(.11*np.sin(t*7.+sy*2.315))[:,None]
        fade=np.sin(u*pi)**.72
        h=fade[:,None]*Y
        ribbon(fx,pts,pts+h*(.064-.002*j),.959 if j%4!=1 else .094,(.696-.024*j)*fade*age)
        ribbon(fx,pts+.022*Y,pts+h*.223,.844,(.075+.015*(j%3))*age*fade)
    ang,rad,hh,phase,sz,speed,salt=rand(7,59)
    mat=[]
    for i in range(len(ang)):
        h=(hh[i]+t*(.531+.391*speed[i]))%1.
        a=ang[i]*tau-(8.1+salt[i]*2.61)*t
        r=width*(.47+.79*h+.46*rad[i])
        point=center+V(r*cos(a),h*2.6*age+.037,r*sin(a))
        s=(.025+.081*sz[i])*age**.746*sin(h*pi)**.48
        mat.append(T(point)@Ry(degrees(-a))@Rz(t*291.+phase[i]*312.)@S(max(s,.0001)))
    solid.spread(leafshape(.04,.327,.04,4),mat,np.tile((.11+.265*salt)[:,None],(1,3)),SHELL)
    if 32.53<t<35.561:
        # Short horizontal debris paths make the direction of the pressure readable.
        a=window(t,32.538,32.96,35.174,35.548)
        for j in range(17):
            x=(t*(.843+sz[j])+hh[j])%1.
            h=.086+ang[j]*1.684
            c=center+V(-3.264*x,h,.814*(rad[j]-.5))
            ps=np.array([c+.366*X,c,c-.221*X-Y*.039])
            stroke(fx,ps,cam,V(.0,.007+sz[j]*.012,.0),.921 if j%2 else .176,.298*sin(x*pi)*a)
HITS=[(2.08,'chest'),(3.48,.583),(8.10,.578),(9.628,.78),(10.905,.762),(11.99,.638),(12.76,'kick'),(16.673,.591),(17.846,1.105),(21.285,.77),(25.032,'ground'),(26.621,1.046),(27.884,.562),(29.374,.81),(32.619,.661),(34.179,.637),(37.689,1.017),(40.158,.586)]
def contact(t,k):
    if k=='chest':return pt(body_root(pose(t))[2],[.018,.316,.145])
    if k=='kick':return pt(foot_transform(near(t)),[0,.061,.185])
    if k=='ground':return V(-.049,.06,-.093)
    return at(t,k)
POINTS=[(s,contact(s,k)) for s,k in HITS]
def hits(fx,t,cam):
    for k,(at0,q) in enumerate(POINTS):
        dt=t-at0
        if not 0<dt<.214:continue
        u=dt/.214
        a,r,drift,yaw,sz,speed,spin=rand(130+k,11)
        angle=a*tau
        amount=.92 if k<10 else 1.246
        d=np.stack((np.cos(angle),np.sin(angle),drift-.5),1)
        if k==10:d[:,1]=abs(d[:,1])
        y=q+unit(cam[0]-q)*.111
        ps=y+(.047+(.19+.384*r)*(1.-(1.-u)**2)*amount)[:,None]*d
        pts=ps-d*(.056+.168*speed)[:,None]*(1.-u)
        side=units(np.cross(d,cam[0]-ps))
        sides=side*(.006+.024*sz)[:,None]*(1.-u)
        # Tiny, short-lived pencil marks point away from the true contact.
        for i in range(len(a)):
            face=np.array([pts[i],ps[i]+sides[i],ps[i]+d[i]*.036,ps[i]-sides[i]])
            fx.add(polygon(face,[[0,1,2],[0,2,3]],Z),.985 if i%3!=1 else .073,VEIL,alpha=.93*(1.-u)**.71)
def trail(fx,t,blade):
    # Only the last 40-60 ms of fast steel leave a trace. The weapon stays legible.
    t0=t-.051
    last=blade_control(pose(t0))
    speed=length(pt(blade,[0,TIP,0])-pt(last,[0,TIP,0]))
    k=smooth(.261,.927,speed)
    if k<.002:return
    u=np.linspace(0.,1.,10)
    q=[blade_control(pose(t-.058*z)) for z in u]
    bottom=np.array([pt(m,[0,.27,0]) for m in q])
    top=np.array([pt(m,[0,TIP,0]) for m in q])
    ribbon(fx,bottom,top,.952,.316*k,TRACE)
    ribbon(fx,top,mix(top,bottom,.016),.984,.679*k*(1.-u))
def ground(solid,fx,t):
    for j,(st,x,z,k) in enumerate([
       (1.62,1.376,-1.073,.62),(2.45,-2.331,.213,.71),(2.72,.957,-.8,.51),
       (2.974,.77,.65,.51),(3.73,-2.779,.158,.73),(4.315,1.1,-.836,.68),
       (5.362,-3.07,.02,.51),(5.856,.283,.53,.51),(6.452,2.195,-.18,.54),
       (7.653,2.135,-.369,.69),(8.17,-.914,.23,.51),(9.091,2.411,-.293,.41),
       (10.402,1.702,-.794,.58),(11.205,2.95,.852,.8),(11.479,-2.03,-.29,.61),
       (13.433,-2.344,-.146,.67),(15.108,-1.52,.025,.67),(16.07,1.916,-.124,.47),
       (17.514,2.62,-.62,.38),(18.31,3.52,-1.525,.65),(19.422,4.99,-2.4,.8),
       (20.058,3.946,-.21,1.67),(21.64,-1.553,.235,.66),(23.59,-.49,.068,.694),
       (24.164,.07,.024,.627),(25.031,-.059,-.166,1.296),(26.031,1.503,.216,.458),
       (27.512,4.462,-.024,1.064),(28.236,1.132,.135,.774),(29.173,3.671,-.054,1.025),
       (30.048,4.532,-.254,1.06),(32.74,.262,.093,.662),(34.312,-.918,.13,.729),
       (36.532,-.112,.238,.541),(37.081,1.255,.358,.786),(37.761,2.722,.326,.962),
       (38.051,4.053,.035,.803),(40.918,4.785,.213,.813),(41.156,4.873,-.169,1.663)]):
        dt=t-st
        if not .0<dt<.628:continue
        n=round(12*k)
        a,r,drift,yaw,sz,speed,spin=rand(251+j,n)
        u=np.clip(dt/(.261+.349*speed),0.,1.)
        ang=a*tau
        l=(.086+(.194+.644*r)*np.sqrt(u))*k
        ps=V(x,.011,z)+np.stack((np.sin(ang)*l,u*(1.-u)*(.176+1.092*drift)*k,np.cos(ang)*l),1)
        mats=[T(p)@Ry(ang[i]*54.)@Rz(u[i]*430.)@S((.014+.041*sz[i])*max(.001,1-u[i]**3)*k) for i,p in enumerate(ps)]
        solid.spread(leafshape(.058,.353,.011,3),mats,.224,SHELL)
def action(solid,fx,t,blade,p,m,q,cam):
    if t>18.62:lash(solid,fx,t,m,q,cam)
    wind(solid,fx,t,p,cam)
    hits(fx,t,cam)
    ground(solid,fx,t)
    trail(fx,t,blade)


from geo import *
from dataclasses import dataclass
TIP=1.176
def ik(a,g,guide,h1,h2):
    vec=g-a;d=length(vec);u=unit(vec)
    d=min(d,h1+h2-.00008)
    v=unit(guide-(guide@u)*u)
    cos1=(d*d+h1*h1-h2*h2)/(2.*d)
    return a+u*cos1+sqrt(max(0,h1*h1-cos1*cos1))*v,a+u*d

def pulse(t,c,w):
    return exp(-((t-c)/w)**2)
@dataclass
class Pose:
    pelvis:np.ndarray
    torso:np.ndarray
    face:np.ndarray
    blade:np.ndarray
    left:np.ndarray
    rightFoot:np.ndarray
    leftFoot:np.ndarray
    hip:float
    open:float=1.
    velocity:np.ndarray=None
    swing:float=0.
    pull:float=0.

def blade_dir(angle,depth):
    a=rad(angle);d=rad(depth)
    return V(cos(a)*cos(d),sin(a)*cos(d),sin(d))
def body_root(p):
    r=p.pelvis
    hip=T(r)@Ry(p.hip)
    spine=T(r)@Ry(p.torso[0])@Rx(p.torso[1])@Rz(p.torso[2])
    return r,hip,spine
def blade_control(p,spine=None):
    if spine is None:_,_,spine=body_root(p)
    hand=p.pelvis+p.blade[:3]
    a=pt(spine,[-.189,.429,0])
    hand=a+(hand-a)*min(1.,.676/max(.0001,length(hand-a)))
    angle,depth,twist=p.blade[3:]
    d=blade_dir(angle,depth)
    x=V(sin(rad(angle)),-cos(rad(angle)),0)
    z=cross(x,d)
    return axis(hand,x,d,z)@Ry(twist)

CLAY,SOIL,TREES,JOINT,EDGE,LIT,SHELL,VEIL,TRACE=range(9)
def cube():
    x=[[a,b,c] for a in [-1,1] for b in [-1,1] for c in [-1,1]]
    f=[]
    for a,b,c,d in ((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)):
        f.extend([[a,b,c],[a,c,d]])
    return polygon(x,f)
def man(b):
    w=.964;g=.315;j=.232
    b.use('waist')
    b.ring([(-.101,.083,.077),(-.069,.149,.088),(.016,.165,.106),(.066,.152,.09),(.08,.087,.077)],.845,CLAY,27,power=.86)
    b.ring([(.038,.154,.101),(.047,.158,.105),(.07,.157,.099),(.074,.129,.098)],.26,JOINT,26)
    b.use('back')
    b.ell((0,.11,0),(.125,.116,.087),.432,JOINT,24,14)
    b.ring([(.101,.117,.093),(.134,.137,.101),(.18,.137,.097),(.2,.122,.093)],.864,CLAY,26)
    b.ring([(.165,.124,.09),(.217,.128,.105)],.336,JOINT,22)
    b.ring([(.194,.119,.099),(.221,.139,.103),(.347,.182,.136,0,.019),(.42,.187,.125,0,.017),(.461,.154,.097),(.502,.083,.063)],w,CLAY,42,power=.893)
    b.ring([(.471,.07),(.497,.067),(.571,.047)],.34,JOINT,20)
    b.use('head')
    b.ring([(-.009,.036,.061,0,.054),(.013,.073,.093,0,.036),(.052,.095,.116,0,.016),(.117,.11,.128),(.168,.107,.122,0,-.005),(.203,.088,.101,0,-.007),(.234,.049,.061,0,-.01),(.242,.013,.018,0,-.01)],.991,CLAY,36,power=.937)
    # Small dark slit makes changes in gaze readable without adding facial features.
    theta=np.linspace(-1.263,1.263,31)
    band=[]
    for h,r in [(.078,.984),(.088,1.015),(.116,1.017),(.124,.989)]:
        band.append(np.stack((.111*r*np.sin(theta),np.full_like(theta,h),.129*r*np.cos(theta)+.007+.002*np.sin(theta)**2),1))
    b.add(surface(np.array(band)),.137,JOINT)
    for s in (-1,1):
        k=str(s)
        b.use('hip'+k)
        b.ell(O,(.086,.087,.088),g,JOINT)
        b.ring([(.024,.066),(.069,.092),(.132,.099,.096),(.234,.092,.091),(.346,.072),(.392,.064),(.418,.045)],w,CLAY,26)
        b.use('knee'+k)
        b.ell(O,(.069,.068,.069),.287,JOINT)
        b.ell((0,.001,.04),(.059,.072,.035),.819,CLAY)
        b.ring([(.041,.052),(.073,.065),(.154,.072,.081,0,-.009),(.249,.062),(.375,.041),(.413,.046)],.923,CLAY,24)
        b.use('foot'+k)
        b.ell((0,.093,.0),(.056,.062,.061),.284,JOINT,16,11)
        b.ring([(.008,.068,.139,0,.067),(.043,.071,.141,0,.065),(.067,.066,.131,0,.058),(.108,.061,.082,0,.013),(.127,.048,.062)],.921,CLAY,26,power=.77)
        b.ring([(.001,.068,.14,0,.068),(.023,.072,.144,0,.067)],.211,JOINT,25,power=.75)
        b.use('upper'+k)
        b.ell(O,(.073,.073,.074),.31,JOINT)
        b.ring([(.017,.059),(.048,.076),(.097,.078),(.238,.059,.063),(.279,.049),(.298,.039)],w,CLAY,25)
        b.use('elbow'+k)
        b.ell(O,(.051,.053,.051),.222,JOINT)
        b.ring([(.027,.043),(.084,.064),(.144,.061),(.248,.043),(.291,.043),(.311,.035)],.95,CLAY,24)
        b.ring([(.273,.047),(.295,.045),(.299,.036)],.34,JOINT,24)
        b.ring([(.299,.033),(.349,.037)],.232,JOINT,15)
        b.use('palm'+k)
        if s==1:
            b.ell((0,.031,0),(.047,.077,.033),w,CLAY,17,11)
            b.ell((-.037,.043,.027),(.022,.044,.021),.92,CLAY,13,9)
        else:
            b.ell((0,0,0),(.055,.071,.055),.959,CLAY,20,12)
            b.ell((0,.032,.028),(.046,.028,.038),.884,CLAY,14,9)
    b.use('blade')
    b.ring([(-.249,.006),(-.239,.037),(-.201,.039),(-.194,.024),(.131,.027)],.116,JOINT,18)
    b.ring([(-.233,.039),(-.225,.042),(-.209,.041)],.7,EDGE,16)
    b.add(cube(),.146,EDGE,T(0,.136,0)@S(.122,.018,.045))
    b.ring([(.144,.049),(.19,.048)],.384,EDGE,10)
    for s in [-1,1]:
        path=np.asarray([[[-d+.018*y,y,0],[.012*y,y,s*.016*w0],[.945*d+.018*y,y,0]] for y,d,w0 in [(.168,.042,1.),(.62,.037,1.),(1.,.034,.79),(1.096,.028,.63),(TIP,.0001,.0)]])
        b.add(surface(path[:,:2]),.211,EDGE)
        b.add(surface(path[:,1:]),.555,EDGE)
        b.tube(path[:,0],[.007,.006,.006,.004,.001],.99,LIT,6)
        b.tube(path[:,2],[.005,.005,.004,.003,.0007],.126,LIT,6)
    b.use('world')
def foot_transform(q):
    toe=.191 if q[4]>0 else -.054
    return T(q[:3])@Ry(q[3])@T(0,0,toe)@Rx(q[4])@T(0,0,-toe)
def rig(bones,p):
    root,hip,spine=body_root(p)
    bones['waist']=hip;bones['back']=spine
    head=T(pt(spine,[0,.55,.012]))@Ry(p.face[0])@Rx(p.face[1])@Rz(p.face[2])
    bones['head']=head
    blade=blade_control(p,spine)
    bones['blade']=blade
    bones['palm-1']=blade
    for s,foot in ((-1,p.rightFoot),(1,p.leftFoot)):
        k=str(s);shoe=foot_transform(foot)
        ankle=pt(shoe,[0,.096,0])
        h=pt(hip,[s*.093,0.,0.])
        pole=rot(Ry(foot[3]),[s*.134,.038,1.])
        knee,_=ik(h,ankle,pole,.456,.452)
        bones['hip'+k]=along(h,knee,pole,.448)
        bones['knee'+k]=along(knee,ankle,pole,.447)
        bones['foot'+k]=shoe
        a=pt(spine,[s*.189,.429,0])
        pole=rot(spine,mix(V(s*.82,-.95,-.77),V(1.35,.15,-.32) if s==1 else V(-1.48,-.18,.29),p.lpole if s==1 else p.rpole))
        goal=pt(blade) if s<0 else root+p.left
        if s>0:
            goal=mix(goal,pt(blade,[0,-.145,.009]),p.pull)
            if p.pull>.001:
                a+=unit(goal-a)*min(.059,max(0.,length(goal-a)-.674))*p.pull
        elbow,hand=ik(a,goal,pole,.326,.352)
        bones['upper'+k]=along(a,elbow,rot(spine,Z),.325)
        bones['elbow'+k]=along(elbow,hand,rot(spine,Z),.351)
        if s==1:
            bones['palm1']=along(hand,hand+(hand-elbow),rot(spine,X))@S(1.,1.-.229*p.pull,1.)
    return blade


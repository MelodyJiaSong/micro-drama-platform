from players import *
from dataclasses import dataclass
from scipy.interpolate import PchipInterpolator, CubicHermiteSpline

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

def testpose(t):
    return Pose(V(0,.904,0),V(37,6,0),V(23,6,0),V(.402,.281,.34,56.,-8.,-10.),V(-.32,.181,.413),V(-.36,0,.196,34.,0),V(.34,0,-.144,58.,0),40.,1.,V(0,0,0))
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
def dress(b,t,p,hip,spine,legs,feet,vel):
    for k,(s,start,end) in enumerate([(-1,12,94),(1,90,182),(1,179,272),(-1,269,349)]):
        levels=np.linspace(0,1,14)
        angles=np.linspace(rad(start),rad(end),17)
        a,r=np.meshgrid(angles,levels)
        f=np.sin(a)*.145
        d=np.cos(a)*.167
        vec=np.stack([d,-.05*r+0.024,f],-1)
        waist=vec@spine[:3,:3].T+spine[:3,3]
        kneeL=legs[-1];kneeR=legs[1]
        q=(np.cos(a)+1)*.5
        knees=kneeL+q[...,None]*(kneeR-kneeL)
        width=(.213+.008*(k%2)+.077*(-np.sin(a))+.018*np.cos(a*9.))
        spread=np.stack([np.cos(a)*width*.79,-.035+np.sin(2*a)*.031,np.sin(a)*width],-1)
        target=knees+spread@hip[:3,:3].T
        back=np.maximum(0,-np.sin(a))
        target+=back[...,None]*(-hip[:3,2]*.153-Y*.115)
        shift=V(-vel[0]*.088,.022-vel[1]*.031,-vel[2]*.065)
        target+=shift*back[...,None]
        v=r[...,None]
        pts=mix(waist,target,v)
        pts+=np.sin(pi*r)[...,None]*(np.stack([np.cos(a)*.028,-.033+0*r,np.sin(a)*.036],-1)@hip[:3,:3].T)
        pts+=r[...,None]**2*(np.sin(5*a+4.6*t)[...,None]*.017*(hip[:3,2]+Y*.63))
        pts[:,:,1]=np.maximum(.08,pts[:,:,1])
        c=[teal,navy,navy,teal][k]
        b.add(surface(pts),c,ROBE,b='worldcloth')
        for mid,w,col in [(.865,.044,azure),(.932,.014,gold),(.991,.014,grey)]:
            x=mid*(len(levels)-1)
            idx=min(len(levels)-2,int(x))
            u=x-idx
            d=pts[idx+1]-pts[idx]
            strip0=pts[idx]+u*d
            n=units(strip0-knees[0])
            n[:,1]=.04
            v0=strip0+.004*n
            b.add(surface(np.array([v0-d*w*6,v0+d*w*6])),col,ROBE,b='worldcloth')
        if k<2:b.tube(pts[:,0 if k==0 else -1],.0035,gold,ROBE,5,b='worldcloth')
    start=pt(spine,[-.106,.503,-.129])
    for i in range(2):
        s=[1,-1][i]
        d=-rot(spine,Z)
        turn=smooth(6.21,6.85,t-.041*i)
        wind=V(-.89+1.78*turn,.065,-.29-.47*sin(turn*pi))
        f=unit(.31*d+wind-vel*.118+V(.05,.021*s,.054*s))
        ls=np.linspace(0,1,17)
        ps=[];axis0=unit(Y-f[1]*f)
        for a in ls:
            wave=sin(a*7.-t*6.2+i*.8)
            fall=a*a*(.34-.052*abs(vel[0])-.046*abs(vel[1]))+a*.02*vel[1]
            v=f*(.826-i*.156)*a+axis0*(.111*s*a+.098*a*wave-fall)
            v+=cross(f,axis0)*(.126*s*a+.09*a*sin(6*a-t*5))
            ps.append(start+v)
        ps=np.array(ps)
        w=units(axis0[None]+(np.sin(ls*4.14-t*4.1+i)*.604)[:,None]*cross(f,axis0)[None])
        w*=((.059-i*.012)*(.92+.26*ls)*np.maximum(.11,1.-.54*ls**9))[:,None]
        b.add(surface(np.stack((ps-w,ps+cross(f,axis0)*.018,ps+w),axis=1)),scarlet if not i else carmi,ROBE,b='worldcloth')
        b.tube(ps+w,.0039,gold if i==0 else flame,ROBE,5,b='worldcloth')
    pos=pt(b.bones['sword'],[0,-.224,0])
    move=p.swing
    ps=[pos]
    for i in range(8):
        d=(i+1)/8
        ps.append(pos+V(-.097*vel[0]*d-.12*move*d,.051*sin(5*t+d*2.8)*d-.23*d+.079*abs(move)*d,.017*sin(t*8+4*d)))
    b.tube(ps,.0049,scarlet,ROBE,5,b='worldcloth')
    b.ell(ps[-1],(.014,.019,.014),gold,METAL,9,6,b='worldcloth')
    b.tube([ps[-1],ps[-1]+V(.012,-.039,.013),ps[-1]+V(.024,-.114,.018)],[.01,.017,.024],scarlet,ROBE,7,b='worldcloth')
def pose_man(b,t,p):
    bones=b.bones
    root,hip,spine=body_root(p)
    bones['spine']=spine
    head=T(pt(spine,[0,.55,.012]))@Ry(p.face[0])@Rx(p.face[1])@Rz(p.face[2])
    bones['head']=head
    expression(b,head,t,p.open)
    vel=p.velocity
    bones['queue']=head@T(0,.273,-.116)@Rz(9*sin(4*t)-vel[0]*2.42)@Rx(-11-5*sin(7*t)-vel[1]*7.)@Ry(9*sin(5*t))
    blade=blade_control(p,spine)
    bones['sword']=blade
    bones['hand-1']=blade
    knee={};feet={}
    for s,fot in [(-1,p.rightFoot),(1,p.leftFoot)]:
        label=str(s)
        yaw=fot[3]; roll=fot[4]
        foot=T(fot[:3])@Ry(yaw)@T(0,0,.168 if roll>0 else -.026)@Rx(roll)@T(0,0,-.168 if roll>0 else .026)
        ankle=pt(foot,[0,.103,0])
        a=pt(hip,[s*.093,0.,0])
        guide=rot(Ry(yaw),[s*.13,.08,1.])
        k,_=ik(a,ankle,guide,.456,.452)
        knee[s]=k;feet[s]=ankle
        bones['thigh'+label]=along(a,k,guide,.446)
        bones['shin'+label]=along(k,ankle,guide,.443)
        bones['foot'+label]=foot
        shoulder=pt(spine,[s*.189,.429,0])
        pole=rot(spine,[s*.82,-.95,-.77])
        goal=pt(blade) if s<0 else root+p.left
        if s>0 and p.pull>0.:
            goal=mix(goal,pt(blade,[0,-.107,.014]),p.pull)
        elbow,hand=ik(shoulder,goal,pole,.326,.352)
        bones['arm'+label]=along(shoulder,elbow,rot(spine,Z),.319)
        bones['fore'+label]=along(elbow,hand,rot(spine,Z),.346)
        if s==1:
            bones['hand1']=along(hand,hand+(hand-elbow),rot(spine,X))
    dress(b,t,p,hip,spine,knee,feet,vel)
    return pt(blade,[0,TIP,0])


from geo import *
import random
from scipy.interpolate import CubicSpline
ink='211b29'; obs='141625';hair='271d2e'; light_hair='392532'
skin='f7b787';shade='d77554'; scarlet='c52827';carmi='8a1727';flame='ef4524'; rust='693229'
navy='15314b';coal='1a2036';deep='112538';teal='186272';azure='247c84';aqua='64c4bc';slate='385063'
gold='e4a552';edge='ffdb8f';brass='91532a';white='eee8d3';grey='c1c3b5';leather='48232b'
def face(b):
    b.use('head')
    profile=np.array([[-.01,.013,.032,.073],[-.004,.036,.054,.053],[.009,.057,.076,.039],[.029,.079,.094,.022],[.055,.099,.109,.012],[.074,.105,.117,.007],[.098,.109,.116,.005],[.119,.11,.117,.004],[.145,.112,.121,.0],[.174,.108,.117,-.006],[.198,.096,.107,-.009],[.22,.076,.093,-.01],[.238,.043,.049,-.017],[.243,.002,.01,-.018]])
    rr=CubicSpline(profile[:,0],profile[:,1:],axis=0)
    theta=np.linspace(0,tau,100,endpoint=False)[None,:]
    h=np.linspace(-.01,.243,64)
    rx,rz,oz=rr(h).T
    def front(x,y):
        a,d,o=rr(y).T
        return o+d*np.maximum(.0001,1-abs(x/a)**2.36)**.465+.0092*np.exp(-((x/.0134)**2+((y-.069)/.021)**2))-.0026*np.exp(-(((abs(x)-.047)/.026)**2+((y-.098)/.017)**2))
    x=rx[:,None]*np.cos(theta)
    y=np.repeat(h[:,None],theta.size,axis=1)
    z=oz[:,None]+rz[:,None]*np.sin(theta)
    z[:,:50]=np.array([front(a[:50],hh) for a,hh in zip(x,h)])
    b.add(surface(np.stack([x,y,z],-1),None,True),skin,SKIN)
    def ft(x,y,d=.001):
        return V(x,y,front(x,y)+d)
    def trace(points,r,c,m=MARK,d=.0015,n=7):
        b.tube([ft(x,y,d) for x,y in points],r,c,m,n,Z,.74)
    for s in (-1,1):
        b.ell((s*.105,.076,-.001),(.022,.034,.018),skin,SKIN)
        b.ell((s*.113,.076,.009),(.0135,.023,.009),'c9664c',SKIN)
        b.tube([[s*.102,.084,.014],[s*.111,.088,.017],[s*.12,.08,.016],[s*.11,.065,.017]],[.003,.004,.003,.002],'e9996a',SKIN,7)
        b.ell((s*.113,.048,.005),(.0068,.0068,.0068),gold,METAL,12,8)
        if s==-1:
            b.line([[s*.113,.045,.006],[s*.113,.026,.01],[s*.113,.014,.013]],.002,gold,METAL)
            b.ell((s*.113,.019,.014),(.0052,.011,.0052),aqua,GEM,10,7)
        for k in range(3):
            xx=.059+.006*k
            trace([(s*xx,.065),(s*(xx+.006),.071)],.00072,'da7551',SKIN,d=.0011,n=4)
        trace([(s*.012,.061),(s*.0074,.0605),(s*.0058,.063)],[.0001,.001,.0002],'a34738',MARK)
        b.use('brow'+str(s))
        trace([(s*.019,.109),(s*.033,.119),(s*.051,.124),(s*.073,.126),(s*.087,.128)],[.0006,.002,.002,.0018,.0001],'d57c54',SKIN,d=.0014)
        trace([(s*.012,.124),(s*.025,.124),(s*.048,.133),(s*.071,.14),(s*.088,.139)],[.001,.004,.0056,.0039,.0001],hair,MARK,d=.0035)
        trace([(s*.014,.121),(s*.036,.1235),(s*.062,.133)],[.0001,.001,.0001],ink,MARK,d=.0035)
        b.use('eye'+str(s))
        def top(x):return .089+.015*x+.0124*np.maximum(.0,np.sin(pi*x))**.92
        def low(x):return .089+.015*x-.0175*np.maximum(.0,np.sin(pi*x))**.88
        def dot(u,v,k=.0028):
            ix=s*(.014+.069*u)
            return ft(ix,mix(low(u),top(u),v),k)
        ax=np.linspace(0.,1.,35)
        pp=np.array([[dot(u,v,.0014) for u in ax] for v in np.linspace(0,1,13)])
        b.add(surface(pp),'fff3df',IRIS)
        def lens(f,c,d,dy=-.0008,dx=-.001):
            center=.445+dx/.069;xx=np.linspace(-f,f,30)
            h=np.sqrt(np.maximum(0.,f*f-xx*xx))*1.20
            ps=[]
            for v in np.linspace(0,1,13):
                row=[]
                for k,a in enumerate(xx):
                    t=center+a/.069
                    yy=mix(max(low(t),.095-h[k]+dy),min(top(t),.095+h[k]+dy),v)
                    row.append(ft(s*(.014+.069*t),yy,d))
                ps.append(row)
            b.add(surface(np.asarray(ps)),c,IRIS)
        b.use('iris'+str(s))
        lens(.0159,ink,.0023);lens(.0136,'934526',.0028)
        lens(.0102,'e5972c',.0031,-.0053);lens(.0081,'271623',.0035,.0001)
        for dx,dy,r in [(-.0055,.0066,.00384),(.006,-.005,.00186)]:
            b.ell(ft(s*.044+dx,.095+dy,.0046),(r,r,.0018),'fff3d1',GLOW,10,6)
        b.use('eye'+str(s))
        b.tube([dot(v,1,.0051) for v in ax],np.array([.0007+.0027*sin(pi*v*.67)**.68 for v in ax]),ink,MARK,6,Z,.8)
        trace([(s*.072,.107),(s*.083,.104),(s*.092,.114)],[.0028,.0036,.0001],ink,MARK,.0049)
        b.tube([dot(v,0,.0049) for v in ax],np.array([.00019+.00072*v for v in ax]),'672f2a',MARK,5,Z,.8)
        b.use('head')
    trace([(-.002,.083),(0,.073),(-.002,.067)],[.0001,.0017,.00015],'ffdbad',SKIN,d=.0014)
    global face_depth
    face_depth=front
    trace([(-.077,.055),(-.069,.049),(-.056,.042)],[.0001,.0013,.0001],'ad4938',MARK,.0017)
    b.ell((0,.17,-.027),(.124,.106,.127),hair,HAIR,36,21)
    b.ell((0,.115,-.047),(.122,.124,.111),hair,HAIR,34,23)
    b.ring([(.166,.120,.124,0,-.009),(.175,.126,.134,0,-.011),(.196,.119,.13,0,-.012),(.204,.106,.118,0,-.013)],carmi,ROBE,36)
    b.ring([(.169,.123,.128,0,-.01),(.174,.127,.135,0,-.01)],flame,ROBE,36)
    b.ell((0,.181,.128),(.013,.013,.004),gold,METAL,10,5)
    b.ell((0,.181,.133),(.006,.007,.004),aqua,GEM,9,5)
    R=random.Random(326)
    def lock(a,r,c=hair,flat=.61,h=Z):
        p=bez(*a,13);u=np.linspace(0,1,len(p))
        w=np.interp(u,[0,.27,.51,.78,1],[r*.39,r,r*.96,r*.68,.00017])
        b.tube(p,w,c,HAIR,10,h,flat,turn=.032)
    for i in range(15):
        v=i/15.
        d=V(cos(v*tau),0,sin(v*tau))
        lock([V(0,.27,-.102),Y*.286+d*.129-Z*.02,Y*.18+d*.161-Z*.045,Y*(.143 if d[2]>.44 else .032)+d*.129-Z*.02],.041,R.choice([hair,obs,'2c1f2c']),.58,d)
    for s in [-1,1]:
        def L(data,r,c,flat=.61):lock([V(a*s,y,z) for a,y,z in data],r,c,flat)
        L([(.022,.244,.059),(.127,.253,.087),(.122,.108,.096),(.143,.076,.059)],.031,obs)
        L([(.056,.221,.075),(.132,.22,.088),(.083,.082,.075),(.09,.007,.068)],.025,hair)
        L([(.047,.245,.076),(.116,.214,.093),(.087,.107,.088),(.129,.032,.081)],.013,'302033')
        L([(.098,.152,.037),(.104,.081,.063),(.146,.059,.03),(.109,.018,.058)],.011,hair,.82)
        for i in range(6):
            v=i/6.
            L([(.051,.225,-.082),(.144,.188-v*.078,-.091),(.106,.056-v*.018,-.123),(.137-.053*v,.015-.054*v,-.143-.049*v)],.021,R.choice([hair,obs,'2c1f2c']))
    lock([[.044,.252,.075],[-.018,.243,.165],[-.009,.159,.144],[-.059,.129,.117]],.025,hair)
    lock([[.039,.252,.075],[-.093,.258,.118],[-.063,.164,.119],[-.109,.128,.058]],.021,'311f31')
    lock([[.021,.248,.079],[.021,.213,.161],[.012,.136,.127],[.049,.103,.117]],.018,obs)
    lock([[.028,.254,.069],[.107,.232,.124],[.057,.145,.108],[.113,.121,.076]],.024,hair)
    lock([[-.029,.224,.128],[-.039,.193,.154],[-.018,.148,.145],[-.046,.104,.114]],.0067,obs)
    lock([[.007,.244,.114],[-.01,.212,.142],[.011,.158,.148],[.028,.13,.127]],.0056,light_hair)
    lock([[.034,.249,.08],[.031,.316,.04],[.063,.336,-.039],[.125,.286,-.044]],.009,hair)
    b.ell((0,.263,-.104),(.072,.069,.07),hair,HAIR)
    cm=T(0,.271,-.097)@Rx(-32)
    b.ring([(-.019,.072),(-.01,.076),(.029,.07),(.032,.066)],scarlet,ROBE,22,M=cm)
    for v in [-.011,.021]:
        b.ring([(v,.076),(v+.005,.077)],gold,METAL,20,M=cm)
    b.tube([[-.105,.276,-.098],[.097,.315,-.115]],[.005,.005],gold,METAL,7)
    b.ell((-.109,.276,-.099),(.013,.013,.015),gold,METAL,10,6)
    b.ell((-.115,.276,-.096),(.01,.009,.01),teal,GEM,9,6)
    b.use('queue')
    for i in range(15):
        a=R.uniform(-.059,.059);d=R.uniform(-.039,.04);s=R.uniform(.19,.38)
        lock([[a*.39,.012,d],[a,.108,-.19],[a+.034,-.093,-.209],[a+.065,-s,-.261+d*2]],R.uniform(.019,.042),R.choice([hair,obs,light_hair,'221c31']),.59,Y)
    b.use('head')


def expression(b,head,t,op):
    bones=b.bones
    # Eyeline leads the head. Lids, brows and mouth move independently.
    smile=.1+.36*smooth(9.732,10.364,t)*smooth(11.042,10.612,t)+.87*smooth(17.19,17.762,t)
    quiet=1.-smooth(.385,.86,t)+smooth(16.13,17.419,t)
    alert=smooth(.542,.819,t)*smooth(1.29,.861,t)
    squeeze=.163*sum(exp(-((t-u)/.106)**2) for u in (3.25,5.821,7.684,9.959,12.112,13.71))
    blink=max(.036,op*(1.006+.12*alert-.093*quiet-squeeze-.10*smile))
    gaze=-2.9+5.36*smooth(.26,.916,t)-2.2*smooth(.924,1.47,t)
    gaze+=-2.16*smooth(3.544,3.82,t)+3.91*smooth(4.116,4.368,t)-3.28*smooth(6.246,6.637,t)
    gaze+=1.14*smooth(16.127,16.535,t)-1.28*smooth(16.534,16.968,t)
    for s in (-1,1):
        base=head@T(0,.094,0)@S(1.,blink,1.)@T(0,-.094,0)
        bones['eye'+str(s)]=base
        bones['iris'+str(s)]=base@T(0,0,-.011)@Ry(gaze)@T(0,0,.01196)
        tilt=quiet*6.3+4.72*alert+smile*3.72
        bones['brow'+str(s)]=head@T(.046*s,.131+.003*quiet+.003*alert,.1095)@Rz(-s*tilt)@T(-.046*s,-.131,-.1084)
    x=np.linspace(-1.,1.,16)
    z=x*(.024+smile*.005)
    h=.0347+.0006*x+(.0089*smile-.0012)*x*x+.0012*x*smile
    y=face_depth(z,h)+.00195
    b.tube(np.stack((z,h,y),1),.00024+.00133*np.maximum(0.,1.-x*x)**.54,'78322e',MARK,6,Z,.71,b='head')
    b.tube([[x*.011,.0278+.001*x*x,face_depth(x*.011,.0278+.001*x*x)+.00177] for x in [-1.,0.,1.]],[.00005,.0012,.00005],'ffd69a',SKIN,6,b='head')

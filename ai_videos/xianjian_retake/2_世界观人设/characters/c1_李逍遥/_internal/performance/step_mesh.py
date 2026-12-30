"""Cross-check the rising step against the garment and sole sections in Workshop and Limbs."""
import csv,sys
import numpy as np
from pathlib import Path
here=Path(__file__).resolve().parent
def plate(data,n=36,pleat=0,depth=0):
    y,rx,rz,dz=np.array(data).T[:,:,None]
    theta=np.arange(n)*2*np.pi/n
    v=np.linspace(0,1,len(y))[:,None]
    k=1+depth*(np.sin(pleat*theta+.75*v)+.33*np.sin((2*pleat+1)*theta-.64*v))
    return np.stack((np.sin(theta)*rx*k,y+np.zeros_like(k),dz+np.cos(theta)*rz*k),axis=2)
def ring(row,p,d):return plate([(y,r,r,0)for y,r in row],56,p,d)
shoe=plate([(-.084,.059,.133,.069),(-.06,.061,.135,.07),(-.028,.058,.126,.062),(.001,.054,.073,.018),(.055,.055,.062,0),(.085,.048,.048,0)])
sole=plate([(-.092,.056,.132,.069),(-.088,.0615,.138,.071),(-.077,.0615,.138,.071),(-.074,.058,.133,.07)])
calf=ring([(.15,.068),(.22,.079),(.42,.071),(.83,.052),(.96,.057),(1.024,.05)],7,.014)
lower=ring([(-.112,.06),(.024,.086),(.076,.092),(.115,.079),(.153,.084),(.204,.066)],8,.037)
upper=plate([(.037,.032,.032,0),(.19,.054,.057,0),(.65,.07,.078,0),(.92,.078,.086,0),(1.055,.076,.076,0),(1.12,.055,.055,0)],56,7,.045)
def binding(leg):
    count=54 if leg else 63
    j=np.arange(count+1)[:,None];v=j/count
    a=np.arange(42)[None,:]*2*np.pi/42
    z=np.clip(v+.027*np.sin(a+5*v)*np.sin(np.pi*v)+.008*np.sin(3*a+7*v),0,1)
    r=.0022*((j%9)/9)**1.45+.00075*np.cos(17*a-32*v)+.0008*np.sin(4*a+22*v)
    if leg:y=.191+.701*z;r+=.0795-.0277*z
    else:y=.35+.636*z;r+=.058-.0239*z
    return np.stack([r*np.sin(a),y,r*np.cos(a)],axis=2)
shinband=binding(True);cuffband=binding(False)
inner=ring([(-.05,.074),(.16,.088),(.57,.075),(.73,.072),(.84,.081),(1.06,.064),(1.125,.052),(1.18,.023),(1.19,.001)],7,.028)
outer=ring([(-.279,.009),(-.205,.063),(-.084,.088),(.06,.101),(.36,.104),(.60,.109),(.623,.097),(.61,.088)],8,.019)
cuff=ring([(.563,.109),(.583,.11),(.599,.109)],8,.022)
fold=ring([(-.183,.001),(-.164,.034),(-.102,.061),(-.029,.072),(.084,.074),(.134,.068),(.202,.073),(.28,.063),(.338,.065),(.43,.047)],7,.022)
bracer=plate([(y,r,r,0)for y,r in ((.32,.052),(.412,.054),(.75,.038),(.97,.034),(1.012,.029))])
def geom(m):
    a=m[:-1];b=np.roll(a,-1,axis=1);c=m[1:];d=np.roll(c,-1,axis=1)
    tri=np.stack((a,b,c,b,d,c),axis=2).reshape(-1,3,3)
    with_ends=np.stack((m,np.roll(m,-1,axis=1)),axis=2).reshape(-1,2,3)
    seg=np.concatenate([with_ends,np.stack([a,c,b,c],axis=2).reshape(-1,2,3)])
    return m.min(axis=(0,1)),m.max(axis=(0,1)),seg,tri
def dp(x,y):return np.einsum('ij,ij->i',x,y)
def touches(edges,faces):
    a=edges.min(axis=1);b=edges.max(axis=1);c=faces.min(axis=1);d=faces.max(axis=1)
    test=a[:,0,None]<=d[:,0];test&=b[:,0,None]>=c[:,0]
    for dim in (1,2):test&=(a[:,dim,None]<=d[:,dim])&(b[:,dim,None]>=c[:,dim])
    x,i=np.where(test)
    if len(x)==0:return 0
    p,q=edges[x].transpose(1,0,2);o,r,s=faces[i].transpose(1,0,2)
    v=q-p;l=r-o;t=s-o;h=np.cross(v,t);q2=np.cross(p-o,l);det=dp(l,h)
    inv=np.divide(1.,det,out=np.zeros_like(det),where=abs(det)>1e-13)
    u=dp(p-o,h)*inv;bary=dp(v,q2)*inv;along=dp(t,q2)*inv
    return int(np.count_nonzero((u>1e-8)&(bary>1e-8)&(u+bary<1-1e-8)&(along>1e-8)&(along<1-1e-8)))
def cross(a,b):
    if (a[0]>b[1]).any()or(b[0]>a[1]).any():return 0
    return touches(a[2],b[3])+touches(b[2],a[3])
def unit(q):return q/np.linalg.norm(q)
def span(mesh,h,k,bend):
    d=k-h;orient=unit(bend-d*(d@bend)/(d@d))
    return mesh@np.stack([np.cross(unit(d),orient),d,orient])+h
def gate(t,a,b,c,d):
    def step(x):
        q=np.clip(x,0,1);return q*q*(3-2*q)
    return step((t-a)/(b-a))*(1-step((t-c)/(d-c)))
def test(tag,change=True,brief=None):
    root=here/'renders'/tag/'k2006'
    foot=here/'reviews/floor128/k2006_toe10/双靴和小腿.tsv'
    rows=list(csv.DictReader(foot.read_text('utf8').splitlines(),delimiter='\t'))
    rig=np.loadtxt(root/'limbs.tsv',skiprows=1)[:,1:].reshape(-1,2,6,3)
    r0=np.loadtxt(here/'renders/toe10/k2006/limbs.tsv',skiprows=1)[:,1:].reshape(-1,2,6,3)
    assert np.array_equal(rig[:,0],r0[:,0])and np.array_equal(rig[:,1,[0,3,5]],r0[:,1,[0,3,5]])
    if tag not in ('toe10','stride01','toe11'):
        solved=np.loadtxt(here/'renders/toe11/k2006/limbs.tsv',skiprows=1)[:,1:].reshape(-1,2,6,3)
        assert np.array_equal(solved[:,:,3:],rig[:,:,3:])
    ground=np.loadtxt(root/'ground.tsv',skiprows=1)
    U=np.array([0.,1.,0.]);F=unit(np.array([-2.8,0,.61]));R=np.cross(U,F)
    al=['shoe','sole','calf','knee','thigh']
    result=[];hitby=[];errs=[];touch=[];clashes=[]
    for i,pose in enumerate(rig):
        if brief and i not in brief:continue
        bodies=[]
        for j in range(2):
            row=rows[2*i+j];yaw=float(row['yaw_deg']);tilt=np.deg2rad(float(row['heel_deg']))
            def fw(a):a=np.deg2rad(a);return F*np.cos(a)+R*np.sin(a)
            if j:
                beta=gate(i,38,44,57,66);swing=gate(i,46,57,57,64) if change else 0
                offset=-11*beta+18*swing;lift=.45*beta+.5*swing
            else:
                offset=(-3-86*gate(i,32,41,53,62)-yaw)*gate(i,29,36,55,64);lift=0
            pole=fw(yaw+offset)+lift*U
            h,k,a=pose[j,3:]
            forward=fw(yaw)
            mat=np.stack([np.cross(U,forward),np.cos(tilt)*U+np.sin(tilt)*forward,np.cos(tilt)*forward-np.sin(tilt)*U])
            pts=[shoe@mat+a,sole@mat+a,span(calf,k,a,pole),span(lower,k,a,pole),span(upper,h,k,pole)]
            bodies.append(list(map(geom,pts)))
            errs.append(abs(ground[i,5+j]-min(q[:,:,1].min()for q in pts[2:]))*1000)
            if j==1 and 45<=i<=57:touch.append(np.array([0,-.088,.207])@mat+a)
        contacts=[(al[x],al[y],z)for x,a in enumerate(bodies[0])for y,b in enumerate(bodies[1])if (z:=cross(a,b))]
        sh,el,wr=pose[1,:3]
        arms=[geom(span(w,sh,el,F)) for w in (inner,outer,cuff)]
        arms.extend(geom(span(w,el,wr,R))for w in (fold,bracer,cuffband))
        legs=bodies[1]+[geom(span(shinband,k,a,pole))]
        bumps=[(x,y,z)for x,lhs in enumerate(arms)for y,rhs in enumerate(legs)if (z:=cross(lhs,rhs))]
        if bumps:clashes.append((i,bumps))
        if contacts:hitby.append((i,contacts))
        result.append((i,round(np.linalg.norm(pose[0,5]-pose[1,4])*1000,3),round(np.linalg.norm(pose[1,4]-rig[max(0,i-1),1,4])*1000,3),sum(z for _,_,z in contacts)))
    fields=['U','left_ankle_right_knee_mm','step_RK_mm','crossings']
    out=here/'_internal'/f'k2006_{tag}_双腿净空.tsv'
    values={i:z for i,z in clashes}
    with (here/'_internal'/f'k2006_{tag}_袖口与支撑腿.tsv').open('w',encoding='utf8',newline='')as stream:
        w=csv.writer(stream,delimiter='\t')
        w.writerow(('U','right_sleeve_leg_hits','detail (arm,leg,hits)'))
        for i,*_ in result:w.writerow([i,sum(b[2]for b in values.get(i,[])),values.get(i,[])])
    print('sleeve and leg',tag,len(clashes),[q[0]for q in clashes],next((z for i,z in clashes if i==51),[]))
    with out.open('w',encoding='utf8',newline='')as stream:
        w=csv.writer(stream,delimiter='\t');w.writerow(fields);w.writerows(result)
    print(tag,'frames',len(result),'min LA RK',min(v[1]for v in result),'max RK update U51-64',max(v[2] for v in result if 51<=v[0]<=64),'toe shift mm',np.linalg.norm(np.ptp(touch,axis=0))*1000,'ground profile error mm',max(errs),'hits',hitby,flush=True)
    return hitby+clashes
if __name__=='__main__':
 for tag in sys.argv[1:]:test(tag,tag!='toe10')

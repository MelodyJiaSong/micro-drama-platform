from fight import *
from lens import *
from paint import look,perspective
from itertools import groupby
import sys

def ranges(vals,limit,do_print=True):
    r=[]
    for ok,indices in groupby(range(len(vals)), lambda i:vals[i]>limit):
        if not ok:continue
        i=list(indices);p=max(i,key=lambda n:vals[n])
        r.append((round(i[0]/120.,3),round(i[-1]/120.,3),round(float(vals[p]),4),round(p/120.,3)))
    if do_print:print(r[:21])
    return r
def check():
    times=np.arange(0.,DURATION,1/120)
    meta=[];R=[];p1=[];p2=[];steps=[];eyes=[];dist=[];x=[];caps=[]
    for t in times:
        p=pose(t)
        root,hip,spine=body_root(p)
        blade=blade_control(p,spine)
        hand=pt(blade);tip=pt(blade,[0,TIP,0])
        a,b=creatures(t)
        head=pt(spine,[0,.575,.012])+rot(Ry(p.face[0])@Rx(p.face[1]),[0,.096,.02])
        s0=pt(spine,[-.189,.429,0]);el,hr=ik(s0,p.blade[:3]+p.pelvis,rot(spine,[-.82,-.95,-.77]),.326,.352)
        s1=pt(spine,[.189,.429,0]);er,lh=ik(s1,p.pelvis+p.left,rot(spine,[.82,-.95,-.77]),.326,.352)
        cam,target,fov,roll,_,_=camera(t)
        vp=perspective(fov,20/9)@look(cam,target,Y,roll)
        def proj(a):
            z=vp@np.append(a,1.);return z[:2]/z[3]
        r0=pt(spine,[0,.319,0])
        pts=np.linspace(hand,tip,17)[3:]
        obstacles=[(head,.155),(r0,.167),(root,.148),(lh,.076),(er,.075)]
        un=[]
        for sign,foot in [(-1,p.rightFoot),(1,p.leftFoot)]:
            roll=foot[4];r=.168 if roll>0 else -.026
            ankle=pt(T(foot[:3])@Ry(foot[3])@T(0,0,r)@Rx(roll)@T(0,0,-r),[0,.103,0])
            pos=pt(hip,[sign*.093,0.,0.])
            leg=length(ankle-pos)
            knee,_=ik(pos,ankle,rot(Ry(foot[3]),[sign*.13,.08,1.]),.456,.452)
            obstacles.extend([(knee,.082),(ankle,.067)])
            un.append(leg)
        c=[r-min(np.linalg.norm(pt0-pts,axis=1)) for pt0,r in obstacles]
        dist.append([np.linalg.norm(q[:3]-pts,axis=1).min() if q[7]>.12 else 5. for q in [a,b]])
        combo=[head,r0,el,hr,lh,er,root,hand,tip]
        R.append(combo)
        meta.append([*un, -tip[1], max(c), np.argmax(c),length(er-lh),length(s0-hand),length(hand-head)])
        rfoot,lfoot=p.rightFoot,p.leftFoot
        on=shot(t) in [2,5,7]
        x.append([abs(proj(head)[1]),abs(proj(head+Y*.177)[1]),max(abs(proj(lfoot[:3])[1]),abs(proj(rfoot[:3])[1])) if on else 0,max(abs(proj(tip))) if on else 0, max(abs(proj(a[:3]))+np.array([.1,.16])) if on and a[7]>.12 else 0.])
    meta=np.asarray(meta);x=np.asarray(x)
    for i,limit in [(0,.946),(1,.946),(2,-.005),(3,0.)]:
        print('legL legR swordFloor selfIntersect'.split()[i],meta[:,i].max());r=ranges(meta[:,i],limit)
        if i==3:
            for l,u,v,t0 in r[:9]:
                print('   ',t0,'depth',v,'on',meta[round(t0*120),4])
    for i,lim in enumerate([.99,1.04,.988,1.,1.04]):
        print('screen','head hair feet swordTip jade'.split()[i]);ranges(x[:,i],lim)
    v=np.linalg.norm(np.diff(np.array(R),axis=0),axis=-1)*120
    print('speed',v.max(axis=0).round(2))
    for i,l in [(0,8),(1,7),(2,16),(4,17),(6,5.4),(8,28)]:print(i,ranges(v[:,i],l,False)[:8])
    for j in [0,1]:
        print('enemy',j,'blade < .3m',ranges(-np.array(dist)[:,j],-.3,False))
    for i,(t,hit) in enumerate(CONTACTS):
        k=1 if i in [1,2] else 0
        p=creatures(t)[k];m=T(p[:3])@Ry(p[3])@Rx(p[4])@Rz(p[5])@S(p[7])
        print(round(t,2),hit.round(3),'relative',pt(np.linalg.inv(m),hit).round(3),'error',round(length(hit-pt(m,[0,.037,.286])),3))
if __name__=='__main__':check()


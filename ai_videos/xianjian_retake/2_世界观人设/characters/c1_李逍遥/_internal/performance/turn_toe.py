"""Study a loaded rear knee under a fixed toe. Rank only safe clearances between both moving legs."""
from toe_trials import *
from pathlib import Path
import csv
def choose():
 here=Path(__file__).resolve().parent
 scene=here/'renders/toe10/k2006'
 rig=np.loadtxt(scene/'limbs.tsv',skiprows=1)[:,1:].reshape(-1,2,6,3)
 sk=list(csv.DictReader((here/'reviews/floor128/k2006_toe10/双靴和小腿.tsv').read_text('utf8').splitlines(),delimiter='\t'))
 U=np.array([0.,1,0]);F=unit(np.array([-2.8,0,.61]));R=np.cross(U,F)
 t=np.arange(43,69).reshape(1,-1,1)
 def angle(deg):
    rad=np.deg2rad(deg);return F*np.cos(rad)+R*np.sin(rad)
 def field(side,key):
    return np.array([float(sk[2*i+side][key])for i in t.ravel()])[None,:,None]
 def point(x,a,b):
    v=b-a
    return norm((x-a)-np.clip(dot(v,x-a)/dot(v,v),0,1)*v)
 left=rig[43:69,0];right=rig[43:69,1]
 hip,knee0,ankle=[v[None] for v in right[:,3:].transpose(1,0,2)]
 lh,lk,la=[v[None] for v in left[:,3:].transpose(1,0,2)]
 d=norm(ankle-hip);axis=unit(ankle-hip)
 dst=(.431**2-.43**2+d*d)/(2*d)
 mid=hip+axis*dst;radius=np.sqrt(.431**2-dst**2)
 toe=la+angle(field(0,'yaw_deg'))*.152-.044*U
 heel=la-.027*angle(field(0,'yaw_deg'))-.022*U
 heeldeg=np.deg2rad(field(1,'heel_deg'))
 shoe=angle(field(1,'yaw_deg'))*np.cos(heeldeg)-U*np.sin(heeldeg)
 lock=smooth(38,44,t)*(1-smooth(57,66,t))
 yaw=field(1,'yaw_deg')-11*lock
 def high(v):return v.max(axis=(1,2))
 def low(v):return v.min(axis=(1,2))
 options=np.array(list(itertools.product(range(0,53,3),[-.7,-.4,-.2,0,.3,.5],[43,46,49],[54,56,57],[57,59,60],[64,67,68])))
 rankings=[]
 for params in np.array_split(options,8):
    amp,vertical,start,end,release,off=[a[:,None,None]for a in params.T]
    load=smooth(start,end,t)*(1-smooth(release,off,t))
    pole=angle(yaw+load*amp)+U*(.45*lock+vertical*load)
    knee=mid+radius*unit(pole-dot(axis,pole)*axis)
    up=U-axis*dot(U,axis);across=unit(np.cross(axis,up))
    across=across*np.sign(dot(across,knee-mid))
    lift=np.clip((.097-mid[:,:,1:2])/norm(up),-radius,radius)
    supported=mid+unit(up)*lift+across*np.sqrt(np.maximum(0,radius**2-lift**2))
    knee=np.where(knee[:,:,1:2]<.097,supported,knee)
    clr=np.minimum.reduce([point(q,a,b)for q in (la,heel,toe,la+.19*(lk-la))for a,b in [(hip,knee),(knee,ankle)]])
    leg=np.minimum.reduce([point(knee,la,lk), point(knee,lk,lh), point(lk,hip,knee),point(lk,knee,ankle),point(la+.48*(lk-la),hip,knee)])
    h=low(knee[:,:,1:2]);p=low(clr)
    sh=high(dot(unit(knee-ankle),shoe)); lg=low(leg)
    speed=high(norm(np.diff(knee,axis=1)));jerk=high(norm(np.diff(knee,n=2,axis=1)))
    err=speed+.76*jerk+np.maximum(.185-p,0)*7+np.maximum(.185-lg,0)*3+np.maximum(.096-h,0)*5+np.maximum(sh-.65,0)+amp.ravel()*.00065
    if not len(rankings):
        k=np.where((amp.ravel()==0)&(vertical.ravel()==0))[0]
        if k.size:print('baseline diff',np.round(norm(knee[k[0]]-knee0[0]).T,4))
    for m in np.argsort(err)[:3]:
        rankings.append((err[m],params[m].tolist(),np.round([v[m]for v in (p,lg,h,speed,jerk,sh)],4),knee[m]))
 for score,params,metrics,k in sorted(rankings,key=lambda v:v[0])[:6]:print(round(score,4),params,metrics)
 k=min(rankings,key=lambda v:v[0])[-1]
 for i in range(48,64):print(i,((k[i-43]-la[0,i-43])@np.stack([R,U,F]).T*1000).round().astype(int))
if __name__=='__main__':choose()

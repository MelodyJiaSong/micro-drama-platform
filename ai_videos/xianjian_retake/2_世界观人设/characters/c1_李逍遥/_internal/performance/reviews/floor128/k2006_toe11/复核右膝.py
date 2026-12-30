from pathlib import Path
u=Path(__file__).resolve().parent
src=(u/'复算左膝与左臂.py').read_text('utf8')
exec(src.split('rows=[];h=[];drift=[];clamps=[];zmax=0')[0])
from PIL import Image,ImageDraw
def lathe(sections,N,pleat=0,depth=0):
    V=[]
    for j,(y,rx,rz,z) in enumerate(sections):
        t=j/(len(sections)-1);ring=[]
        for i in range(N):
            a=2*math.pi*i/N;k=1+depth*(sin(pleat*a+.75*t)+.33*sin((pleat*2+1)*a-.64*t))
            ring.append([sin(a)*rx*k,y,z+cos(a)*rz*k])
        V.append(ring)
    return np.array(V)
boot=lathe([(-.084,.059,.133,.069),(-.06,.061,.135,.07),(-.028,.058,.126,.062),(.001,.054,.073,.018),(.055,.055,.062,0),(.085,.048,.048,0)],36)
wrap=lathe([(t,r,r,0) for t,r in ((.15,.068),(.22,.079),(.42,.071),(.83,.052),(.96,.057),(1.024,.05))],56,7,.014)
def tri(v):
    a=v[:-1];b=np.roll(a,-1,axis=1);c=v[1:];d=np.roll(c,-1,axis=1)
    return np.stack([a,b,c,b,d,c],axis=2).reshape(-1,3,3)
def dot(a,b):
    return (a*b).sum(axis=-1)
# Reconstruct the foot meshes in world coordinates; use exact finite edge / face tests in both directions.
sole=lathe([(-.092,.056,.132,.069),(-.088,.0615,.138,.071),(-.077,.0615,.138,.071),(-.074,.058,.133,.07)],36)
def edges(v):
    out=[]
    for a,b in ((v,np.roll(v,-1,axis=1)),(v[:-1],v[1:]),(np.roll(v[:-1],-1,axis=1),v[1:])):
        out.append(np.stack((a,b),axis=2).reshape(-1,2,3))
    return np.vstack(out)
def intersects(edges,t):
    # Reduce to bounding-box candidates before the triangle test.
    u=edges.min(axis=1);v=edges.max(axis=1);p=t.min(axis=1);q=t.max(axis=1)
    ok=(u[:,0,None]<=q[:,0])&(v[:,0,None]>=p[:,0])
    for k in [1,2]:ok&=(u[:,k,None]<=q[:,k])&(v[:,k,None]>=p[:,k])
    m,n=np.nonzero(ok)
    base=edges[m,0];vec=edges[m,1]-base
    a,b,c=t[n].transpose((1,0,2));e=b-a;f=c-a;h=np.cross(vec,f);det=dot(e,h)
    idet=np.where(abs(det)>1e-13,1/np.where(det!=0,det,1),0)
    s=base-a;u=idet*dot(s,h);q=np.cross(s,e);v=idet*dot(vec,q);t=idet*dot(f,q)
    hit=(abs(det)>1e-13)&(u>1e-8)&(v>1e-8)&(u+v<1-1e-8)&(t>1e-8)&(t<1-1e-8)
    return base[hit]+vec[hit]*t[hit,None]
bt=tri(boot);be=edges(boot);st=tri(sole);se=edges(sole)
def sample(hip,knee,ankle,dir,side,bend,heel,up):
    axis=unit(ankle-knee)
    pole=face@rot(y=dir+bend)@np.array([0.,0,1])+np.array([0.,up,0])
    raw=joint(hip,ankle,pole,.431,.43)
    test=raw
    if side=='R' and raw[1]<.097:
        ab=unit(ankle-hip);center=hip+np.dot(raw-hip,ab)*ab
        h=np.array([0.,1,0])-ab[1]*ab
        if np.linalg.norm(h)>.031623:
            across=unit(np.cross(ab,h))
            if np.dot(across,raw-center)<0:across=-across
            r=np.linalg.norm(raw-center)
            k=np.clip((.097-center[1])/np.linalg.norm(h),-r,r)
            test=center+unit(h)*k+across*math.sqrt(max(r*r-k*k,0))
            pole=unit(knee-center)
    forward=unit(pole-np.dot(pole,axis)*axis)
    right=np.cross(axis,forward)
    foot=face@rot(y=dir)@rot(x=heel);trans=np.stack([right,ankle-knee,forward],axis=1)
    wrap_in_boot=((wrap@trans.T)+knee-ankle)@foot
    we=edges(wrap_in_boot);wt=tri(wrap_in_boot)
    hits=np.vstack((intersects(we,bt),intersects(be,wt)))
    sole_hits=np.vstack((intersects(we,st),intersects(se,wt)))
    allsole=sole@foot.T+ankle
    lowest=allsole[:,:,1].min()
    toe=allsole[1,0] if allsole[1,0,1]<allsole[0,0,1] else allsole[0,0]
    rear=allsole[0,18]
    sep=np.degrees(math.acos(np.clip(np.dot(-axis,foot[:,2]),-1,1)))
    return hits,raw[1],sep,toe,rear,lowest,np.linalg.norm(test-knee),len(sole_hits)
rows=[];prior={}
for i,(l,g) in enumerate(zip(limbs,ground)):
    v={name:curve(i/50,knots) for name,knots in fields.items()}
    turn=v['turn'];adj=gate(38,44,57,66,i)
    ly=-21-5*turn+(-58+21+5*turn)*v['leftStep'];ry=(6+12*turn)*(1-adj)+4*adj
    for side,angle in (('L',ly),('R',ry)):
        bend=(-3-86*gate(32,41,53,62,i)-ly)*gate(29,36,55,64,i) if side=='L' else -11*adj+18*gate(46,57,57,64,i)
        heel=66*gate(34,45,58,66,i) if side=='R' else 0
        up=.45*adj+.5*gate(46,57,57,64,i) if side=='R' else 0
        hip,knee,ankle=[xyz(side+k) for k in 'HKA'];h=float(g[side+'foot'])
        hits,raw,sep,toe,rear,lowest,err,sole_hits=sample(hip,knee,ankle,angle,side,bend if abs(bend)>.001 else 0,heel,up)
        if len(hits):
            idx=int(np.argmax(hits[:,2]));p=hits[idx];x,y,z=p*1000
        else:x=y=z=0
        pk,pa,pt,ph=prior.get(side,(knee,ankle,toe,1));prior[side]=(knee,ankle,toe,h)
        row=[i,side,h*1000,angle,sep,raw*1000,knee[1]*1000,1000*np.linalg.norm(knee-pk),1000*np.linalg.norm((ankle-pa)[[0,2]]),1000*np.linalg.norm((toe-pt)[[0,2]]),int(h==0 and ph==0),len(hits),int((hits[:,2]>.105).sum()),x,y,z,heel,rear[1]*1000,lowest*1000,1000*abs(lowest-h),1000*err,sole_hits,*list(toe*1000)]
        rows.append([round(float(z),5) if isinstance(z,(float,np.floating)) else z for z in row])
with (u/'双靴和小腿.tsv').open('x',encoding='utf8',newline='') as f:
    wr=csv.writer(f,delimiter='\t',lineterminator='\n')
    wr.writerow('U side sole_mm yaw_deg angle_ankle_knee_vs_shoe_deg rawKneeHeight_mm kneeHeight_mm kneeDelta_mm ankleHorizontal_mm toeHorizontal_mm plantedPair surfaceHits hitsZgt105 farthestX_mm farthestY_mm farthestZ_mm heel_deg rearY_mm lowY_mm groundError_mm kneeError_mm soleHits toeX_mm toeY_mm toeZ_mm'.split());wr.writerows(rows)
for side in 'LR':
    part=[r for r in rows if r[1]==side]
    print(side,'ground gap ranges',[i for i,r in enumerate(part) if r[2]>0])
    print('count fixed ground',sum(r[10] for r in part),'worst planted ankle, toe',*[max((r[c],r[0]) for r in part if r[10]) for c in [8,9]])
    print('min angle',min((r[4],r[0]) for r in part),'forward hits',[(r[0],r[15]) for r in part if r[12]])
    print('peak knee movement',max((r[7],r[0]) for r in part),'max z',max((r[15],r[0]) for r in part))
    print('max ground, knee error,sole hits',*[max((r[k],r[0]) for r in part) for k in [19,20,21]])
    if side=='R':
        print('R toe drift 54–57',math.dist(part[54][-3:],part[57][-3:]))
        print('R toe drift 45–57',math.dist(part[45][-3:],part[57][-3:]))
        for i,r in enumerate(part[34:61],34): print('U',i, 'leg angle, knee height,delta,toe delta,z,heel pitch and Y',*[round(r[j],3) for j in [4,6,7,9,15,16,17]])

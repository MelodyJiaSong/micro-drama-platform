from pathlib import Path
u=Path(__file__).resolve().parent
exec((u/'复核表面.py').read_text('utf8').split('def ext_measure(')[0])
from scipy.spatial import cKDTree
def dummy():pass
def vface(p,t):
    a,b,c=t.transpose(1,0,2);x=b-a;y=c-a
    s=p-a;xx=dot(x,x);xy=dot(x,y);yy=dot(y,y);sx=dot(s,x);sy=dot(s,y)
    det=xx*yy-xy**2
    v=(yy*sx-xy*sy)/det;w=(xx*sy-xy*sx)/det
    ok=(v>=0)&(w>=0)&(v+w<=1)
    yield p[ok],a[ok]+x[ok]*v[ok,None]+y[ok]*w[ok,None]
def edist(A,B):
    a,b=A[:,0],B[:,0];x=A[:,1]-a;y=B[:,1]-b;s=b-a
    xx=dot(x,x);xy=dot(x,y);yy=dot(y,y);sx=dot(s,x);sy=dot(s,y)
    det=xx*yy-xy**2;mask=det>1.e-18;det=np.where(mask,det,1.)
    v=(yy*sx-xy*sy)/det;w=(xy*sx-xx*sy)/det
    ok=mask&(v>=0)&(w>=0)&(v<=1)&(w<=1)
    yield a[ok]+x[ok]*v[ok,None],b[ok]+y[ok]*w[ok,None]
    for k in [0,1]:
        v=np.clip((sx+k*xy)/xx,0,1);w=np.clip((k*xy-sy)/yy,0,1)
        yield a+x*v[:,None],b+k*y
        yield a+k*x,b+y*w[:,None]
def dist(A,B):
    P=A.reshape(-1,3);Q=B.reshape(-1,3)
    d,idx=cKDTree(Q).query(P);ind=int(np.argmin(d));mx=d[ind]+1e-9
    first=P[ind];second=Q[idx[ind]];axis=unit(second-first)
    best=[float(d[ind]),first,second]
    def update(p,q):
        if len(p)==0:return
        ds=dot(p-q,p-q);j=int(np.argmin(ds));value=math.sqrt(ds[j])
        if value<best[0]:best[:]=[value,p[j],q[j]]
    def pairs(a,b):
        # Keep every candidate that can improve the current vertex bound along the trial separating direction.
        ha=(a@axis).max(axis=1);lb=(b@axis).min(axis=1)
        a=a[ha>=lb.min()-mx];b=b[lb<=ha.max()+mx]
        l=b.min(axis=1);h=b.max(axis=1)
        for k in range(0,len(a),100):
            z=a[k:k+100]
            lo=z.min(axis=1);hi=z.max(axis=1)
            dm=np.maximum(np.maximum(l[None,...]-hi[:,None,:],lo[:,None,:]-h[None,...]),0)
            m,n=np.nonzero(dot(dm,dm)<=mx*mx)
            if len(m):yield z[m],b[n]
    for p,q in pairs(P[:,None,:],tri(B)):
        for x,y in vface(p[:,0],q):update(x,y)
    for p,q in pairs(tri(A),Q[:,None,:]):
        for x,y in vface(q[:,0],p):update(y,x)
    for p,q in pairs(edges(A),edges(B)):
        for x,y in edist(p,q):update(x,y)
    return best
belt=lathe([(-.018,.19,.164,0),(-.012,.192,.166,0),(.032,.183,.154,0),(.09,.178,.153,0),(.137,.182,.155,0),(.14,.147,.122,0)],56,7,.017)
bands={'obi':belt,'knot':sphere*np.array([.039,.027,.027])+np.array([.089,.018,.15])}
for j in range(5):
    h=j*.03;a=.181+abs(j-2)*.004
    rings0=lathe([(h,a,.156,0),(h+.008,a+.0015,.161,0),(h+.017,a-.001,.155,0)],56,7,.013)
    bands[f'wound{j}']=rings0@rot((j%2)*4-2,0,(j%2)*6-3).T

def radial(v,mesh):
 q=v.reshape(-1,3);base=q.copy();base[:,0]=0;base[:,2]=0
 delta=q-base;rr=np.linalg.norm(delta,axis=1)
 axis=(delta/rr[:,None])[:,None,:]
 a,b,c=tri(mesh).transpose(1,0,2)
 e=b-a;f=c-a;h=np.cross(axis,f);det=dot(e,h)
 inv=np.where(abs(det)>1e-13,1/np.where(det!=0,det,1),0)
 s=base[:,None,:]-a
 y=dot(s,h)*inv
 z=np.cross(s,e);t=dot(axis,z)*inv;w=dot(f,z)*inv
 ok=(abs(det)>1e-13)&(y>=0)&(t>=0)&(t+y<=1)&(w>0)
 return float(max(0,np.max(np.where(ok,w-rr[:,None],0.0))))*1000
rows=[];other=[]
for i,l in enumerate(limbs):
    turn=curve(i/50,fields['turn'])
    low=gate(31,45,51,66,i)
    spin=face@rot(0,-7-5*turn-8*low,turn*3)
    hip=vec(motion[i],'root')
    aa,hh=arm('R',i)
    for key,s in aa.items():
        for n,m in bands.items():
            v=(s-hip)@spin
            if bbdist(scale(v),scale(m))>1e-8:continue
            pts=contacts(v,m)
            if len(pts):other.append((i,key,n,len(pts)))
    if 35<=i<=41:
        drow=[i]+[round(radial((hh['distal'+str(j)]-hip)@spin,belt),4) for j in range(5)]
        rows.append(drow);print(drow)
print('other',other[:40])
with (u/'指尖与腰封径向.tsv').open('x',encoding='utf8',newline='') as f:
 wr=csv.writer(f,delimiter='\t',lineterminator='\n');wr.writerow('U distal0_mm distal1_mm distal2_mm distal3_mm distal4_mm'.split());wr.writerows(rows)

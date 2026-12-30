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
rows=[];events=[]
for i,(l,m) in enumerate(zip(limbs,motion)):
    turn=curve(i/50,fields['turn'])
    low=gate(31,45,51,66,i)
    spin=face@rot(0,-7-5*turn-8*low,turn*3)
    hip=vec(m,'root')
    aa,hh=arm('R',i)
    bl={key:x@spin.T+hip for key,x in bands.items()}
    nearest=1e3;pair=None
    br={key:scale(x) for key,x in bl.items()};hr={key:scale(x) for key,x in hh.items()}
    for bound,h,b in sorted((bbdist(hr[h],br[b]),h,b) for h in hh for b in bl):
        if bound>nearest+1e-8:continue
        if bound<1e-8:
            hits=contacts(hh[h],bl[b])
            if len(hits):
                events.append([i,h,b,len(hits),*hits[0]*1000])
                nearest=0;pair=(h,b,*hits[0]*1000,*hits[0]*1000)
                continue
        if nearest==0:continue
        d,p,q=dist(hh[h],bl[b])
        if d<nearest:nearest=d;pair=(h,b,*p*1000,*q*1000)
    h,b,*p=pair
    rows.append([i,h,b,round(nearest*1000,5),*[round(float(v),5) for v in p]])
    if i in (33,34,35,41,42,51,54,55,64,65):print(rows[-1],flush=True)
print('minimum',min(rows,key=lambda row:row[3]),'hits',len(events),'first',events[:4])
for fn,head,rec in [('右手与腰封.tsv','U hand belt gap_mm handX_mm handY_mm handZ_mm beltX_mm beltY_mm beltZ_mm',rows),('腰封交点.tsv','U hand belt count x_mm y_mm z_mm',events)]:
 with (u/fn).open('x',encoding='utf8',newline='') as f:
  wr=csv.writer(f,delimiter='\t',lineterminator='\n');wr.writerow(head.split());wr.writerows(rec)

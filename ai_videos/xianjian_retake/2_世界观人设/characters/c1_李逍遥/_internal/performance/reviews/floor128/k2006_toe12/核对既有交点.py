from pathlib import Path
u=Path(__file__).resolve().parent
exec((u/'复核表面.py').read_text('utf8').split('def ext_measure(')[0])
from scipy.spatial import cKDTree
old=u.parent/'k2006_toe11'
hist=list(csv.DictReader((old/'表面交点.tsv').read_text('utf8').splitlines(),delimiter='\t'))
assert len(hist)==43 and len((u/'表面交点.tsv').read_text('utf8').splitlines())==1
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
rows=[];per=[]
for i,l in enumerate(limbs):
    aa,_=arm('R',i);ll=leg('R',i)
    todo={(r['first'][2:],r['second'][2:]):r['hit_count'] for r in hist if int(r['U'])==i}
    nearest=1e3;pair=None
    for box,a,b in sorted((bbdist(scale(A),scale(B)),a,b) for a,A in aa.items() for b,B in ll.items()):
        if box>nearest and (a,b) not in todo:continue
        n,p,q=dist(aa[a],ll[b])
        if n<nearest:nearest=n;pair=(a,b,*p*1000,*q*1000)
        if (a,b) in todo:rows.append([i,'Ra'+a,'Rl'+b,todo[(a,b)],round(n*1000,5),*[round(float(x),5) for x in np.r_[p,q]*1000]])
    a,b,*xyzpair=pair;per.append([i,'Ra'+a,'Rl'+b,round(nearest*1000,5),*[round(float(x),5) for x in xyzpair]])
    if 46<=i<=56:print(per[-1],flush=True)
assert len(rows)==len(hist)
for nm,head,records in [('旧交点复核.tsv','U first second toe11_count gap_mm',rows),('右臂右腿净空.tsv','U first second gap_mm',per)]:
    with (u/nm).open('x',encoding='utf8',newline='') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow((head+' armX_mm armY_mm armZ_mm legX_mm legY_mm legZ_mm').split());w.writerows(records)
print('old minimum',min(rows,key=lambda t:t[4]),'all minimum',min(per,key=lambda t:t[3]))

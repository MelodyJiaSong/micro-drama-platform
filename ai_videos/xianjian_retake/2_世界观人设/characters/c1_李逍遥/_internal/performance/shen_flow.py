from baseline import *
import numpy as np
def flow(k,save=False):
    f,m=info(1003,k)
    end=m['last'];start=end-24
    clean=f.frame(start-1)
    A=[f.frame(t) for t in range(start,end)]
    D=[np.any(a!=clean,2) for a in A]
    print(k,start,end, [int(d.sum()) for d in D])
    results=[]
    for l in range(1,24):
        y,x=np.where(D[l-1]);src=A[l-1][y,x]
        pairs=[]
        for dx in range(-96,97,2):
            dy=dx//2
            valid=(x+dx>=0)&(x+dx<320)&(y+dy>=0)&(y+dy<200)
            u,v=x[valid]+dx,y[valid]+dy
            score=int((D[l][v,u]&np.all(src[valid]==A[l][v,u],1)).sum())
            pairs.append((score,dx,dy))
        top=sorted(pairs,reverse=True)[:3]
        results.append([start+l-1,start+l,f.ts[start+l-1],f.ts[start+l],len(x),*top[0],*top[1]])
    print(results[:5]);print(collections.Counter(tuple(t[6:8]) for t in results))
    if save:
        with (card(1003)/'ref'/('像素同移_'+k+'.tsv')).open('w',encoding='utf8',newline='') as stream:
            csv.writer(stream,delimiter='\t').writerows([['F','Fnext','t','tnext','total','same','dx','dy','second','dx2','dy2']]+results)
    f.close()
if __name__=='__main__':
    for v in ('shen_base','shen_replay','shen_check'):flow(v,True)

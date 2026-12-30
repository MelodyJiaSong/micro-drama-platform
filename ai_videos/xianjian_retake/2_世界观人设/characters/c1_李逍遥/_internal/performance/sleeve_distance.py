"""Measure clearance on the solved arm segments exported with the animation."""
import numpy as np
from pathlib import Path
from measure_limbs import separation
def check(o,frames=False):
    a=np.loadtxt(o/'limbs.tsv',skiprows=1)[:,1:].reshape(-1,2,6,3)
    v=np.array([[separation(l[i],l[i+1],r[j],r[j+1])for i in (0,1)for j in (0,1)]for l,r in a])
    if frames:print('arm clearance',v.min(0).round(4),v.argmin(0),v[27].round(4),v[50].round(4))
    return v
def samples():
    from itertools import product
    N=np.array(list(product([.21,.23,.245,.265],[.19,.218,.235],[.343,.371,.397],[.237,.267,.301],[-.86,-.64,-.37],[-.12,.07,.226],[.095,.131],[.122,.15])))
    def dot(a,b):return np.sum(a*b,axis=-1,keepdims=True)
    def unit(a):return a/np.clip(np.linalg.norm(a,axis=-1,keepdims=True),1e-7,None)
    def elbow(a,b,c):
        x=unit(b-a)
        d=np.linalg.norm(b-a,axis=-1,keepdims=True)
        z=(.318**2-.283**2+d*d)/(2*d)
        return a+x*z+unit(c-x*dot(c,x))*np.sqrt(np.maximum(.318**2-z*z,0))
    def seg(a,b,c,d):
        ans=100.
        for i in np.linspace(0,1,12):
            x=a+(b-a)*i
            v=d-c
            h=c+v*np.clip(dot(x-c,v)/dot(v,v),0,1)
            ans=np.minimum(ans,np.linalg.norm(x-h,axis=-1))
        return ans
    def ryx(z,x,y):
        x,y,z=np.deg2rad([x,y,z])
        c,s=np.cos,np.sin
        return np.array([[c(y),0,s(y)],[0,1,0],[-s(y),0,c(y)]])@np.array([[1,0,0],[0,c(x),-s(x)],[0,s(x),c(x)]])@np.array([[c(z),-s(z),0],[s(z),c(z),0],[0,0,1]])
    ry,rz,ly,lz,lk,lf,lx,rx=N.T
    best=np.zeros(len(N))
    for g in [.48,.57,.633,.7,.8,.86,.93,1]:
        q=ryx(g*2,4-g*10,-6-3*g)
        l=q@[-.18,.305*1.163,0]+[0,.086,0]
        r=q@[.18,.305*1.163,0]+[0,.086,0]
        rt=np.array([-rx,ry,rz]).T*g+np.array([.262,-.102,.139])*(1-g)
        lt=np.array([lx,ly,lz]).T*g+np.array([-.261,-.101,.135])*(1-g)
        le=elbow(l,lt,np.stack([np.full_like(ly,-.82),lk,lf],-1)*g+np.array([-.66,-.54,-.71])*(1-g))
        re=elbow(r,rt,np.array([.7,-1,.156])*g+np.array([.66,-.54,-.71])*(1-g))
        ff=seg(le,lt,re,rt);lf1=seg(l,le,re,rt);rf1=seg(r,re,le,lt)
        loss=6*np.maximum(0,.123-ff)+7*np.maximum(0,.132-lf1)+7*np.maximum(0,.138-rf1)
        best+=loss
        if g==1:
            best+=np.abs(ff-.137)*2+np.abs(lf1-.147)+np.abs(rf1-.155)+np.abs(ry-.247)+np.abs(ly-.352)+np.abs(lt[:,2]-.254)+np.abs(rz-.224)
    for i in np.argsort(best)[:5]:
        print(round(best[i],3),N[i],np.round([ff[i],lf1[i],rf1[i]],3),le[i].round(3),re[i].round(3))
if __name__=='__main__':samples()

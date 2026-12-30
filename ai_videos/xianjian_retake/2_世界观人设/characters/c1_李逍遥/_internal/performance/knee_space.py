"""Geometric design space measured on counter01. Always re-render the chosen choreography."""
from measure_limbs import *
def unit(x):return x/np.maximum(1e-8,np.linalg.norm(x,axis=-1,keepdims=True))
def dot(x,y):return np.sum(x*y,axis=-1,keepdims=True)
def segment(a,b,c,d):
    e,f=b-a,c-d
    q=c-a
    z1,z2,t=dot(e,e),dot(f,f),dot(e,f)
    denom=np.maximum(1e-9,z1*z2-t*t)
    x,y=(dot(e,q)*z2-dot(f,q)*t)/denom,(dot(f,q)*z1-dot(e,q)*t)/denom
    def edge(p,b0,d):
        return np.linalg.norm(p-b0-d*np.clip(dot(p-b0,d)/dot(d,d),0,1),axis=-1)
    mid=np.where(((x>=0)&(x<=1)&(y>=0)&(y<=1))[...,0],np.linalg.norm(e*x+f*y-q,axis=-1),1)
    return np.minimum(mid,np.minimum(np.minimum(edge(a,c,-f),edge(b,c,-f)),np.minimum(edge(c,a,e),edge(d,a,e))))
def gate(a,b,t):
    u=np.clip((t-a)/(b-a),0,1)
    return u*u*(3-2*u)
def try_solve():
    path=home/'renders/counter01/k2006'
    q=np.loadtxt(path/'limbs.tsv',skiprows=1)[:,1:].reshape(-1,2,6,3)
    m=np.loadtxt(path/'motion.tsv',skiprows=1)
    ax=np.array([.61,0,2.8])/np.hypot(.61,2.8);y=np.array([0,1,0]);z=np.cross(ax,y);rot=np.array([ax,y,z]).T
    a=(q-m[:,None,None,2:5])@rot
    span=slice(37,57)
    s,e,w,h,k,b=[a[span,0,j][None,...]for j in range(6)]
    hip,k0,b0=[a[span,1,j][None,...]for j in (3,4,5)]
    t=m[span,0][None,:,None]
    low=gate(31,38,t)*(1-gate(50,57,t))
    pose=gate(32,41,t)*(1-gate(53,62,t))
    options=np.stack(np.meshgrid(np.arange(-.34,.151,.025),np.arange(-.25,.201,.025),np.arange(-79.,40.,4)),axis=-1).reshape(-1,3)
    B=b+low*(options[:,None,:]*np.array([1,1,0]))[:,:,[0,2,1]]
    angle=np.radians(-3+(options[:,2,None,None]+3)*pose)
    pole=np.concatenate((np.sin(angle),0*angle,np.cos(angle)),axis=2)
    v=B-h;d=np.linalg.norm(v,axis=2,keepdims=True);u=unit(v)
    x=(d*d+.431**2-.43**2)/(2*d)
    K=h+u*x+np.sqrt(np.maximum(0,.431**2-x*x))*unit(pole-u*dot(pole,u))
    ext=np.min(np.minimum(np.minimum(segment(s,e,h,K),segment(s,e,K,B)),np.minimum(segment(e,w,h,K),segment(e,w,K,B))),axis=1)
    cross=np.min(np.minimum(segment(hip,k0,h,K),segment(k0,b0,K,B)),axis=1)
    head=np.min(segment(h*0,s*.5+a[span,1,0][None,...]*.5,K,B),axis=1)
    upper=np.min(segment(s*.5+a[span,1,0][None,...]*.5,s,K,B),axis=1)
    kneey=np.min(K[:,:,1]+m[span,3][None,...],axis=1)
    maxd=np.max(d[:,:,0],axis=1)
    rng=(ext>.182)&(head>.175)&(upper>.172)&(cross>.147)&(kneey>.115)&(maxd<.852)
    rank=np.minimum(.25,ext)+np.minimum(.24,upper)+np.minimum(.242,head)-.51*np.linalg.norm(options[:,:2],axis=1)-abs(options[:,2])*.00054-2*np.maximum(0,maxd-.81)
    rank[~rng]-=100
    print('valid',sum(rng))
    for i in np.argsort(-rank)[:5]:
        print(options[i].round(3),np.round([ext[i],upper[i],head[i],kneey[i],cross[i],maxd[i]],3),K[i,14].round(3))
if __name__=='__main__':try_solve()

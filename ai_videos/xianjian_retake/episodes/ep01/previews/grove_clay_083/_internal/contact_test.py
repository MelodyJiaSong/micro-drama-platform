from stage import *
from vines import POINTS
def collision(pos,d,A,B,C):
    e1=B-A;e2=C-A
    q=np.cross(d,e2)
    denom=np.einsum('ij,ij->i',e1,q)
    inv=1./np.where(np.abs(denom)<1e-8,1.,denom)
    w=pos-A
    r=np.cross(w,e1)
    u=np.einsum('ij,ij->i',w,q)*inv
    v=r@d*inv
    p=np.einsum('ij,ij->i',e2,r)*inv
    return p[(np.abs(denom)>1e-8)&(u>=0)&(v>=0)&(u+v<=1.)&(p>.17)&(p<=TIP+.008)]
def make():
    b=Bones();groups=[]
    for i in range(3):
        unit=Batch(b)
        if i<2:monster(unit,i)
        else:keeper(unit)
        a,j=unit.export()
        groups.append((a[:,:3],a[:,12].astype(int),j))
    return b,groups
def results(b,g,t,index):
    p=pose(t)
    blade=blade_control(p)
    if index<2:
        move_small(b,index,t,actors(t)[index])
    else:
        q=boss(t)
        keeper_rig(b,t,q)
    m,ids,ix=g[index]
    wp=np.einsum('ijk,ik->ij',b.mx[ids,:3,:3],m)+b.mx[ids,:3,3]
    A,B,C=wp[ix].reshape(-1,3,3).transpose(1,0,2)
    a=collision(blade[:3,3],blade[:3,1],A,B,C)
    return min(a) if len(a) else -1
if __name__=='__main__':
    b,g=make()
    for l,r,i in [(3.26,4.32,1),(8.,8.54,1),(9.52,9.76,0),(10.82,11.12,0),(11.83,12.41,1),(15.063,15.63,1),(16.6,17.34,1),(17.67,18.26,1),(26.47,26.94,2),(27.72,28.86,2),(29.14,29.58,2),(37.54,38.511,2),(40.036,40.44,2)]:
        ts=np.arange(l,r,1/240.)
        h=np.array([results(b,g,t,i) for t in ts])
        a=np.where(h>0)[0]
        sections=np.split(a,np.where(np.diff(a)>2)[0]+1)
        print(l,'hit',[(round(float(ts[v[0]]),3),round(float(ts[v[-1]]),3),round(float(h[v].min()),3)) for v in sections if len(v)])


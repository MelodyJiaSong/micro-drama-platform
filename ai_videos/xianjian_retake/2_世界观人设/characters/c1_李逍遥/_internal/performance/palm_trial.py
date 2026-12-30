"""k2006 右掌与衣带的距离。用同一套旋转和网格参数，检查候选曲线、已封存的动画采样和局部网格。"""
from step_mesh import plate,geom,cross,unit,gate,here
import math,re,numpy as np,sys
from scipy.spatial.transform import Rotation as R
def rot(x=0,y=0,z=0):
    return R.from_euler('YXZ',[y,x,z],degrees=True).as_matrix()
def anim():
    text=(here.parents[1]/'C1Motion/Assets/C1/LibraryC1/k2006/k2006.anim').read_text('utf8')
    text=text.split('  m_FloatCurves:')[1].split('  m_PPtrCurves:')[0]
    fields={}
    for group in text.split('  - serializedVersion: 2\n    curve:')[1:]:
        name=re.search('attribute: (.+)\n',group)[1]
        fields[name]=[tuple(map(float,q)) for q in re.findall('time: (.+)\n        value: (.+)\n        inSlope: (.+)\n        outSlope: (.+)\n',group)]
    return fields
fields=anim()
def value(i,key):
    t=i/50;nodes=fields[key]
    if t<=nodes[0][0]:return nodes[0][1]
    for a,b in zip(nodes,nodes[1:]):
        if t<=b[0]:
            h=b[0]-a[0];u=(t-a[0])/h
            return a[1]*(1+2*u)*(1-u)**2+a[3]*h*u*(1-u)**2+b[1]*u**2*(3-2*u)+b[2]*h*u**2*(u-1)
    return nodes[-1][1]
face=rot(y=np.rad2deg(math.atan2(-2.8,.61)))
def radial_shape(h):
    return plate([(y,r,r,0)for y,r in h])
sphere=plate([(np.sin(t),np.cos(t),np.cos(t),0)for t in np.linspace(-np.pi/2,np.pi/2,17)],24)
shell=plate([(-.018,.19,.164,0),(-.012,.192,.166,0),(.032,.183,.154,0),(.09,.178,.153,0),(.137,.182,.155,0),(.14,.147,.122,0)],56,7,.017)
belt=[shell,sphere*[.039,.027,.027]+[.089,.018,.15]]
for k in range(5):
    h=k*.03;r=.181+abs(k-2)*.004
    belt.append(plate([(h,r,.156,0),(h+.008,r+.0015,.161,0),(h+.017,r-.001,.155,0)],56,7,.013)@rot((k%2)*4-2,0,(k%2)*6-3).T)
solids=[geom(q)for q in belt]
digits=[]
for d in range(5):
    thumb=d==4
    r=.0118 if thumb else .00935
    length=[.079,.088,.079,.061,.057][d]
    base=[-.032 if thumb else (d-1.5)*.018,[.074,.074,.074,.067,.025][d],.009 if thumb else 0]
    digits.append((np.array(base),length,radial_shape([(-.004,r),(.31*length,.94*r),(.58*length,.98*r)]),radial_shape([(0,.97*r),(.36*length,.85*r),(.48*length,.72*r),(.5*length,.002)]),sphere*r))
def hand(i,add):
    turn=value(i,'turn');send=value(i,'send');low=gate(i,31,45,51,66)
    spin=face@rot(0,-7-5*turn-8*low,3*turn)
    s=gate(i,28,extra_end,52,69)
    pitch=-math.atan(.72*send)*(1-s)+2.315*s
    k=.96*gate(i,27,34,39,45)+.98*gate(i,55,62,64,70)-add[0]*gate(i,*add[1:])
    up=unit(np.array([-k,-np.sin(pitch),np.cos(pitch)]))
    view=rot(y=-7-2*turn+9*send-6*low)@[-1,0,.08]
    z=unit(view-up*(up@view))
    frame=face@np.stack([np.cross(up,z),up,z],axis=1)
    grip=.45-.414*low
    meshes=[];tips=[]
    for d,(base,L,m,q,c) in enumerate(digits):
        a=frame@(rot(32+24*grip,0,24-41*grip) if d==4 else rot(9+66*grip,0,(1.5-d)*(1+6*.28)))
        b=a@rot(35+38*grip if d==4 else 4+86*grip)
        root=frame@base
        j=root+a[:,1]*L*.5
        tips.append(j+b[:,1]*.039)
        meshes.extend([m@a.T+root,q@b.T+j,c@b.T+j])
    return spin,frame,meshes,tips
def angle(a,b):
    return math.degrees(math.acos(np.clip(unit(a)@unit(b),-1,1)))
def run(take,extra,full=False):
    src=here/'renders'/take/'k2006'
    vals=np.loadtxt(src/'motion.tsv',skiprows=1)
    prev=None;rows=[]
    for i,m in enumerate(vals):
        spin,q,p,tip=hand(i,extra)
        w=m[20:23];handpos=tip[0]+w
        if prev is None:prev=(q,tip[0],handpos)
        old,r,t=prev
        turn=R.from_matrix(old.T@q).magnitude()*180/np.pi
        bend=angle(q[:,1],w-m[32:35])
        gap=999;hit=0
        if full or 29<=i<=46:
            for part in p:
                local=(part+w-m[2:5])@spin
                P=local.reshape(-1,3)
                # Lower bound on horizontal radial margin from the outermost belt ellipse, in the belt's height range.
                use=P[(P[:,1]>=-.029)&(P[:,1]<=.152)]
                if len(use):
                    gap=min(gap,1000*(np.min(np.linalg.norm(use[:,[0,2]]/[.197,.171],axis=1))-1)*.171)
                if full:hit+=sum(cross(geom(local),x)for x in solids)
        rows.append([i,gap,hit,turn,angle(tip[0],r),bend,np.linalg.norm(handpos-t)*1000,(handpos-t)[1]*1000,np.linalg.norm(handpos-m[5:8])*1000])
        prev=q,tip[0],handpos
    data=np.array(rows)
    print(extra,'radial',np.round(data[:,1].min(),3),'hit',int(data[:,2].sum()),'maxima',np.round(data[:,3:].max(axis=0),4),'risk',[(i,int(z[1])) for i,z in enumerate(rows)if z[1]<0 or z[2]>0])
    return data
extra_end=38
if __name__=='__main__':
    for add in [0,.3,.45,.55,.65,.75,.85]:
        run('toe13',(add,30,36,39,45),add==0)
def separate(tag,add):
    from scipy.optimize import minimize
    src=here/'renders'/tag/'k2006'
    vals=np.loadtxt(src/'motion.tsv',skiprows=1)
    bounds=[]
    for i in range(30,48):
        m=vals[i]
        spin,q,p,tip=hand(i,add)
        xyz=np.concatenate([part.reshape(-1,3) for part in p])
        digits=(xyz+m[20:23]-m[2:5])@spin
        torso=np.concatenate([b.reshape(-1,3)for b in belt])
        n=unit(digits.mean(axis=0)-torso.mean(axis=0))
        def objective(v):
            a=unit(v)
            return (torso@a).max()-(digits@a).min()
        res=minimize(objective,n,method='Nelder-Mead',options={'xatol':.00001,'fatol':1e-7})
        axis=unit(res.x)
        bounds.append((i,-1000*objective(axis),*axis))
    return np.array(bounds)

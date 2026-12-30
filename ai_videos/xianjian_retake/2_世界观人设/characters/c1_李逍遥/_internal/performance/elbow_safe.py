"""Identify the least departure from the prior arm arc that leaves the loaded sleeve and knee clear."""
import numpy as np,math,itertools
from pathlib import Path
from step_mesh import gate,unit
from measure_limbs import separation
here=Path(__file__).parent
def choose():
    rig=np.loadtxt(here/'renders/toe11/k2006/limbs.tsv',skiprows=1)[:,1:].reshape(-1,2,6,3)
    F=unit(np.array([-2.8,0,.61]));U=np.array([0.,1.,0.]);R=np.cross(U,F)
    # For a fixed wrist the elbow is a circle in the plane perpendicular to shoulder-wrist.
    ss=rig[:,1,0];ww=rig[:,1,2];old=rig[:,1,1];h=rig[:,1,3];k=rig[:,1,4];aa=rig[:,1,5]
    norm=lambda q:np.linalg.norm(q,axis=-1,keepdims=True)
    dot=lambda a,b:np.sum(a*b,axis=-1,keepdims=True)
    d=norm(ww-ss);axis=(ww-ss)/d
    c=ss+axis*((d*d+.318**2-.283**2)/(2*d))
    radius=norm(old-c);ref=(old-c)/radius
    t=np.arange(len(rig))[:,None]
    def minimum(z):
        return min((separation(a,b,p,q),i) for i,(a,b,p,q) in enumerate(zip(*z))if 35<=i<=66)
    def measure(e):
        fa,fb=ss+.635*(e-ss),ss+.045*(e-ss)
        elbow=minimum([fa,fb,h,k])
        lower=minimum([ww,e,h,k])
        arms=minimum([ss,e,h,k])
        shins=min(minimum([ss,e,k,aa]),minimum([ww,e,k,aa]))
        speed=np.max(norm(np.diff(e[34:66],axis=0)))
        jerk=np.max(norm(np.diff(e[34:66],n=2,axis=0)))
        return np.array([elbow[0],lower[0],arms[0],shins[0],speed,jerk]),elbow[1]
    print('old',measure(old),flush=True)
    options=[]
    rise,fall=(34,46),(54,67)
    factor=gate(t,*rise,*fall)
    base=ww.copy()
    for x,z,y,dz in itertools.product([.46,.7,.88,1.1,1.45],[-.6,-.3,.25],[.035,.075,.11,.14],[.00,.036,.08,.128]):
        ww=base+(U*y+F*dz)*factor
        d=norm(ww-ss);axis=(ww-ss)/d
        if d.max()>.5979:continue
        dist=(d*d+.318**2-.283**2)/(2*d)
        c=ss+axis*dist
        radius=np.sqrt(np.maximum(.318**2-dist**2,0))
        q=R*x+U+F*z
        v=q-axis*dot(q,axis)
        v/=norm(v)
        p=ref-axis*dot(ref,axis);p/=norm(p)
        v2=p+(v-p)*factor
        el=c+radius*v2/norm(v2)
        m,idx=measure(el)
        errors=np.maximum([.208,.177,.186,.191]-m[:4],0)
        score=errors.sum()*8+m[4]+m[5]+np.max(norm(el-old))*.064+(y+dz)*.088
        options.append((score,m.tolist(),idx,x,z,y,dz))
    for score,m,idx,x,z,rise,fall in sorted(options)[:7]:
        print(round(score,4),np.round(m,4),idx,x,z,rise,fall)
if __name__=='__main__':choose()

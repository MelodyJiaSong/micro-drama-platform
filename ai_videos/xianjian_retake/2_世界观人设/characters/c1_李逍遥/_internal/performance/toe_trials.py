import numpy as np
from pathlib import Path
import itertools
def smooth(a,b,t):
 x=np.clip((t-a)/(b-a),0,1)
 return x*x*(3-2*x)
def norm(a):return np.linalg.norm(a,axis=-1,keepdims=True)
def dot(a,b):return (a*b).sum(axis=-1,keepdims=True)
def unit(a):return a/np.maximum(1e-7,norm(a))
def tests():
 t=np.arange(35,67).reshape(1,-1,1)
 rows=np.loadtxt(Path(__file__).parent/'renders/support09/k2006/limbs.tsv',skiprows=1)[:,1:].reshape(-1,2,6,3)
 hip=rows[None,35:67,1,3];foot=rows[None,35:67,1,5]
 cast=np.arctan2(-2.8,.61)
 F=np.array([np.sin(cast),0,np.cos(cast)])
 U=np.array([0.,1,0])
 R=np.cross(U,F)
 def angle(deg):
  rad=np.deg2rad(deg);return F*np.cos(rad)+R*np.sin(rad)
 turn=np.interp(t,[32,42,51,58,69],[.912,1,.93,.51,0])
 stance=smooth(38,45,t)*(1-smooth(57,68,t))
 lock=smooth(38,44,t)*(1-smooth(57,66,t))
 best=[]
 for pitch in [66,72,76]:
    param=np.array(list(itertools.product([.04,.084,.123,.171,.2],[.066,.105,.154,.181,.212],[-4,4,10],[-11,0,12,21],[0,.231,.45],[43,45],[56,58]))).reshape(-1,7,1,1)
    longi,lat,yaw,bend,up,a,b=[param[:,i]for i in range(7)]
    ang=pitch*smooth(34,a,t)*(1-smooth(b,66,t))
    ang=np.deg2rad(ang)
    psi=(6+turn*12)*(1-lock)+yaw*lock
    f=angle(psi)
    support=foot+(-F*longi+R*lat)*stance
    ankle=support+U*(.088*(np.cos(ang)-1)+.207*np.sin(ang))+f*(.207*(1-np.cos(ang))+.088*np.sin(ang))
    uf=ankle-hip;d=norm(uf)
    pole=angle(psi+bend*lock)+U*up*lock
    axis=unit(uf)
    dist=(.431**2-.43**2+d*d)/(2*d)
    normal=unit(pole-dot(pole,axis)*axis)
    knee=hip+dist*axis+np.sqrt(np.maximum(0,.431**2-dist**2))*normal
    toe=f*np.cos(ang)-U*np.sin(ang)
    flex=dot(unit(knee-ankle),toe)
    def maxv(field):return np.max(field,axis=(1,2))
    speed=norm(np.diff(knee,axis=1))
    shin=maxv(flex)
    low=-knee[:,:,1].min(axis=1)
    l=maxv(d)
    peak=maxv(speed)
    anklePeak=maxv(norm(np.diff(ankle,axis=1)))
    jerk=maxv(norm(np.diff(knee,n=2,axis=1)))
    peakBefore=maxv(speed[:,7:]);peakFirst=maxv(speed[:,:7])
    err=80*np.maximum(l-.851,0)+4*np.maximum(low+.099,0)+1.3*np.maximum(shin-.64,0)+peakBefore+peakFirst*.28+jerk*.42+anklePeak*.23+np.maximum(-low-.145,0)*.48+np.abs(shin-.284)*.026
    for i in np.argsort(err)[:4]:
       best.append((err[i],pitch,param[i,:,0,0].tolist(),[x[i]for x in [l,-low,peakBefore,peakFirst,jerk,anklePeak,shin]]))
 for err,pitch,param,ms in sorted(best)[:8]: print(f'{err:.3f}',pitch,param,np.round(ms,4))
if __name__=='__main__':tests()

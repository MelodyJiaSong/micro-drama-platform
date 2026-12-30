from pathlib import Path
import numpy as np,json
from scipy.interpolate import PchipInterpolator as P
K=Path(__file__).parent; old=K.parent/'choice'
q=json.loads((old/'action.json').read_text('utf8'))
T=np.array([o['src'] for o in q]);c=np.load(old/'cams.npz')
side=c['side'].copy();main=c['main'].copy()
def track(keys):
 a=np.array(keys);return P(a[:,0],a[:,1:])(np.clip(T,a[0,0],a[-1,0]))
# An unbroken path for the roots behind the stone. In-plane turn, then two bounds.
path=track([
 (0,9.32,3.16,0,14,-3),(467,9.32,3.16,0,14,-3),
 (474,9.31,3.17,0,19,3),(484,9.08,3.30,.811,22,-6),
 (488,8.96,3.355,.825,15,-3),(493,8.52,3.51,.633,4,4),
 (499,7.26,3.85,.282,-3,6),(502,6.66,3.95,.035,5,3),
 (504,6.41,3.96,.012,9,0),(509,5.68,3.76,.279,19,-5),
 (514,5.12,3.33,.351,32,-6),(520,4.83,2.67,.045,44,2),
 (522,4.82,2.54,0,43,4),(529,4.78,1.50,.332,30,-3),
 (537,4.725,.582,.025,12,2),(540,4.744,.48,.0,6,-1),
 (545,4.79,.472,.105,10,-3),(550,4.853,.45,.129,8,0)])
def smooth(x):
 a=np.clip(x,0,1);return a*a*(3-2*a)
# Camera at the edge of the path. Keep the same rock in shot when the crown clears the edge.
for j,t in enumerate(T):
 if 750<=j<872:
  z=smooth((j-750)/122)
  target=np.array([2.76-.65*z,.385-.25*z,1.11-.16*z])
  eye=np.array([-4.82+2.3*z,-10.42+.79*z,2.04+1.19*z])
  main[j]=[*target,*eye,39]
 if 388<t<604:
  a=smooth((t-388)/82)*(1-smooth((t-490)/114))
  # Start the reveal at the right edge of the overhead. The actor stays visible on the left.
  x,y,z=side[j,:3]*(1-a)+np.array([3.64,1.455,.36])*a
  side[j]=[x,y,z,x,y-3.45*(1+a*.254),z+12.31*(1+a*.254),39]
np.savez(K/'cams.npz',main=main,side=side);np.save(K/'emerge.npy',path)
ed=json.loads((old/'ed.json').read_text('utf8'))
ed[14].update(title='F15 · 石后探角，绕出拦路',detail='石顶叶片颤动，两只卷角先露出来。大叶怪从石头左缘绕出，再向前跳进路心。')
(K/'ed.json').write_text(json.dumps(ed,ensure_ascii=False,indent=1),'utf8')

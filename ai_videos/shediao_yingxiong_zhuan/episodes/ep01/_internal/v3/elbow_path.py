"""两人共托一碗。用腕点和肩点逐帧解可行肘轨迹，再按衣料厚度和桌面高度筛选。"""
from edition import *
import sys,os,math
import numpy as np
def unit(a):
 return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def ramp(a,b,t):
 t=np.clip((t-a)/(b-a),0,1)
 return t*t*(3-2*t)
def path(samples,k,j):
 grab=lambda name:np.array([t[name]for t in samples],float)
 frame=grab('f')
 shoulder,center,goal=map(grab,('arm','center','target'))
 axis=grab('axis')*(1-2*j)
 scale=grab('scale')[:,None]
 arm=.305*scale;fore=.30*scale
 u=unit(goal-shoulder)
 # perpendicular vectors, with an independent up vector away from the frame's singular axis
 starting=np.where(np.abs(u[:,2])[:,None]<.935,np.array([0,0,1.]),np.array([0.,1.,0.]))
 e1=unit(np.cross(u,starting));e2=unit(np.cross(e1,u))
 d=np.linalg.norm(goal-shoulder,axis=1)[:,None]
 assert np.all(d>0.045) and np.all(d<.6045*scale),(k,j,d.max(),d.min(),np.argmax(d))
 v=(d**2+arm**2-fore**2)/(2*d)
 height=np.sqrt(np.maximum(0,arm**2-v**2))
 around=np.linspace(.0,2*np.pi,118,endpoint=False)[None,:,None]
 basis=np.cos(around)*e1[:,None,:]+np.sin(around)*e2[:,None,:]
 elbow=(shoulder+u*v)[:,None,:]+basis*height[:,None,:]
 front=1 if (k,j) in ((6,1),(8,0)) else -1
 home=-1 if k==6 else 1
 # Reserve a vertical tangent margin for cloth. Use the distance to the table top and corners,
 # not an infinite plane. The figures can tuck their hands down past either end of it.
 def solid(edge):
  q=np.abs(edge-np.array([0.,.06,.5735])[None,None,:])-np.array([.36,.589,.1545])[None,None,:]
  return np.linalg.norm(q.clip(0),axis=-1)+np.minimum(np.max(q,axis=-1),0)
 def below(x):return np.clip(x,0,None)**2
 edge_dist=solid(elbow)-.098
 for b in np.linspace(.045,.955,10):
  pt=elbow+(goal[:,None,:]-elbow)*b
  limit=float(np.interp(b,[0,.34,.58,.81,.9,1],[.093,.096,.083,.065,.058,.033]))
  edge_dist=np.minimum(edge_dist,solid(pt)-limit)
  top=elbow+(shoulder[:,None,:]-elbow)*b
  edge_dist=np.minimum(edge_dist,solid(top)-.098)
 # A seated person usually keeps their elbows at or just above the table,
 # with gradual elevation for feeding and for the finger-to-lips gesture.
 in_service=(ramp(.707,.803,goal[:,2]))
 low=np.minimum(shoulder[:,2]-.17,goal[:,2]+.071)
 z=np.maximum(.789, .66+goal[:,2]*.151)
 target=(1-in_service)*low+in_service*z
 ex=shoulder[:,0]+.006*home
 ey=shoulder[:,1]-.105*front
 pref=np.stack([ex,ey,target],-1)
 out=elbow-pref[:,None,:]
 rel=elbow-center[:,None,:]
 away=(rel*axis[:,None,:]).sum(-1)
 avoid=np.linalg.norm(rel,axis=-1)
 cost=((out*np.array([1.65,1.14,4.36])[None,None,:])**2).sum(-1)
 cost+=below(.239-away)*36+below(.253-avoid)*105+below(.004-edge_dist)*4960
 # Prefer a consistent outside solution, no overlap of sleeve and face, limit high arm positions.
 cost+=below((elbow[:,:,2]-.891))*19.
 # Smooth by choosing a trajectory, not the prettiest elbow for each individual frame.
 N,M=cost.shape;memo=[np.zeros(M,dtype=int)]
 prev=cost[0].copy()
 for i in range(1,N):
  shift=elbow[i-1,:,None,:]-elbow[i,None,:,:]
  delta=(shift*shift).sum(-1)
  table=delta*292+below(np.sqrt(delta)-.026)*3820+prev[:,None]
  now=table.argmin(0);memo.append(now)
  prev=table[now,np.arange(M)]+cost[i]
 ix=[int(prev.argmin())]
 for i in range(N-1,0,-1):ix.append(int(memo[i][ix[-1]]))
 idx=np.arange(N),np.array(ix[::-1])
 poles=basis[idx]
 for r in [2,2,1,1]:
  a=np.pad(poles,((r,r),(0,0)),mode='edge')
  smooth=np.mean([a[i:i+N] for i in range(2*r+1)],axis=0)
  poles=unit(smooth-(u*smooth).sum(-1)[:,None]*u)
 joint=(shoulder+u*v)+poles*height
 sol=joint[:,2]
 data={'frame':frame.astype(int).tolist(),'pole':np.round(poles,7).tolist(),'elbow':np.round(joint,6).tolist(),'z':np.round(sol,4).tolist(),'minimum':np.round(edge_dist[idx],4).tolist(),'d':np.round(d[:,0],6).tolist()}
 print(k,j,'净空下限',round(edge_dist[idx].min()*1000,2),'毫米','最低肘',round(sol.min(),3),'最高肘',round(sol.max(),3),'相邻最大位移',round(np.linalg.norm(np.diff(joint,axis=0),axis=1).max()*1000,2))
 return data
def build(origin,out):
 root=V/'retake'/origin;p=root/'poles.json'
 values=get(p)
 info={'source':sha(p),'solve':sha(Path(__file__)),'origin':origin}
 tracks={}
 for k in (6,8):
  for j in range(2):
   samples=[v for v in values if v['actor']==k and v['joint']==j]
   assert [v['f'] for v in samples]==list(range(1,452))
   tracks[str(10*k+j)]=path(samples,k,j)
 q=V/'retake'/out
 dump(q,{'binding':info,'tracks':tracks});print('验证',sha(q))
if __name__=='__main__':build(*sys.argv[1:])

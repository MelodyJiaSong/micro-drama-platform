"""Fit a monotonic walking chart between inferred physical landmarks, without editing the building.
Every neighbour edge will be tested separately in the evaluated scene.
"""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np
from pathlib import Path
from scipy.optimize import minimize
from occupancy691 import load,p,l,b,scale
from points692 import projection
import sys,json,math,hashlib
def indices(coords,r):
 return np.array([r[tuple(pt)]for pt in coords],int)
def solve(grid,card,dist,after=False):
 coords=sorted(map(tuple,grid['seen']))
 mapping={pt:i for i,pt in enumerate(coords)}
 origins=np.array([projection(card,u,v) for u,v in coords])
 start=origins[:,:2].copy()
 targets=start.copy()
 locked=set()
 if card=='inn':locked.update([(94,16),(95,16)])
 if card=='hall':
  # Door choices and the stair foot are exact. Interpolation spans between these points.
  locked.update([(125,60),(125,61),(125,62),(136,73),(137,73),(138,73),(131,51),(132,51),(131,52),(141,51),(142,51)])
 if card=='kitchen':locked.update([(90,57),(91,57),*( (100,v)for v in range(58,61) )])
 if card=='loft':locked.update([(121,49),*(a for a in coords if a[1]==44)])
 if card in ('west','middle'):locked.update([tuple(i[0])for i in grid['exits']])
 hold=np.array([mapping[k]for k in sorted(locked)])
 ed=[];turns=[];plus=[];adj=[]
 for u,v in coords:
  i=mapping[u,v]
  for dx,dy in [(0,1),(1,0)]:
   if (u+dx,v+dy)in mapping:
    j=mapping[u+dx,v+dy];ed.append([i,j]);plus.append([dx,-dy])
  for n in [((1,0),(0,-1)),((0,1),(1,0)),((-1,0),(0,1)),((0,-1),(-1,0))]:
   a,b0=n;q=(u+a[0],v+a[1]);r=(u+b0[0],v+b0[1])
   if q in mapping and r in mapping:turns.append((i,mapping[q],mapping[r]))
 aa,bb=np.array(ed).T;ax=np.array(plus)
 p0,p1,p2=np.array(turns).T
 def scatter(ind,grad):
  return np.stack([np.bincount(ind,grad[:,j],minlength=len(start))for j in (0,1)],1)
 def grad(x,weights,N):
  loc=x.reshape(-1,2)
  d=loc-targets;f=(d*d).sum();g=d*2
  delta=loc[bb]-loc[aa]
  along=(ax*delta).sum(1,keepdims=True)
  lens=np.linalg.norm(delta,axis=1,keepdims=True)
  want=.476 if card not in ('hall','loft') else .61
  er=delta-ax*want
  small=np.minimum(along-.179,0);large=np.maximum(lens-1.03,0)
  ang=np.minimum(along-.122,0)
  f+=.407*(er*er).sum()+6.21*(small*small).sum()+2.98*(large*large).sum()+weights*(ang*ang).sum()
  t=.814*er+12.42*small*ax+5.96*large*delta/(1.e-8+lens)+2*weights*ang*ax
  g+=scatter(bb,t)-scatter(aa,t)
  l1=loc[p1]-loc[p0];l2=loc[p2]-loc[p0]
  A=l1[:,0]*l2[:,1]-l1[:,1]*l2[:,0]
  diff=np.minimum(A-.025,0)
  f+=weights*2.92*(diff**2).sum()
  ga=(np.array([1,-1])*l2[:,::-1])*diff[:,None]*5.84*weights
  gb=(np.array([-1,1])*l1[:,::-1])*diff[:,None]*5.84*weights
  g+=scatter(p1,ga)+scatter(p2,gb)-scatter(p0,ga+gb)
  # Optimize an interpolant. Never replace the later Blender clearance check by this approximation.
  t=np.linspace(0,1,N)[None,:,None]
  pts=(loc[aa,None,:]*(1-t)+loc[bb,None,:]*t).reshape(-1,2)
  xx=(pts[:,0]-l)*scale;yy=(pts[:,1]-b)*scale
  i=xx.astype(int);j=yy.astype(int);xf=xx-i;yf=yy-j
  a=dist[j,i];ab=dist[j,i+1]-a;ac=dist[j+1,i]-a;mix=dist[j+1,i+1]-a-ab-ac
  sd=(a+ab*xf+ac*yf+mix*xf*yf)/scale
  soft=np.minimum(sd-.24,0)
  hard=np.minimum(sd-.218,0)
  f+=24./N*(soft**2).sum()+weights*(hard**2).sum()
  gh=np.stack([ab+mix*yf,ac+mix*xf],1)*(soft*48./N+2*hard*weights)[:,None]
  g+=scatter(aa,(gh.reshape(-1,N,2)*(1-t)).sum(axis=1))+scatter(bb,(gh.reshape(-1,N,2)*t).sum(axis=1))
  if len(hold):g[hold]=0.
  return f,g.ravel()
 loc=start.ravel()
 for weight,N,steps in [(26,10,140),(372,16,190),(1780,27,290)]:
  z=minimize(grad,loc,args=(weight,N),jac=True,method='L-BFGS-B',bounds=[(a-1.45,a+1.45) for a in start.ravel()] if card=='inn' else None,options={'maxiter':steps,'maxls':50,'ftol':1e-10})
  loc=z.x
 result=np.round(loc.reshape(-1,2),5)
 delta=result[bb]-result[aa]
 lens=np.linalg.norm(delta,axis=1)
 l1=result[p1]-result[p0];l2=result[p2]-result[p0]
 A=l1[:,0]*l2[:,1]-l1[:,1]*l2[:,0]
 seq=np.linspace(0,1,151)[None,:,None]
 points=(result[aa,None,:]*(1-seq)+result[bb,None,:]*seq)
 ci=np.rint((points-[l,b])*scale).astype(int);sds=dist[ci[:,:,1],ci[:,:,0]]
 risk=[(coords[aa[i]],coords[bb[i]],float(sds[i].min()))for i in np.flatnonzero(np.min(sds,axis=1)<20.5)]
 report=dict(stations=len(coords),segments=len(aa),minStep=float(lens.min()),maxStep=float(lens.max()),average=float(lens.mean()),minTriangle=float(A.min()),
   smallest=float(sds.min()),heading=float((ax*delta).sum(1).min()),controlPoints=[list(v)for v in sorted(locked)],maxAdjustment=float(np.linalg.norm(result-targets,axis=1).max()))
 print(card,len(risk),[round(report[t],4)for t in ['minStep','maxStep','minTriangle','smallest','heading','maxAdjustment']],risk[:5],flush=True)
 report.update(positions=[[list(key),[*xy.tolist(),float(origins[i,2])]]for i,(key,xy)in enumerate(zip(coords,result))])
 return report
if __name__=='__main__':
 v,site,*cards=sys.argv[1:]
 d=p/v/'study';path=d/(site+'_walkchart.json')
 levels={}
 table=json.loads(path.read_bytes()) if path.exists() else {}
 for card in cards:
  level=2 if card in ('west','middle','loft') else 1
  if level not in levels:levels[level]=load(v,site,level)[0]
  file='apron' if card=='inn'else card
  grid=json.loads((p/'game'/('walkable_'+file+'.json')).read_bytes())
  table[card]=solve(grid,card,levels[level])
  path.write_text(json.dumps(table,ensure_ascii=False,indent=2),'utf8')


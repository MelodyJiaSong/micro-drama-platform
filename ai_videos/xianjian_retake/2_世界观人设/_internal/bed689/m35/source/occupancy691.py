"""几何计算中间结果。按层把 3D 三角面投影到厘米级平面，辅助检查可通路径，最终由 Blender 对工程复验。"""
from pathlib import Path
import numpy as np, cv2, itertools, sys, json
p=Path(__file__).resolve().parent
l,b=-18,-34
scale=100
def make(version,site):
 directory=p/version/'study'
 data=np.load(directory/(site+'_envelope.npz'))
 a=data['triangles'];aa=data['labels'];names=data['name'];floor=np.min(a[:,:,2],axis=1);ceil=np.max(a[:,:,2],axis=1)
 for level,z in enumerate([0,3.6],1):
  ix=np.flatnonzero((floor<=z+1.82)&(ceil>=z+.083))
  xy=np.rint((a[ix,:,:2]-[l,b])*scale).astype('i')
  # Clip sloped surfaces (especially the long stair stringers) against both
  # planes so the inaccessible footprint does not extend through the kitchen.
  ids=aa[ix]
  mask=np.zeros((4050,3600),np.int32)
  inside=(floor[ix]>=z+.083)&(ceil[ix]<=z+1.82)
  for poly,tag in zip(xy[inside],ids[inside]):cv2.fillConvexPoly(mask,poly,int(tag)+1)
  for index in ix[~inside]:
   ring=list(a[index])
   for plane,sign in [(z+.083,1),(z+1.82,-1)]:
    prev=ring[-1];new=[]
    for cur in ring:
     keep=sign*(cur[2]-plane)>=0
     if keep!=(sign*(prev[2]-plane)>=0):
      new.append(prev+(cur-prev)*((plane-prev[2])/(cur[2]-prev[2])))
     if keep:new.append(cur)
     prev=cur
    ring=new
    if len(ring)<3:break
   if len(ring)>=3:cv2.fillConvexPoly(mask,np.rint((np.array(ring)[:,:2]-[l,b])*scale).astype('i'),int(aa[index])+1)
  distance=cv2.distanceTransform((mask==0).astype('uint8'),cv2.DIST_L2,cv2.DIST_MASK_PRECISE)
  np.savez(directory/(site+'_level'+str(level)+'.npz'),distance=distance,hit=mask,items=names,project=data['project'])
  print(level,len(ix),flush=True)
def load(version,site,level):
 path=p/version/'study'/(site+'_level'+str(level)+'.npz')
 data=np.load(path)
 layout=json.loads((p/version/(site+'_layout.json')).read_bytes())
 return data['distance'],data['hit'],['',*data['items']],layout
def cell(x,y):return round((y-b)*scale),round((x-l)*scale)
def diagram(v,site,key,step=.2):
 level=2 if key in ('loft','west','middle','bed') else 1
 d,m,names,book=load(v,site,level)
 limits={'west':(-10,-2.5,-.5,6),'middle':(-2.5,5,-.5,6),'kitchen':(-14,-6,-9.56,-1),'hall':(-6,12.5,-12.5,-1),'loft':(-10,12.5,-12.5,-.5),'inn':(-16,16,-32,-12),'sickbed':(-2,7.08,-1,6),'bed':(5,12.5,-.5,6)}
 x,X,y,Y=limits[key]
 legend={}
 used='ABCDEFGHIJKLMNOPQRSTUVWXYZ123456789abcdefgijklmnoqrstuvwxyz@'
 def value(u,v):
  a=cell(u,v);r=d[a];tag=names[m[a]].split('.')[0]
  if not tag:return '+' if r<20.5 else ' '
  if tag not in legend:legend[tag]=used[len(legend)] if len(legend)<len(used) else '#'
  return legend[tag]
 print(key,x,X,y,Y,step)
 for yy in np.arange(Y,y-.01,-step):print('%6.2f '%yy+''.join(value(xx,yy)for xx in np.arange(x,X+.01,step)))
 print(' '.join(z+':'+u for u,z in legend.items()))
if __name__=='__main__':
 v,site,*cards=sys.argv[1:]
 if not cards:make(v,site)
 else:
  for arg in cards:
   k,_,step=arg.partition(':');diagram(v,site,k,float(step or '.2'))


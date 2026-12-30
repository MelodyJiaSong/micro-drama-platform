from points692 import projection
from occupancy691 import *
import math,collections,statistics
def check(version,site,cards):
 loaded={}
 for card in cards:
  level=2 if card in ('west','middle','loft') else 1
  if level not in loaded: loaded[level]=load(version,site,level)
  distance,mask,names,layout=loaded[level]
  grid=json.loads((p/'game'/('walkable_'+card+'.json')).read_bytes())
  pt={tuple(s):np.array(projection(card,*s))for s in grid['seen']}
  zz=collections.Counter();edges=[]
  for u,v in sorted(pt):
   for dx,dy in [(1,0),(0,1)]:
    x=(u,v);y=(u+dx,v+dy)
    if y not in pt:continue
    a,b=pt[x],pt[y];span=math.dist(a,b);edges.append(span)
    if dx and b[0]<a[0]+.06 or dy and b[1]>a[1]-.06:print('逆向/密接',card,x,y,a,b)
    seq=np.linspace(a,b,int(math.ceil(span/.012))+1)
    ij=np.rint((seq[:,:2]-[-18,-34])*100).astype(int)
    d=distance[ij[:,1],ij[:,0]]
    if d.min()<20.91:
     i=int(d.argmin());r,c=ij[i,1],ij[i,0]
     q=mask[r-22:r+23,c-22:c+23]
     tags=[names[t] for t in np.unique(q) if t][:2]
     key=tuple(np.round(np.array(x)+(np.array(y)-x)*i/(len(d)-1),2).tolist())
     zz[key]=(tuple(np.round(seq[i,:2],3).tolist()),round(float(d[i]),1),'/'.join(tags))
  print(card,len(zz),[round(f(edges),3)for f in [min,statistics.mean,max]])
  for k,s in list(zz.items())[:55]:print(k,*s)
if __name__=='__main__':check(sys.argv[1],sys.argv[2],sys.argv[3:])


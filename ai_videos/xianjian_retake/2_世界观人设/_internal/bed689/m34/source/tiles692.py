"""余杭客栈双坡屋面。仰瓦与筒瓦逐行搭接，阴角做滴水，正脊收口。"""
from math import pi, sin, cos
from random import Random
from roomlib import wood

def course(R,tilepoint,side,colors):
 # Crown of each hollow cover sits outside the backing slope. Three separate
 # rings along the tile show a darker lip over the head of the tile below.
 rng=Random(8117+side)
 vv=[];ff=[];fm=[]
 def quad(a,b,c,d,shade,flip=False):
  f=(a,b,c,d)
  ff.append(f[::-1] if flip else f);fm.append(shade)
 def strip(row,shade,flip):
  for k in range(1,len(row)):
   p=row[k]
   for i in range(len(p)-1):quad(row[k-1][i],p[i],p[i+1],row[k-1][i+1],shade,flip)
 def points(a,b,coords):
  line=[]
  for u,h in coords:
   line.append(len(vv));vv.append(tilepoint(a+u/28.088,b,side,h))
  return line
 for i in range(126):
  a=(i+.5)/126
  for k in range(36):
   b=k/36;c=(k+1)/36
   shade=rng.choice((0,1,1,2,2,3,4))
   offset=rng.uniform(-.0012,.0026)
   lip=.078+offset
   profile=[]
   for q,h in [(b,.067),(c-.0032,lip),(c-.0014,lip+.002),(c-.0011,lip-.007)]:
    profile.append(points(a,q,[(h*cos(t*pi/7),.045+h*sin(t*pi/7)) for t in range(8)]))
   strip(profile,shade,side<0)
   if i==125:continue
   # Lapped channel tiles sit between the rolls. Separating each course
   # avoids a continuous roof that reads as a smooth sheet at garden height.
   a2=(i+1)/126
   profile=[]
   for q,h in [(b,.014),(c-.002,.031),(c-.001,.018)]:
    profile.append(points(a2,q,[(t*.018,h+offset+t*t*.00121)for t in range(-4,5)]))
   strip(profile,rng.choice((0,1,2,3,4)),side>0)
 obj=R.mesh('南坡搭瓦' if side<0 else '北坡搭瓦',vv,ff,colors[0])
 for material in colors[1:]:obj.data.materials.append(material)
 for face,idx in zip(obj.data.polygons,fm):face.material_index=idx
 obj['筒瓦列数']=126;obj['仰瓦列数']=125;obj['瓦行数']=36
 obj['坡向']='南' if side<0 else '北'
 for i in range(125):
  a=(i+1)/126
  x,y,z=tilepoint(a,1,side,.016)
  h=rng.uniform(.087,.102)
  # Narrow pointed water tile between adjacent round end tiles.
  R.mesh('滴水',[(x+dx,y+side*dy,z+dz)for dy in(-.018,.018) for dx,dz in [(-.059,0),(.059,0),(.044,-h*.68),(0,-h),(-.044,-h*.68)]],
    [(0,1,2,3,4),(9,8,7,6,5),*((j,j+5,5+(j+1)%5,(j+1)%5)for j in range(5))],rng.choice(colors))
 for j in range(50):
  a=(j+.5)/50
  x,y,z=tilepoint(a,0.,side)
  R.box('正脊压砖',x,y+side*.145,z+.237,.556,.094,.198,rng.choice(colors),.011)
  R.box('正脊上檐',x,y+side*.094,z+.341,.557,.216,.055,rng.choice(colors),.012)


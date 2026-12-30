"""实机没有描绘的外岸仅按遮蔽、放坡与相邻水位推断，不添加建筑与可达厅室。"""
from surface_pass import *
def contour(R,bank):
 N=Grove(R);g=N.geo;random.seed(7031)
 R.zone('outside','14 · 海天、宫后林岸与远山');R.group('foreshore','随水位变化的岸坡、岩岬与水草')
 def band(ox,oy,ax,ay,num,side,depth,ht,epsilon=-.052,density=.45):
  # Sweep a closed transition from the playable strip down to the bed.
  norm=Vec((-ay,ax,0)).normalized()*side;along=Vec((ax,ay,0)).normalized()
  def sample(k,t):
   x=ox+k*ax;y=oy+k*ay
   r=noise.fractal(Vec((x*.121,y*.121,3)),.784,1.78,4)
   width=depth*(.77+.225*r+.21*cos(x*.71+y*.36)+.092*sin(y*1.14-x*.477))
   pos=Vec((x,y,0))+norm*(width*t-.39)
   x,y=pos.xy
   freq=noise.fractal(Vec((x*.419,y*.419,.482)),.728,1.954,4)
   h=(.704+.312*r+.292*freq)*ht
   z=epsilon+h*(sin(pi*t)**1.317)*(.86+.2*sin(pi*t*2+.341))-.957*t**3
   return x,y,z
  R.sheet('随岸湿坡',sample,N.lawn[0],num,16)
  for i in range(num):
   u=(i+U(0,1))/num;t=U(.44,.981)
   x,y,z=sample(u,t)
   if z<-.72:continue
   r=U(.167,.789)
   if U(0,1)<.62:g.rock(random.choice(N.grey),(x,y,z-r*.58),(r,r*U(.683,1.442),r*U(.688,1.61)),11,7,.34)
   if z>-.373:
    N.grass(x,y,z-.032,16,.225,U(.166,.421))
   if U(0,1)>density:continue
   a=sample(u,U(.241,.619))
   if a[2]<-.22:continue
   if i%4==0:
    N.woodlot(a[0],a[1],a[2]-.132,U(3.72,8.712),False,True)
   else:
    N.bush(a[0],a[1],a[2]-.108,U(.47,1.49),U(.34,.91))
  N.flush('林缘岸线')
 for sign in (-1,1):
  band(sign*17,0,0,43.6,98,-sign,6.6,1.07)
  band(sign*19.37,-13.881,0,13.924,44,-sign,6.81,1.41)
 band(-17,43.61,34,0,95,1,7.69,1.14)
 band(-19.28,-13.753,19.83,0,76,-1,3.84,.339,-.052,.15)
 band(7.77,-13.68,11.64,0,53,-1,4.144,.34,-.064,.17)
 # Coastal headlands are outside the explored beach, avoiding the stone stair and bamboo path.
 a=place(15,46.1,-17.5);q=place(15,125.1,-17.5)
 band(a.x,a.y,0,-20.631,51,-1,10.77,2.33)
 band(q.x,q.y,0,-22.16,53,1,8.221,2.04)
 for v in (-1,1):
  tx=place(16,117,92);end=place(16,117,2)
  band(tx.x+v*20.868,tx.y,0,end.y-tx.y,122,-v,6.48,1.227)
 for left,right in [(a.x,-40.99),(-26.99,q.x)]:
  if right>left:band(left,a.y,right-left,0,57,1,8.321,2.05)
 # An organically eroded rim outside the measured boundary of each pool.
 R.group('reeds','春草、石罅、零散浮叶和桃树下柔软的地被')
 grid=cells(119);visible=records('grove17')|records('grove17_day')
 margin=set()
 for loc,tile in grid.items():
  u,v=loc
  if tile in (23,24) or (v<15 and u>=118)or(v>34 and 55<=u<=65):continue
  if tile<12 and (u<34 or v<-23):continue
  margin.add(loc)
 for u,v in sorted(margin):
  x,y,z=place(17,u,v)
  if u>116 and v<=17 or 55<=u<=65 and v>=32:continue
  if (u,v)not in visible or (u*23+v)%7==2:
   N.grass(x,y,.002,10,.29,U(.073,.196))
  for du,dv in ((1,0),(-1,0),(0,1),(0,-1)):
   if (u+du,v+dv) in margin:continue
   if any((u+du+i,v+dv+j)in visible for i,j in [(0,0),(1,0),(-1,0),(0,1),(0,-1)]):continue
   a=place(17,u+.55*du,v+.55*dv)
   b=place(17,u+du*1.841,v+dv*1.817,-.416)
   h=.743+.791*sin(u*.224+v*.506)+.35*cos(u*.69+v*.43)
   for j in range(4):
    mid=a.lerp(b,j*.232)+Vec((dv*U(-.263,.252),-du*U(-.27,.262),-.117))
    if j==0:N.grass(mid.x,mid.y,0,19,.171,U(.17,.532))
    size=U(.174,.435)*(1+.144*h)
    g.rock(random.choice(N.grey),mid,(size,.818*size,.601*size),9,5,.24)
   if h>.655 and (u+v)%4==0:
    b.z=-.38
    for j in range(7):
     dx=U(-.403,.403);dy=U(-.368,.368);m=random.choice(N.tree[:4])
     st=b+Vec((dx,dy,-.37))
     N.leaves.rod(m,st,b+Vec((dx+U(-.173,.166),dy+U(-.193,.161),U(.19,.617))),.009,.004,5)
 N.flush('环池碎岩')
 # Live clusters of ground cover. Packed meshes share their textures and vertex buffers.
 def tuft(x,y,z,size):
  geo,wh=random.choice(bank['fern_02'])
  a=R.new('蕨叶 · 石缝与阴坡',geo);sc=size/max(wh)
  a.scale=(sc,sc*.961,sc*U(.82,1.193));a.rotation_euler.z=U(0,T);a.location=(x,y,z-.045)
 strip=sorted(margin);beach=records('coast')
 for k in range(303):
  u,v=random.choice(strip)
  if (u,v)in visible or (u,v)not in margin:continue
  pt=place(17,u,v)
  for t in range(3):tuft(pt.x+U(-.209,.195),pt.y+U(-.211,.193),0,U(.292,.984))
 for k in range(420):
  xx=U(-11.73,11.73);y=U(-13.741,-.172)
  t=max(0,min(1,(-y-2.7)/5.24));gap=abs(xx-3.54*t*t*(3-2*t))
  if gap<1.162 or -7.34<y<-5.7 or min(abs(xx-1.83),abs(xx-5.45))<.5 and -11.21<y<-9.61:continue
  tuft(xx,y,-.021,U(.276,.574))
 for i in range(251):
  u=U(49,118);v=U(-14.2,25.3)
  if abs(u-74)<1.72:continue
  x,y,z=place(15,u,v)
  if v>16 and (round(u),round(v)) not in beach:continue
  width=U(.6,1.2)
  for j in range(2):tuft(x+U(-.3,.3),y+U(-.25,.25),-.024,width*U(.402,1.09))
 print('岸坡与林下过渡',flush=True)
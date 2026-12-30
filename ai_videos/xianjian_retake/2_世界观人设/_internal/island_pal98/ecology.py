from estuary import *
from math import sin,cos,pi,sqrt
from collections import defaultdict
import numpy as np
def place(scene,u,v,z=0):
 uoff,voff={17:(0,0),18:(-28,74),19:(-28,74),16:(-54.5,129),15:(-12,241)}[scene]
 return Vec((3.54+(u+uoff-123)*.61,-43.184-(v+voff-15.5)*.65,z))
def cells(n):
 a=np.load(D/f'map{n}.npy')
 return {(x+y+h,y-x):(int(z)&255)+((int(z)&4096)>>4) for (y,x,h),z in np.ndenumerate(a)}
class Mesh:
 def __init__(self,R):
  self.R=R;self.bins=defaultdict(lambda:([],[]))
 def face(self,mat,*points):
  v,f=self.bins[mat];i=len(v);v.extend(points);f.append(tuple(range(i,len(v))))
 def rod(self,mat,a,b,r,t,n=6):
  v,f=self.bins[mat];s=len(v);a=Vec(a);b=Vec(b)
  q=(b-a).to_track_quat('Z','Y')
  for i in range(n):
   w=q@Vec((cos(i*T/n),sin(i*T/n),0));v.extend([a+w*r,b+w*t])
  for i in range(n):
   j=s+2*i;k=s+2*((i+1)%n);f.append((j,k,k+1,j+1))
  f.append(tuple(s+2*i+1 for i in range(n)))
 def rock(self,m,c,r,n=8,k=5,noise=.15):
  v,f=self.bins[m];s=len(v);offset=U(0,T);a,b,h=r
  for j in range(k+1):
   t=pi*(j/k-.5);u=cos(t)
   for i in range(n):
    p=i*T/n+offset+U(-.08,.08)
    amp=U(1-noise,1+noise)
    v.append((c[0]+a*cos(p)*u*amp,c[1]+b*sin(p)*u*amp,c[2]+h*(sin(t)+U(-noise,noise)*u)))
  for j in range(k):
   for i in range(n):
    t=s+j*n+i;l=s+j*n+(i+1)%n;f.append((t,l,l+n,t+n))
 def flush(self,label,smooth=False):
  for m,(v,f) in self.bins.items():
   if v:self.R.mesh(label,v,f,m,smooth=smooth)
  self.bins.clear()
class Nature:
 def __init__(self,R):
  self.R=R;self.geo=Mesh(R)
  def mats(prefix,colors,rough=.74):return [goldstone(prefix+str(i),c,rough)for i,c in enumerate(colors.split())]
  self.peach=mats('春桃','A85D56 CF7C77 DA9093 F4C1B6 F6D6BD')
  self.tree=mats('山林','172C1F 243B24 384827 4B5B2C 5D6F35 7F8844')
  self.wood=mats('苍皮','463124 523E2A 372B24')
  self.grey=mats('湖岸','55554E 666259 767468 535651 93897A',.65)
  self.soil=mats('山道','645037 7A674F 94775D 827053')
  self.lawn=mats('春草','445031 505734 545C38 595A31')
  self.pads=mats('贴水睡莲','334C2A 3C5A29 556E31 546B33',.428)
 def grass(self,x,y,z,n=12,w=.27,h=.14):
  for i in range(n):
   q=U(0,T);size=U(h*.38,h);r=U(.006,.022)
   a=Vec((x+U(-w,w),y+U(-w,w),z-.015))
   self.geo.face(random.choice(self.tree[1:]),a+Vec((-r*cos(q),-r*sin(q),0)),a+Vec((r*cos(q),r*sin(q),0)),a+Vec((size*.61*sin(q),-size*.61*cos(q),size)))
 def woodlot(self,x,y,z,h,blossom=False,distant=False):
  wood=random.choice(self.wood);a=Vec((x,y,z-.121));diam=h*(.031 if blossom else .038)
  wind=U(-.16,.16);tilt=U(-.08,.08)
  segs=4
  for i in range(segs):
   b=a+Vec((h*(wind*.25+U(-.045,.045)),h*(tilt*.25+U(-.057,.057)),h*.176))
   self.geo.rod(wood,a,b,diam*(1-i*.187),diam*(1-(i+1)*.187),7)
   if i>0:
    for j in range(2 if distant else 3):
     angle=(j/3+i*.225)*T+U(-.53,.53);r=U(.123,.346)*h
     p=b+Vec((cos(angle)*r,sin(angle)*r,h*U(.042,.25)))
     self.geo.rod(wood,b,p,diam*.44,diam*.172)
     for k in range(2 if distant else 4):
      ang=angle+U(-1.34,1.34);length=U(.071,.23)*h
      tip=p+Vec((length*cos(ang),length*sin(ang),h*U(.049,.16)))
      self.geo.rod(wood,p,tip,diam*.187,diam*.033,5)
      if distant:
       self.geo.rock(random.choice(self.tree[:5]),tip,(h*.175,h*.162,h*.106),7,4,.32)
       continue
      for l in range(17 if blossom else 42):
       an=U(0,T);t=U(.005,.151)*h
       o=tip+Vec((t*cos(an),t*sin(an),U(-.08,.076)*h))
       if blossom and l%4!=0:
        m=random.choice(self.peach)
        for f in range(5):
         az=f*T/5+an;v=Vec((.047*cos(az),.047*sin(az),U(.008,.032)));w=Vec((-v.y,v.x,0))*.47
         self.geo.face(m,o,o+v*.62-w,o+v,o+v*.62+w)
       else:
        e=Vec((cos(an),sin(an),U(-.8,.7)))*U(.061,.183);w=Vec((-e.y,e.x,.011))*.296
        self.geo.face(random.choice(self.tree),o-e*.54,o-w,o+e,o+w)
   a=b
 def lotus(self,x,y,z,r,m=None):
  mat=m or random.choice(self.pads)
  spin=U(0,T);n=28 if r>.32 else 15
  for i in range(n):
   a=spin+(T-.16)*i/n;b=spin+(T-.16)*(i+1)/n
   def rim(t,u):return (x+r*cos(t)*u,y+r*sin(t)*u,z+r*u*u*(.05+.049*sin(t*4)+.025*cos(t*7)))
   self.geo.face(mat,(x,y,z-.015),rim(a,.72),rim(b,.72))
   self.geo.face(mat,rim(a,.72),rim(a,1),rim(b,1),rim(b,.72))
   if r>.32 and i%2==0:self.geo.rod(self.pads[-1],(x,y,z-.008),rim(a,.94),.006,.002,4)
 def path(self,points,width,material,z=.012):
  for a,b in zip(points,points[1:]):
   t=Vec(b)-Vec(a);d=t.length;n=t.normalized();side=Vec((-n.y,n.x,0))
   for j in range(max(1,int(d*width*24))):
    p=Vec(a)+t*U(0,1)+side*U(-width/2,width/2)
    self.geo.rock(random.choice(material),(p.x,p.y,z-.019),(U(.091,.16),U(.064,.151),U(.023,.046)),6,3,.097)
 def pond(self):
  R=self.R;R.zone('forest','12 · 仙灵洞天与桃花九池')
  R.group('ponds','池岸与桃林平地',True)
  a=cells(119);p=lambda u,v,z=0:place(17,u,v,z)
  g=self.geo
  random.seed(73145)
  trees=[];rocks=[];path=[];grass=[]
  land=set()
  for (u,v),t in a.items():
   if t in [23,24] or (v<17 and u>=118) or (v>33 and 57<=u<=65):continue
   if t<12 and (u<34 or v<-23):continue
   land.add((u,v))
  for u,v in sorted(land):
   t=a[u,v];x,y,_=p(u,v)
   if 25<=t<=29 or t>=217:
    m=self.lawn[1] if t not in [26,27] else self.soil[0]
    if t in (26,27):path.append((x,y))
    else:grass.append((x,y))
    if t==231:trees.append((x,y))
   elif t<12:m=self.grey[1]
   elif 31<=t<50:m=self.lawn[1]
   else:m=self.lawn[0];rocks.append((x,y))
   g.face(m,(x-.305,y-.325,0),(x+.305,y-.325,0),(x+.305,y+.325,0),(x-.305,y+.325,0))
   for du,dv in dirs4:
    if (u+du,v+dv) in land:continue
    a0=Vec((x+du*.305,y-dv*.325,0));q=Vec((dv*.305,du*.325,0));low=Vec((0,0,.92))
    g.face(self.grey[2],a0-q-low,a0+q-low,a0+q,a0-q)
  g.flush('池岸地面')
  R.group('gully','天然池缘与散石',True)
  for x,y in rocks:
   g.rock(random.choice(self.grey),(x,y,-.041),(U(.29,.52),U(.281,.56),U(.182,.427)),9,5)
  g.flush('岸石',True)
  R.group('garden','春桃花径')
  for x,y in grass:
   self.grass(x,y,0,8)
   for i in range(4):
    a=Vec((x+U(-.26,.26),y+U(-.31,.31),.004))
    g.face(random.choice(self.peach),a,a+Vec((.032,.01,.003)),a+Vec((-.011,.025,.001)))
  for x,y in path:
   for j in range(9):
    g.rock(random.choice(self.grey),(x+U(-.251,.251),y+U(-.286,.286),-.021),(.145,.127,.038),6,3,.09)
  g.flush('花径与落英')
  for i,(x,y) in enumerate(trees):
   self.woodlot(x,y,0,U(1.78,3.69),True)
   if i%22==21:g.flush('山桃')
  g.flush('山桃')
  R.group('stump','浴池岸边 · 树桩与搭衣石',True)
  a=p(125.1,53.65)
  R.lathe('旧树桩',*a,[(0,.598),(.18,.51),(.617,.45),(.804,.491),(.849,.413),(.82,.325)],self.wood[0],31)
  for k in range(9):
   q=k*T/9
   g.rod(self.wood[k%3],a+Vec((.871*cos(q),.871*sin(q),.022)),a+Vec((.31*cos(q),.31*sin(q),.395)),.051,.173)
  g.flush('外露树根')
  R.ball('搭衣石',a.x-.61,a.y-1.39,.154,.593,.467,.349,self.grey[2],(.063,.18,.31),18,11)
  R.group('approach','洞天南端栏桥',True)
  start=p(61,33);end=p(61,46)
  R.block('引桥',start.x,(start.y+end.y)/2,-.211,2.39,start.y-end.y+.38,.442,'base',.01)
  for j in range(7):
   for side in [-1,1]:
    x=start.x+side*1.091;y=start.y-1.401*j
    R.block('栏望柱',x,y,.532,.196,.196,1.06,'wall',.015)
    R.ball('莲头',x,y,1.086,.148,.148,.143,'base',N=12,K=7)
    if j<6:
     R.block('石栏',x,y-.7,.474,.148,1.215,.764,'base',.018)
     R.block('石栏顶',x,y-.7,.858,.194,1.217,.102,'wall',.011)
  print('桃林',len(trees),'池岸',len(rocks),flush=True)
dirs4=((1,0),(-1,0),(0,1),(0,-1))

from moonlib696 import *
from moonsculpt696 import carving
def external(R):
 R.zone('stonegate','03 · 水月宫门与门前路')
 M=R.M;B=R.block
 # Gate eaves are lightly grown over at the ends. Stones are individually varied.
 R.group('ground','门前 · 草甸与曲径')
 earth=goldstone('褐土','4B4030',.86,scale=1.35)
 grass=goldstone('湿苔','525A34',.792,scale=.68)
 R.pin('门前地',B('草甸与野径',0,-6.9,-.108,39,14.64,.181,grass,.005))
 for s in [-1,1]:B('树下苔面',s*12,7.7,-.103,17,15,.181,grass)
 U=random.uniform
 def path(t):
  a=min(1,max(0,(t-2.7)/4.784));a=a*a*(3-2*a)
  return 2.87*a-.048*sin(2.7*t)
 def wd(t):return .864+.32*min(1,max(0,(t-3.07)/4.3))+.066*cos(t*1.64)
 def walk(u,v):
  t=.056+v*13.19
  return (path(t)+2*(u-.5)*(wd(t)+.021*sin(109*t)),-t,-.0154)
 R.pin('卵石路',R.sheet('石径褐土',walk,earth,5,135))
 ground=[goldstone('卵砾'+str(i),c,.57,scale=.59)for i,c in enumerate(['69665C','948771','857D71','B0A590','6E675F','5D6159'])]
 for m,v,f in [(m,[],[])for m in ground]:
  pass
 batch=[([],[])for _ in ground]
 def pebble(x,y,r):
  v,f=random.choice(batch);u=len(v);n=random.randint(6,9);height=U(.011,.035);d=U(.533,.878);spin=U(-pi,pi)
  for k in range(n):
   t=math.tau*k/n;dr=r*U(.838,1.171);dx=dr*cos(t);dy=dr*sin(t)*d
   for j,z in [(1,-.017),(.965,height*.43),(.732,height)]:
    v.append((x+j*(dx*cos(spin)-dy*sin(spin)),y+j*(dx*sin(spin)+dy*cos(spin)),z+U(-.002,.002)))
  for k in range(n):
   a=u+3*k;b=u+3*((k+1)%n)
   f.extend([(a,b,b+1,a+1),(a+1,b+1,b+2,a+2)])
  f.append(tuple(u+k*3+2 for k in range(n)))
 for j in range(129):
  t=j*.1024+.188
  for i in range(-12,13):
   x=i*.112+U(-.037,.037)+(.036 if j%2 else 0)
   if abs(x)>wd(t)+U(-.041,.137):continue
   pebble(x+path(t),-t+U(-.019,.019),U(.047,.084))
 for j in range(2649):
  t=U(.176,13.2);x=path(t)+wd(t)*U(-1.094,1.094)
  pebble(x,-t,U(.013,.037))
 for m,(v,f)in zip(ground,batch):
  R.mesh('圆砾散铺',v,f,m,smooth=False)
 R.group('bridge','池岸与石桥 · 连接镜头')
 # Stone bridge abutment, framed by two lotus figures on the north bank.
 for s in [-1,1]:
  x=2.87+s*1.214
  for i in range(5):
   B('石栏望柱',x,-14.464-i*1.431,.527,.222,.233,1.037,'base',.012)
   R.ball('莲苞柱头',x,-14.464-i*1.431,1.116,.144,.144,.161,'wall',N=12,K=8)
   R.rim('莲苞托',x,-14.464-i*1.431,1.015,.136,.021,'base')
   if i==4:continue
   for z,w,h in [(.235,.165,.273),(.532,.119,.289),(.769,.161,.181),(.881,.207,.089)]:
    B('云栏',x,-15.18-i*1.431,z,w,1.241,h,'base' if z<.77 else 'wall',.008)
   for j in [-1,0,1]:
    a=x-s*.059;b=-15.18-i*1.431+j*.365
    R.rim('团草',a,b,.536,.113,.016,'wall',(0,pi/2,0),20,6)
 for k in range(8):B('桥面整石',2.87,-14.093-k*.826,-.152,2.754,.823,.345,'base',.007)
 B('岸边土层',0,-13.976,-.364,40,.283,.666,earth)
 water=mat('莲潭','375951',.126,.283,style='stone')
 def rip(u,v):return (56*u-28,-14.022-28*v,-.423+.007*sin(u*516+v*99)*cos(v*310)+.006*sin(v*433))
 R.sheet("莲潭",rip,water,107,135)
 for j in range(59):
  x=U(-5,11);y=U(-22,-14.16)
  if abs(x-2.87)<1.814:continue
  R.ball('荷叶',x,y,-.404,U(.116,.238),U(.103,.211),.012,M['lotusleaf'],(.069,.045,U(0,6)),N=18,K=5)
  if j%7==0:flower(R,(x+.17,y,-.38),.173)
 for i,(u,v) in enumerate([(74.5,20.02),(80.44,20.08)]):
  R.group('avenue'+str(i),'莲台护像 · '+('西' if not i else '东'),True)
  x,y,z=ext(u,v);y-=.93
  R.pin('护像'+str(i+1),carving(R,(x,y,-.015),2.121,1 if not i else -1,True,-pi/2))
 # Broadleaf shrubs with inset blossom clusters and a changing perimeter.
 R.group('bush','灌丛 · 山茶与野花')
 foliage=[mat('岛叶'+str(i),c,.746,style='leaf')for i,c in enumerate(['2B3B22','36492C','4C642E','677738','607340','7C8A48','758442'])]
 flowers=[mat('野花'+str(i),c,.718,style='leaf')for i,c in enumerate(['EADBC3','CB5247','A82621','D7736F','F0DCD4'])]
 wood=goldstone('树干','483625',.81)
 def leaf(v,f,source,V1,side,tip,mid,k=0):
  n=len(v);a=source;b=source+V1*.51+mid
  v.extend([a,b-side,b+mid*.15,b+side,source+V1+tip])
  f.extend([(n,n+1,n+2),(n+2,n+1,n+4),(n,n+2,n+3),(n+2,n+4,n+3)])
 def plant(x,y,h,w,petals=None,count=530):
  bins=[([],[])for _ in foliage];extra=([],[])
  source=V((x,y,-.031))
  for j in range(11):
   a=U(0,2*pi)
   R.rod('枝梗',source+V((U(-.096,.096),U(-.096,.096),0)),source+V((.61*w*cos(a),.61*w*sin(a),h*U(.44,.745))),.014,wood,.0047,N=6)
  for i in range(count):
   a=U(0,math.tau);r=w*sqrt(U(.001,1));d=min(1,r/w)
   z=h*(.04+(.87-.46*d**3)*U(.47,1.074))
   s=source+V((r*cos(a),r*sin(a),z))
   light=int(min(6,max(0,U(0,3.5)+z/h*3-.5)))
   for j in range(3):
    t=a+U(-1.2,1.2);v=V((cos(t),sin(t),U(-.23,.94)))*U(.07,.169)
    side=V((-sin(t),cos(t),0))*U(.021,.054)
    leaf(*bins[light],s,v,side,V((0,0,-.026)),V((0,0,.018)))
   if petals is not None and i%14==0:
    for j in range(7):
     t=j*math.tau/7
     leaf(*extra,s+V((0,0,.078)),V((.066*cos(t),.066*sin(t),.036)),V((-.032*sin(t),.032*cos(t),0)),V((0,0,.017)),V((0,0,.009)))
  for (v,f),m in zip(bins+[extra],foliage+[petals]):
   if v:R.mesh('叶丛'if m!=petals else'山花',v,f,m,smooth=True)
 # Bushes and rocks occupy the original blocked cells. Keep the monk's approach passable.
 for i,(u,v) in enumerate([(66.51,6.6),(67.04,7.95),(64.5,8.76),(64.5,10.48),(68,11),(66.53,13.5),(63,13),(64,16.6),(68.49,18.5),(69.53,20.5),(72.48,22.63),(76,6.21),(75.38,7.62),(78,7.97),(76.51,10.47),(78,12),(79.46,14.51),(81,17),(83,18.65),(80.57,21.28),(81.11,22.84),(79.66,25.21)]):
  x,y,_=ext(u,v)
  big=i in [0,2,3,5,8,9,10,12,14,16,18,19]
  wid=.612 if big else .336
  plant(x,y,U(.582,1.126)if big else U(.33,.531),wid,flowers[2] if i in (0,1,2,16)else flowers[0] if i%3 else flowers[3],523 if big else 252)
  if i in (1,5,9,12,14,16):
   R.ball('山石',x-.068,y+.071,.046,.248,.193,.267,M['base'],(.131,-.22,.795),N=9,K=5)
 R.group('background','边缘深林与远岸')
 for s in [-1,1]:
  for j in range(19):
   x=s*U(7.97,14.28);y=U(-13.59,2)
   plant(x,y,U(1.02,1.833),U(.807,1.548),random.choice([flowers[2],flowers[4],None,None]) if j%3==0 else None,441)
  for j in range(8):
   x=s*U(3.13,10.4);y=U(.82,6.86)
   plant(x,y,U(2.581,4.38),U(.827,1.726),None,342)
 R.group('tree','阔叶林 · 树干与背光冠层')
 def tree(x,y,height,radius,nt):
  def scalp(V0,V1,r,n):
   tip=V1-V0
   R.rod('枝干',V0,V1,r,wood,r*.718,N=10 if n>1 else 7)
   if n>0:
    for j in range(3 if n>1 else 2):
     a=U(0,math.tau);d=height*U(.168,.336)
     seg=V((d*cos(a),d*sin(a),d*U(.378,1.161)))+tip*.293
     scalp(V1,V1+seg,r*U(.369,.654),n-1)
   else:
    bins=[([],[])for _ in foliage]
    for i in range(nt):
     a=U(0,math.tau);r=U(0,1)**.51*height*.171
     s=V1+V((cos(a)*r,sin(a)*r,U(-.75,.96)))
     t=U(0,math.tau);l=U(.199,.382)if nt>205 else U(.233,.497)
     v=V((cos(t),sin(t),U(-.7,.6)))*l
     leaf(*random.choice(bins),s,v,V((-sin(t),cos(t),0))*l*.376,V((0,0,-.061)),V((0,0,.028)))
    for (v,f),m in zip(bins,foliage):
     if v:R.mesh('林叶',v,f,m)
  scalp(V((x,y,-.58)),V((x+U(-.134,.134),y+U(-.131,.131),.389*height)),radius,2)
 for s in [-1,1]:
  for x,y,h in [(5.773,.637,6.44),(8.221,-4.5,8.48),(8.54,3.654,7.54),(4.496,5.073,6.816),(10.714,-7,8.32),(12.648,-1.71,8.054),(11.64,-10.48,8.793),(8.42,-12.6,7.31),(8.27,-8.62,7.658),(6.934,1.58,8.234),(3.52,6.7,6.971),(6.137,5.737,6.898)]:
   tree(s*x,y,h,U(.187,.322),164 if x>7 else 244)
 # Distance beyond the framing frustum is an original wooded island, not an uncovered edge.
 R.group('forest','远岸 · 山光与竹林')
 B('殿周散水',0,17.5,-.198,45,36.267,.279,grass,.017)
 for s in [-1,1]:
  for j in range(8):
   tree(s*U(12.8,18.8),U(1,27),U(7.97,12.86),.46,82)
 for j in range(7):
  tree(U(-13.8,16.4),U(33.7,37.28),U(13.7,16.2),.51,125)
 B('彼岸',0,-23.919,-.313,56,7.65,.559,grass)
 for i in range(11):tree(U(-14,16),U(-23,-21.7),U(6.76,11.49),.267,144)
 for i in range(22):
  a=i/22*math.tau;x=sin(a)*47;y=cos(a)*47
  g=goldstone('山黛','607369',.93)
  R.ball('远山',x,y,-6.73,U(11,21),U(11,19),U(11,19),g,(.08,.13,U(0,6.265)),19,12)
 # Loose ground cover, avoiding the walking strip.
 v=[];f=[]
 for k in range(17190):
  t=U(.2,13.89);x=U(-8,10)
  if abs(x-path(t))<wd(t)+U(-.221,.692):continue
  a=U(-pi,pi);h=U(.034,.173)
  leaf(v,f,V((x,-t,-.018)),V((.031*cos(a),.031*sin(a),h)),V((-.006*sin(a),.006*cos(a),.002)),V((.025*cos(a),.025*sin(a),-.018)),V((0,0,.011)))
 R.mesh('青芒',v,f,foliage[3])


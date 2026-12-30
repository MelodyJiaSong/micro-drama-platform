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
 def rip(u,v):return (115*u-57.5,-14.022-52*v,-.423+.007*sin(u*516+v*99)*cos(v*310)+.006*sin(v*433))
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
  wid=.612 if big else .349
  plant(x,y,U(.585,1.237)if big else U(.33,.531),wid,flowers[2] if i in (0,1,2,16)else flowers[0] if i%3 else flowers[3],523 if big else 252)
  if i in (1,5,9,12,14,16):
   R.ball('山石',x-.068,y+.071,.046,.248,.193,.267,M['base'],(.131,-.22,.795),N=9,K=5)
 R.group('background','边缘深林与远岸')
 for s in [-1,1]:
  for j in range(19):
   x=s*U(7.97,14.28);y=U(-13.59,2)
   plant(x,y,U(1.02,1.833),U(.807,1.548),random.choice([flowers[2],flowers[4],None,None]) if j%3==0 else None,441)
  for j in range(8):
   x=s*U(6.74,11.4);y=U(.72,6.71)
   plant(x,y,U(2.581,4.38),U(.827,1.726),None,342)
 R.group('tree','阔叶林 · 树干与背光冠层')
 def tree(x,y,height,radius,nt):
  def scalp(V0,V1,r,n):
   tip=V1-V0
   R.rod('枝干',V0,V1,r,wood,r*.718,N=10 if n>1 else 7)
   if n>0:
    for j in range(3 if n>1 else 2):
     a=U(0,math.tau);d=height*U(.124,.303)
     seg=V((d*cos(a),d*sin(a),d*U(.378,1.161)))+tip*.293
     scalp(V1,V1+seg,r*U(.369,.654),n-1)
   else:
    bins=[([],[])for _ in foliage]
    for i in range(nt):
     a=U(0,math.tau);r=U(0,1)**.51*height*.171
     s=V1+V((cos(a)*r,sin(a)*r,U(-.75,.96)))
     t=U(0,math.tau);l=U(.132,.299)if nt>205 else U(.189,.387)
     v=V((cos(t),sin(t),U(-.7,.6)))*l
     leaf(*random.choice(bins),s,v,V((-sin(t),cos(t),0))*l*.324,V((0,0,-.061)),V((0,0,.028)))
    for (v,f),m in zip(bins,foliage):
     if v:R.mesh('林叶',v,f,m)
  scalp(V((x,y,-.58)),V((x+U(-.721,.694),y+U(-.815,.431),.337*height)),radius,2)
 for s in [-1,1]:
  for x,y,h in [(6.917,.523,6.434),(8.221,-4.5,8.48),(8.54,3.504,6.31),(6.814,5.094,5.257),(10.714,-7,8.32),(12.648,-1.71,8.054),(11.64,-10.48,8.793),(8.42,-12.6,7.31),(8.27,-8.62,7.658),(7.33,1.58,7.447),(4.729,5.203,4.596),(9.72,2.797,6.45)]:
   tree(s*x,y,h,U(.187,.322),164 if x>7 else 244)
 # Distance beyond the framing frustum is an original wooded island, not an uncovered edge.
 R.group('forest','远岸 · 山光与竹林')
 B('殿周散水',0,35.5,-.198,107,71.92,.279,grass,.017)
 for s in [-1,1]:
  for j in range(8):
   tx=s*U(17.8,24.8);ty=U(1,27);ht=U(7.97,12.86)
   if R.state=="shuiyue_cut" and s>0 and ty>16:ty-=12
   tree(tx,ty,ht,.46,82)
 for j in range(7):
  tree(U(-13.8,16.4),U(42.7,48.28),U(13.7,16.2),.51,125)
 B('彼岸',0,-45.673,-.313,112,51.16,.559,grass)
 for i in range(11):tree(U(-14,16),U(-23,-21.7),U(6.76,11.49),.267,144)
 # Mixed deciduous trees grouped into separate meshes across the pond
 R.group('foothills','远岸 · 隔水山林')
 def groves(cx,cy,ex,ey,num,tall):
  bins=[([],[])for _ in foliage];bark=([],[])
  trunk=goldstone('老树皮','392F24',.816)
  def shaft(a,b,w0,w1):
   points,faces=bark;n=len(points);s=b-a
   q=s.to_track_quat('Z','Y')
   for i in range(7):
    t=i*2*pi/7;d=q@V((cos(t),sin(t),0))
    points.extend([a+w0*d,b+w1*d])
   for i in range(7):
    j=n+2*i;h=n+2*((i+1)%7)
    faces.append((j,h,h+1,j+1))
  def cluster(at,radius,n,sh):
   for i in range(n):
    a=U(0,2*pi);v=U(-1,1);r=radius*sqrt(1-v*v)*sqrt(U(.009,1))
    c=at+V((r*cos(a),r*sin(a),v*radius*.79))
    t=U(-1.07,1.07)+a
    l=U(.248,.523)
    leaf(*bins[max(0,min(6,int(U(-1,2)+sh+v)))],c,V((l*cos(t),l*sin(t),U(-.28,.237))),V((-.32*sin(t)*l,.32*cos(t)*l,.047)),V((.008,0,-.133)),V((0,0,.024)))
  for j in range(num):
   O=V((cx+U(-ex,ex),cy+U(-ey,ey),-.186))
   h=U(.51,1.421)*tall
   a=O+V((U(-.631,.747),U(-.661,.761),h*.438))
   b=O+V((U(-.953,1.079),U(-.863,.945),h*.85))
   r=h*.0265
   shaft(O,a,r*1.474,r);shaft(a,b,r,r*.397)
   for i in range(6):
    ang=(i+U(-.246,.27))*math.tau/6
    at=a.lerp(b,U(-.104,.64))
    top=at+V((cos(ang)*h*U(.146,.28),sin(ang)*h*U(.156,.29),h*U(.228,.492)))
    shaft(at,top,r*.472,.017)
    cluster(top,U(.136,.23)*h,166,U(1,4))
  for i,((v,f),m) in enumerate(zip(bins+[bark],foliage+[trunk])):
   R.mesh('远岸丛林'if i<7 else'林木',v,f,m,smooth=True)
 groves(1.4,-25.025,26.6,3.61,55,8.741)
 groves(1.4,-32,31,5,36,14.42)
 for x in [-14.361,15.968]:groves(x,-7.449,3.1,5.6,19,6.802)
 for j in range(51):plant(U(-12.3,15.6),U(-22.263,-20.6),U(1.11,3.464),U(.642,1.662),None,172)
 for side in [-1,1]:
  for j in range(18):
   plant(side*U(7.401,11.123),U(-12,1.6),U(1.156,3.249),U(1.121,1.874),None,264)
 # low crowns on the two outermost edge trees; retain an unbroken sightline to the gate
 for s in [-1,1]:
  tree(10.129*s,-6.419,6.036,.224,254)
  tree(8.382*s,-3.409,7.394,.235,279)
  tree(7.818*s,-2.307,7.047,.233,222)
  tree(7.839*s,1.126,8.272,.334,286)
 for i in range(22):
  a=i/22*math.tau;x=sin(a)*75;y=cos(a)*78
  g=goldstone('山黛','607369',.93)
  R.ball('远山',x,y,-7.33,U(18,31),U(18,33),U(16,24),g,(.08,.13,U(0,6.265)),19,12)
 # Loose ground cover, avoiding the walking strip.
 v=[];f=[]
 for k in range(44632):
  t=U(.2,13.89);x=U(-9,10)
  if abs(x-path(t))<wd(t)+U(-.221,.692):continue
  a=U(-pi,pi);h=U(.042,.151)
  leaf(v,f,V((x,-t,-.018)),V((.031*cos(a),.031*sin(a),h)),V((-.011*sin(a),.011*cos(a),.002)),V((.025*cos(a),.025*sin(a),-.018)),V((0,0,.011)))
 R.mesh('青芒',v,f,foliage[3])
 if R.state=='shuiyue_after':
  # Broad dry leaves on the entrance runner; they do not occlude foot contacts.
  R.group('aftermath','门口无人清扫 · 落叶')
  autumn=[mat('秋叶'+str(i),c,.791,style='leaf')for i,c in enumerate(['855634','C08C4E','D3AA53','A58047'])]
  random.seed(19007)
  for j in range(63):
   t=U(.38,9.7);x=path(t)+U(-1.22,1.18);y=-t;z=.037
   if j<17:
    x=U(-.824,.825);y=U(.621,3.362);z=.019
   tilt=U(0,6.28);c=random.choice(autumn);length=U(.082,.193);dx=cos(tilt)*length;dy=sin(tilt)*length
   def dry(u,h):
    w=(h-.5)*sin(pi*u)*.536
    return (x+dx*u-dy*w,y+dy*u+dx*w,z+.018*u**4+.009*abs(w)*4)
   a=R.sheet('落叶',dry,c,11,4,.002)
   if j==2:R.pin('毯边枯叶',a)
  for x,y in [(.577,-.7),(-.331,-1.08)]:
   R.rod('枯枝',(x,y,.036),(x+.14,y+.069,.036),.005,wood,.003,N=5)
 if R.state=='shuiyue_cut':
  R.zone('clearwell','05 · 清泉室与东甬道')
  R.group('horizon','窗外实景延伸 · 水天和岩岸')
  ocean=mat('外海','57828D',.246,.041,style='stone')
  def sea(u,v):
   return (11.51+76.839*u,4+72*v,.015-.416*u+.015*cos(271*v+419*u)+.027*sin(177*v)*sin(85*u))
  R.pin('海面',R.sheet('临海',sea,ocean,188,173))
  rock=goldstone('海隅岩','635F53',.74)
  for j in range(12):
   R.ball('海蚀石',U(19,33),U(15,21),U(-2.67,2.96),U(1.45,4.62),U(1.97,4.38),U(4,8),rock,(U(-.19,.118),U(-.167,.133),U(0,3.61)),13,11)
  for j in range(11):
   R.ball('海蚀石',U(21,33),U(39,47),U(-3.627,1.786),U(1.88,5.476),U(2.47,4.34),U(3,9),rock,(.1145,-.113,U(0,6.283)),12,9)


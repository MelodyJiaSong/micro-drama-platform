from peach import *
def coast(N):
 R=N.R;g=N.geo
 R.zone('island','15 · 登岛、林隙、山坳石径');R.group('landing','潮岸、南埠和渔舟',True)
 random.seed(74172);p=lambda u,v,z=0:place(15,u,v,z)
 seen=records('coast');cols=defaultdict(set);edge=[]
 for u,v in seen:cols[u].add(v)
 a=p(74,27);x,y=a.xy
 # Every shoreline vertex comes from the farthest successful southern step in the corresponding strip.
 heights={k:max((v for v in values if v<=29),default=26)for k,values in cols.items()}
 for k in range(46,126):
  top=heights.get(k,min(heights.values()))
  if k>81 and k in cols:top=max(cols[k])
  if k not in cols:top=12 if k<49 else 20
  if k in [73,74,75]:top=28
  point=p(k,top+.55)
  left=point.x-.3052;right=point.x+.3052;ey=point.y;back=p(k,-18).y
  g.face(N.lawn[1],(left,ey,-.024),(right,ey,-.024),(right,back,-.024),(left,back,-.024))
  g.face(N.grey[0],(left,ey,-.95),(right,ey,-.95),(right,ey,-.024),(left,ey,-.024))
  if k>46:
   g.face(N.grey[0],(left,ey,-.95),(left,ey,-.024),(left,last,-.024),(left,last,-.95))
  last=ey
  if abs(k-74)>2:
   for j in range(6):
    q=point+Vec((U(-.29,.29),U(-1.017,-.628),U(-.549,-.352)));r=U(.28,.651)
    edge.append((q,(r,r*U(.697,1.174),U(.329,.593))))
  for j in range(12):
   q=p(k+U(-.36,.33),U(-17,top))
   if abs(k-74)>2:N.grass(q.x,q.y,-.024,21,.26,U(.154,.364))
 g.flush('浅滩草地')
 R.group('pebble','退潮漂石')
 inside=[p(u,v)for u,v in seen if v>2]
 for q,r in edge:
  # A receding pocket beach must never project into a neighbouring playable strip.
  safe=min((q.xy-a.xy).length for a in inside if abs(q.x-a.x)<2.64)if any(abs(q.x-a.x)<2.64 for a in inside)else 4
  clamp=max(.067,min(1,(safe-.295)/(1.55*max(r[:2]))))
  g.rock(random.choice(N.grey),q,[v*clamp for v in r],12,8,.281)
 N.flush('潮石')
 R.group('jetty','有实木龙骨的十九板浮埠',True)
 R.block('木桥龙骨',x,y-2.472,-.254,2.157,4.205,.156,N.timber[0],.014)
 for k in range(19):
  zz=-.106-.007*k
  R.block('登岛原木',x,y-.564-k*.222,zz,2.24+U(-.04,.058),.217,.164,N.timber[k%4],.011,(0,0,U(-.004,.004)))
  for side in (-1,1):
   xx=x+side*1.081;yy=y-.564-k*.222
   if k in (6,12,18):
    R.rod('系缆桩',(xx,yy,-1.45),(xx,yy,.329),.079,N.wood[0],N=16)
    for j in range(4):R.rim('绞麻缆圈',xx,yy,.159+j*.013,.086,.007,'muslin',N=25,K=5)
   for pos in [.88,.63]:
    R.ball('木桥榫钉',x+side*pos,yy,zz+.083,.016,.016,.0032,N.wood[1],N=9,K=4)
   if not k:R.rod('栈桥横枋',(x+side*.727,y-.452,-.189),(x+side*.727,y-4.665,-.319),.081,N.wood[2],rect=True)
 R.group('boat','南埠系舟 · 橹、横座、舷和肋')
 bx=x+2.184;by=y-3.453
 def hull(u,v):
  t=(u-.5)*2;angle=v*pi
  return bx+.76*sin(angle-pi*.5)*(1-t*t*.985),by+t*2.498,-.204-.561*sin(angle)+.388*t**4
 R.sheet('实木舷',hull,N.timber[2],43,16,.04)
 for i in range(15):
  t=(i-7)/7
  R.block('舱板',bx,by+t*2.09,-.321+.183*t**4,1.332*(1-.728*t*t),.291,.041,N.timber[i%4],.008)
  if i%3==0:
   for j in range(9):g.rod(N.wood[0],hull(.5+t*.42,j/9),hull(.5+t*.42,(j+1)/9),.031,.031)
 for s in [-1,1]:
  R.block('横座',bx,by+s*.863,-.154,1.323,.335,.063,N.timber[1],.009)
  for j in range(32):g.rod(N.wood[1],hull(j/32,(s+1)/2),hull((j+1)/32,(s+1)/2),.032,.032)
 R.rod('木桨',(bx-.379,by-1.685,-.075),(bx+.44,by+.934,-.083),.031,N.wood[2],N=12)
 R.block('桨叶',bx+.536,by+1.212,-.085,.211,.628,.045,N.timber[2],.022,(0,0,-.308))
 for i in range(20):
  def line(t):return x+1.076+t*1.174,y-1.896+t*.372,.189-.14*sin(pi*t)-.047*t
  g.rod(R.M['muslin'],line(i/20),line((i+1)/20),.012,.012,8)
 g.flush('船肋与麻绳',True)
 R.group('groves','一线竹林与山坳西崖')
 # The original beach opens out eastward before the narrow, three-person forest passage.
 N.path([p(74,27),p(74,14),p(74,-17)],1.663,N.soil,-.029)
 g.flush('花径与落英 · 沙岸',True)
 for i in range(783):
  u=random.randint(49,121);v=random.randint(-16,16)
  if (u,v)in seen or abs(u-74)<2.21 or v>heights[u]-2:continue
  a=p(u+U(-.27,.27),v+U(-.22,.22))
  tip=a+Vec((U(-.33,.33),U(-.39,.39),U(3.983,7.1)))
  shade=random.choice(N.tree[:4]);rr=U(.041,.068)
  g.rod(shade,a-Vec((0,0,.121)),tip,rr,.019,9)
  for k in range(13):
   z=(k+.71)/14;pt=a.lerp(tip,z);g.rod(N.tree[3],pt,pt+Vec((0,0,.031)),rr*(1.061-.612*z),rr*(1.056-.612*z),9)
  for j in range(9):
   b=a.lerp(tip,U(.484,1));q=U(0,T);c=b+Vec((cos(q),sin(q),U(.21,.744)))*U(.48,1.073)
   g.rod(N.tree[1],b,c,.014,.005,5)
   for k in range(19):
    z=U(q-1.317,q+1.317);o=c.lerp(b,U(0,.82))
    N.leaves.leaf(random.choice(N.tree),o,Vec((.26*cos(z),.26*sin(z),U(-.159,.143))),U(.014,.029),.027)
 N.flush('竹枝与竹节')
 for i in range(86):
  u=random.randint(49,121);v=random.randint(-16,10)
  if abs(u-74)<4 or any((u+k,v+j) in seen for k in range(-1,2) for j in range(-1,2)):continue
  pt=p(u,v);N.woodlot(pt.x,pt.y,-.078,U(4.29,8.6),distant=True)
 N.flush('林涛')
 R.group('ravine','岩巷山径 · 连续断壁与溪谷')
 q=lambda u,v,z=0:place(16,u,v,z)
 start=q(117,94);end=q(116,2);reachable=records('cliff')
 R.block('坳底',start.x,(start.y+end.y)/2,-.565,16.74,end.y-start.y+.789,1.091,N.soil[0],.06)
 N.path([q(117,94),q(117,69),q(116,57),q(116,2)],1.401,N.soil,-.022)
 g.flush('花径与落英 · 山脚',True)
 for v in range(3,96):
  line=[u for u,t in reachable if abs(t-v)<3]
  if not line:continue
  for side in (-1,1):
   bound=min(line) if side<0 else max(line)
   for i in range(3):
    x0,y0,_=q(bound,v+U(-.431,.432));r=U(.72,1.782)
    xx=x0+side*(r*1.501+.414+U(.034,.397))
    top=U(2.531,4.284) if side<0 else U(.461,1.142)
    g.rock(random.choice(N.grey),(xx,y0,-.226),(r,U(.853,1.617),top),14,9,.251)
   if v%4==1:
    a=q(117+side*5.614,v)
    N.woodlot(a.x,a.y,-.131,U(3.83,7.603),distant=True)
   N.grass(x0+side*.591,y0,-.013,52,.298,U(.093,.393))
  if v%14==13:N.flush('峡谷壁与林木')
 N.flush('峡谷壁与林木')
 R.group('lowland','林外有坡 · 崖顶断续缓丘')
 for side in (-1,1):
  def hill(u,v):
   t=side*(4.609+u*18.38);x=start.x+t;y=start.y+(end.y-start.y)*v
   ht=(sin(pi*u)**.892)*(6.14+1.7*side+2.24*sin(13*v)+1.647*noise.fractal(Vec((x*.247,y*.197,1)),.79,2.011,5))
   return x,y,-.65+ht*min(1,v*11.07,(1-v)*7.872)
  R.sheet('柔丘',hill,N.lawn[0],94,248)
 print('地理修订完成',flush=True)

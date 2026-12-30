from habitat import *
def visible_cells():
 a=cells(119)
 # Tile 24 is empty black in the game. The walkable glitch west of the scenery
 # is recorded separately. Do not extend the island onto this absent artwork.
 return {q for q in islandwalk()if a[q]!=24 and a[q]!=23}
def orchard(N):
 R=N.R;g=N.geo;R.zone('forest','12 · 仙灵洞天与桃花九池');R.group('ponds','池岸、砾径和过桥踏面',True)
 random.seed(21572);a=cells(119);seen=visible_cells();starts=islandwalk()
 p=lambda u,v,z=0:place(17,u,v,z)
 soils=[];rocks=[];flowers=[];rim=[];trees=[];land=set()
 for (u,v),t in a.items():
  if (u,v) in seen:land.add((u,v));continue
  if t in (23,24) or (v<15 and u>=118)or(v>34 and 55<=u<=65):continue
  if t<12 and (u<34 or v<-23):continue
  land.add((u,v))
 for u,v in sorted(land):
  x,y,_=p(u,v);t=a[u,v]
  if (v<15 and u>=118) or (v>34 and 60<=u<=61):continue
  if t==231 and (u,v)not in seen:trees.append((u,v))
  if t in (10,11,9,5,25,26):
   tone=N.lawn[1];soils.append((x,y))
  elif t<12:tone=N.grey[1]
  elif 31<=t<=49:tone=N.lawn[0]
  elif 53<=t<=216 and (u,v)not in starts:tone=N.lawn[0];rocks.append((u,v))
  else:tone=N.lawn[1];flowers.append((x,y))
  # The path can be walked continuously on top of each slab. Centres are original grid coordinates.
  g.face(tone,(x-.3051,y-.3251,0),(x+.3051,y-.3251,0),(x+.3051,y+.3251,0),(x-.3051,y+.3251,0))
  for du,dv in dirs4:
   if (u+du,v+dv) in land:continue
   pos=Vec((x+du*.305,y-dv*.325,0));q=Vec((dv*.305,du*.325,0));low=Vec((0,0,.928))
   g.face(N.grey[2],pos-q-low,pos+q-low,pos+q,pos-q)
   rim.append((u,v,du,dv))
 g.flush('池岸地面')
 R.group('gully','天然池缘与花岗岸线',True)
 for u,v in rocks:
  x,y,_=p(u,v);d=U(.182,.392)
  g.rock(random.choice(N.grey),(x,y,-.091),(d*.782,d*.83,U(.155,.452)),11,7,.263)
 for u,v,du,dv in rim:
  if v<17 and u>=117 or v>32 and 55<=u<=65 or any((u+du+i,v+dv+j)in seen for i,j in ((0,0),(1,0),(-1,0),(0,1),(0,-1))):continue
  x,y,_=p(u+du*1.014,v+dv*1.014)
  for j in range(2):
   g.rock(random.choice(N.grey),(x+dv*U(-.26,.26),y+du*U(-.27,.27),-.201),(U(.24,.412),U(.21,.388),U(.256,.539)),11,7,.27)
  if random.random()<.36:N.grass(x-.4*du,y+.4*dv,0,34,.116,U(.087,.342))
 N.flush('岸石');R.group('garden','疏枝春桃与桃花砾路')
 for x,y in flowers:
  N.grass(x,y,.0,16,.298,U(.057,.182))
  for j in range(6):
   h=Vec((x+U(-.28,.28),y+U(-.29,.29),.004));g.face(random.choice(N.peach),h,h+Vec((.031,.01,.002)),h+Vec((-.016,.023,.004)))
 for x,y in soils:
  for j in range(10):
   g.rock(random.choice(N.grey),(x+U(-.232,.242),y+U(-.281,.286),-.024),(U(.06,.15),U(.054,.132),.045),6,3,.112)
 g.flush('花径与落英',True)
 for i,(u,v)in enumerate(trees):
  x,y,_=p(u,v);N.woodlot(x,y,0,U(3.737,5.01),True)
  if i%25==24:N.flush('山桃')
 N.flush('山桃')
 R.group('approach','进洞天的南侧窄桥',True)
 start=p(60.5,35.38);end=p(60.5,46.36)
 R.block('引桥',start.x,(start.y+end.y)/2,-.216,2.453,start.y-end.y+1.217,.46,'base',.006)
 for j in range(7):
  for side in [-1,1]:
   x=start.x+side*1.093;y=start.y-1.187*j
   R.block('栏望柱',x,y,.534,.198,.197,1.055,'wall',.014)
   R.ball('莲头',x,y,1.083,.149,.149,.147,'base',N=18,K=11)
   if j<6:
    R.block('石栏',x,y-.592,.474,.149,1.011,.756,'base',.015)
    R.block('石栏顶',x,y-.592,.861,.194,1.011,.097,'wall',.009)
 # Thin continuous stone backing is visible through the joints of the varied pavers.
 R.group('north','洞天北岸 · 石岸承重与交界',True)
 R.block('接埠长桥承层',3.54,-28.452,-.113,2.721,29.823,.233,'base',.006)
 R.block('接埠衬层',3.54,-44.149,-.122,6.79,3.389,.202,'base',.012)
 print('桃花溪',len(trees),len(land),len(seen),flush=True)
 stump(N)
def stump(N):
 R=N.R;g=N.geo;R.group('stump','岩池西岸 · 老根、小桩和青藤',True)
 def trunk(label,x,y,h,r):
  count=62
  def wood(u,v):
   t=T*u
   return x+r*cos(t)*(.888+.32*(1-v)**3+.06*sin(7*t)+.034*cos(19*t+v)+.023*sin(31*t-2*v)),y+r*sin(t)*(.917+.3*(1-v)**2+.067*cos(5*t)+.039*cos(19*t+v)+.018*sin(31*t-2*v)),v*(h+.054*sin(4*t)+.031*cos(9*t))-.021
  R.sheet(label,wood,N.bark,count,11,.017)
  def cross(u,v):
   ex,ey,ez=wood(v,1)
   return x+(ex-x)*u,y+(ey-y)*u,h-.023+u*(ez-h+.018)+.0035*sin(63*u)
  R.sheet('不平断面',cross,N.wood[1],17,count)
  for i in range(17):
   t=i/17*T+U(-.119,.115);root=Vec((x,y,.097));w=Vec((cos(t),sin(t),0))
   z=root+w*r*U(1.03,1.13)+Vec((0,0,U(.063,.166)))
   a=root+w*r*U(1.09,1.457);tip=root+w*r*U(1.243,1.671)-Vec((0,0,.102))
   g.rod(N.wood[i%3],root+w*r*.799+Vec((0,0,h*U(.38,.66))),z,r*.165,r*.232,11)
   g.rod(N.wood[i%3],z,a,r*.232,.064,9);g.rod(N.wood[i%3],a,tip,.064,.027,7)
  for i in range(14):
   t=U(0,T);old=Vec((x,y,h))
   for j in range(20):
    p=T*(i/14+.018*sin(j*.55));z=1-j*.049
    tip=Vec(wood(p/T,z));tip.xy+=(tip.xy-Vec((x,y)))*.047
    if j:g.rod(N.tree[1],tip,old,.007,.009,5)
    old=tip
    if j%2:N.leaves.leaf(random.choice(N.tree),tip,Vec((.085*cos(t+j),.093*sin(t+j),-.114)),.048)
 x,y,_=place(17,124.91,53.44);trunk('粗桩苍皮',x,y,.902,.526)
 x,y,_=place(17,124.55,55.99);trunk('搭衣小桩',x,y,.681,.373)
 N.flush('老根与常春藤')
 if R.state!='shuiyue_after':
  c=R.group('robe','初至沐浴池 · 月白衣与靛蓝披帛')
  c.hide_render=True;c.hide_viewport=True
  for j,(m0,w,ofs) in enumerate([('DDD9C9',.541,-.081),('273C62',.142,.238)]):
   m=mat('细麻衣'+str(j),m0,.81,style='linen')
   def cloth(u,v):
    dx=(u-.5)*w+ofs;dy=(v-.5)*1.496
    z=.724+.009*j+.025*sin(25*u+.7*v)+.012*cos(45*u-2*v)+.006*sin(69*u+2*v)
    if abs(dy)>.30:z-=(abs(dy)-.3)*1.11
    return x+dx+.033*sin(8*v),y+max(-.314,min(.314,dy))+(dy-.3*math.copysign(1,dy))*.14,z
   R.sheet('月白衣'if not j else '靛蓝披帛',cloth,m,33,47,.005)

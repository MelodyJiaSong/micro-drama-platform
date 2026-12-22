rec=json.loads((here.parent/'plan.json').read_text('utf8'))[here.name];s=rec['n'];sub=rec['sub'];T=1e5
fist={};FRAME=-1;states=[];cams=[]
fn=geom('01_Terrain');fx=geom('06_Particles');props=geom('03_Prop')
sea=(.25,.49,.59);rock=(.36,.45,.5);cold=(.55,.59,.58);sand=(.65,.63,.57);fern=(.16,.56,.358);rose=(.83,.34,.22);saffron=(.88,.56,.18);lime=(.38,.62,.125)
def pill(f,k,a,b,rad,col):
 ell(f,k,(a+b)/2,(rad,rad,(b-a).length*.56),col,axis(b-a))
def disc(f,k,p,w,d,c):
 f(k,'rod',c,p,I,(w,w,d))
def debris(p,dt,mode=0):
 if not 0<=dt<1.45:return
 rng=random.Random(971)
 for j in range(37):
  a=dt-rng.uniform(0,.13)
  if a<0:continue
  v=xyz(rng.uniform(-.7,1.95),rng.uniform(-1.9,1.9),rng.uniform(.1,3.7))
  q=p+a*v-Z*4.9*a*a
  if q.z<0:continue
  r=rng.uniform(.012,.083)*(1-smooth(.69,1.45,a))
  fx('chip'+str(j),'box' if mode==0 else 'ovoid', [rock,cold,clay][j%3] if not mode else [fern,lime,jade][j%3],q,rz(j+a*3)@ry(j+a*8),(r,r*.53,r*.69))
def actor(t,p,tilt,yaw,feet,aim,off,look=.05):
 R=rz(yaw)@ry(tilt)
 hero(t,p,R,feet,{-1:(aim-X*.049,X),1:(off-Y*.049,Y)},rz(look)@ry(-tilt*.45+.076),-X*.16)
 return fist[-1]
def pad(f,k,p,r):
 ell(f,k,p,(r,r,.09*r),fern)
 for z in range(9):
  v=rz(z*pi*2/9)@X
  link(f,k+'v'+str(z),p+Z*.087*r,p+v*r*.90+Z*.045*r,.012*r,(.44,.68,.43))
def effigy(n,pt,elapsed,level):
 f=geom('Statue'+str(n));dt=max(0,elapsed)
 disc(f,'footing',pt-Z*.07,.51,.23,rock)
 anchor=pt+Z*level
 def part(k,a,b,r,col,ix):
  dt1=max(0,dt-.025*ix)
  u=pt+(a+b)/2
  v=xyz(.33+.16*cos(ix),.42*sin(ix),.38+.23*sin(ix))
  z=u+v*dt1-Z*4.9*dt1**2
  z.z=max(r*.56,z.z)
  rot=ry(min(1.57,dt1*(2.2+.26*ix)))@rz(.371*ix*smooth(0,.55,dt1))
  if dt1>0:z.x+=.05
  if dt1>1.15:z.z-=1.8*smooth(1.15,1.85,dt1)
  f(k,'box',col,z,rot@axis(b-a),(r*1.74,r*1.84,(b-a).length))
 for side in (-1,1):
  part('leg'+str(side),xyz(0,.118*side,.026),xyz(0,.10*side,.81),.11,rock,side+1)
  part('arm'+str(side),xyz(0,.246*side,.87),xyz(0,.235*side,1.40),.092,rock,side+2)
 part('body',xyz(0,0,.73),xyz(0,0,1.38),.237,cold,4)
 part('head',xyz(0,0,1.34),xyz(0,0,1.64),.152,rock,5)
 part('crest',xyz(0,0,1.62),xyz(0,0,1.79),.09,cold,6)
 part('belt',xyz(0,0,.76),xyz(0,0,.92),.248,rock,7)
 debris(anchor,elapsed)
def landscape():
 rng=random.Random(9)
 for k in range(50):
  u=rng.uniform(-22,39);w=rng.uniform(1.3,4.)
  ell(fn,'rock'+str(k),xyz(u,rng.uniform(10,22),.8),(w,w,rng.uniform(1.6,8)),(.35,.474,.48))
 if s<34:return
 for j in range(31):
  x=j-12
  for z,y in enumerate((4.6,7.1,-4.7)):
   a=xyz(x,y+sin(x*.77)*.8,-.55);link(fn,'post%d_%d'%(j,z),a,a+Z*(1.39+.1*cos(j)),.21,rock)
   if z==0 or j%3==0:pad(fn,'leaf%d_%d'%(j,z),a-Y*1.2+Z*.55,.58)
 for j in (-1,1):
  a=xyz(16,j*2,-.6);link(fn,'exit'+str(j),a,a+Z*5.3,.49,cold)
  disc(fn,'exitCap'+str(j),a+Z*5.2,.68,.4,rock)
 q=xyz(6,5.6,0);disc(fn,'plinth',q,1.3,.84,rock);disc(fn,'plinth2',q+Z*.47,.96,.35,clay)
 link(fn,'robe',q+Z*.63,q+Z*3.23,(.91,.43),clay,'taper')
 ell(fn,'mercy',q+Z*3.5,(.4,.395,.52),clay)
 ell(fn,'crown',q+Z*3.98,(.22,.22,.27),clay)
 for j in (-1,1):pill(fn,'hands'+str(j),q+Z*3.05+X*j*.5,q+Z*2.16-Y*.65,.25,clay)
def pond(t):
 schedule={34:[(13.26,0,.98)],35:[(4.84,0,1.34),(10.12,5,1.31)],36:[(9.47,0,1.13),(12.37,3,1.20)],37:[(4.85,0,1.05)]}[s]
 hit,x,h=min(schedule,key=lambda row:abs(row[0]-t));a=t-hit
 u=smooth(7.35,12.4,t) if s==34 else smooth(.05,4.0,t)if s==35 else smooth(6.0,8.95,t)if s==36 else smooth(0,3.1,t)
 center=-3.35*(1-u)
 if len(schedule)>1:
  one,two=schedule[0][0],schedule[1][0]
  center+=schedule[1][1]*smooth(one+.63,two-.52,t)
 turn=(smooth(5.41,9.6,t)if s==35 else smooth(10.,11.95,t)if s==36 else 0)
 endbend= smooth(11.,14.68,t) if s==35 else 0
 center+=endbend*2.55
 drop=smooth(8.6,13,t)if s==37 else 0
 water=xyz(0,0,-.095-drop*.46);fn('water','box',sea,water-Z*.15,I,(95,85,.3))
 press=pulse(t,6.85,7.65,8.1,9.61)if s==34 else 0
 dip=-.06*press+.012*sin(t*3.77)+.021*sin(t*6)*press-.047*pulse(a,-.81,-.4,.03,.45)
 z=dip-.137*drop
 side=.75*sin(pi*turn)+1.7*endbend
 padpos=xyz(center,side,z)
 pad(fn,'rider',padpos,.877)
 if s==37:fn('bridge','box',cold,xyz(9,0,-.39),I,(16.4,1.86,.58))
 for j,(ht,px,hz)in enumerate(schedule):effigy(j,xyz(px+1.47,-.20,0),t-ht,hz)
 for j in range(7):
  x0=padpos.x-.92-.26*j
  for sign in [-1,1]:
   p0=xyz(x0,side+sign*(.25+j*.148),-.092)
   if drop<.3 and (0<u<1 or .01<turn<.99 or endbend>0):pill(fx,'wave'+str(j)+str(sign),p0,p0+xyz(-.28,.21*sign,0),.036,clay)
 foot=padpos+Z*.073
 feet={i:(foot+xyz(.23*i,.15*i,0),rz(.18*i+.62*endbend))for i in [-1,1]}
 load=pulse(a,-1.27,-.52,-.4,-.1);strike=pulse(a,-.41,.018,.125,.64)
 bob= .012*sin(t*3)
 p=foot+xyz(-.05*load+.123*strike+.089*press,0,.912-.073*load-.15*strike-.12*press-.108*endbend+bob)
 yaw=-.46*load+.36*strike+.52*endbend
 headturn=(-1.48*pulse(t,5.3,6.25,7.22,8.25)if s==36 else .22*sin(t*1.69))
 ready=xyz(.36,-.29,.16+.03*sin(t*2))
 aim=p+lerp(lerp(ready,xyz(-.14,-.36,.899),load),xyz(.605,-.2,h-.85),strike)
 off=p+xyz(.25-.55*strike,.34+.29*strike,.13+.22*load+.045*sin(t*3))
 grip=actor(t,p,.085+.19*strike,yaw,feet,aim,off,headturn)
 angle=.038+.109*sin(t*1.6)+1.42*load-.09*strike
 direction=xyz(cos(angle),0,sin(angle))
 head=grip+.441*direction
 link(props,'grip',grip-.122*direction,head,.032,ink)
 if s==37 and a>.091:
  dt=a-.091;head=xyz(1.17+.34*min(dt,1),-.21-.52*min(dt,1),max(-.055,1.10+.15*dt-4.9*dt*dt));angle=dt*4 if dt<.48 else 1.92
 props('metal','box',saffron,head,ry(-angle),(.205,.197,.306))
 if s==34 and t>13.6:
  pad(fn,'seedleaf',xyz(.78,-1.01,-.036),.33);ell(props,'seed',xyz(.78,-1.01,.079),(.095,.087,.105),clay)
 if s==36 and t>12.46:
  for j in range(5):props('talis'+str(j),'box',saffron,lerp(xyz(3.91,-.4+.178*j,.14+.35*pulse(t,12.46,12.95,13.14,13.78)),p+xyz(.035,.223,.143),smooth(14.64,15.73,t-.052*j)),rz(.1*j),(.32,.114,.023))
 focus=xyz(center+.48,side,1.0)
 c=focus+xyz(.85+sin(t*.51)*1.7,-4.36,1.06+.58*cos(.69*t));l=41.
 if s==34 and t<6.78:
  m=smooth(0,6.8,t);c=lerp(xyz(-10,-6,7.8),xyz(-6.6,-2.44,2.4),m);focus=lerp(xyz(2,2,.76),xyz(-1.85,.3,.75),m);l=31.
 elif s==34 and t<9.88:focus=foot+Z*.31;c=focus+xyz(1.2,-3.18,.75);l=48.
 elif s==34 and t>14.7:focus=xyz(.76,-.9,.079);c=focus+xyz(-.62,-2.27,1.42);l=47.
 elif s==36 and t<5.79:
  focus=xyz(6,5.6,2.1);c=xyz(3+t*.48,-3.2,1.85+.21*t);l=34.
 elif s==36 and t>13.33:focus=xyz(3.86,0,.25);c=focus+xyz(-.68,-1.81,1.84);l=48.
 elif s==37 and t>9.2:
  m=smooth(9.2,17.9,t);c=xyz(-3.4,-1.92+1.9*m,2.5+2.9*m);focus=xyz(3+7*m,0,1.1);l=31.+m*9
 elif s==37 and t>5.7:focus=xyz(1.19,-.19,.39);c=focus+xyz(.64,-3.05,.81);l=41.
 elif -.48<a<.48:focus=xyz(x+.76,-.20,1.07);c=focus+xyz(-.5,-3.32,.36);l=48.
 return p,c,focus,l
def trees():
 rng=random.Random(4)
 if s==33:
  fn('pool','box',sea,xyz(13.25,0,-.081),I,(17,21,.19))
  for j in range(24):
   a=xyz(5.7+j//5*2.21,-4.3+(j%5)*2.19+.31*sin(j),.076)
   if j%3==0:disc(fn,'pondpost'+str(j),a,.19,1.1,rock)
   else:pad(fn,'arrival'+str(j),a,.82)
 fn('earth','box',(.49,.46,.41),xyz(0,0,-.13),I,(70,45,.24))
 for j in range(32):
  x=rng.uniform(-8,19);y=rng.uniform(3.1,10);r=rng.uniform(.18,.58)
  if not j:x=-.9;y=.56;r=.46
  p=xyz(x,y,0)
  link(fn,'trunk'+str(j),p-Z*.5,p+Z*6,(r,r*.53),rock,'taper')
  for w in range(4):
   d=rz(w*pi*.5+.3)@X
   link(fn,'root'+str(j)+str(w),p+Z*.47,p+d*r*2.53-Z*.08,(r*.61,.04),rock,'taper')
  ell(fn,'canopy'+str(j),p+Z*5.8,(2.4,2.1,1.8),(.24,.45,.41))
 for j in range(52):
  x=rng.uniform(-4,16);y=rng.uniform(1.46,4);r=rng.uniform(.1,.54)
  ell(fn,'stone'+str(j),xyz(x,y,0),(r,.7*r,r*.66),sand)
def monster(k,p,t,r,lean,open):
 f=geom('Leaf'+str(k));col=lime if r<.5 else jade
 z=rz(.10*sin(t*1.55))@ry(lean)
 q=p+Z*r*.62
 ell(f,'bulb',q,(r*.76,r*.84,r*.59),ghost,z)
 for i in range(9):
  a=rz(i*.6981)@X
  b=z@(a*.88-Z*(.22+.127*cos(4*t-i)+open*.18))
  pill(f,'frond'+str(i),q+z@Z*r*.4,q+b*r,r*.246,col)
  link(f,'stalk'+str(i),q+b*r*.53,q+(a-Z*.78)*r*.74,.037,ink,'taper')
 for i in [-1,1]:
  if open>0:ell(f,'red'+str(i),q+z@xyz(-.706,i*.287,.015)*r,(r*.081,r*.09,r*.1*max(.05,open)),(1,.132,.043,1.),z)
  arc=q+z@xyz(0,.25*i,.41)*r
  for j in range(6):
   b=arc+z@xyz(-.08*cos(j),i*(.13-.043*j),.224-.066*j)*r
   link(f,'curl'+str(i)+str(j),arc,b,.053*(r+.27),col)
   arc=b
def fire(q,t,level):
 for n in range(13):
  a=n*.483+t*4.14;v=xyz(cos(a)*.237,sin(a)*.31,cos(a*2)*.09)
  ell(fx,'charge'+str(n),q+v*level,(.025*level,.025*level,.048*level),fu)
def forest(t):
 first=s==32
 if first:
  evade=pulse(t,12.34,13.49,17.6,19.93)
  step=smooth(19.77,20.94,t)
  load=pulse(t,19.13,20.78,20.86,21.34)
  strike=pulse(t,20.9,21.42,21.63,22.64)
  parry=hop=0
  heal=pulse(t,16.18,17.43,19.14,19.75)
  fling=pulse(t,5.8,6.53,6.64,7.44)
  draw=pulse(t,8.35,9.04,9.17,10.12)
  x=-.23*evade+.35*step
 else:
  evade=pulse(t,9.8,11.46,14,17.5)+pulse(t,19.45,20.62,24.24,25.75)
  step=smooth(25.,26.69,t)
  load=pulse(t,25.26,26.9,27.27,27.85)
  strike=pulse(t,27.2,27.84,28.3,29.44)
  parry=pulse(t,8,9.39,11,12.26)
  hop=pulse(t,17.1,17.77,18.18,18.85)
  heal=pulse(t,20.75,22.32,24.16,25.32)
  fling=draw=0
  x=.35-.54*evade+.16*step
 footx=(.35 if not first else 0)+step*(.16 if not first else .35)
 feet={i:(xyz(footx+i*.238,.158*i,.23*hop if i==1 else 0),rz(i*.241))for i in (-1,1)}
 if first:
  feet[1]=(xyz(.235+.365*smooth(19.8,20.41,t),.15,.156*pulse(t,19.77,20,20.13,20.4)),I)
  feet[-1]=(xyz(-.235+.342*smooth(20.37,20.79,t),-.164,.101*pulse(t,20.34,20.5,20.58,20.8)),rz(-.33))
 else:
  feet[-1]=(xyz(.11-.48*smooth(10.04,11.21,t)+.71*smooth(24.9,26,t),-.157,.115*(pulse(t,10,10.55,10.67,11.21)+pulse(t,24.89,25.38,25.57,26.07))),rz(-.41))
  feet[1]=(xyz(.59-.52*smooth(18,19.16,t)+.63*smooth(25.43,26.44,t),.155,.23*hop+.11*pulse(t,25.45,25.86,26.09,26.52)),I)
 p=xyz(x+.11*strike-.065*load,.108*evade,.898-.139*evade-.094*strike-.123*draw+.021*sin(t*3)-.05*parry)
 tilt=.083+.205*strike+.195*draw+.106*heal
 yaw= -.68*load+.53*strike+.86*evade-.16*parry-.18*fling
 idle=xyz(.32,-.3,.133+.061*sin(2.13*t))
 aim=lerp(idle,xyz(-.11,-.36,.792),load)
 aim=lerp(aim,xyz(.56,-.125,-.087),strike)
 aim=lerp(aim,xyz(.53,-.26,.276),parry)
 aim=lerp(aim,xyz(.19,.15,.086),draw)
 aim=lerp(aim,xyz(.59,-.24,.47),fling)
 off=lerp(xyz(.283,.328,.144+sin(2.05*t)*.065),xyz(.198,-.037,.36),heal)
 grip=actor(t,p,tilt,yaw,feet,p+aim,p+off,.058-.74*evade)
 if heal>0:fire(p+xyz(.268,-.079,.37),t,heal)
 if not first or t>9.05:
  angle=.32+.16*sin(1.66*t)+1.05*load-1.01*strike+.88*parry
  if first:angle-=1.77*(1-smooth(9.05,10.05,t))+.95*pulse(t,13.9,15.16,18.56,19.92)
  vec=xyz(cos(angle),0,sin(angle))
  link(props,'handle',grip-vec*.15,grip+vec*.09,.028,ink)
  link(props,'guard',grip+vec*.09-Y*.09,grip+vec*.09+Y*.09,.026,saffron)
  props('blade','box',silver,grip+vec*.45,ry(-angle),(.721,.035,.079))
 focus=xyz(.92,0,.892);c=focus+xyz(-1+2.36*sin(.55*t),-5.1,1.05+.86*cos(.71*t));l=42.
 apple=xyz(.83,-.64,.099)
 if first:
  if t<5.21:
   m=smooth(0,5.18,t);c=lerp(xyz(-4.26,-1.67,2.5),xyz(-1.95,-3.23,1.44),m);focus=lerp(xyz(.93,0,1.21),xyz(1.42,.12,.59),m);l=32+6*m
  elif t<5.91:focus=xyz(2.29,.03,.27);c=focus+xyz(-1.32,-1,.45);l=52
  elif 6.48<t<8.54:focus=xyz(1.19,0,1.04);c=focus+xyz(-.55,-3.47,.59);l=35
  elif 10.66<t<13.08:focus=apple;c=focus+xyz(-.26,-1.57,.34);l=47
  elif 16.29<t<20:focus=p+Z*.44;c=focus+xyz(1.51,-2.1,.35);l=48
  elif t>23.4:focus=xyz(1.96,.29,1.03);c=xyz(-1.3,-2.15,1.8);l=34
  leap=pulse(t,6.88,7.63,7.85,8.65)
  lunge=smooth(13.1,14.61,t);rtn=smooth(14.64,16.21,t)
  foe=xyz(2.29-.81*leap-2.51*lunge+2.4*rtn-.56*smooth(19.77,21.53,t),-.345*lunge+.12*rtn,.89*leap+1.19*sin(pi*smooth(13.11,15.79,t))+.32*smooth(20.91,21.5,t))
  if t<21.51:monster(1,foe,t,.376,.17*sin(t*3),smooth(5.26,5.59,t))
  if 6.43<t<8.36:
   for j in range(24):
    u=clamp((t-6.43-.013*j)/1.46)
    q=lerp(xyz(.48,-.25,1.37),xyz(2.33,.44*cos(j),.86+.43*sin(j*5)),u)+Z*(.28*sin(pi*u))
    ell(fx,'petal'+str(j),q,(.045,.023,.055),violet if j%3 else gold)
  debris(xyz(1.54,-.1,.59),t-21.44,1)
  if t>=10.45:
   dx=clamp(t-10.45,0,.6);v=xyz(.05+.78*smooth(10.45,12.53,t),-.3-.34*smooth(10.45,12.53,t),max(.1,.86-4.9*dx*dx)+(.07*abs(sin(17*dx))if dx>.39 and dx<.60 else 0))
   ell(props,'apple',v,(.1,)*3,rose)
 else:
  z=xyz(3.09,.15,0);fall=smooth(27.94,30.46,t)
  monster(2,z-X*.45*fall,t,.733,-fall*1.48,1)
  for i in [-1,1]:
   fly=pulse(t,18.91,20.16,20.63,22.31) if i==1 else 0
   monster(4+i,xyz(2.14+i*.26-(2.72*fly)+.45*smooth(25.35,26.91,t),i*(1.02+.63*smooth(25.3,26.91,t))-.45*fly,.1+.075*cos(t*4+i)+.62*sin(pi*fly)),t,.339,.21*sin(t*3+i),1)
  if t<6.79:ell(props,'apple',apple,(.1,)*3,rose)
  pinch=smooth(3.72,6.4,t);snap=pulse(t,6.73,9.65,10.52,12.5)
  f=geom('Vine');fling=pulse(t,16.74,17.73,18.42,19.52)
  endpt=lerp(xyz(2.91,-.61,.3),apple,pinch)
  endpt=lerp(endpt,xyz(.956,-.26,1.34),snap)
  endpt=lerp(endpt,xyz(-.56,.45,.15),fling)
  endpt=lerp(endpt,xyz(.04,-.18,.11),smooth(20,23.49,t))
  split=smooth(27.83,28.54,t)
  for lobe in range(2):
   last=None
   for j in range(15):
    v=(j/14+lobe)*.5
    q=lerp(endpt,z+xyz(-.29,-.31,.53),v)
    q+=Z*(sin(pi*v)*.18)+Y*.16*sin(pi*v)*sin(t*4+.96*j)*(1-snap)*(1-fling)
    q+=xyz(1.41*(lobe*2-1),.22,0)*split*(1-abs(2*v-1))
    if j:link(f,str(lobe)+'vine'+str(j),last,q,.047,jade)
    last=q
  if 6.73<t<7.47:debris(apple,t-6.73,1)
  if 27.83<t<29.14:debris(xyz(1.43,-.19,.47),t-27.83,1)
  if t<2.96:focus=xyz(1.6,0,.73);c=xyz(-2.91,-2.13,2.48);l=33
  elif t<8:focus=apple+X*.35;c=focus+xyz(.4,-2.43,.54);l=41
  elif 11.58<t<14.33 or 20.4<t<25.65:focus=p+Z*.44;c=focus+xyz(1.64,-2.34,.31);l=48
  elif 14.33<t<16.75:focus=xyz(2.63,0,.81);c=xyz(.57,.17,1.74);l=31
  elif 16.75<=t<19.51:focus=xyz(.4,0,.47);c=focus+xyz(1.04,-2.56,.15);l=38.
  elif 27.26<t<28.97:focus=xyz(1.43,-.2,.56);c=focus+xyz(.21,-2.69,1.42);l=38
  elif t>31:focus=xyz(7.83,0,.32);c=xyz(-1.3+1.55*(t-31),-.37,2.03+.41*(t-31));l=33.
 return p,c,focus,l
landscape()
if s<=33:trees()
for FRAME in range(end):
 t=FRAME/24;tape={}
 p,c,a,l=pond(t)if s>=34 else forest(t+(16.75 if sub==2 else 0.0))
 cams.append([*c,*a,l,0.,*p]);states.append(tape)
(here/'keys.json').write_text(json.dumps(list(objects)))


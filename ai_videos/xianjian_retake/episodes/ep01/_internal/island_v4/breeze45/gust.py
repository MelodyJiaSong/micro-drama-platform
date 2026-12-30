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
  if not j:x=-.9;y=1.02;r=.32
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
def ease(keys,t):
 a,z=keys[0]
 for b,w in keys[1:]:
  if t<b:return lerp(z,w,smooth(a,b,t))
  a,z=b,w
 return z
def vecs(keys,t):return ease([(a,xyz(*b))for a,b in keys],t)
def track(t):
 clock=t
 delta=clamp(t-23.31,0,4.5)
 t-=delta
 burst=pulse(delta,.98,1.59,1.78,2.42)
 braced=pulse(delta,1.28,2.09,2.7,3.86)
 flinch=pulse(delta,.47,1.05,1.37,1.95)
 foot={-1:xyz(-3.64,-.142,0),1:xyz(-3.35,.142,0)}
 steps=[(.34,.95,-1,-2.84,-.136),(1.04,1.65,1,-2.3,.144),(1.76,2.36,-1,-1.86,-.13),(2.4,3,1,-1.34,.146),(3.13,3.69,-1,-.94,-.147),(3.82,4.46,1,-.53,.144),(5.32,5.9,-1,-.19,-.17),(7.4,7.92,1,.17,.15),(10.28,10.7,-1,-.54,-.22),(11.53,11.93,1,-.04,.08),(12.1,12.48,-1,-.72,-.21),(14.04,14.43,1,.07,.20),(15.72,16.05,-1,.47,-.21),(16.22,16.66,1,.18,.19),(18.14,18.67,-1,.81,-.19),(19.06,19.6,1,1.19,.15),(20.9,21.4,-1,1.61,-.15),(21.66,22.16,1,1.99,.14),(24.6,24.97,-1,1.34,-.21),(25.05,25.44,1,1.71,.17),(26.25,26.66,-1,1.16,-.32),(27.25,27.65,1,1.54,.02),(29.34,29.71,-1,1.97,-.27),(29.91,30.34,1,1.58,.11),(31.67,32.07,1,1.31,.15),(32.33,32.8,-1,1.88,-.18),(33.35,33.85,1,2.12,.35),(34.35,34.7,-1,2.65,.03),(35.02,35.48,1,2.3,.37),(38.34,38.91,-1,2.69,-.3),(39.24,39.88,1,3.04,-.55),(40.05,40.64,-1,3.54,-.85),(40.82,41.45,1,4.04,-.58),(41.58,42.24,-1,4.5,-.75),(42.36,43.05,1,4.97,-.43)]
 lift=0
 for a,b,i,x,y in steps:
  u=smooth(a,b,t);z=sin(pi*u);lift+=z
  foot[i]=lerp(foot[i],xyz(x,y,0),u)+Z*.102*z
 for side,a0,b0,c0,d0 in [(-1,1.11,1.59,3.58,4.21),(1,1.61,2.21,3.13,3.64)]:
  u=pulse(delta,a0,b0,c0,d0)
  foot[side]+=xyz(-.54*u,.046*u,.114*sin(pi*u))
 feet={i:(v,rz(i*.23))for i,v in foot.items()}
 def wave(*times):return sum(pulse(t,*row)for row in times)
 wind=wave((14.98,15.64,15.71,16.12),(28.46,29.09,29.27,29.8),(33.38,34.2,34.28,34.84))
 cut=wave((15.78,16.12,16.43,17.65),(29.38,29.8,30.04,30.9),(34.42,34.84,35.18,36.64))
 defense=wave((10.39,10.92,11.57,12.72),(24.42,25.06,25.57,26.34))
 dodge=wave((11.54,12.15,12.42,13.64),(26,26.51,27.35,28.2),(31.22,31.89,32.54,33.38))
 guard=wave((7.36,8.76,17.06,18.43),(22.02,23.25,36.61,38.24))
 # Weight transfers precede contact, then the torso absorbs impact.
 recoil=wave((11.04,11.32,11.45,11.91),(25.1,25.33,25.39,25.88))
 launch=wave((15.16,15.65,15.71,16.13),(28.8,29.27,29.33,29.79),(33.72,34.26,34.35,34.78))
 x=(foot[-1].x+foot[1].x)*.5+.145*cut-.068*dodge-.088*recoil-.072*launch
 y=(foot[-1].y+foot[1].y)*.5+.026*sin(4*t)
 h=.917+.04*lift-.071*guard-.052*cut-.23*dodge-.054*recoil-.052*launch+.01*sin(t*3)
 p=xyz(x-.14*burst,y-.068*burst,h-.19*braced);tilt=-.41*burst+.39*braced+.082+.305*cut+.15*wind+.47*dodge+.059*defense-.196*recoil
 yaw=-.116-.54*wind+.69*cut+.28*defense+.065*sin(3.48*t)
 right=xyz(.126+.026*sin(4*t),-.296,.017+.04*sin(t*3))
 for vec,amt in [(xyz(.357,-.3,.29),guard),(xyz(.444,-.3,.435),defense),(xyz(.308,-.422,.157),dodge),(xyz(-.127,-.36,.8),wind),(xyz(.607,-.152,-.044),cut)]:right=lerp(right,vec,amt)
 left=xyz(.176-.062*sin(t*4),.266,.082+.12*guard)
 left=lerp(left,xyz(.38,.19,.447),wind+defense)
 left=lerp(left,xyz(-.242,.36,.292),cut+dodge)
 right=lerp(right,xyz(.27,-.221,.641),flinch)
 right=lerp(right,xyz(.41,-.32,.028),braced)
 left=lerp(left,xyz(.14,.13,.72),flinch)
 left=lerp(left,xyz(-.24,.37,.11),burst)
 grip=actor(clock,p,tilt,yaw,feet,p+right,p+left,.19*sin(t*2)-.25*dodge)
 def turn(base):
  return ease([(0,base),(7.36,base),(8.78,.52),(10.5,.43),(10.98,1.137),(11.52,1.31),(12.34,.17),(13.63,.32),(15.1,.42),(15.69,1.99),(16.01,-.17),(16.25,-.6),(17.61,-.18),(18.35,base),(22.05,base),(23.25,.51),(24.53,.51),(25.02,1.2),(25.54,1.44),(26.46,.22),(28.29,.35),(29.26,1.95),(29.72,-.19),(29.95,-.52),(30.8,.17),(31.73,.04),(33.39,.38),(34.28,2.03),(34.73,-.15),(34.98,-.57),(36.8,.29),(38.2,base)],t)
 angle=turn(-.595)+.04*sin(t*3)+1.17*flinch-1.17*braced
 V0=rz(.29*cut-.34*wind-.07)@ry(-angle)
 direction=V0@X
 link(props,'grip',grip-direction*.177,grip+direction*.112,.028,ink)
 link(props,'cross',grip+V0@xyz(.11,0,-.124),grip+V0@xyz(.11,0,.124),.023,saffron)
 ell(props,'pommel',grip-direction*.18,(.033,)*3,saffron)
 props('longsword','box',silver,grip+direction*.505,V0,(.792,.028,.066))
 link(props,'swordtip',grip+direction*.893,grip+direction*1.017,(.034,.001),silver,'taper')
 point=grip+direction*.726
 # Grounded opponents. Each impact is measured against the animated grip and blade.
 small=vecs([(0,(1.93,.21,0)),(8,(1.93,.21,0)),(10.21,(1.74,-.08,0)),(11.07,(.77,-.265,1.39)),(11.27,(.83,-.27,1.31)),(11.97,(1.84,.02,0)),(13.52,(1.76,.28,0)),(15.48,(1.74,.22,0)),(16.0,(1.36,-.064,.363)),(16.8,(2.55,.92,.12)),(17.08,(2.6,.94,0)),(18.3,(2.6,.94,0))],t)
 small=lerp(small,grip+direction*.486+xyz(.225,0,-.278),pulse(t,10.87,11.05,11.25,11.51))
 small=lerp(small,point+xyz(.18,.035,-.202),pulse(t,15.89,15.99,16.035,16.21))
 if t<18.72:
  k=smooth(17,18.65,t)
  monster(1,small,t,.403*(1-.84*k),-.21+1.8*k-.44*pulse(t,9,10.09,10.26,11.02)+.57*recoil,smooth(5.48,6.3,t))
  debris(xyz(1.37,-.18,.669),t-16.02,1)
 if t<9:
  for j in range(13):
   wt=t-.145*j
   if wt<0:continue
   b=clamp((wt-3.02)/2.33)
   z=xyz(1.09+.72*sin(j*3)+.127*wt-1.2*b,.447*cos(j)+.049*wt,max(.034,1.38-.213*wt)+.51*sin(pi*b))
   ell(fx,'leaf'+str(j),z,(.089,.031,.012),lime,rz(j+wt)@ry(wt*3))
 if t>=17.83:
  f=geom('Root')
  cycle=(FRAME+round(rec['offset']*24)-426)/24
  if 0<cycle<7.3:
   q=pulse(cycle,0,2.94,5.31,7.29)
   vortex=xyz(3.60-2.83*smooth(3.02,5.64,cycle),.08-.19*q,0.)
   for j in range(5):
    for ix in range(21):
     v=ix/20
     phi=1.2566*j+cycle*(5.4+.2*j)-v*8.2
     h=(.12+2.17*v)*q
     r=(.144+.461*v+.04*sin(6*cycle+v*8))*q
     a=vortex+xyz(cos(phi)*r,sin(phi)*r,h)
     if ix>0 and (ix+2*j)%7<5:link(f,'wind%d_%d'%(j,ix),last,a,(.005+.008*sin(pi*v))*q,(.44,.921,.958))
     last=a
   for i in range(64):
    phase=(cycle*(.28+(i%5)*.08)+.618*i)%1
    r=.28+1.36*(1-phase)**4+.42*phase
    ang=cycle*(4.5+.24*(i%7))+2.39*i
    r*=.82+.16*sin(i*4)
    u=vortex+xyz(cos(ang)*r,sin(ang)*r,.05+q*phase**1.8*2.47)
    ell(fx,'whorl'+str(i),u,(.077*q,.028*q,.012*q),[jade,lime,sand,cold][i%4],rz(ang+1.5)@ry(phase*4))
  if 1.48<delta<2.59:debris(xyz(1.26,-.35,.054),delta-1.48,1)
  center=xyz(3.86,.30+2.3*(1-smooth(19.15,21.83,t)),0)
  collapse=smooth(34.86,35.91,t)
  monster(2,center+xyz(.477,.48,0)*collapse+Z*.16*flinch,clock,.784-.32*collapse,-.4*flinch+.03+.06*sin(3*t)+1.22*collapse,smooth(21.62,22.36,t))
  for i in [-1,1]:
   tip=xyz(3.34,center.y+i*.98,.24)
   targets=[(19,tip),(22.4,tip),(23.68,(3.15,-.61,1.64)),(24.33,(3.28,-.49,1.94)),(25.16,(2.29,-.39,1.78)),(25.35,(2.32,-.27,1.87)),(26.22,(3.08,-.74,1.27)),(28.5,(3.01,-.68,.77)),(29.37,(2.94,-.25,.74)),(29.74,(2.82,-.3,.55)),(30.77,tip)]if i<0 else [(19,tip),(25,tip),(25.75,(3.48,.68,1.451)),(26.46,(1.57,.31,1.74)),(27,(1.11,-.45,1.77)),(28.47,tip),(30.4,tip),(31.21,(2.93,.74,1.52)),(31.97,(1.51,.01,1.77)),(32.51,(1.19,-.68,1.72)),(33.79,tip)]
   v=ease([(a,xyz(*b))for a,b in targets],t)
   if i<0:
    v=lerp(v,point,pulse(t,24.86,25.08,25.23,25.66))
    v=lerp(v,point,pulse(t,29.49,29.68,29.77,29.98))
   dead=smooth(29.76,30.61,t) if i<0 else collapse
   origin=center+xyz(-.12+.47*collapse,.39*i,.64-.43*collapse)
   v=lerp(v,origin+xyz(-.22,.3*i,-.19),dead)
   last=origin
   for j in range(1,18):
    u=j/17;z=lerp(origin,v,u)+xyz(-.2,i*.22,.34+.16*sin(6*t))*sin(pi*u)*(1-dead)
    link(f,'reed%d_%d'%(i,j),last,z,.057-.019*u,jade)
    last=z
   ell(f,'claw'+str(i),v,(.07,)*3,lime)
  debris(xyz(2.76,-.29,.727),t-29.708,1)
  debris(xyz(3.47,.15,.702),t-34.75,1)
 focus=xyz(.74+.52*x,-.028,.946);cam=focus+xyz(1.1*sin(.61*t),-5.02,.94+.62*cos(t*.91));lens=39.
 if t<4.5:
  focus=p+xyz(1.1,0,.19);cam=p+xyz(-2.84,-2.31,1.29+.54*cos(t*.65));lens=32
 elif t<6.37:focus=xyz(1.93,.15,.3);cam=focus+xyz(-1.45,-1.71,.36);lens=44
 elif t<8.29:focus=p+xyz(.082,-.198,.32);cam=focus+xyz(1.45,-1.47,.24);lens=44
 elif t<10.1:focus=xyz(1.32,.17,.39);cam=xyz(-.55,-1.59,1.05);lens=43
 elif t<13.64:focus=xyz(.68,-.12,1.0);cam=focus+xyz(-.38,-4.68,.78);lens=37
 elif t<17.83:focus=xyz(.92,.04,1.0);cam=focus+xyz(1.37-1.9*smooth(13.64,17.83,t),-4.59,.29);lens=36
 elif t<21:focus=p+xyz(.71,0,.18);cam=focus+xyz(.79,-4.61,.77);lens=38
 elif t<23.28:focus=xyz(3.36,.25,.61);cam=xyz(.12,-1.83,1.7);lens=36
 elif t<28.43:focus=xyz(2.58,0,1.05);cam=focus+xyz(1.22-1.82*smooth(23.28,28.43,t),-5.02,.79);lens=38
 elif t<30.75:focus=xyz(2.45,-.17,1.0);cam=focus+xyz(.31,-3.96,.417);lens=36
 elif t<36.97:focus=xyz(2.74,.04,.98);cam=focus+xyz(-1.11+2.1*smooth(31,36.91,t),-5.29,1.46-.97*smooth(31,36.91,t));lens=37
 else:focus=lerp(p+xyz(.66,0,.11),xyz(6.47,.02,.24),smooth(38,43.87,t));cam=p+xyz(-2.72,-2.08+1.3*smooth(37,44,t),1.22+1.08*smooth(37,44,t));lens=31
 if 22.75<clock<27.81:
  focus=xyz(2.26-.39*burst,-.07,1.014+.031*burst*sin(47*delta))
  cam=focus+xyz(-.72+.72*smooth(22.75,24.8,clock),-5.84,.77+.23*smooth(23,25,clock));lens=36.5
 # Keep the axis. Subtle camera recoil only at contact.
 for time in (11.06,16.01,25.12,34.76):
  a=t-time
  if 0<a<.44:
   cam+=xyz(.04,-.076,.063)*sin(15*a)*(1-a/.44)
 if 10.1<=t<13.64:cam.z+=.187;focus.z+=.174;lens=34
 if 13.64<t<17.83:lens=40
 if 28.43<t<30.75:lens=38
 if 30.75<t<36.97:lens=40
 if t<4.5:cam.z-=.55
 return p,cam,focus,lens
landscape()
s=33
trees()
for FRAME in range(end):
 f=FRAME+round(rec['offset']*24);tape={}
 t=next(aa+(bb-aa)*(f-i)/(j-i) for (i,aa),(j,bb) in zip(rec['knots'],rec['knots'][1:])if i<=f<j)
 p,c,a,l=track(t)
 cams.append([*c,*a,l,0.,*p]);states.append(tape)
(here/'keys.json').write_text(json.dumps(list(objects)))

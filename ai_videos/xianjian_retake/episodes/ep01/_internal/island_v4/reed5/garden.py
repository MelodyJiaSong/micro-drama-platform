def pond():
 rand=random.Random(73)
 # The only foreground land ends at x=0. Water stays 47 cm below it.
 frame(stone,'pool',xyz(27,0,-.585),(85,103,.23),(.154,.399,.469))
 for j in range(14):
  for i in range(-3,3):
   frame(stone,'deck%02d_%02d'%(j,i),xyz(-.52-1.04*j,i*.898+.449,-.482),(1.035,.891,.964),(.60,.675,.686)if (j+i)%3 else (.56,.629,.641))
 for i in [-1,1]:
  for j in range(10):
   x=-.248-.845*j
   frame(stone,'edge%d_%d'%(i,j),xyz(x-.17,i*2.68,-.32),(.839,.19,.92),(.44,.562,.59))
   if j%3==0:
    p=xyz(x-.17,i*2.68,.32);key='rail%d_%d'%(i,j)
    frame(stone,key,p,(.28,.28,.81),wool);frame(stone,key+'h',p+Z*.42,(.339,.339,.12),shade)
    stone(key+'s','knot',wool,p+Z*.57,I,(.168,.168,.28))
 # Low stone dividers, offset openings. No exit, mountain or statue in the reveal.
 for j in range(10):
  x=4.65+4.24*j;gap=(-1,1,-2,1,0,3,-1,2,0,-2)[j]
  for n in range(-9,10):
   if n in [gap,gap+1,gap-5,gap+6]:continue
   pos=xyz(x,2.13*n,-.14);name='bend%02d_%02d'%(j,n)
   frame(stone,name,pos,(.48,2.118,.95),(.40,.528,.567))
   frame(stone,name+'rim',pos+Z*.511,(.59,2.122,.09),wool)
   if (n+j)%2==0:
    frame(stone,name+'post',pos+Y+Z*.29,(.514,.523,1.051),(.44,.57,.592))
    frame(stone,name+'cap',pos+Y+Z*.852,(.61,.64,.131),wool)
   if (n+j)%4==0:
    frame(stone,name+'lane',pos+X*2.12-Y,(4.19,.375,.978),(.436,.558,.569))
    frame(stone,name+'laneH',pos+X*2.12-Y+Z*.519,(4.19,.437,.076),wool)
 for j in range(22):
  for n in range(-8,9):
   if j%2==0 and j>1 and n>2 and rand.random()<.32:continue
   x=1.14+j*2.118
   p=xyz(x+rand.uniform(-.154,.154),n*2.127+rand.uniform(-.284,.28),-.39)
   if j==0 and n==0:p=xyz(1.07,0,-.38)
   r=rand.uniform(.49,.845)
   if n==0 and j<2:r=.9
   key='pad%02d_%02d'%(j,n);tilt=rz(2*pi*rand.random())@ry(rand.uniform(-.037,.037))
   stone(key,'lotus',[(.238,.516,.406),(.292,.539,.418),(.164,.427,.35)][(n+j)%3],p,tilt,(r,r,.12))
   if j<5 and abs(n)<=4:
    for k in range(9):
     h=tilt@rz(k*2*pi/9)@X
     link(stone,key+'line'+str(k),p+Z*.053,p+Z*.07+h*r*.92,.009,(.403,.623,.476),'taper')
   if rand.random()<.27 or (j==0 and abs(n)==1):
    stem=p+Y*.61;tip=stem+Z*rand.uniform(.5,.98)
    link(stone,key+'stem',stem,tip,.035,rush)
    for q in range(7):tuft(key+'lot'+str(q),stone,tip,rz(q*2*pi/7)@xyz(.13,0,.17),.245,.109,(.935,.754,.709))
 for i in range(53):
  x=rand.uniform(14,54);y=rand.choice([-1,1])*rand.uniform(19,27)
  h=rand.uniform(2.5,5.)
  p=xyz(x,y,0)
  link(stone,'forest'+str(i),p,p+Z*h,.37,bark,'palm');ell(stone,'top'+str(i),p+Z*h,(2.6,2.4,1.4),moss)
def boss(t):
 active=take=='b'
 if active:
  rise=smooth(.37,1.688,t);open0=.24*pulse(t,1.44,2.,2.52,3.0)+.29*pulse(t,3.4,3.82,4.28,4.55)+.14*pulse(t,10.33,10.64,11.39,12.14)
  recoil=.10*pulse(t,9.428,9.603,9.65,9.96);q=xyz(8.573-.272*rise+recoil,.072,.855+.063*rise+recoil*.14)
  r=.919;R=ry(-.07+.13*rise+recoil*1.54);fall=0
 else:
  rise=1;burst=pulse(t,.53,2.87,5.8,7.15)
  spent=pulse(t,6.14,7.49,12.55,13.33)
  fall=smooth(12.597,13.616,t)
  open0=.89*burst+.97*spent+.047*sin(t*13)*spent
  recoil=.18*pulse(t,3.15,3.41,3.49,4.05)+.14*pulse(t,4.34,4.59,4.72,5.4)
  q=xyz(8.301+recoil+.884*fall,.072,.918+.104*burst+.254*spent-.618*fall)
  r=.919-.609*fall;R=ry(.06+recoil-.15*burst-.21*spent+.76*fall)
 q.z+=.023*sin(4*t)
 target('boss',q,R,r,open0,fall,True)
 if take=='c':
  # Exposed prop root comes out below the opened armour.
  p=xyz(8.30-.252*spent,-.144,.04)
  if t>12.622:p+=xyz(.57,0,.12)*fall
  link(linkage,'root',p,q+xyz(-.29,-.16,-.10),.147,(.81,.47,.157),'taper')
  if spent>.001:
   ell(linkage,'budWeak',lerp(p,q+xyz(-.29,-.16,-.10),.346),(.184*spent,.157*spent,.135*spent),gold)
  if fall>.05:ell(linkage,'offcut',xyz(7.97,-.167,.068),(.149,.14,.09),bronze)
 return q
def lash(code,base,end,ext=.0,lift=.0,r=.057):
 prev=base
 for n in range(20):
  f=(n+1)/20
  b=lerp(base,end,f)+xyz(0,ext*sin(2*pi*f+t*2.7),lift*sin(pi*f))*sin(pi*f)
  link(linkage,code+str(n),prev,b,r*(1.13-.236*f),(.667,.376,.139)if code!='secondary'else (.384,.27,.113),'taper')
  if n%3==1:ell(linkage,code+'knot'+str(n),b,(r*1.23,)*3,brass)
  prev=b
def tether(t,q,p,grip,d,joints,probe_head):
 # Upper feint, snaring sweeper, taut section, recoil. No point passes through the actor's legs.
 basal=q+xyz(-.48,-.16,-.34);ca=V(joints[1][:3])+Z*.151
 # A pair of independent counterbeats, each vine stops at the sword.
 for code,start,hit,end,along,curve in [('snap',.794,1.346,1.8,.397,-.5),('flick',2.989,3.525,3.941,.453,.38)]:
  if start<t<end:
   f=pulse(t,start,hit,hit+.08,end)
   lash(code,basal,lerp(basal,grip+d*along,f),curve*(1-f),.07+.46*(1-f),.067)
 if 1.76<t<3.60:
  g=pulse(t,1.76,2.619,2.926,3.59)
  v=lerp(basal,xyz(.39,.154,1.524),g)+Y*(.39*sin((t-2.619)*7)*g)
  lash('secondary',basal,v,.36*(1-g),.45*(1-g),.06)
 if 3.441<t<7.19:
  f=smooth(3.441,4.075,t);anchor=ca+xyz(.091,-.057,.012)
  v=lerp(basal,anchor,f)
  if 6.575<=t<6.841:link(linkage,'stump',anchor,lerp(xyz(3.245,-.061,.262),anchor,smooth(6.575,6.841,t)),.043,brass)
  if t>=6.575:v=lerp(xyz(3.245,-.061,.262),basal,smooth(6.575,7.19,t))
  lash('snare',basal,v,.21*(1-f)+.05,.281*(1-f)+.024,.057)
  if 4.04<t<6.905:
   count=smooth(4.04,4.256,t)*(1-smooth(6.575,6.905,t))
   for j in range(19):
    def loop(x):return ca+xyz(.137*cos(x*2.54*pi),-.134*sin(x*2.54*pi),.143*x)
    link(linkage,'loop'+str(j),loop(j/19),loop((j+1)/19),.043*count,brass)
 if 10.22<t<11.286:
  f=pulse(t,10.22,10.882,10.966,11.286)
  spot=grip+d*.302
  lash('reply',basal,lerp(basal,spot,f),-.51*(1-f),.26+.32*(1-f),.073)
 # Counterwhip passes below the high guard and catches the exposed ribs once.
 if 10.935<t<11.95:
  g=pulse(t,10.935,11.29,11.357,11.95)
  target=lerp(p,V(probe_head),.428)+xyz(.112,-.075,0)
  strike=q+xyz(-.35,-.39,-.53)
  lash('rib',strike,lerp(strike,target,g),-.76*(1-g),-.17*(1-g),.082)
 return ca
def small(t,p,grip,d):

 first=grip+d*.427+xyz(.265,.02,.003)
 last=grip+d*.70+xyz(.12,.0,-.009)
 def hop(a,b,lo,hi,h):
  f=(t-a)/(b-a)
  return lerp(lo,hi,f)+Z*4*h*f*(1-f)
 # The lower lane scout hits steel and springs back. Its second leap meets a thrust.
 if t<7.105:
  q=Vt(t,[(0,5.02,-.82,.354),(1.81,4.721,-.607,.414),(2.31,4.636,-.54,.375),(2.74,4.31,-.49,.463),(3.145,3.831,-.364,.261)])
  if 3.145<=t<3.875:q=hop(3.145,3.875,xyz(3.831,-.364,.261),xyz(1.053,-.171,1.524),.481)
  if 3.875<=t<4.71:q=hop(3.875,4.71,xyz(1.053,-.171,1.524),xyz(3.352,-.42,.34),.34)
  q=lerp(q,first,pulse(t,3.718,3.872,3.918,4.03))
  if t>=4.71:q=Vt(t,[(4.71,3.352,-.42,.34),(4.844,3.489,-.42,.225),(5.067,3.419,-.38,.388),(5.209,3.338,-.32,.21)])
  if 5.209<=t<5.81:q=hop(5.209,5.81,xyz(3.338,-.32,.21),xyz(1.368,-.124,1.013),.294)
  if t>=5.81:q=Vt(t,[(5.81,1.368,-.124,1.013),(6.08,2.106,-.65,.88),(6.394,2.827,-1.135,.183),(6.64,2.948,-1.237,.081),(7.105,2.988,-1.263,.034)])
  q=lerp(q,grip+d*.861+xyz(.058,0,0),pulse(t,5.605,5.782,5.851,5.99))
  fall=smooth(5.807,6.676,t)
  r=.361-.291*fall-.087*pulse(t,2.81,3.03,3.16,3.46)-.065*pulse(t,4.92,5.17,5.19,5.32)-.063*smooth(6.67,7.105,t)
  m=ry(-.18*pulse(t,1.29,1.74,3.085,3.44)+.95*pulse(t,3.74,4.34,4.432,4.76)+1.45*fall)
  target('front',q,m,r,.27*pulse(t,1.45,1.86,2.51,2.96),fall)
  near=q
 # Second scout waits on the far side of the clearing. It follows the first at ground level.
 q=Vt(t,[(0,7.41,.964,.372),(1.58,7.178,1.264,.341),(2.22,6.951,1.351,.518),(2.76,6.711,1.41,.347),(4.381,6.34,1.55,.354),(5.439,5.933,1.344,.355),(6.129,5.317,1.245,.318),(6.531,4.74,.818,.466),(7.016,4.239,.335,.331),(7.255,4.054,.234,.22),(7.358,4.022,.197,.289),(8.925,1.91,-.153,.368),(9.225,1.974,-.243,.437),(9.8,2.761,-.332,.18),(10.34,2.83,-.348,.085)])
 if 7.358<=t<8.11:q=hop(7.358,8.11,xyz(4.022,.197,.289),xyz(.092,-.299,.274),.56)
 if 8.11<=t<8.925:q=Vt(t,[(8.11,.092,-.299,.274),(8.19,.064,-.315,.244),(8.32,.109,-.313,.21),(8.56,.793,-.298,.55),(8.78,1.51,-.234,.338),(8.925,1.91,-.153,.368)])
 q=lerp(q,last,pulse(t,9.03,9.206,9.24,9.43))
 fall=smooth(9.22,9.98,t)
 r=.348-.256*fall-.09*pulse(t,2.51,3.079,3.215,3.4)-.099*pulse(t,7.01,7.23,7.34,7.46)
 m=ry(-.18*pulse(t,1.29,1.74,3.085,3.44)+.95*pulse(t,3.74,4.34,4.432,4.76)+1.25*fall)
 m=rz(pi*pulse(t,7.99,8.372,8.739,9.07))@m
 if t<10.78:target('flank',q,m,max(.005,r-.089*smooth(10.25,10.78,t)),.31*pulse(t,5.661,6.342,6.852,7.11),fall)
 global farScout
 farScout=list(q)if t<10.78 else None
 if t<7.105:return near
 return q


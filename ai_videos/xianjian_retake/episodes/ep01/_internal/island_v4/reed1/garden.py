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
def stem(t):
 if take!='c':t=0
 # One pinned bough. Its splintered end and the fork touching the leaf stay the same length.
 hinge=xyz(7.82,1.24,3.23)
 angle=.36-.43*pulse(t,4.7,6.38,6.49,7.08)+.378*smooth(6.53,7.357,t)
 if t>=7.367:angle+=.041*sin((t-7.367)*21)*exp(-5*(t-7.36))
 if t>12.597:angle+=.51*smooth(12.646,13.39,t)
 D=norm(xyz(-.837,-.547,0));direction=cos(angle)*D-Z*sin(angle)
 end=hinge+direction*2.819
 link(linkage,'fork',hinge,end,.146,(.517,.303,.173),'taper')
 for j in [-1,1]:
  a=lerp(hinge,end,.68)
  b=end+xyz(-.151,.335*j,-.161)
  link(linkage,'hook'+str(j),a,b,.086,(.575,.382,.217),'taper')
 return end
def boss(t):
 active=take=='b'
 if active:
  rise=smooth(.37,1.688,t);open0=.24*pulse(t,1.44,2.,2.52,3.0)+.29*pulse(t,3.4,3.82,4.28,4.55)+.14*pulse(t,10.33,10.64,11.39,12.14)
  recoil=.10*pulse(t,9.428,9.603,9.65,9.96);q=xyz(6.813-.272*rise+recoil,.072,.855+.063*rise+recoil*.14)
  r=.919;R=ry(-.07+.13*rise+recoil*1.54);fall=0
 else:
  rise=1;burst=pulse(t,.53,2.87,5.8,7.15)
  wedge=pulse(t,7.08,7.335,12.5,13.33)
  fall=smooth(12.597,13.616,t)
  open0=.86*burst+.7*wedge+.12*sin(t*21)*wedge
  recoil=.18*pulse(t,3.15,3.41,3.49,4.05)+.14*pulse(t,4.34,4.59,4.72,5.4)
  q=xyz(6.541+recoil+.884*fall,.072,.918+.104*burst+.223*wedge-.618*fall)
  r=.919-.609*fall;R=ry(.06+recoil-.15*burst+.22*wedge+.76*fall)
 q.z+=.023*sin(4*t)
 target('boss',q,R,r,open0,fall,True)
 if take=='c':
  # Exposed prop root comes out below the opened armour.
  p=xyz(6.288,-.144,.04)
  if t>12.622:p+=xyz(.57,0,.12)*fall
  link(linkage,'root',p,q+xyz(-.29,-.16,-.10),.147,(.81,.47,.157),'taper')
  if fall>.05:ell(linkage,'offcut',xyz(6.21,-.167,.068),(.149,.14,.09),bronze)
 return q
def lash(code,base,end,ext=.0,lift=.0,r=.057):
 prev=base
 for n in range(20):
  f=(n+1)/20
  b=lerp(base,end,f)+xyz(0,ext*sin(2*pi*f+t*2.7),lift*sin(pi*f))*sin(pi*f)
  link(linkage,code+str(n),prev,b,r*(1.13-.236*f),(.667,.376,.139)if code!='secondary'else (.384,.27,.113),'taper')
  if n%3==1:ell(linkage,code+'knot'+str(n),b,(r*1.23,)*3,brass)
  prev=b
def tether(t,q,p,grip,d,joints):
 # Upper feint, snaring sweeper, taut section, recoil. No point passes through the actor's legs.
 basal=q+xyz(-.48,-.16,-.34);ca=V(joints[1][:3])+Z*.151
 if 1.76<t<3.8:
  g=pulse(t,1.76,2.619,2.95,3.8)
  v=lerp(basal,xyz(.39,-.046,1.398),g)+Y*(.53*sin((t-2.619)*7)*g)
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
 if 10.22<t<11.607:
  f=pulse(t,10.22,10.882,10.966,11.607)
  spot=grip+d*.302
  lash('reply',basal,lerp(basal,spot,f),-.51*(1-f),.26+.32*(1-f),.073)
 return ca
def small(t,p,grip,d):
 q=Vt(t,[(0,3.61,-.068,.318),(1.41,3.435,-.134,.378),(1.99,3.27,-.127,.51),(2.463,3.08,-.134,.38),(3.064,2.973,-.15,.242),(3.223,2.927,-.167,.28),(3.91,.994,-.181,1.34),(4.61,2.462,-.13,.328),(4.801,2.53,-.16,.232),(5.024,2.594,-.191,.411),(5.349,2.719,-.188,.322),(6.512,2.674,-.176,.371),(7.207,2.502,-.121,.266),(8.219,1.294,-.20,.28),(8.331,1.264,-.203,.211),(8.57,1.366,-.19,.367),(8.898,1.868,-.155,.347),(9.225,1.974,-.243,.437),(9.8,2.761,-.332,.18),(10.34,2.83,-.348,.085)])
 def flight(a,b,lo,hi):
  f=(t-a)/(b-a)
  return lerp(lo,hi,f)+Z*4.905*(t-a)*(b-t)
 first=grip+d*.427+xyz(.265,.02,.003)
 last=grip+d*.70+xyz(.12,.0,-.009)
 if 3.223<=t<3.875:q=flight(3.223,3.875,xyz(2.927,-.167,.28),xyz(1.053,-.171,1.524))
 if 3.875<=t<4.61:q=flight(3.875,4.61,xyz(1.053,-.171,1.524),xyz(2.462,-.13,.328))
 q=lerp(q,first,pulse(t,3.718,3.872,3.918,4.03))
 if 7.358<t<8.11:q=flight(7.358,8.11,xyz(2.49,-.126,.267),xyz(.092,-.299,.274))
 if 8.11<=t<8.925:q=Vt(t,[(8.11,.092,-.299,.274),(8.19,.064,-.315,.244),(8.32,.109,-.313,.21),(8.56,.793,-.298,.55),(8.78,1.51,-.234,.338),(8.925,1.91,-.153,.368)])
 q=lerp(q,last,pulse(t,9.03,9.206,9.24,9.43))
 fall=smooth(9.22,9.98,t)
 r=.348-.256*fall-.09*pulse(t,2.51,3.079,3.215,3.4)-.099*pulse(t,7.01,7.23,7.34,7.46)
 m=ry(-.18*pulse(t,1.29,1.74,3.085,3.44)+.95*pulse(t,3.74,4.34,4.432,4.76)+1.25*fall)
 m=rz(pi*pulse(t,7.99,8.372,8.739,9.07))@m
 target('scout',q,m,r,.27*pulse(t,1.45,1.86,2.51,2.96),fall)
 return q


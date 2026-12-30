# Coordinates in metres. A faceless stunt proxy and two botanical training targets.
FRAME=-1; states=[];cams=[];probe=[];over=[];T=1e6
rec=json.loads((here.parent/'plan.json').read_text('utf8'))[here.name]
land=geom('Ground');wood=geom('Grove');fig=geom('Stunt');tool=geom('Single blade');bud=geom('Leaf');linkage=geom('Tethers');stone=geom('Basin')
rad=pi/180
def flow(t,r):
 if t<=r[0][0]:return r[0][1:]
 for i,(a,*u) in enumerate(r[:-1]):
  b,*v=r[i+1]
  if t<=b:
   x=(t-a)/(b-a);l,*w=r[max(0,i-1)];h,*z=r[min(len(r)-1,i+2)]
   def slope(a,b):return 0. if a*b<=0 else 2*a*b/(a+b)
   result=[]
   for j,k in enumerate(v):
    d=(k-u[j])/(b-a)
    m=slope((u[j]-w[j])/max(.00001,a-l),d)if i else 0
    n=slope(d,(z[j]-k)/max(.00001,h-b)) if i<len(r)-2 else 0
    result.append(lerp(u[j],k,x*x*(3-2*x))+x*(1-x)*(b-a)*((1-x)*m-x*n))
   return result
 return r[-1][1:]
def Vt(t,keys):return V(flow(t,keys))
def arc(t,x,y,u,v):return lerp(x,y,smooth(u,v,t))
def frame(fn,key,p,s,c,r=I):fn(key,'box',c,p,r,s)
def tuft(name,fn,p,d,l,w,clr,up=Z):
 u=norm(d);side=norm(up.cross(d))
 if not side.length:side=Y
 r=M((u,side,u.cross(side))).transposed()
 fn(name,'sheet',clr,p,r,(l,w,w))
v=[];faces=[]
for i in range(8):
 f=i/7;w=.023+sin(pi*f)**.78
 for j in range(5):
  y=(j-2)/2
  v.append((f,y*w,.4*sin(pi*f)-.18*y*y*w-.22*f))
  if j and i:
   a=i*5+j;faces.append((a-6,a-1,a,a-5))
addmesh('sheet',v,faces,False)
revolve('leafBlock',[(-.53,.15,.11),(-.31,.86,.19),(.08,1,.29),(.36,.69,.226),(.55,.018,.015)],9)
revolve('knot',[(-.48,.57,.6),(-.23,.97,1),(.18,.94,.91),(.33,.72,.74),(.47,.46,.52)],10,False)
revolve('palm',[(-.5,.86,.89),(-.13,.82,.85),(.31,.78,.77),(.5,.59,.66)],10,False)
revolve('back',[(-.195,.03,.07),(-.148,.084,.144),(-.032,.097,.155),(.098,.080,.123),(.156,.045,.069)],14)
revolve('steel',[(.072,.031,.014),(.157,.034,.015),(.60,.033,.012),(.81,.028,.011),(.912,.0001,.0001)],6,False)
teal=(.039,.235,.264);clay=(.955,.971,.99);linen=(.78,.844,.876);shade=(.193,.299,.361)
gold=(.91,.55,.167);brass=(.51,.29,.15);bronze=(.29,.275,.174);bark=(.255,.329,.336);soil=(.47,.527,.530);dark=(.11,.185,.197)
bowl=(.215,.525,.53);rush=(.149,.412,.366);moss=(.28,.447,.389);wool=(.64,.717,.733)
def human(t,legs,arm,foot,mode=0):
 x,y,z,tilt,spin0,look=flow(t,legs)
 if take=='z':
  u=pulse(t,3.852,4.56,8.23,9.614)
  x-=.242*u+.334*smooth(11.62,12.32,t);y-=.095*u
 if take=='b':
  b0=pulse(t,8.28,9.24,9.68,10.73)
  x-=.358*b0
  shock=pulse(t,11.302,11.481,11.515,11.945)
  tilt+=9*pulse(t,1.103,1.32,1.39,1.557)-9*pulse(t,1.36,1.52,1.61,1.849)-21*shock
  spin0-=19*shock
  look-=21*shock
  z-=.075*shock
 x+=approach(t)
 left,right=foot
 # Translate each support at touchdown, and keep it planted through push off.
 if take=='b':
  def fix(points):
   ret=[]
   for j,r in enumerate(points):
    time,loc,*other=r;dx=approach(time)
    if ret and points[j-1][1:5]==r[1:5]:dx=ret[-1][1]-loc
    ret.append((time,loc+dx,*other))
   return ret
  left,right=fix(left),fix(right)
 if take=='a':
  thrust=pulse(t,5.365,5.792,5.867,6.42)
  tilt+=25*thrust;spin0+=23*thrust;z-=.089*thrust;x+=.173*thrust
 points=[];joints=[]
 for seq,i in [(left,1),(right,-1)]:
  (u,v,h,az)=seq[0][1:];al=0
  for j in range(len(seq)-1):
   a,*a0=seq[j];b,*b0=seq[j+1];a0=a0[:4]
   if t<a:break
   if t>b:u,v,h,az=b0[:4];continue
   f=(t-a)/(b-a);q=f*f*(3-2*f)
   rise=b0[4]if len(b0)==5 else 0.
   u,v,h,az=[lerp(a0[k],b0[k],q) for k in range(4)]
   h+=rise*(sin(pi*f)**1.22);al=rise*1.54*sin(2*pi*f);break
  points.append([xyz(u,v,h),rz(az*rad)@ry(al)])
 p=xyz(x,y,z);tor=rz(spin0*rad)@ry(tilt*rad)
 for (ank,B),i in zip(points,(1,-1)):
  if take=='b':ank.x-=.358*pulse(t,8.28,9.24,9.68,10.73)
  if take=='z':ank.x-=.225*pulse(t,3.87,4.58,8.87,9.672)+.334*smooth(11.62,12.32,t)
  j=p+tor@xyz(0,.093*i,0)
  if ank.z<.009 and (ank+Z*.1-j).length>.908:
   # Maintain the contact patch through the push-off, let the non-support leg follow the hip.
   keep=ank.z;delta=ank-j;rad0=sqrt(max(.03,.908**2-(delta.z+.1)**2))
   if delta.xy.length>rad0:
    v=delta.xy.normalized()*rad0;ank.x=j.x+v[0];ank.y=j.y+v[1]
   continue
  if (ank+Z*.1-j).length>.908:
   d=norm((ank+Z*.1)-j);a=j+d*.908-Z*.1
   ank.x=a.x;ank.y=a.y;ank.z=max(.002,a.z)
 def pos(a,b,c):return p+tor@xyz(a,b,c)
 fig('tunic','chest',clay,p,tor)
 fig('hips','coat',linen,p,tor,(.93,.98,.62))
 fig('belt','wrap',teal,pos(0,0,.064),tor,(1.,1.,.65))
 # Single narrow carry pouch attached rigidly to the same side of the belt.
 fig('satchel','back',(.376,.486,.517),pos(-.167,.118,.212),tor@rx(-.17),(.87,.79,.84))
 link(fig,'collar',pos(0,0,.435),pos(0,0,.602),.068,linen)
 hr=rz(spin0*.38*rad+(headturn if take in route else 0.))@ry(look*rad)
 head=pos(.023,0,.645)
 fig('mask','skull',clay,head,hr)
 ell(fig,'facing',head+hr@xyz(.094,0,-.012),(.016,.066,.013),shade,hr)
 fig('neckband','rod',shade,pos(0,0,.528),tor,(.078,.081,.038))
 a,b,c,beta,gamma,ad,bd,cd=flow(t,arm)
 for j,((at,B),i) in enumerate(zip(points,(1,-1))):
  k=str(i);r=at+B@xyz(0,0,.10);l=p+tor@xyz(0,.093*i,0)
  kne=two(l,r,.475,.464,xyz(.94,.37*i+.36*sin(spin0*rad),.04))
  link(fig,'leg'+k,l,kne,(1.1,1.1),linen,'pants',X)
  ell(fig,'kneecap'+k,kne,(.081,.074,.078),linen)
  link(fig,'shin'+k,kne,r,(.92,.97),wool,'cuff',X)
  link(fig,'boot top'+k,lerp(kne,r,.37),r,.061,shade,'taper')
  fig('shoe'+k,'boots',shade,at,B)
  ell(fig,'pad'+k,at+B@xyz(.055,0,.016),(.155,.061,.017),dark,B)
  shoulder=pos(.018,i*.207,.426)
  ell(fig,'shoulder'+k,shoulder,(.085,.084,.091),clay,tor)
  target=p+(xyz(ad,bd,cd)if i==1 else xyz(a,b,c))
  ball=neutral(fig,i,shoulder,target,xyz(-.62,i*.94,-.96))
  if i==-1:grip=ball
  joints.append([*at,*kne,*ball])
 direction=rz(gamma*rad)@ry(-beta*rad)@X
 orientblade=axis(direction,Z if abs(direction.z)<.99 else X)
 # Solid proxy for blade. Elbow and palm use fixed-radius joints.
 tool('blade','steel',(.845,.889,.917),grip,orientblade)
 link(tool,'spine',grip+direction*.122,grip+direction*.817,.013,shade)
 link(tool,'hilt',grip-direction*.186,grip+direction*.125,.024,dark)
 ell(tool,'pommel',grip-direction*.178,(.035,)*3,brass)
 tool('quillon','ovoid',gold,grip+direction*.097,orientblade,(.123,.046,.022))
 tip=grip+direction*.912
 return p,head,grip,direction,tip,joints
def target(prefix,center,R,radius,flex=0.,collapse=0.,big=False):
 emerald=(.056,.334,.236)if big else (.27,.525,.122)
 lime=(.14,.49,.296)if big else (.53,.708,.19)
 colors=[emerald,lime,(.1,.413,.261)if big else(.41,.605,.156)]
 def rel0(x,y,z):return center+R@xyz(x,y,z)*radius
 ell(bud,prefix+'heart',center,(radius*.65,radius*.71,radius*.65),dark,R)
 for i in [-1,1]:
  j=str(i)
  ell(bud,prefix+'socket'+j,rel0(-.575,i*.256,.066),(radius*.113,radius*.158,radius*.10),dark,R)
  ell(bud,prefix+'eye'+j,rel0(-.68,i*.252,.067),(radius*.06,radius*.104,radius*.068),(.985,.353,.037,.36),R@rx(-.26*i))
  for k in [-1,1]:
   a=rel0(.24*k,.26*i,-.34);b=rel0(.49*k,i*.46,-.69);c=rel0(.69*k-i*.058,.57*i,-.93)
   link(bud,prefix+'l'+j+str(k),a,b,.135*radius,bronze,'taper')
   link(bud,prefix+'f'+j+str(k),b,c,.097*radius,brass,'taper')
 for ring in [0,1]:
  for j in range(8):
   phi=pi*2*(j+.5*ring)/8
   z1=.21+ring*.44;w=rz(phi)@X;open0=.30*flex+.27*collapse
   u=.96+open0-ring*.235
   climb= -.50+.25*ring+flex*.54
   off=(.13 if ring else .01)*sin(phi*4+t*3.5)
   if 2.0<phi<4.3:climb-=.29 if ring==0 else -.36
   ori=norm(w*u+Z*(climb+off))
   ori=R@ori
   at=center+R@(w*(u*.59)+Z*(z1+climb*.51-.113))*radius
   bud(prefix+str(ring)+'scale'+str(j),'leafBlock',colors[(j+ring)%3],at,axis(ori,R@rz(phi)@Y),(radius*(.32+.14*ring),radius*.59,radius*(1.04-.23*ring)))
 tuft(prefix+'point',bud,rel0(0,0,.51),R@xyz(.43,.01,.81),radius*.85,radius*.26,lime,R@X)
 if big:
  for k in [-1,1]:
   for j in range(9):
    def curl(f):
     u=1.8*pi*f;return rel0(.06+.28*sin(u)*f,k*(.36+.26*sin(u)*(.8-.48*f)),.51+.74*f-.22*f*cos(u))
    link(bud,prefix+'roll'+str(k)+'_'+str(j),curl(j/9),curl((j+1)/9),radius*(.084-.005*j),lime,'taper')
def ground():
 rng=random.Random(193)
 frame(land,'level',xyz(16,0,-.17),(108,77,.34),soil)
 for i in range(150):
  p=xyz(rng.uniform(-20,29),rng.uniform(3.5,23),0);r=rng.uniform(.12,.44);h=rng.uniform(7,12)
  b=p+xyz(rng.uniform(-1,1),.32,h)
  link(wood,'ash'+str(i),p-Z*.4,b,r,(.324,.43,.431) if i%3 else bark,'palm')
  if i%3==0:ell(wood,'cap'+str(i),b-Z*1.6,(3,3,1.7),moss)
  if i<55:
   ell(wood,'outcrop'+str(i),p,(r*4,r*3,r*2.8),(.36,.435,.46),rz(i))
   for j in range(6):tuft('fan'+str(i)+'_'+str(j),wood,p+Y*.26,rz(j)@xyz(.5,0,rng.uniform(.04,.81)),rng.uniform(.5,1.74),rng.uniform(.14,.29),moss)
 for i in range(94):
  p=xyz(rng.uniform(-6,13),rng.uniform(-4,3.5),0)
  ell(land,'gravel'+str(i),p,(rng.uniform(.035,.14),.049,.023),(.35,.42,.43),rz(i))
 for i in range(58):
  p=xyz(rng.uniform(-4,12),rng.choice([rng.uniform(-3.75,-2.3),rng.uniform(2.35,3.8)]),-.04)
  for j in range(5):tuft('fern'+str(i)+'_'+str(j),wood,p,rz(j*1.36+i)@xyz(.54,0,rng.uniform(.06,.52)),rng.uniform(.33,.71),.077,moss)
 for j,(x,y,w)in enumerate([(-1.26,.32,.594),(11.54,2.55,.60),(4.25,3.25,.47),(-4.7,1.44,.51),(3.49,1.57,.504)]):
  base=xyz(x,y,0);key='tree%d_'%j
  link(wood,key+'trunk',base-Z*.35,base+Z*9+X*.21,w,bark,'palm')
  for i in range(7):
   d=rz(i*spin(1/7)+.41*j)@X
   link(wood,key+'root'+str(i),base+d*w*.42+Z*.48,base+d*w*1.53-Z*.088,.19,bark,'thorn')
  link(wood,key+'fork',base+Z*3.2,base+xyz(1.41,-.74,5.73),w*.55,bark,'taper')
  if j==0:link(wood,key+'reach',base+Z*3.4,base+xyz(3.,1.,4.5),.19,bark,'taper')


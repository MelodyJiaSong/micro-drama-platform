# A bend downstream of the clearing; rocks screen the basin until the final dolly over the dyke.
def copse():
 rng=random.Random(2314)
 for x0,y0 in [(10.985,-8.72),(16.72,3.95),(20.28,2.24),(23.052,1.98),(27.93,-4.81),(30.045,-4.95),(33.363,2.083),(35.572,2.431),(38.,2.96)]:
  for j in range(6):
   p=xyz(x0+rng.uniform(-.911,.915),y0+rng.uniform(-.339,.32),.125)
   k='cliff%d_'%int(x0*100)+str(j)
   h=rng.uniform(1.96,5.81);r=rng.uniform(.6,1.64)
   rock=rz(j)@ry(rng.uniform(-.13,.14))
   stone(k,'knot',(.295,.416,.441)if j%2 else (.32,.44,.452),p+Z*h*.212,rock,(r,r*.8,h))
   ell(stone,k+'p',p+Z*h*.56,(r*.828,r*.702,.476),moss)
   for l in range(3):
    d=rz(l*2.1)@xyz(1.,0,-.62)
    tuft(k+'f'+str(l),stone,p+Z*h*.58,d,1.08,.193,rush)
 for i in range(86):
  x=rng.uniform(14.6,58.);y=rng.choice([-1,1])*rng.uniform(4.8 if x<42 else 3.65,11.)
  p=xyz(x,y,-.12);r=rng.uniform(.125,.517)
  k='path'+str(i);w=p+xyz(.21,.551,rng.uniform(6.1,11))
  link(wood,k,p,w,r,bark,'palm');ell(wood,k+'a',w-Z*1.3,(2.53,2.45,1.781),moss)
 for i in range(70):
  x=rng.uniform(8.81,39.);u=next(y for _,a,y,*o in route['h'] if a>=min(37.67,x))
  p=xyz(x,u+rng.uniform(-1.12,1.12),-.027)
  ell(land,'mark'+str(i),p,(.374,.222,.041),(.575,.622,.603),rz(i))
 for i in range(130):
  x=rng.uniform(10.3,38.);y=rng.choice([-1,1])*rng.uniform(2.51,4.92)
  p=xyz(x,y,-.025)
  for j in range(4):
   tuft('undergrowth%d_%d'%(i,j),wood,p,rz(j*1.56+i)@xyz(1,0,rng.uniform(.31,1.41)),rng.uniform(.41,.962),.143,moss if j%2 else rush)
 for i in range(14):
  x=35.535+i*.89
  frame(stone,'pave'+str(i),xyz(x,0,-.088),(.856,3.21,.18),(.60,.675,.686))
 for j in range(8):
  p=xyz(7.37,-.043,.135);tuft('husk'+str(j),stone,p,rz(j*.785)@xyz(.8,0,.02),.494,.201,moss)
def passage(t,p):
 # Camera travels on the human side of the gap.
 key=[(0,1.77,-4.83,1.44),(1.85,.69,-4.27,1.359),(4.38,-2.092,-3.104,1.215),(6.735,-3.695,-1.966,1.733),(10,-4.047,-1.032,2.122),(12.61,-3.136,.34,1.062),(14.335,-2.685,-.151,1.333),(17.21,-3.86,-.4,1.625),(19.241,-3.357,-.08,1.556),(21.675,-3.88,1.158,1.67),(23.13,-3.719,-.34,1.901),(25,-1.334,-2.813,3.265)]
 orig,_,_,_=root_at(t)
 c=orig+Vt(t,key)
 a=orig+Vt(t,[(0,.22,0,.934),(3.08,.0,0,1.068),(7.457,.41,.14,1.031),(10.873,.49,-.227,1.077),(13.145,.21,-.296,.97),(17.23,.791,.17,1.127),(20.02,.806,-.341,1.01),(23.754,.611,.211,.97),(25,.16,.19,.556)])
 return c,a,36


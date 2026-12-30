# Timed metres, heading (degrees), forward lean and pelvis height. Strides follow the path, not the clock.
take=here.name
route={
'e':[(0,-3.79,-1.476,13,18,.864),(1.43,-2.55,-.217,7,23,.813),(2.07,-2.467,.013,-23,32,.645),(2.784,-2.327,-.358,-27,24,.747),(3.479,-2.186,-.713,-14,27,.797),(4.146,-1.39,-.995,9,19,.791),(4.75,-.827,-.943,17,20,.722),(5.364,-.535,-.817,14,12,.791),(5.581,-.799,-.928,6,-11,.716),(6.129,-1.29,-1.121,17,26,.697),(6.984,-1.446,-.944,7,21,.758),(7.676,-1.569,-.892,2,26,.63),(8.129,-2.021,-.603,-27,32,.687),(8.55,-2.298,.131,-58,31,.582),(8.97,-2.346,.32,-46,28,.564),(9.663,-2.384,.25,-27,17,.701),(10.372,-2.282,-.159,-24,18,.721),(10.96,-1.879,-.698,-9,23,.694),(11.433,-1.461,-.904,8,25,.794),(11.964,-1.075,-.985,18,14,.801),(12.174,-1.327,-1.051,13,-7,.74),(12.623,-1.502,-1.123,10,26,.704),(13.57,-1.26,-1.021,11,21,.766),(14.269,-.878,-1.256,4,24,.815),(15,-.54,-1.056,21,17,.759)]}
def root_at(z):
 a=flow(z,route[take]);return xyz(a[0],a[1],0),a[2]*rad,a[3],a[4]
def running(t):
 p,r,tilt,z=root_at(t)
 return min(3.6,(root_at(t+.0625)[0]-root_at(t-.0625)[0]).length/.125)
exec((here.parent/"track.py").read_text("utf8"))
if take in route:
 duration=rec['frames']/24;steps=[];cc=0
 for i in range(end+1):
  s=i/24;v=running(s)
  steps.append(cc);cc+=min(4.73,1.65*v,.741+1.07*v)/24
 phases=np.asarray(steps);times=np.arange(end+1)/24
 plants=[]
 for j in range(-1,int(cc)+3):
  toe=float(np.interp(j,phases,times))
  center,rot,_,_=root_at(toe);sgn=1 if j%2==0 else -1
  v=running(toe)
  lateral=.118+(.087 if take!='h'else .021)*max(0,1-v/2.74)
  world=center+rz(rot)@xyz(-.038-sgn*.108*max(0.,1-v/2) if take!='h' else -.042,sgn*lateral,0)
  plants.append((j,world,rot+sgn*rad*max(0,11-v*4),toe))
def body(t):
 p,r,tilt,z=root_at(t);v=running(t)
 phase=steps[FRAME]
 halves=math.floor(phase)
 heel=abs(sin(pi*phase))
 burst=min(1,v/2.87)
 z+=(-.037+.071*heel)*(1 if take=='h' else .69+.19*burst)
 jump=0
 feet=[]; R=rz(r)
 for i in [0,1]:
  j=halves-((halves-i)%2)
  aj,aa,ar,st=plants[j+1];bj,bb,br,et=plants[j+3]
  support=.554-.199*burst if take!='h'else .541-.083*burst
  g=clamp((phase-j-support)/(2-2*support))
  smoothg=smooth(0,1,g);lift=sin(pi*g)
  pt=lerp(aa,bb,smoothg)
  yaw=lerp(ar,br,smoothg)
  pt.z=.003+(.113+.152*burst)*lift**1.46+jump*1.24
  if jump:pt+=R@X*(.24 if not i else -.07)*jump
  local=R.transposed()@(pt-p)
  feet.append([(0,*local,(yaw-r)/rad)])
 bob=sin(pi*phase)
 sway=cos(pi*phase)
 swing=.68+.42*burst
 arm=(.274+.203*swing*bob,-.389,.022+.095*burst+.059*sway,-19+17*bob+26*burst,-14,.215-.298*swing*bob,.357,.034+.139*burst-.091*bob)
 facing=0;twist=0;look=9;runarm=.42
 facing,twist,look,runarm=flow(t,beats[take])
 arm=[lerp(m,n,runarm)for m,n in zip(flow(t,blade_keys[take]),arm)]
 global headturn
 headturn=facing*rad
 k=[(0,0,.028*sway,z,tilt,twist-8*bob,look)]
 start=len(tape)
 root,h,g,u,tip,joint=human(0,k,[(0,*arm)],feet)
 B=tf(p,R)
 for key in list(tape)[start:]:tape[key]=B@tape[key]
 j0=[]
 for row in joint:
  j0.append([v for n in [0,3,6]for v in B@V(row[n:n+3])])
 return B@root,B@h,B@g,R@u,B@tip,j0


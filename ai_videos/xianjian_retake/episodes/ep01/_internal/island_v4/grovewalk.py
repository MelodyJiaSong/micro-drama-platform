def run(t):
 return max(weight(t,35.59,36.33,37.245,37.69),.73*weight(t,8.749,9.34,10.14,10.83),.6*weight(t,39.63,40.34,42,43),.47*weight(t,-.27,.37,1.49,2.26))
def swing(t):return max(-1.,min(1.,(footprint(t+.037,'r')[0].x-footprint(t+.037,'l')[0].x)*2.03))
def twist(t):
 return 10.4*run(t)*swing(t)-16*weight(t,7.196,8.154,8.598,9.34)+20*weight(t,14.373,15.607,15.919,16.697)+8*weight(t,28.062,29.25,29.613,31.625)
def gaze(t):
 return 9*weight(t,1.681,2.129,2.826,3.33)-12*weight(t,8.151,8.564,8.78,9.39)+12*weight(t,15.212,15.875,16.014,16.356)-14*weight(t,38.813,39.736,40.13,41.1)
def runlean(t):
 return 11*weight(t,35.72,36.134,36.98,37.727)+6.4*weight(t,8.69,9.2,9.92,10.63)-12*weight(t,28.94,29.205,29.424,29.812)+9*weight(t,29.52,30.21,30.77,31.917)+6*weight(t,17.47,17.92,18.4,19.73)
def stride_heading(n,x,t):
 side=1 if n=='l'else -1
 neutral=96 if side==1 else 64
 if 35.855<t<37.75 or 9.03<t<10.2 or t<1.9 or t>40:neutral=91 if n=='l'else 82
 if 7.43<t<8.9:neutral+=13
 if 14.87<t<16.2:neutral-=21
 if 29.12<t<30.2:neutral-=10
 return neutral
steps={}
for n in 'lr':
 prev=V((-1.763,.145,0)if n=='l'else(-2.114,-.158,0));ang=stride_heading(n,0,0);steps[n]=[]
 for a,b,k,x,y in footfalls:
  if n!=k:continue
  goal=V((x,y,0));yaw=stride_heading(n,x,b)
  steps[n].append((a,b,prev,goal,ang,yaw))
  prev=goal;ang=yaw
def footprint(t,n):
 # Fix the front of the sole in world space while the heel rolls up, then keep
 # the same toe pivot through the swing. Backward steps roll through the heel.
 p=steps[n][0][2];angle=steps[n][0][4];lift=0.;pitch=0.;pivot=None
 for j,(a,b,start,target,aa,ba)in enumerate(steps[n]):
  prev=steps[n][j-1][1]if j else -.22
  span=min(.125,.67*(a-prev));delay=min(.074,span*.75)
  if t<a-span:break
  if t>b:
   p=target;angle=ba;continue
  travel=target-start;dist=travel.length;forward=travel.x>0
  s=max(0,(t-a)/(b-a));u=.5-.5*cos(pi*s)
  u=.9*u+.1*ease(s)
  angle=aa+(ba-aa)*u
  p=start.lerp(target,u)
  lift=sin(pi*s)**2*min(.092,.024+.076*dist)
  strong=weight(t,a-span,a+delay,a+delay+.006,b-.013)
  pitch=strong*min(24.,dist*25)*(1 if forward else -.58)
  p.y+=(1 if n=='l'else -1)*.019*sin(pi*s)**2
  if abs(pitch)>.00001:
   local=V((0,-.182 if forward else .046,-.074))
   pivot=rot(angle)@(local-Q(X,radians(pitch))@local)
   p.x+=pivot.x;p.y+=pivot.y
  break
 q=rot(angle)@Q(X,radians(pitch))
 depth=min((q@v).z for v in sole[n]);p=p.copy();p.z=.004+lift-depth
 return p,q,lift

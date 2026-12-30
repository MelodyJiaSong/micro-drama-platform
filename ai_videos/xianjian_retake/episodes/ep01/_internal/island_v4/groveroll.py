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

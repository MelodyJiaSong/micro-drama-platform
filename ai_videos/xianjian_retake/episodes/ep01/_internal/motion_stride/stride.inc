# A short approach run at 4.6 m/s with explicit world-space contacts and alternating push-off.
strikes=[-.674,-.339,-.015,.310,.622,.926,1.224,1.505,1.812,2.12]
def gait(t,leg):
 i=max(i for i in range(2,8) if strikes[i]<=t and (1 if i%2==0 else -1)==leg) if (leg==1 or t>=.310)else 1
 i=min(i,7)
 a=strikes[i]
 cycle=strikes[i+2]-a;final=i==7
 dt=t-a;end=.190 if final else .178
 step0=.253 if final else .259
 heel=.005
 if dt<=end:
  # Heel lifts around a planted toe. Keep the contact fixed, even during the final jump.
  pitch=(.94 if final else .81)*smooth(.086,end,dt)
  m=ry(pitch)
  q=xyz(distance(a)+step0+.205,leg*.094,heel)-m@xyz(.205,0,0)
  return q,m
 ph=(dt-end)/(cycle-end)
 sx=distance(a)+step0+.205*(1-cos(.81))+.10*sin(.81)-distance(a+end)
 x=move(ph,[(0,sx),(.10,-.616),(.191,-.66),(.302,-.607),(.398,-.473),(.514,-.245),(.642,.036),(.76,.303),(.862,.388),(.932,.357),(1,.259)])
 z=move(ph,[(0,.005+.205*sin(.81)+.1*cos(.81)),(.13,.339),(.295,.55),(.39,.566),(.56,.475),(.73,.29),(.865,.179),(.939,.129),(1,.105)])
 pitch=move(ph,[(0,.81),(.211,1.034),(.374,1.188),(.58,.793),(.81,.167),(.927,-.055),(1,0)])
 m=ry(pitch)
 ankle=xyz(distance(t)+x,leg*(.094+.035*sin(pi*ph)),z)
 return ankle-m@Z*.1,m
def runner(t,p,body,F,hands,look,P,R):
 k=max(i for i in range(2,8)if strikes[i]<=t)
 phase=(k-2)+(t-strikes[k])/(strikes[k+1]-strikes[k])
 # Blend out of the last opposite-arm drive into a balance reflex.
 launch=1.695
 unit=phase%1
 pre=smooth(1.265,1.6,t)
 z=move(unit,[(0,.928),(.255,.872),(.412,.902),(.59,.936),(.791,.964),(1,.928)])
 z-=pre*.037
 if t>=1.505:
  if t<=launch:
   z=move(t,[(1.505,.906),(1.544,.847),(1.602,.802),(1.632,.828),(1.661,.898),(1.695,.997),(1.745,1.15)])
  else:
   # A ballistic flight to the blade, with compression on contact.
   dt=t-launch
   z=.997+3.37*dt-4.905*dt*dt
   if t>2.265:z=move(t,[(2.265,1.324),(2.306,1.236),(2.39,1.099),(2.452,1.063),(2.565,1.093),(2.68,1.11)])
 fade=smooth(2.39,2.69,t)
 lateral=.027*cos(pi*(phase-.22))*(1-smooth(1.49,1.77,t))
 centre=lerp(xyz(distance(t),lateral,z),p,fade)
 drive=cos(pi*(phase+.071))
 twist=-.149*drive
 dip=.222+.034*cos(2*pi*(phase-.28))+.095*pre
 sway=.039*cos(pi*(phase-.44))
 a=smooth(1.534,1.814,t);b=smooth(1.83,2.58,t)
 trunk=rz(lerp(twist,-.196,a))@ry(lerp(dip,.184,a))@rx(sway*(1-a))
 trunk=lerpM(trunk,body,b)
 gaze=lerpM(rz(-twist*(1-a)*.77)@ry(-.172-.068*pre+.114*smooth(1.46,1.87,t)),look,b)
 for leg in [1,-1]:
  pos,m=gait(min(t,1.695),leg)
  # The lead knee drives upwards before the supporting foot leaves the ridge.
  if leg==1 and t>1.505:
   x=move(t,[(1.505,-.59),(1.57,-.428),(1.704,.033),(1.801,.211),(1.915,.353),(2.073,.472),(2.19,.453),(2.28,.396)])
   up=move(t,[(1.505,.395),(1.55,.317),(1.653,.396),(1.73,.469),(1.859,.553),(1.965,.584),(2.116,.66),(2.265,.771)])
   m=ry(move(t,[(1.505,1.18),(1.69,.798),(1.828,.458),(1.981,.304),(2.185,.01),(2.292,0)]))
   pos=xyz(distance(t)+x,.119,z-up)-m@Z*.1
   full=smooth(2.161,2.294,t)
  elif leg==-1 and t>launch:
   x=move(t,[(launch,-.455),(1.764,-.584),(1.864,-.598),(1.99,-.565),(2.139,-.504),(2.349,-.363)])
   up=move(t,[(launch,.768),(1.77,.634),(1.926,.416),(2.058,.437),(2.196,.572),(2.361,.65)])
   m=ry(move(t,[(launch,.94),(1.805,1.076),(1.954,1.105),(2.167,.529),(2.377,0)]))
   pos=xyz(distance(t)+x,-.12,z-up)-m@Z*.1
   full=smooth(2.085,2.378,t)
  else:full=0.
  rf=lerpM(m,F[leg][1],full)
  q=lerp(pos,F[leg][0],full)
  # During aerial recovery, keep the landing foot inside a reachable leg arc.
  if 1.75<t<2.29 and leg==1:
   hip=centre+trunk@xyz(-.01,leg*.096,.008)
   dv=q+rf@Z*.1-hip
   if dv.length>.912:q=hip+norm(dv)*.912-rf@Z*.1
  F[leg]=(q,rf)
  shoulder=centre+trunk@xyz(.008,leg*.198,.435)
  angle=lerp(-.253-.79*leg*cos(pi*(phase+.086)),-.175-.95*leg,smooth(1.555,1.799,t))
  bend=1.52+.204*max(0.,sin(angle))-.12*max(0.,-sin(angle))
  upper=norm(xyz(sin(angle),leg*.173,-cos(angle)))
  fore=norm(xyz(sin(angle+bend),-leg*.045,-cos(angle+bend)))
  aim=shoulder+upper*.302+fore*.333
  opent=smooth(1.797,2.437,t)
  target=lerp(aim,hands[leg][0]+norm(hands[leg][1])*.049,opent)
  hands[leg]=(target,xyz())
 return centre,trunk,F,hands,gaze


def reach(t):
 # Guard, bind, recoil, release. The hand drives the weapon along an angle
 # curve, so a fast rising edge cannot flip around the pole of the sword.
 w=run(t);hand=V((.336,-.04,-.331))
 pitch=17+3.0*sin(3*t);yaw=2.3*sin(1.9*t)
 lower=max(weight(t,-3,-1,2.43,3.505),weight(t,5.61,6.45,7.09,7.811),weight(t,13.18,13.929,14.44,15.04),weight(t,17.429,18.157,21.378,22.284),weight(t,25.16,25.854,26.57,27.592),weight(t,38.535,39.041,42.331,43))
 hand=hand.lerp(V((.222,.025,-.366)),lower)
 pitch=pitch*(1-lower)+(-25+2.45*sin(3.43*t))*lower
 hand=hand.lerp(V((.075-.186*swing(t),-.11,-.31)),w)
 yaw=yaw*(1-w)-46*w;pitch=pitch*(1-w)-14*w
 dodge=weight(t,7.349,8.38,8.655,9.183)+weight(t,14.82,15.68,16.019,16.414)
 hand=hand.lerp(V((.231,-.12,-.184)),dodge)
 yaw=yaw*(1-dodge)-38*dodge;pitch=pitch*(1-dodge)+29*dodge
 wind=weight(t,27.771,28.771,30.678,31.836)
 hand=hand.lerp(V((.355,-.11,-.064)),wind)
 yaw=yaw*(1-wind)+79*wind;pitch=pitch*(1-wind)+21*wind
 for h in blocks:
  dt=t-h
  if -.69<dt<.727:
   g=weight(dt,-.63,-.086,.162,.674)
   bounce=weight(dt,-.015,.128,.148,.428)
   hand=hand.lerp(V((.37-.097*bounce,-.182,-.069-.05*bounce)),g)
   yaw=yaw*(1-g)+(76-9*bounce)*g;pitch=pitch*(1-g)+(8.5-7*bounce)*g
 for i,h in enumerate(slashes):
  dt=t-h+(.078 if i<2 else .024)
  if -.84<dt<.86:
   g=weight(dt,-.816,-.478,.348,.822)
   # Change the cutting plane for each opponent. On recovery, let the shoulder
   # continue travelling past the cut instead of reversing the blade immediately.
   side=[-.16,-.207,-.07][i]
   x,y,z,phi,zeta=at(dt,[(-.815,.281,-.022,-.27,22,0),(-.55,.209,-.163,.005,54,-26),(-.31,.239,-.122,.253,104,-19),(-.22,.309,-.104,.215,85,-16),(-.097,.449,-.03,.027,23,-8),(.014,.405,.104+side*.47,-.264,-24,5),(.143,.313,.165+side*.53,-.332,-32,28),(.32,.238,.13,-.341,-27,39),(.512,.285,.012,-.316,-15,17),(.83,.336,-.042,-.331,11,1)])
   hand=hand.lerp(V((x,y,z)),g)
   yaw=yaw*(1-g)+(zeta+side*140)*g;pitch=pitch*(1-g)+phi*g
 a=radians(yaw);b=radians(pitch)
 return hand,V((cos(a)*cos(b),sin(a)*cos(b),sin(b)))

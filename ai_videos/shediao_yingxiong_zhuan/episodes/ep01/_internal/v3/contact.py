def contact(sid,mv,k,j,spec):
 # Coordinates in metres. World targets join two independently animated rigs.
 t,p,b,turn,sec,side,x,y,z,ang,fall,sz,lean,twist,point,hold=spec
 def aim(px,py,pz):
  local=Euler((radians(-89*fall),0,radians(ang))).to_quaternion().inverted() @ Vector((px-x,py-y,pz-z))/sz - Vector((0,0,.89))
  return Euler((radians(lean),0,radians(twist))).to_quaternion().inverted()@local
 if mv in ('reach','open','rescue','invite','clap','bow')and sid not in ('b24','c03','c11a','c13','a24','a25'):
  hold=(-55,-7*side,-4*side)
 if mv in ('offer','bowl')and sid not in ('c11','f20','c10'):
  hold=(-11 if j else -62,18*side,-19*side)
 if sid=='a05':
  if k==2:
   point=(side*.059,-.496,.391+.036*sin(6*t));hold=(-15 if j==0 else -58,4,22)
  if k==1 and j:point=(-.052,-.446,.381);hold=(-11,17,17)
 if sid in ('a38','a39'):
  if k==4 and not j:point=(.075,-.459,.327);hold=(-6,14,0)
  if k==3 and not j:point=(.075,-.484,.321);hold=(-10,0,0)
 if sid=='a25'and k==3:
  point=aim(.29,-2.131,1.377-.188*p)if j else point
  if j:hold=(-43,0,21)
 if sid=='c13':
  if k==6:
   if j:point=aim(-1.909,1.841,.949);hold=(-78,18,-26)
   else:point=(.184,-.281,.232)
  if k==7:
   if not j:point=aim(-1.941,1.873,1.134-.105*turn+.005*b);hold=(-46,2,-18)
   else:point=(-.191,-.238,.248)
  if k in (2,3):point=None
 if sid=='c19'and k==7:
  scr=(.022*sin(11.5*sec))*(.32+.68*p)
  if not j:point=aim(-1.851,1.752,.973);hold=(-39,26,12)
  else:point=aim(-2.088+.073*t+scr,1.768,1.029+.008*b);hold=(0,-17+4*b,0)
 if sid=='c20'and k==7:
  point=(.118*side,-.381-.109*turn,.497+.036*b+.041*turn);hold=(6,side*12,0)
 if sid in ('c24','c26')and j:point=(-.126,-.32,.301);hold=(-39,-12,0)
 if sid in ('c27','c28') and k==6 and not j:
  point=(.231,-.441,.291+.054*sin(3.84*sec));hold=(0,0,0)
 if sid in ('c29','c30','c31','c32') and k==6:
  if j:point=aim(-.188,-.428,.494+.113*(1-turn)+.021*b);hold=(-9,-23,-5)
  else:point=aim(-.054,-.262,.394+.121*(1-turn)+.034*b);hold=(-29,17,-23)
 if sid=='c33'and k==6:
  point=aim(x+.412,y-.104+.134*j,1.02+.031*b);hold=(-14,0,0)
 if sid=='c35'and k==6:
  if j:point=aim(-.164,-.057,.96+.051*turn);hold=(0,0,0)
  else:point=aim(-.262,-.211,.915+.037*turn);hold=(-62,4,-23)
 if sid=='c35'and k==8:
  point=aim(.144,.072-.201*j,.975+.046*turn);hold=(-67,21,16)
 if sid=='d02':
  if k==3:point=aim(-1.993,.657-.184*j,.851+.051*p);hold=(-89,0,-28)
  if k==6:point=aim(-2.103,.694-.16*j,.886+.041*p);hold=(-46,8,-21)
 if sid=='d08'and k==9:point=aim(.175+.108*j,.118,.892+.013*turn);hold=(-45,-5,-49)
 if sid in ('d35','d36','d37'):
  loss=ease((t-.327)*2.284)if sid=='d37'else 0
  if k==2:
   if j:point=aim(-.369,-2.353+.074*loss,.868-.269*loss);hold=(-61+46*loss,-3,-39)
   else:point=(.202,-.154,.031);hold=(-12,5,9)
  if k==3:
   if not j:point=aim(-.406,-2.286,.807-.053*loss);hold=(-58,3,-9)
   else:point=aim(-.415,-2.18,.985+.011*b);hold=(-63,23,1)
 if sid in ('e11a','e11b','e14','e15','e16','e16a','e16b') and k==5:
  if mv=='slip':point=(.118*side,-.435,.226+.352*t);hold=(-30+31*t,19,2)
  else:point=(.154*side,-.549,.241+.041*b);hold=(-72,19,19)
 if sid=='e11a'and k==3 and j:
  point=(-.302,.31-.225*t,.192+.201*t);hold=(-21,-31,-12)
 if sid=='e22'and k==8:
  point=aim(.012+.136*side,-.173+.11*side,1.322-.179*turn);hold=(-58,7,8)
 if sid=='e36'and k==8 and j:
  point=aim(.104,.078,1.095+.026*t);hold=(-6,0,-4)
 if sid=='f07'and k==14:
  point=(.166*side,-.381,.319+.017*b);hold=(-57,side*18,-6)
 if sid=='f20'and k==6 and not j:
  lift=ease((t-.271)*2.34)
  theta=pi*lift
  rim=Vector((-.1+.03*lift+.052*sin(theta),.043-.193*lift+.075,.729+.087*lift+.125*sin(theta)+.052*cos(theta)))
  reach=Vector((.101,-.033,-.061))
  point=aim(*(rim-reach))
  inv=Euler((radians(lean),0,radians(twist))).to_quaternion().inverted()@Euler((0,0,radians(ang))).to_quaternion().inverted()
  q=Vector((0,0,-1)).rotation_difference(inv@reach)
  hold=tuple(math.degrees(a)for a in q.to_euler())
 if sid in ('f19','f01')and k==6 and not j:
  point=(.193,-.171+.158*turn,.572+.172*turn);hold=(-131,-41,-31)
 if sid in ('e20','e21')and k==6:
  point=(.098*side,-.424,.061);hold=(-42,0,0)
 if sid=='e21'and k==8:
  point=(-.085 if j else .104,-.454-.071*p,.478+.081*b if j else .235);hold=(-22,7,3)
 if sid=='e22'and k==8:
  point=aim(-.025+.114*side,-.116+.059*side,1.38-.154*turn);hold=(-71,11,17)
 if sid=='c06':
  point=(side*.224,-.249+.124*cos(8*sec+pi*j),.703+.156*sin(8*sec+pi*j))
  hold=(16+18*b,side*26,-21*side)
 if sid in ('c24','c26')and not j:
  point=(.101,-.341-.079*p,.483+.046*b)
  hold=(10,-52-19*turn,17)
 if sid=='c31'and k==6 and not j:point=(.156,-.26,.186);hold=(-29,0,0)
 if sid in ('c29','c30','c32')and k==6:
  if not j:point=aim(-.046,-.311,.469+.071*(1-turn));hold=(-61,26,-18)
  else:point=aim(-.301,-.269,.434+.076*(1-turn)+.031*b);hold=(-61,21,15)
 if sid in ('d35','d36','d37') and k==3 and not j:
  point=aim(-.465,-2.347,.75-.048*loss);hold=(-46,27,-8)
 if sid in ('d35','d36','d37') and k==2 and j:
  point=aim(-.321,-2.396,.81-.221*loss);hold=(-63+39*loss,35-24*loss,-16)
 if sid in ('e30','e33') and k==6:
  point=(side*.138,-.251,.272+.067*b);hold=(-76,0,side*-21)
 if sid=='e36'and k==8 and not j:point=(.16,-.207,-.012);hold=(-25,0,0)
 if sid=='d18'and k==3 and j:
  point=(-.339,.164,.127-.089*p);hold=(-11,-32,9)
 if sid=='d18'and k==6:
  point=(side*.088,-.213,.497+.239*turn);hold=(-129,-12,12)
 if sid=='e11a'and k==3:
  if j:point=(-.332,.244,.046+.163*t);hold=(21,-22,19)
  else:point=(.177,-.417,.275);hold=(1,0,0)
 if sid=='e11a'and k==5 and j:point=(-.169,-.351,.508+.219*(1-turn));hold=(-106,0,-15)
 if sid=='e13' and k==5 and j:
  point=(-.306,-.382-.085*turn,.376-.173*turn);hold=(-64,0,11)
 if sid=='e16b' and k==10:
  point=(.093*side,-.458-.099*p,.671-.317*turn);hold=(-68,8,12)
 if sid=='e17'and k==10:
  point=(side*.11,-.442,.091+.087*turn);hold=(-41,-23,5)
 if sid in ('b01','b02')and k==3 and j:
  knock=.047*sin(sec*21.5)*max(0,min(1,sin(sec*3.377)))if sid=='b01'else .073*(1-turn)
  point=aim(-3.516,-1.469-knock,1.23 if sid=='b01'else 1.078-.045*turn);hold=(-21,-7,-23)if sid=='b01'else(-47,8,29)
 if sid=='a41':
  point=aim(-.086+(k-2)*.178+.074*side,-2.223+.088*sin(sec*5.11+side),.169+.073*abs(sin(sec*4.28)));hold=(-41,6*side,0)
 if sid=='a05'and k==2:
  if not j:point=(.178,-.541,.347+.031*b);hold=(-51,13,17)
  else:point=(-.171,-.328,.162);hold=(-31,12,42)
 if sid=='e05'and k==6:point=(.139*side,-.346,.205+.133*p);hold=(-57,side*18,-12)
 if sid=='e18':
  if k==6:point=(side*.196,-.208,.238);hold=(-17,4,19)
  elif k==10:point=aim(-.21,.335,.948);hold=(-56,-5,-17)
  elif k==11:point=aim(.202,.302,1.03);hold=(-61,4,7)
 if sid=='b21'and k==2:
  point=(side*.274,-.343,.268+.03*b);hold=(-21,side*17,8)
 return point,hold

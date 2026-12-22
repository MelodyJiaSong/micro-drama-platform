def ease(keys,t):
 a,z=keys[0]
 for b,w in keys[1:]:
  if t<b:return lerp(z,w,smooth(a,b,t))
  a,z=b,w
 return z
def vecs(keys,t):return ease([(a,xyz(*b))for a,b in keys],t)
def track(t):
 foot={-1:xyz(-3.64,-.142,0),1:xyz(-3.35,.142,0)}
 steps=[(.34,.95,-1,-2.84,-.136),(1.04,1.65,1,-2.3,.144),(1.76,2.36,-1,-1.86,-.13),(2.4,3,1,-1.34,.146),(3.13,3.69,-1,-.94,-.147),(3.82,4.46,1,-.53,.144),(5.32,5.9,-1,-.19,-.17),(7.4,7.92,1,.17,.15),(10.28,10.7,-1,-.54,-.22),(11.53,11.93,1,-.04,.08),(12.1,12.48,-1,-.72,-.21),(14.04,14.43,1,.07,.20),(15.72,16.05,-1,.47,-.21),(16.22,16.66,1,.18,.19),(18.14,18.67,-1,.81,-.19),(19.06,19.6,1,1.19,.15),(20.9,21.4,-1,1.61,-.15),(21.66,22.16,1,1.99,.14),(24.6,24.97,-1,1.34,-.21),(25.05,25.44,1,1.71,.17),(26.25,26.66,-1,1.16,-.32),(27.25,27.65,1,1.54,.02),(29.34,29.71,-1,1.97,-.27),(29.91,30.34,1,1.58,.11),(31.67,32.07,1,1.31,.15),(32.33,32.8,-1,1.88,-.18),(33.35,33.85,1,2.12,.35),(34.35,34.7,-1,2.65,.03),(35.02,35.48,1,2.3,.37),(38.34,38.91,-1,2.69,-.3),(39.24,39.88,1,3.04,-.55),(40.05,40.64,-1,3.54,-.85),(40.82,41.45,1,4.04,-.58),(41.58,42.24,-1,4.5,-.75),(42.36,43.05,1,4.97,-.43)]
 lift=0
 for a,b,i,x,y in steps:
  u=smooth(a,b,t);z=sin(pi*u);lift+=z
  foot[i]=lerp(foot[i],xyz(x,y,0),u)+Z*.102*z
 feet={i:(v,rz(i*.23))for i,v in foot.items()}
 def wave(*times):return sum(pulse(t,*row)for row in times)
 wind=wave((14.98,15.64,15.71,16.12),(28.46,29.09,29.27,29.8),(33.38,34.2,34.28,34.84))
 cut=wave((15.78,16.12,16.43,17.65),(29.38,29.8,30.04,30.9),(34.42,34.84,35.18,36.64))
 defense=wave((10.39,10.92,11.57,12.72),(24.42,25.06,25.57,26.34))
 dodge=wave((11.54,12.15,12.42,13.64),(26,26.51,27.35,28.2),(31.22,31.89,32.54,33.38))
 guard=wave((7.36,8.76,17.06,18.43),(22.02,23.25,36.61,38.24))
 x=(foot[-1].x+foot[1].x)*.5+.098*cut-.068*dodge
 y=(foot[-1].y+foot[1].y)*.5+.026*sin(4*t)
 h=.917+.04*lift-.071*guard-.052*cut-.181*dodge+.01*sin(t*3)
 p=xyz(x,y,h);tilt=.082+.305*cut+.15*wind+.47*dodge+.059*defense
 yaw=-.116-.45*wind+.58*cut+.28*defense+.065*sin(3.48*t)
 right=xyz(.126+.026*sin(4*t),-.296,.017+.04*sin(t*3))
 for vec,amt in [(xyz(.357,-.3,.29),guard),(xyz(.444,-.3,.435),defense),(xyz(.308,-.422,.157),dodge),(xyz(-.127,-.36,.8),wind),(xyz(.607,-.152,-.044),cut)]:right=lerp(right,vec,amt)
 left=xyz(.176-.062*sin(t*4),.266,.082+.12*guard)
 left=lerp(left,xyz(.38,.19,.447),wind+defense)
 left=lerp(left,xyz(-.242,.36,.292),cut+dodge)
 grip=actor(t,p,tilt,yaw,feet,p+right,p+left,.19*sin(t*2)-.36*dodge)
 def turn(base):
  return ease([(0,base),(7.36,base),(8.78,.52),(10.5,.43),(10.98,1.137),(11.52,1.31),(12.34,.17),(13.63,.32),(15.1,.42),(15.69,1.99),(16.01,-.17),(16.25,-.6),(17.61,-.18),(18.35,base),(22.05,base),(23.25,.51),(24.53,.51),(25.02,1.2),(25.54,1.44),(26.46,.22),(28.29,.35),(29.26,1.95),(29.72,-.19),(29.95,-.52),(30.8,.17),(31.73,.04),(33.39,.38),(34.28,2.03),(34.73,-.15),(34.98,-.57),(36.8,.29),(38.2,base)],t)
 angle=turn(-.595)+.04*sin(t*3)
 V0=rz(.29*cut-.34*wind-.07)@ry(-angle)
 direction=V0@X
 link(props,'grip',grip-direction*.177,grip+direction*.112,.028,ink)
 link(props,'cross',grip+V0@xyz(.11,0,-.124),grip+V0@xyz(.11,0,.124),.023,saffron)
 ell(props,'pommel',grip-direction*.18,(.033,)*3,saffron)
 props('longsword','box',silver,grip+direction*.505,V0,(.792,.028,.066))
 link(props,'swordtip',grip+direction*.893,grip+direction*1.017,(.034,.001),silver,'taper')
 point=grip+direction*.726
 # Grounded opponents. Each impact is measured against the animated grip and blade.
 small=vecs([(0,(1.93,.21,0)),(8,(1.93,.21,0)),(10.21,(1.74,-.08,0)),(11.07,(.77,-.265,1.39)),(11.27,(.83,-.27,1.31)),(11.97,(1.84,.02,0)),(13.52,(1.76,.28,0)),(15.48,(1.74,.22,0)),(16.0,(1.36,-.064,.363)),(16.8,(2.55,.92,.12)),(17.08,(2.6,.94,0)),(18.3,(2.6,.94,0))],t)
 if t<18.72:
  k=smooth(17,18.65,t)
  monster(1,small,t,.403*(1-.84*k),-.21+1.8*k,smooth(5.48,6.3,t))
  debris(xyz(1.37,-.18,.669),t-16.02,1)
 if t>=19.22:
  f=geom('Root')
  center=xyz(3.86,.3,0)
  collapse=smooth(34.86,35.91,t)
  monster(2,center+xyz(.477,.48,0)*collapse,t,.784-.32*collapse,.03+.06*sin(3*t)+1.22*collapse,smooth(21.62,22.36,t))
  for i in [-1,1]:
   tip=xyz(3.34,.27+i*.98,.24)
   targets=[(19,tip),(22.4,tip),(23.68,(3.15,-.61,1.64)),(24.33,(3.28,-.49,1.94)),(25.16,(2.29,-.39,1.78)),(25.35,(2.32,-.27,1.87)),(26.22,(3.08,-.74,1.27)),(28.5,(3.01,-.68,.77)),(29.37,(2.94,-.25,.74)),(29.74,(2.82,-.3,.55)),(30.77,tip)]if i<0 else [(19,tip),(25,tip),(25.75,(3.48,.68,1.451)),(26.46,(1.57,.31,1.5)),(27,(1.11,-.45,1.523)),(28.47,tip),(30.4,tip),(31.21,(2.93,.74,1.52)),(31.97,(1.51,.01,1.52)),(32.51,(1.19,-.68,1.47)),(33.79,tip)]
   v=ease([(a,xyz(*b))for a,b in targets],t)
   if i<0:
    v=lerp(v,point,pulse(t,24.86,25.08,25.23,25.66))
    v=lerp(v,point,pulse(t,29.49,29.68,29.77,29.98))
   dead=smooth(29.76,30.61,t) if i<0 else collapse
   origin=center+xyz(-.12+.47*collapse,.39*i,.64-.43*collapse)
   v=lerp(v,origin+xyz(-.22,.3*i,-.19),dead)
   last=origin
   for j in range(1,18):
    u=j/17;z=lerp(origin,v,u)+xyz(-.2,i*.22,.34+.16*sin(6*t))*sin(pi*u)*(1-dead)
    link(f,'reed%d_%d'%(i,j),last,z,.057-.019*u,jade)
    last=z
   ell(f,'claw'+str(i),v,(.07,)*3,lime)
  debris(xyz(2.76,-.29,.727),t-29.708,1)
  debris(xyz(3.47,.15,.702),t-34.75,1)
 focus=xyz(.74+.52*x,-.028,.946);cam=focus+xyz(1.1*sin(.61*t),-5.02,.94+.62*cos(t*.91));lens=39.
 if t<4.5:
  focus=p+xyz(1.1,0,.19);cam=p+xyz(-2.84,-2.31,1.29+.54*cos(t*.65));lens=32
 elif t<6.37:focus=xyz(1.93,.15,.3);cam=focus+xyz(-1.45,-1.71,.36);lens=44
 elif t<8.29:focus=p+xyz(.082,-.198,.32);cam=focus+xyz(1.45,-1.47,.24);lens=44
 elif t<10.1:focus=xyz(1.32,.17,.39);cam=xyz(-1.45,-.56,1.52);lens=36
 elif t<13.64:focus=xyz(.68,-.12,1.0);cam=focus+xyz(-.38,-4.68,.78);lens=37
 elif t<17.83:focus=xyz(.92,.04,1.0);cam=focus+xyz(1.37-1.9*smooth(13.64,17.83,t),-4.59,.29);lens=36
 elif t<21:focus=p+xyz(.71,0,.18);cam=focus+xyz(.94,-4.16,.87);lens=40
 elif t<23.28:focus=xyz(3.36,.25,.61);cam=xyz(.12,-1.83,1.7);lens=36
 elif t<28.43:focus=xyz(2.58,0,1.05);cam=focus+xyz(1.22-1.82*smooth(23.28,28.43,t),-5.02,.79);lens=38
 elif t<30.75:focus=xyz(2.45,-.17,1.0);cam=focus+xyz(.31,-3.96,.417);lens=36
 elif t<36.97:focus=xyz(2.74,.04,.98);cam=focus+xyz(-1.11+2.1*smooth(31,36.91,t),-5.29,1.46-.97*smooth(31,36.91,t));lens=37
 else:focus=lerp(p+xyz(.66,0,.11),xyz(6.47,.02,.24),smooth(38,43.87,t));cam=p+xyz(-2.72,-2.08+1.3*smooth(37,44,t),1.22+1.08*smooth(37,44,t));lens=31
 return p,cam,focus,lens
landscape()
s=33
trees()
for FRAME in range(end):
 t=FRAME/24+rec['offset'];tape={}
 p,c,a,l=track(t)
 cams.append([*c,*a,l,0.,*p]);states.append(tape)
(here/'keys.json').write_text(json.dumps(list(objects)))

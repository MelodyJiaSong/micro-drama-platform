from pathlib import Path
base=Path(__file__).parent;path=base/'motion.py'
bak=base/'_internal/rough.txt'
if not bak.exists():bak.write_bytes(path.read_bytes())
t=bak.read_text('utf8')
def sub(a,b):
 global t
 assert a in t,a
 t=t.replace(a,b)
sub('[(0,0),(1.4,0),(1.88,.24),(2.32,.16),(2.59,.08),(3.52,2.15)', '[(0,0),(1.4,0),(1.88,.32),(2.32,.37),(2.59,.314),(3.52,2.15)')
sub('(.81,-3.01),(1.48,-1.23),(2.11,-.046)','(.81,-3.18),(1.48,-2.11),(1.82,-.93),(2.11,-.046)')
sub('(.404 if s==1 else -.412,-.01*s,.037)','(.396 if s==1 else -.344,-.01*s,.028)')
sub('R@xyz(1,i*.58,-.05)','R@xyz(.8,i*.94,.046)')
sub('-.088*lean,.025,.856-lean+bounce','-.035*lean,.025,.862-lean*.665+bounce')
sub('(.12 if s==1 else -.47)', '(.05 if s==1 else -.59)')
sub('a=(phase+(1 if s>0 else 0))%2','a=(phase+(1 if s<0 else 0))%2')
sub('(.411 if s==1 else -.46),s*.097,.046+.746*smooth(1.52,1.89,t)','(.362 if s==1 else -.428),s*.097,(.044 if s==1 else .476)+(.806 if s==1 else .38)*smooth(1.52,1.89,t)')
sub('1.43),jump*.89','1.56),jump*.95')
sub('w=smooth(1.56,2.32','w=smooth(1.91,2.32')
sub('p=lerp(lerp(p,base,run),xyz(distance(t),0,1.56),jump*.95)','p=lerp(lerp(p,base,run),xyz(distance(t),0,1.566),jump*.95)')
sub('u(1.07,3.24)','u(2.09,3.35)')
sub('ledge=distance(2.934)','ledge=distance(2.73)')
sub('puls'+'e(t,6.46,7.35,9.62,10.48)','pulse(t,6.46,7.35,9.62,10.48)')
sub('1.47*back','1.24*back')
sub('p,body,F,hands,look,wind)','p,body,F,hands,look,wind)')
# Looser opening, line of force running left to right; lead the rider in the valley
sub('(.95,-2.69,.65),(-.43,0,.77),43','(.85,-3.52,.77),(-.39,0,.85),34')
sub('(.42,-4.56,.92),(-.47,0,1.02),37','(.42,-5.17,1.03),(-.57,0,1.03),35')
sub('(-.5,-4.73,.66),(.03,0,1.19),37','(-.5,-5.49,.87),(-.115,0,1.28),34')
sub('(-1.96,-4.74,.73),(.44,0,.91),35','(-1.96,-5.51,.97),(.516,0,.91),34')
sub('(-7.41,-9.46,5.31),(1.4,0,-.18),31','(-7.41,-11.44,6.24),(1.4,0,-.58),32')
sub('(-6.22,-1.19,1.687),(-8.68,2.51,1.26),49','(-6.08,-1.99,2.1),(-8.68,2.51,1.26),42')
sub('(-6.85,.06,1.33),(-7.93,2.87,1.34),57','(-8.28,-.54,1.93),(-7.93,2.87,1.34),43')
sub('(-6.91,-1.46,1.45),(-6.54,2.58,1.12),43','(-8.75,-2.35,1.94),(-6.54,2.58,1.12),39')
sub('(-4.36,-6.49,1.62),(-3.32,1.13,.68),34','(-5.27,-7.71,2.2),(-3.32,1.13,.68),33')
sub('(-2.91,-11.59,1.79),(-4.02,1.8,.41),32','(-3.95,-14.63,2.52),(-5.8,1.8,.78),32')
sub('(-6.63,-16.65,4.11),(-5.03,1.84,.86),33','(-6.63,-18.57,3.88),(-6.94,1.67,1.08),32')
sub('(-2.48,-17.32,5.77),(-1.18,.5,1.27),33','(-2.48,-19.62,5.74),(-1.19,.5,1.92),32')
sub('(.74,.12,.72),31','(.74,.12,.72),28')
sub('(1.49,.27,1.51),31','(1.49,.27,.87),28')
sub('(1.36,1.08,1.06),28','(1.36,1.08,.84),27')
sub('(1.84,.11,1.67),30','(1.84,.11,1.18),27')
sub('(2.55,.19,2.84),31','(2.15,.19,1.67),27')
sub('(-6.35,-4.31,2.59)','(-6.35,-5.56,3.31)')
sub('(.39,-2.22,.041),(-1.315,-.85,-.19),59','(.29,-2.44,-.23),(-1.275,-.85,-.318),52')
sub('pos=r+a;aim=r+q+xyz','''pos=r+a;aim=r+q
 focus=pulse(t,7.84,8.78,9.69,10.27)
 center=foe(t)+xyz(.58,-.128,.74)
 aim=lerp(aim,center,focus)
 if 9.62<t<11.42:
  path=lerp(foe(9.54)+xyz(1.13,-.50,.51),flight(11.41)+xyz(0,.08,-.85),clamp((t-9.54)/1.87))
  aim=lerp(aim,path,pulse(t,9.62,10.19,10.43,11.31)*.92)
 # follow from behind with quiet tilt compensation
 aim.z-=.226*pulse(t,20.11,21.1,24.8,26.15)
 aim.z-=.16*pulse(t,27.83,28.28,28.45,29.01)
 aim.z+=.37*pulse(t,26.14,26.68,27.01,27.33)
 aim.z-=.55*pulse(t,30.12,30.67,31.1,31.86)
 aim+=xyz''')
sub('flight(11.41)+xyz(0,.08,-.66)','flight(11.41)+xyz(0,.08,-1.174)')
sub('(.23 if n==0 else 3.38)','(-.48 if n==0 else 3.38)')
sub('z=6.12-11.4*m-4.905*m*m','z=4.53-10.4*m-4.905*m*m')
sub('p=xyz(distance(29.08)-1.74*m,.15-.54*m,z)','p=xyz(distance(29.08)-1.74*m,-.42-.54*m,z)')
sub('if a-.76<t<a:g=foe(t)+xyz(.91,(-.56 if n==0 else .27),.57)','''if a-.76<t<a:
    joint=tape['03_Matron/witchHand'+('-1' if n==0 else '1')+'palm'].translation
    g=lerp(joint+X*.087,origin,smooth(a-.13,a,t))''')
# vary heights and create ledges instead of flat pillars across the valley
sub('x=u(4,264);y=u(24,160);r=u(5,22);z=u(-19,30)+.102*y','x=u(4,264);y=u(27,160);r=u(5,20);z=u(-26,7)+.128*y')
sub('for i in range(116):','for i in range(78):')
sub('x,16 if i%2 else 11,[2,15,8,11,17,6][i],4.23','x,20 if i%2 else 13,[2,15,8,11,17,6][i],4.23')
sub('h=height*u(.63,.994)','h=height*u(.572,.973)')
sub('v.append((cos(a)*b+.09*sin(2*z+seed),sin(a)*b+.084*cos(z*3+seed),z+rng.uniform(-.026,.026)*(.43 if j==len(rings)-1 else 1.)))','''v.append((cos(a)*b+.174*sin(5*z+seed),sin(a)*b+.116*cos(z*5+seed),z+rng.uniform(-.033,.033)*(.31 if j==len(rings)-1 else 1.)))''')
sub('    f.extend([(a,c,c+n),(a,c+n,a+n)])','    f.extend([(a,c,c+n),(a,c+n,a+n)])')
sub('inn(\'wall\',\'box\',(.191,.267,.285),xyz(tip.x+1,tip.y+4.95,-13),I,(24,10,65))',"""inn('wall','box',(.191,.267,.285),xyz(tip.x+1,tip.y+6.78,-13),I,(21,10,65))
 for j in range(31):
  tower('beyond'+str(j),u(310,365),u(-34,42),u(12,51),u(5,10),83,inn)
 for j in range(38):
  inn('rift'+str(j),'rock'+str(rng.randrange(10,18)),tint(stone,u(.62,1.4)),xyz(tip.x+u(-6.7,8.7),tip.y+u(1.57,2.64),tip.z+u(-5.,8.1)),rx(.24)@rz(.12),(u(.8,2.),1.9,u(.7,4.74)))
 for q in range(9):
  a=spin(q/9)
  inn('crack'+str(q),'rock'+str(10+q%8),tint(stone,u(.71,1.3)),tip+xyz(cos(a)*1.52,.87,sin(a)*1.22),ry(-a)@rz(.05),(1.84,1.11,.74))
 for q in range(6):
  a=spin(q/6)+.4
  link(inn,'seam'+str(q),tip-xyz(.17,.21,0),tip+xyz(cos(a)*u(.32,.68),-.17,sin(a)*.6),.016,ink,'thorn')
 inn('impact','rock15',tint(stone,1.04),tip+xyz(.1,.46,.35),ry(.32),(1.16,.81,1.15))""")
sub('inn(\'shelf\',\'box\',(.33,.396,.412),xyz(cross.x+1,cross.y-.15,ground-.593),I,(9.89,6.84,1.18))',"""inn('shelf','box',(.33,.396,.412),xyz(cross.x+1,cross.y-.15,ground-.593),I,(9.89,6.84,1.18))
 for j in range(33):
  inn('lip'+str(j),'rock'+str(10+j%8),tint(stone,u(.8,1.21)),xyz(cross.x+u(-3.8,5.67),cross.y+u(-3.48,-2.04),ground-.56),rz(j),(1.12,.83,.62))""")
sub('for i in range(19):','for i in range(19):')
sub('(.423*rad,.443*rad,h)','(.46*rad,.46*rad,h)')
sub("print('Animation',len(objects),flush=True)","print('Animation',len(objects),flush=True);(here/'keys.json').write_text(json.dumps(list(objects)))")
sub('(.31,.01),(.62,.143)','(.31,.01),(.62,.143)')
sub('for i in range(10):tree','for i in range(10):tree')
# trim
sub('link(fn,\'sock\'+sign,knee,lerp(knee,ankle,.31),.081,hem,\'taper\')',"""link(fn,'sock'+sign,knee,lerp(knee,ankle,.33),.092,hem,'taper')""")
path.write_text(t,'utf8')


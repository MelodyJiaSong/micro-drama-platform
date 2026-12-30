from moonlib696 import *
from moonsculpt696 import carving
def shrine(R):
 R.zone('palace','01 · 主供殿')
 B=R.block;M=R.M;yy=Y(52);xx=X(94.5);after=R.state=='shuiyue_after'
 R.group('altar','龛 · 花头券石与石台',True)
 # face of niche lies on the west wall. Base projects 0.10m.
 R.pin('供台',B('青石供台',xx-1.014,yy,.642,2.177,6.46,1.284,'wall',.015))
 for name,z,w,d,h,c in [('趾石',.076,6.587,2.347,.15,'base'),('沿线',.174,6.507,2.309,.046,'trim'),('带石',.292,6.464,2.261,.17,'base'),('飞檐',1.009,6.514,2.291,.097,'trim'),('束腰',1.109,6.589,2.351,.078,'base'),('边檐',1.196,6.482,2.276,.121,'trim'),('背光',1.303,6.415,2.187,.118,'base')]:
  B(name,xx-1.031,yy,z,d,w,h,c,.011)
 for i in (-1,1):
  B('侧室龛壁',xx-1.072,yy+i*3.239,3.258,2.314,.253,6.515,'base',.014)
  B('石质额枋',xx+.016,yy+i*3.269,3.34,.17,.265,6.562,'wall',.011)
  for dd in (.047,.133):
   B('阴刻线脚',xx+.105,yy+i*(3.08+dd),2.878,.034,.023,3.146,'trim',.006)
 B('后龛',xx-2.269,yy,3.253,.231,6.576,6.506,'dark')
 # Profile of the stepped stone arch. Three curved shoulders blend into one lintel.
 half=[]
 for cy,cz,dy,dz in [(2.46,4.43,.632,.661),(2.,5.091,.46,.363),(1.471,5.454,.529,.489)]:
  for i in range(15):
   t=i*pi/28
   half.append((cy+dy*cos(t),cz+dz*sin(t)))
 arch=[(-a,b)for a,b in half]+[(a,b)for a,b in half[::-1]]
 va=[];fa=[]
 for j,(y,z)in enumerate(arch):
  for x,t in [(xx+.11,z),(xx+.11,6.682),(xx-2.208,6.682),(xx-2.208,z)]:va.append((x,yy+y,t))
  if j:
   for k in range(4):
    l=j*4+(k+1)%4;r=j*4+k;fa.append((r-4,r,l,l-4))
 R.mesh('三折花龛',va,fa,M['wall'])
 for rad,col in [(.037,'trim'),(.074,'dark'),(.125,'wall')]:
  R.thread('龛额线脚',[(xx+.117,yy+a*(1+.242*rad),z+rad)for a,z in arch],.015 if rad<.08 else .032,M[col])
 R.group('central','一尊 · 古铜跏趺坐像',True)
 R.pin('古铜坐像',carving(R,(xx-1.123,yy,1.362),3.496,0))
 for i in [-1,1]:
  R.group('statue'+str(i),('左' if i<0 else '右')+'胁侍 · 白石立像',True)
  R.pin('白石立像'+('左'if i<0 else '右'),carving(R,(xx-.777,yy+2.316*i,1.362),3.177,i))
 R.group('wicks','台前细烛与背龛供灯')
 for i in range(-12,13):
  candle(R,xx-.057,yy+.237*i,1.362,U(.129,.173),not after and i%17!=14,.61 if i%3==0 else 0)
 for i in [-1,1]:
  for j in range(1,8):
   candle(R,xx-.059-.23*j,yy+i*2.855,1.362,.198,not after,.34 if j%2 else 0)
 for i in range(-11,12):candle(R,xx-2.018,yy+i*.239,1.362,.183,not after,.84 if i%2==0 else 0)
 # Freestanding altar. The table and the plinth leave a neck of passable floor on the sides.
 R.group('table','六支红烛与翘头供案',True)
 x=X(95.86);w=4.492
 R.pin('供案',B('供案厚板',x,yy,.916,.758,w,.094,'cedar',.012))
 B('案面',x,yy,.969,.773,w+.012,.018,'cedar',.005)
 for i in [-1,1]:
  for s in [-1,1]:
   b=yy+s*(w/2-.343);a=x+i*.284
   B('供案足',a,b,.44,.097,.111,.88,'cedar',.009)
   B('铜包脚',a,b,.029,.109,.124,.058,'ore',.005)
   B('肩座',a,b,.808,.134,.175,.155,'cedar',.008)
  B('牙板',x+i*.288,yy,.816,.078,w-.569,.124,'cedar',.011)
  B('牙板线脚',x+i*.313,yy,.758,.041,w-.607,.012,'leaf')
  for h in (.191,.297,.791):B('腿间横枨',x,yy+i*(w/2-.343),h,.631,.074,.066,'cedar')
  def corner(t,q):
   return (x+(q-.5)*.778,yy+i*(w/2-.124+t*.3),.978+t**2*.098)
  R.sheet('翘头',corner,M['cedar'],16,3,.068*i)
  R.rod('案头',(x-.392,yy+i*(w/2+.176),1.079),(x+.392,yy+i*(w/2+.176),1.079),.026,M['cedar'],N=26)
 for j in range(6):
  ob=candle(R,x+.07,yy+(j-2.5)*.576,.978,.217,not after or j in [1,4],1.03)
  if j==2:R.pin('案上朱烛',ob)
 # red rug and two separate thin prayer cushions
 R.group('rug','金线横毯与两只跪垫')
 R.pin('织毯',carpet(R,'绒毯',X(100),yy,2.808,6.173))
 R.group('kneel','两处跪垫位置',True)
 for j in [-1,1]:
  shift=after and j==1
  sy=yy+j*1.13+(.198 if shift else 0);sx=X(98.543)+(.595 if shift else 0)
  turn=-.53 if shift else 0
  def foot(a,b,t):return (sx+a*cos(turn)-b*sin(turn),sy+b*cos(turn)+a*sin(turn),t)
  mat= B('跪垫',sx,sy,.079,.698,.781,.124,'seat',.063,(0,0,turn))
  R.pin('左跪垫' if j<0 else'右跪垫',mat)
  L=.344;W=.385
  pts=[]
  for i,jj,a in [(1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,1.5*pi)]:
   for t in range(7):
    aa=a+t*pi/12
    pts.append(foot(i*(L-.035)+cos(aa)*.035,jj*(W-.035)+sin(aa)*.035,.079))
  R.thread('手缝滚边',pts,.005,M['edge'],False,True)
  def tuft(u,v):
   return foot((u-.5)*.627,(v-.5)*.712,.139+.025*(sin(pi*u)*sin(pi*v))**.752)
  R.sheet('绒面微鼓',tuft,M['seat'],19,19,.004)
 # incense
 R.group('pot','敞口兽足炉',True)
 cx=X(103.5);cy=Y(52.36)
 pr=[(.117,.144),(.129,.202),(.153,.279),(.197,.329),(.247,.369),(.302,.386),(.388,.386),(.458,.353),(.506,.312),(.531,.309),(.548,.327),(.561,.335),(.589,.33),(.603,.309),(.599,.27),(.584,.255),(.527,.256),(.443,.289),(.341,.298),(.277,.248),(.256,.041)]
 R.pin('兽足铜炉',R.lathe('敞口炉身',cx,cy,0,pr,M['green'],88))
 for h,r,d,c in [(.146,.251,.011,'bronze'),(.215,.346,.006,'bronze'),(.482,.336,.009,'bronze'),(.514,.315,.008,'leaf'),(.578,.33,.008,'bronze'),(.599,.306,.005,'leaf')]:
  R.rim('错铜线',cx,cy,h,r,d,c,N=68)
 for j in range(3):
  t=j*math.tau/3+pi
  a,b=cx+.274*cos(t),cy+.274*sin(t)
  R.lathe('兽足',a,b,0,[(0,.069),(.012,.082),(.042,.078),(.066,.066),(.108,.058),(.123,.078),(.173,.088),(.218,.071)],M['bronze'])
  R.ball('兽首',a,b,.173,.083,.07,.075,'green',(0,0,t))
  for k in [-1,1]:R.ball('耳',a+.058*cos(t+.733*k),b+.058*sin(t+.733*k),.199,.031,.026,.044,'bronze')
 for k in [-1,1]:
  ears=[(cx,cy+k*.338,.417),(cx,cy+k*.41,.478),(cx,cy+k*.427,.624),(cx,cy+k*.402,.658),(cx,cy+k*.357,.65),(cx,cy+k*.346,.568)]
  R.thread('炉耳',ears,.027,M['bronze'],True)
 for j in range(24):
  t=j*2*pi/24
  pts=[]
  for i in range(26):
   a=i/25*math.tau
   phi=t+.093*sin(a)+.017*sin(3*a)-.016*cos(a)
   z=.355+.088*cos(a)
   r=.39-.019*(cos(a)*cos(a))+.004*sin(4*a)
   pts.append((cx+r*cos(phi),cy+r*sin(phi),z))
  R.thread('卷云',pts,.00447,M['bronze'],False,True)
  for sign in [-1,1]:
   def shape(i):
    a=i/35*math.tau*1.365+.855;u=.991-.987*i/35
    phi=t+.081*u*cos(a)*sign
    z=.352+sign*(.032+.042*u*sin(a))
    r=.3895-.009*((z-.35)/.095)**2
    return (cx+r*cos(phi),cy+r*sin(phi),z)
   R.thread('勾云纹',[shape(i)for i in range(36)],.0029,M['bronze'])
  for d,z0,rr in [(-1,.212,.342),(1,.479,.339)]:
   pts=[]
   for f in range(13):
    t1=t+(f/12-.5)*math.tau/24
    z=z0+.017*d*abs(f/6-1)
    r=rr-.011*abs(f/6-1)+.005
    pts.append((cx+r*cos(t1),cy+r*sin(t1),z))
   R.thread('三角雷纹',pts,.0039,M['green'])
 R.lathe('香灰',cx,cy,0,[(.336,.293),(.391,.284),(.411,.195),(.423,.054)],goldstone('炉灰','817466',.94),50)
 # corner coffer, at wall. Offset beyond the last playable floor cell.
 R.group('relic','北侧石座与铜扣木匣',True)
 x=X(94.79);y=Y(42.391)
 R.pin('石座',B('边角小石座',x,y,.449,.641,.687,.898,'wall',.011))
 B('石座沿',x,y,.881,.688,.729,.102,'trim',.009)
 R.pin('木匣',B('木匣',x,y,1.026,.344,.507,.188,'cedar',.012))
 B('匣盖',x,y,1.152,.347,.512,.07,'cedar',.011)
 B('铜合口',x+.173,y,1.12,.005,.51,.009,'leaf')
 for s in [-1,1]:
  B('包角',x+.172,y+s*.232,1.054,.009,.026,.233,'ore')
 B('匣扣',x+.18,y,1.091,.021,.053,.096,'leaf',.009)
 R.rim('铜环',x+.2,y,1.073,.022,.004,'leaf',(0,pi/2,0))
 if after:fall(R)
def fall(R):
 # A disturbed section of the vigil without duplicating any props in the base case.
 R.group('damage','遇袭后 · 倒灯与散叶',True)
 x=X(105);y=Y(57);M=R.M
 R.pin('倾覆灯台',R.lathe('卧灯',x,y,.196,[(0,.161),(.015,.196),(.042,.159),(.077,.137),(.131,.062),(.741,.036),(.762,.081),(.803,.139),(.864,.19),(.882,.192)],M['bronze'],46,(0,pi/2,-.667)))
 for i in range(7):
  a=U(0,pi);p=(x+U(.4,.82),y+U(-.89,-.34),.028)
  R.rod('断烛',p,(p[0]+.12*cos(a),p[1]+.12*sin(a),p[2]),.024,M['wax'])
 t=mat('枯叶','966233',.869,style='leaf')
 for i in range(34):
  x=U(-2.4,1.6);y=U(8.891,13.63);a=U(0,math.tau)
  R.ball('落叶',x,y,.004,.083,.026,.0033,t,(0,0,a),N=10,K=5)


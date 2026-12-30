"""独立纸影版。唯一叙事输入 timeline.json，所有像素由 Python 路径逐帧绘制。"""
import math,random,sys,subprocess,json,skia as sk
from math import sin,cos,pi
from pathlib import Path
I=Path(__file__).resolve().parent
tl=json.loads((I/'timeline.json').read_text('utf8'))
paper=sk.Surface(1280,720); c=paper.getCanvas()
def p(k):return sk.Paint(Color=int('ff'+k if len(k)==6 else k,16),AntiAlias=True)
def box(x,y,w,h,k):c.drawRect(sk.Rect.MakeXYWH(x,y,w,h),p(k))
def oval(x,y,w,h,k):c.drawOval(sk.Rect.MakeXYWH(x-w,y-h,2*w,2*h),p(k))
def path(k,*pts):
 u=sk.Path();u.moveTo(*pts[0])
 for xy in pts[1:]:
  if len(xy)==2:u.lineTo(*xy)
  else:u.quadTo(*xy)
 u.close();c.drawPath(u,p(k))
def line(x,y,X,Y,w,k):
 q=p(k);q.setStrokeWidth(w);q.setStrokeCap(sk.Paint.kRound_Cap);c.drawLine(x,y,X,Y,q)
def grad(y,Y,a,b):
 q=sk.Paint();q.setShader(sk.GradientShader.MakeLinear([(0,y),(0,Y)],[int(a,16),int(b,16)]));c.drawRect(sk.Rect.MakeXYWH(-100,y,1500,Y-y),q)
ink='15232a';gold='e6bb77';dark='111e22'
def world(loc):
 global c
 layer=sk.Surface(1440,790);c=layer.getCanvas();c.translate(80,20)
 R=random.Random(loc);U=R.uniform
 night=loc in ['grove','raid','road','shed','home'];snow=loc in ['pine','snow']
 grad(-20,600,*(['ff172835','ffab8e76' if loc=='raid' else 'ff88a4a2'] if night else ['ff8ba6ad','fff4f3e9'] if snow else ['ffdaaa7d','ffffe8bb']))
 oval(910,155,87,87,'fff4d6' if night else 'ec6946')
 for j in range(4):
  h=270+j*59;a=U(1,5);b=U(0,6)
  pts=[(x,h+55*sin(x/163+a)+27*sin(x/69+b)+15*sin(x/29+a)+U(-10,12)) for x in range(-90,1400,6)]
  path(['35446266','5540565b','77526868','99546561'][j],(-90,720),*pts,(1400,720))
  grad(h,h+92,'00d0d1bc','60d0d1bc')
 if loc=='bank':
  grad(383,572,'ffdbc3a1','ff567677')
  for j in range(350):
   x=U(-80,1360);y=U(383,570);line(x,y,x+U(6,92),y,1.6,'60ffffdc')
  for x,y in [(845,410),(955,430),(215,456)]:
   path(ink,(x-38,y),(x+36,y-4),(x+23,y+6),(x-21,y+8));line(x,y,x,y-79,2,ink);path('e8d5b1',(x-1,y-73),(x-29,y-13),(x-1,y-14))
 if loc in ['bank','grove','pine','road','snow','raid']:
  for j in range(18 if loc in ['grove','pine','road'] else 5):
   x=U(-42,1322);L=U(80,490);w=L/21;k=R.choice(['9f233e42','a1405858','94405850'])
   path(k,(x-w,559),(x+30,552-L),(x+w,560))
   for l in range(13):
    y=555-L+l*L/20;s=U(.65,1.35)*L*(l+3)/73
    path(k,(x+19,y-45),(x+s+22,y+21),(x+32,y+11),(x-s+15,y+34))
    if snow:line(x+20,y-36,x-s+15,y+26,4,'aaf5f8fd')
 if loc in ['snow','raid','bank']:
  for x,y,s in [(47,490,1),(1110,482,.84)]:
   c.save();c.translate(x,y);c.scale(s,s);box(-200,-209,400,260,'533f35')
   for j in range(-173,180,73):
    box(j,-161,50,129,'f3ae64');box(j+24,-161,3,129,ink)
    for l in range(-150,-32,15):box(j,l,50,3,ink)
   path(ink,(-292,-250),(-180,-209,-108,-333),(114,-333),(170,-230,310,-251),(246,-190),(-230,-185))
   line(-115,-334,115,-334,9,'f1eff1' if snow else dark);c.restore()
 if loc in ['inn','shed','home','bed','stop','last']:
  box(-80,-20,1440,590,'4f3029')
  for x in range(-60,1350,210):
   grad(70,468,'ffad6b42' if night else 'ffca9964','ffedcb8c' if night else 'ffffe4ae')
   break
  for x in range(-60,1350,210):
   box(x,0,28,572,'311e1b')
   for j in range(0,190,26):box(x+26+j,69,5,400,'67442c')
   for y in [98,132,385,409]:box(x,y,210,8,'563925')
  for x in [105,1129]:
   line(x,0,x,112,6,dark);oval(x,139,53,61,'b13f25');oval(x,139,32,59,'dc6731');box(x-28,75,56,12,dark);box(x-28,191,56,11,dark);box(x-6,202,12,57,'b03325')
  box(-80,455,1440,12,ink)
 grad(544,762,'ffbfc9c5' if snow else 'ff655447' if not night else 'ff384549','ff172530')
 for j in range(560):
  x=U(-80,1360);y=U(546,743);line(x,y,x+U(8,84),y,1,'24303128')
 for j in range(14000):oval(U(-75,1360),U(-15,740),.7,.8,'14552211')
 c=paper.getCanvas();return layer.makeImageSnapshot()
def horse(t):
 for a in [-1,1]:
  for b in [-1,1]:
   y=a*b*39*sin(t*14);line(a*64,20,a*79+y,72,16,dark);line(a*79+y,72,a*65+y*1.7,130-abs(y)*.63,11,dark)
 oval(0,0,106,45,'2e2626');path('2e2626',(55,10),(98,-138),(135,-91),(142,14));oval(130,-83,55,29,'392a27');oval(128,-92,4,4,gold)
 path(ink,(-78,-23),(-162,-48,-204,4),(-148,-10,-103,49))
 line(161,-72,53,-71,3,gold)
def figure(i,m,t,u,x,y,s,face,r):
 k=['','77503e','943e26','29505a','423933','6d3440','a7c2b1','d1c49e','284169','743727'][i] if i<=9 else '303d47'
 a=sin(pi*u);h=min(1,max(0,(u-.22)*2.55));b=h*h*(3-2*h);strike=sin(pi*b)
 dead=m in ['fall','down','drag'];ride=r['n'] in (45,46);girl=i in (5,6)
 x+=face*(110*u if m in ['walk','leave','pull','drag'] else 97*strike if m in ['thrust','slash','kick'] else -80*strike if m in ['dodge','recoil'] else 0)
 c.save();c.translate(x,y);c.scale(face*s,s);oval(0,1,140,10,'7115252b')
 if ride:c.translate(0,-127+sin(t*13)*6);horse(t)
 if dead:c.rotate(-87*(b if m=='fall' else 1))
 if m=='kick':c.translate(0,-74*strike)
 for j in [-1,1]:
  X=30*j+ (j*47*sin(t*6) if m in ['walk','leave','pull'] else 0);Y=0
  if ride:X=j*32;Y=58
  if j==1 and m=='kick':X+=133*strike;Y-=136*strike
  line(j*10,-127,X,Y-10,26,ink);line(X-9,Y-6,X+29,Y-6,14,dark)
 c.translate(0,-138 if not ride else -69);c.rotate(3*sin(t*2+i)+(37*a if m in ['bow','bend','faint','pull'] else -17*a if m in ['recoil','dodge'] else 18*strike if m in ['slam','thrust','kick'] else 0))
 path(k,(-37,-99),(33,-95),(64,94),(-90-10*sin(t*2),101),(-40,51,-37,-99))
 path('4520151a',(-35,-86),(7,8),(-60,88),(-96,102))
 line(-36,-90,26,-9,7,gold);line(27,-90,-23,-7,11,ink);line(-42,-8,43,-8,15,'3e2624');box(13,-15,21,15,gold)
 c.save();c.translate(0,-104);c.rotate(4*sin(t*4)+(18*a if m in ['turn','ask','look','flower'] else 0))
 skin='f1c694' if girl else 'cd9265';hair='bfb3a0' if i in [1,7] else dark
 oval(0,-34,37,50,skin);path(skin,(31,-55),(48,-31),(32,-29))
 path(hair,(-35,2),(-77,-92,4,-89),(34,-86,40,-65),(9,-58),(-10,-31),(-10,4))
 oval(-19,-93,21,20,hair);line(-44,-81,9,-82,5,gold)
 if not girl and i not in (8,15):path(hair,(4,-21),(35,-13),(27,33 if i in [1,7] else 14),(2,-2))
 if girl:
  path(dark,(-43,-50),(-63,20,-81,76),(-16,-6));oval(-12,-10,5,6,gold)
  if i==6 and r['n']>=51:
   for j in range(6):oval(-22+10*cos(j),-78+10*sin(j),7,8,'fffbed')
 line(12,-52,30,-46,4,dark);line(18,-40,28,-40,2,dark);oval(25,-39,2.8,3,dark)
 c.restore()
 for j in [-1,1]:
  X=(57+17*a)*j;Y=8+6*sin(t*2+j)
  if m in ['point','invite','ask','offer','order','beckon','reach','bowl','open','paper','pair','reveal','rescue','clap','bow','pull','bound','flower','guard','stand','look']:
   X=(84+j*29)*(1+.22*a);Y=-43-39*a
   if m in ['order','point','invite']:Y-=51*a
   if m=='bound':X=-53;Y=10
   if m=='flower':X=18;Y=-40-128*b
  if m in ['slash','throw','swing','slam','thrust','return','halberd','drop','break']:
   X=56+94*strike+j*31;Y=-93+ (118*b if m=='slam' else -76*(1-b) if m in ['slash','swing','throw'] else 65*b if m=='drop' else -14*strike)
  line(0,-79,X*.54,Y*.48-13,49,k);line(X*.54,Y*.48-13,X,Y,36,k);line(X*.81,Y*.8-4,X,Y,8,gold);oval(X,Y,11,10,skin)
  if j==1:
   c.save();c.translate(X,Y)
   if m in ['thrust','return','halberd','slash','swing','drop','guard']:
    if m=='drop':c.translate(0,146*b)
    c.rotate({'thrust':-9+12*strike,'return':-168+182*b,'slash':-109+153*b,'swing':-100+153*b,'drop':-76+76*b}.get(m,-63+19*a))
    line(-80,0,172,0,7,'322321');path('eee4ca',(159,-9),(215,0),(159,10));line(151,-1,115,16,7,'bf3421')
   if m=='bowl':path('e5ddba',(-42,-21),(43,-21),(21,1),(-22,1))
   if m=='paper':box(-52,-54,74,103,'ebd5a5')
   if m=='pair':
    for q in [-1,1]:line(q*22,0,q*31,-110,7,'eee4cf');box(q*24-16,-18,32,5,gold)
   if m=='throw':oval(553*b,-152*strike,20,20,ink)
   c.restore()
 c.restore()
def paint(r,bg,f):
 u=f/max(1,r['duration']*12-1);t=f/12;n=r['n']
 c.save();c.translate((u-.5)*47,0);c.drawImage(bg,-80,-20);c.restore()
 lead=r['lead'];actors=list(map(int,r['actors']));m=r['moves']
 actors.sort(key=lambda i:(i!=lead,str(i)not in m,i>9,i!=r['who']))
 wide=n in [1,5,10,11,12,17,20,21,24,28,29,31,34,35,37,38,39,40,44,45,46,54]
 if not wide:actors=actors[:2 if r['lens']<45 else 1]
 if n in (20,21,39,40):actors=[lead,7 if n<=21 else 9,2 if n<=21 else 3]
 if n in (45,46):actors=actors[:2]
 right=lead in [1,4,7,8,9]
 if n in (45,46):right=False
 s0=1 if not right else -1
 c.save();c.translate(640,345);z=(1+.072*u);c.scale(z,z);c.translate(-640,-345)
 for j in reversed(range(len(actors))):
  i=actors[j];side=s0*(-1)**j;d=1 if len(actors)==1 else 1+2*(j//2)
  X=640-side*(62 if len(actors)==1 else (117*d if wide and len(actors)>3 else 244 if not wide else 162*d))
  Y=582-14*j;S=1.24-.06*j if wide else 1.72 if len(actors)>1 else 2.07
  if len(actors)==1:Y=744
  if n in [45,46]:side=1;X=262+j*553+177*u
  if n==31:side=1;X=624-j*69+215*u
  if n in [30,41] and j==1:X=735;side=-1;S=1.15
  if i==15:S*=.65
  if n==56:Y=790;S=1.99
  figure(i,m.get(str(i),''),t,u,X,Y,S,side,r)
 if r['place'] in ['inn','home','last','stop'] and n!=56:
  box(481,460,338,27,'382624');box(510,481,24,105,dark);box(764,481,24,105,dark)
  for x in [561,730]:path('eddeba',(x-26,437),(x+26,437),(x+11,460),(x-14,460))
 if n in [24,45]:
  X=1440-1830*u;Y=196+167*u;line(X,Y,X+180,Y-16,4,ink);path(ink,(X,Y),(X+29,Y-11),(X+29,Y+5))
 c.restore()
 if r['place'] in ['snow','pine','raid','grove','bank','road']:
  snow=r['place'] in ['snow','pine'];fire=r['place']=='raid'
  for j in range(134 if snow else 44):
   X=(j*157.4-t*62+sin(j+t)*27)%1280;Y=(j*j*21.6+t*(-114 if fire else 66+j%4*11))%720
   oval(X,Y,1+j%4,2 if snow else 4,'cfffffff' if snow else 'b2e97736' if fire else '7154381f')
 grad(478,720,'0012212b','ed10191d')
if __name__=='__main__':
 test='test' in sys.argv;last=None
 if not test:enc=subprocess.Popen(['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgra','-s','1280x720','-r','12','-i','pipe:0','-vf','fps=24','-c:v','libx264','-threads','6','-preset','veryfast','-pix_fmt','yuv420p','-crf','16',str(I/'ink.mp4')],stdin=subprocess.PIPE)
 for r in tl:
  if last!=r['place']:last=r['place'];bg=world(last)
  for f in ([r['duration']*6] if test else range(r['duration']*12)):
   paint(r,bg,f);snap=paper.makeImageSnapshot()
   if test:(I/('ink%02d.jpg'%r['n'])).write_bytes(bytes(snap.encodeToData(sk.kJPEG,90)))
   else:enc.stdin.write(snap.tobytes())
  if not test:print('shot',r['n'],flush=True)
 if not test:enc.stdin.close();assert enc.wait()==0
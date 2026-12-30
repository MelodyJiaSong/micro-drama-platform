"""同一地点在每个镜头沿用同一地坐标，出门、扩散、复位、岔路分开调度。"""
from conform import *
from math import sin,cos,radians,atan2,pi,dist
import copy
orig=get(I/'timeline.json')
seq=get(V/'edit.json')
people={str(speaker(c)):name for c,name in names.items()}
people.update({'11':'随骑','12':'黑衣人','13':'弓手','14':'店伴','15':'孩童','16':'村民'})
places=get(I/'places.json')
places.update(yard=['bg3','郭杨两家门前','初秋暮色','招呼饭食和夜猎'],shut=['bg3','曲三酒店门口','积雪后','紧锁的店门'],guo=['bg118','郭家','雪日','两个孩子，两柄信物'],deal=['bg6','临安城外驿舍','雨夜','以银子和罪名换人'],turn=['bg104','柳树下至官道','微明','另一条路'],journey=['bg73','柳堤官道','次日','寻人与往北'],market=['bg74','嘉兴街道','日中','到店投宿'])
def baseline(n):return {int(k):list(v) for k,v in orig[n-1]['actors'].items()}
def pt(x,y,yaw,c=''):return [x,y,yaw]+([c]if c else[])
def stage(r):
 sid,pl=r['sid'],r['place'];prefix=sid[0];j=int(sid[1:3])
 if sid in ('a41','c21','c40','f14','d12'):pl=r['place']={'a41':'yard','c21':'snow','c40':'pine','f14':'market','d12':'home'}[sid]
 if sid=='c40':r['location']='杨家后门外'
 if sid=='a41':r['location']='郭家后院'
 if sid=='c21':r['location']='杨家门前'
 if sid=='d12':r['location']='杨家堂屋'
 cast=list(map(speaker,r['cast'].replace('0','')))
 who=r['who'];hero=cast[0]if cast else 0
 l=pt(-.62,-.32,55);h=pt(.57,-.23,-55);q=pt(0,.7,1)
 props=[];s={}
 def setpos(k,*args):s[k]=pt(*args)
 if pl=='bank':
  s=baseline(1);s[3]=pt(-.34,-1.23,150);s[2]=pt(-1.14,-.89,130)
  if j<=4:s[14]=[-2.52,-1.41,121];s[16]=[1.95,-.63,-72];s[15]=[1.07,-1.28,-126]
  else:s={k:v for k,v in s.items() if k<4};s[1]=pt(.31,.18,-44);s[3]=pt(-1.46,.2,75);s[2]=pt(-.77,-.62,124)
 elif pl=='inn':
  s=baseline(6);s[4][2]=-38
 elif pl=='yard':
  s={2:pt(-1.55,-2.02,46),3:pt(1.15,-1.65,-44),5:pt(-.68,-2.29,-56),6:pt(.46,-1.81,-42)}
  if j==21:s={2:pt(-.63,-2.97,166),3:pt(.28,-3.06,169)}
  if j==26:s[2][2]=-40;s[3][2]=-50
 elif pl=='grove':
  s=baseline(10);s[2][2]=86;s[3][2]=93;s[4][2]=-50
  if j<29:s={k:v for k,v in s.items()if k in [2,3]}
  if j>32:s={k:v for k,v in s.items()if k<=4}
  if j>=35:s.update({2:pt(-1.13,.06,86),3:pt(-.48,-.94,132),4:pt(.24,-.04,-58)})
  if j==41:s.pop(4);s[3]=pt(.37,-.22,-55)
 elif pl=='guo':
  s={5:pt(-.71,.45,63,'sit'),6:pt(.07,.12,-48,'sit'),2:pt(.97,.76,-61)}
  if j in (3,4):s.pop(2)
  if prefix=='c':s={5:pt(-.68,.51,54,'sit'),2:pt(.07,.18,-53,'sit')}
 elif pl=='shut':
  s={3:pt(-1.4,-1.23,159)}
 elif pl=='home':
  s=baseline(18)
  s[3]=pt(-1.53,.59,-147,'sit');s[2]=pt(-2.51,.61,142,'sit')
  s[6]=pt(-.91,1.53,-55)
  if sid in ['b06','b07','b08','b19','c22','c23','c24','c41','c42','d01','d02','d03','d09','d10']:s.pop(7)
  if sid in ['b07','b08','b14','b15','b29','b30','b31','b32','c16','c17','c18','c19','c20','c24']:s.pop(6,None)
  if sid in ('b16','b17','b18','b19'):
   s[3]=pt(-.99,1.01,-104)
   s[6]=pt(-.66,2.18,-54)
  if sid in ('c13','c14','c15'):
   s[7]=pt(-2.42,2.31,27,'sit');s[6]=pt(-1.65,2.24,-38,'sit');s[3]=pt(-1.03,1.58,-84)
   s[2]=pt(-3.23,1.57,57)
  if sid in ('c41','c42','d01','d02','d03'):
   s={6:pt(-2.48,.65,110,'sit'),3:pt(-1.56,.7,-108,'sit')}
  if sid.startswith('d')and j>=9:s={6:pt(-1.39,.26,48),3:pt(-.39,.33,33)}
 elif pl=='snow':
  s=baseline(17)
  if sid in ['b09','b10']:s[7]=pt(1.59,-2.59,-63)
  if sid=='b12':s={7:pt(.13,-1.86,-78),3:pt(-.84,-1.86,77)}
  if sid=='c21':s[7]=pt(1.13,-2.06,98)
  if prefix=='c' and j<=9:
   s={7:pt(-1.3,-1.67,48,'up'),8:pt(1.01,-2.43,-60,'ride'),10:pt(.28,-.64,-61,'ride'),11:pt(2.48,-1.1,-42,'ride'),12:pt(3.32,-2.5,-67),13:pt(1.33,.21,-62)}
   if j==5:s[8]=pt(.71,-2.59,-66,'ride')
   if j==6:s={8:pt(.97,-2.13,-58)}
   if j==7:s={3:pt(-1.39,-1.09,43),2:pt(-2.14,-1.29,52)}
   if j==8:s={7:pt(-.93,-2.03,79),10:pt(.37,-2.02,-62,'ride'),11:pt(2.34,-1.1,92,'ride')}
   if j==9:s={7:pt(-1.28,-1.76,49),2:pt(-.39,-1.73,35),10:pt(.17,-2.36,35)}
  if sid in ['c10','c11','c12']:s={2:pt(.27,-2.1,-57),3:pt(-.77,-2,46)}if j<12 else{3:pt(.03,-1.87,-35),6:pt(-.58,-2.14,62)}
 elif pl=='pine':
  s=baseline(30 if j in (29,30,31,32,33)else 29)
  if j==33:s[6]=pt(-1.23,-.55,-48)
  if not cast:s={}
 elif pl=='shed':s=baseline(33 if j==39 else 32)
 elif pl=='deal':s={8:pt(-.61,.31,50,'sit'),9:pt(.6,.27,-48,'sit')}
 elif pl=='raid':
  s=baseline(35)
  if j in (11,13,16):s={9:pt(.03,-1.85,-8,'ride'),10:pt(1.38,-1.21,10),11:pt(-1.36,-1.02,-25),12:pt(2.29,-1.36,0),13:pt(-2.27,-1.74,38)}
  if j==12:s={6:pt(-1.69,-1.31,53),3:pt(-.76,-1.45,-40)}
  if j in (15,17):s={2:pt(-1.85,-1.51,20),5:pt(-2.54,-.85,21)}
  if j==14:s={3:pt(-.66,-1.57,63),10:pt(.54,-1.68,-55),11:pt(1.04,-2.43,-44)}
  if 18<=j<=20:
   s={3:pt(-.74,-2.78,60,'ride') if j==18 else pt(-.22,-1.89,-117 if j==19 else -73),6:pt(-1.62,-1.56,48)if j==18 else pt(.59,-2.79,67,'ride'),2:pt(-1.36,-1.39,-75),10:pt(-2.83,-1.7,64),11:pt(1.7,-.56,-63)}
   if j>=19:s[5]=pt(-.01,-2.55,67,'pillion')
  if j in (21,22):s[5]=pt(-.78,-1.38,24,'kneel');s[6]=pt(-.13,-1.56,-28,'kneel')
  if j in (23,24,25):s[2]=pt(-.45,-2,73);s[3]=pt(-1.42,-2.03,66)
  if j in (26,34):s={5:pt(-.69,-2.2,-56),6:pt(.72,-2.24,48),10:pt(-1.43,-1.67,-72),11:pt(1.48,-1.78,70)}
  if 27<=j<=33:s=baseline(38);s[3][1]=-1.34
  if j>=35:s={3:pt(-.58,-1.86,46,'kneel'),2:pt(-.25,-2.26,-17,'kneel')}if j!=38 else{3:pt(-.06,-2.13,74,'ride')}
 elif pl=='road':
  s=baseline(42)
  if j==1:s[10]=pt(1.52,.14,-70);s[3]=pt(.05,-.53,69);s[6]=pt(-.66,-.17,39)
  if j>=5:s={6:pt(-.51,-.39,64),3:pt(.33,-.41,-61)}
  if j in (8,9):s[3]=pt(1.13,.23,-117 if j==9 else -75)
  if j in (10,11):s=baseline(44)
  if j==10:s.pop(3)
  if j in (12,13):s={3:pt(.31,-.27,70),5:pt(-.79,.07,69,'ride')}
  if j in (14,15,16):s=baseline(45);s[5][-1]='pillion'
  if j==14:s[10]=pt(1.46,-.68,-82);s[11]=pt(2.05,.31,-75)
  if j==15:s[12]=pt(-2.48,-1.02,117)
  if j==17:s={3:pt(1.16,1.08,107,'ride'),5:pt(-.09,-.45,61,'kneel'),10:pt(-.86,.07,42)}
 elif pl=='turn':
  s=baseline(46)
  if j==18:s={6:q,10:l,11:h}
  if j==19:s={6:pt(-.13,-.14,59,'ride'),10:pt(-1.52,.24,65),11:pt(-1.29,-.86,65),12:pt(1.44,.79,-42),13:pt(1.66,-.26,-78)}
  if j==22:s={8:pt(-.51,.22,54),6:pt(.29,-.38,-46)}
 elif pl=='bed':
  s=baseline(48)
  if sid in ['e24','f02']:s={8:l,10:h}if sid=='e24'else{6:l,8:h}
  if sid in ['e30','f01']:s.pop(8)
 elif pl=='stop':
  s={6:pt(-.66,.32,55),8:pt(.56,.53,-53)}
  if j in [3,7]:s[14]=pt(-.06,1.07,0)
  if j==7:s.pop(8)
  if j in [5,6]:s[8]=pt(.96,.45,-72,'kneel');s[6]=pt(-.73,.62,55,'sit')
 elif pl in ['journey','market']:
  state='ride' if pl=='journey'else ''
  s={6:pt(-.86,-.44,67,state),8:pt(.94,.88,-35 if j>8 and j!=14 else 76,state)}
 elif pl=='last':s=baseline(54);s[8][2]=-55
 if sid in ('f17','f18'):s[8]=pt(.81,.95,-37)
 if sid in ('f19','f20'):s.pop(8)
 return s,hero
# 每一拍明确反应人物。未列者只有呼吸、重心和视线变化。
directions="""a01 1clap
a02 1point
a03 2look 3turn
a04 1talk
a05 2offer 1bend
a06 2invite 1turn
a07 2point 3bow
a08 1open
a09 2open 1bow
a10 4turn 3beckon
a11 1bowl 2bow
a12 3ask
a13 2bowl 3reach
a14 3ask
a15 1point
a16 2talk 4look
a17 4talk
a18 2slam 1recoil 3turn
a19 1reach 2bend
a20 4turn
a21 2walk 3walk
a22 2bend 5offer
a23 5beckon 6turn
a24 6bend
a25 3bend 6reach
a26 5point 2guard 3guard
a27 2guard 3bend
a28 2guard 3guard
a29 4walk 10slash 11guard 12guard
a30 4swing 10recoil 11slash 12guard
a31 4dodge 11slash 10down
a32 4throw 10down 11down 12fall
a33 2reach 3guard 4turn
a34 4beckon
a35 2bow 3turn
a36 4offer 2look
a37 2open 3look
a38 4offer 2reach
a39 3reach 2bend 4offer
a40 4look
a41 2bend 3bend
b01 3slam
b02 3bend
b03 6bowl 5reach
b04 5bend
b05 2turn 6offer
b06 6bowl 3talk
b07 2point 3turn
b08 3offer 2turn
b09 3invite 7turn
b10 7turn
b11 2bow 3turn
b12 3reach 7break
b13 7point
b14 2drink 7turn
b15 7drink
b16 7slam 6recoil
b17 6recoil 3turn
b18 3slash 7reach
b19 3guard 2break 6leave
b20 3thrust 7dodge
b21 2guard 3swing 7dodge
b22 3feint 7walk
b23 3return 7dodge
b24 7catch 3thrust
b25 7open 3guard
b26 3guard 2bow
b27 7bow
b28 2bow 3point
b29 7talk
b30 2bowl 7turn
b31 3bow
b32 7turn 3look
c01 10order 8turn 11guard
c02 8shoot 11shoot 12shoot 13shoot
c03 7catch
c04 7throw 8recoil
c05 8spill 10guard
c06 8crawl
c07 2reach 3guard
c08 7slash 10spill
c09 2bend 10down 7point
c10 2paper 3offer
c11 3offer 2paper
c11a 6bend
c12 6faint 3reach
c13 7reach 3bend
c14 7open 3turn
c15 2turn 6talk 3bow
c16 3point 2talk
c17 7talk
c18 2bend 3turn
c19 7carve
c20 7pair
c21 3bow 2bow 7walk
c22 3open 6turn
c23 2open 6offer
c24 2reach 3reach
c25 2offer 5reach
c26 2bow 5offer
c27 6turn
c28 6walk
c29 6look 8down
c30 6bend 8down
c31 6turn 8down
c32 6reach 8down
c33 6pull 8drag
c34 8look 6bend
c35 6bowl 8reach
c36 8bowl 6turn
c37 6point 8bend
c38 8bowl
c39 6turn
c40 
c41 3bowl 6reach
c42 6bowl 3turn
d01 3reach 6bend
d02 3reach 6turn
d03 6talk 3turn
d04 8offer 9bend
d05 9reach
d06 8point
d07 8talk
d08 9bend 8turn
d09 3turn 6recoil
d10 3bend
d11 9order 10guard 11guard
d12 3guard 6reach
d13 10order 11swing 9turn
d14 3swing 10fall 11dodge
d15 2shoot 5bend
d16 9paper
d17 2shoot 5reach
d18 3rescue 6reach 10dodge
d19 3reach 5recoil 6turn 2guard
d20 2halberd 3thrust 10dodge 11recoil
d21 6recoil 5reach 10guard
d22 2turn 3guard 5bend 6recoil
d23 9order 10guard
d24 3guard 2halberd
d25 2drop 3drop
d26 5bound 6bound 10pull 11pull
d27 3bound 9point 2bound
d28 9slash 2bound 3bound
d29 2kick 9recoil 3bound
d30 2bound 9slash 10thrust
d31 2fall 9order
d32 2down 3break 9recoil
d33 3thrust 2down 9dodge 10fall 11recoil
d34 5bound 6bound 10leave 11walk
d35 3reach 2faint
d36 2reach 3bend
d37 2faint 3reach
d38 3guard
e01 3thrust 10fall 6recoil
e02 6reach 3reach
e03 6point 3turn
e04 3bend
e05 6pull 3turn
e06 3reach 6reach
e07 3bow 6reach
e08 3point 6reach
e09 3leave 6bend
e10 5break 10recoil 11turn
e11 3thrust 10fall 11dodge
e11a 3reach 5mount
e11b 3turn 5reach
e12 3bend 5look
e13 5point 3turn
e14 3thrust 10swing 11guard
e14a 10fall 3thrust 5reach
e15 12shoot 3turn
e16 3faint 5reach
e16a 3thrust 5reach 10dodge
e16b 3faint 5slip 10reach
e17 5bound 10pull 3faint
e18 6recoil 10reach 11reach
e19 12order 13slash 10guard 11recoil 6turn
e20 6faint 8reach
e21 8rescue 6faint
e22 8reach 6faint
e23 8bend 6faint
e24 8order 10bow
e25 8reveal 6look
e26 6reach 8turn
e27 8bow 6recoil
e28 6ask
e29 8bend
e30 6faint
e31 6point 8turn
e32 8bow
e33 6open 8bowl
e34 8bowl
e35 6reach 8bowl
e36 8bowl 6reach
f01 6flower
f02 8offer 6turn
f03 8point 14bow 6recoil
f04 6open 8turn
f05 8bend 6look
f06 8down 6turn
f07 14offer 6reach
f08 6look 8turn
f09 6ask
f10 8point
f11 8invite
f12 6bend
f13 6turn
f14 6walk 8walk
f15 6ask
f16 8stand
f17 6reach 8turn
f18 8talk
f19 6flower
f20 6offer"""
acts={q.split()[0]:dict(re.fullmatch(r'(\d+)([a-z]+)',k).groups()for k in q.split()[1:])for q in directions.splitlines()}
assert set(acts)=={r['sid']for r in seq}
wide='a01 a10 a21 a23 a26 a27 a29 a30 a35 a39 b01 b06 b09 b11 b19 b20 b22 b23 b28 c01 c04 c08 c21 c28 c33 c40 d01 d04 d11 d13 d14 d18 d19 d20 d21 d22 d25 d26 d28 d29 d33 d34 d38 e01 e08 e09 e11 e12 e14 e17 e18 e19 e20 e21 e22 e24 f02 f03 f05 f06 f08 f11 f14 f15'.split()
pair='a03 a06 a07 a09 a13 a16 a19 a22 a25 a28 a34 a36 a37 a38 a41 b03 b05 b07 b08 b12 b13 b14 b15 b17 b18 b21 b24 b25 b26 b29 b30 b31 c07 c09 c10 c12 c13 c14 c15 c16 c18 c22 c23 c24 c25 c26 c29 c30 c32 c35 c37 c41 c42 d02 d03 d05 d09 d12 d17 d24 d27 d30 d31 d32 d35 e02 e03 e05 e06 e07 e10 e13 e16 e23 e26 e27 e31 e33 e35 e36 f04 f07 f13 f17'.split()
propsets='a05 a31 a41 b16 c19 c20 c24 c32 c35 c40 d02 d08 d37 e36 f01 f20'.split()
def framefor(sid,k,s,mv):
 x,y,a,*aux=s[k];state=aux[0] if aux else ''
 h=1.53 if k!=15 else .99
 if state in ['ride','pillion']:h+=.97
 if state=='up':h+=1.21
 if state in ('sit','kneel'):h-=.43 if state=='sit' else .66
 if mv in ('down','drag','crawl'):h=.32
 if mv in ('bend','faint'):h-=.19
 if mv=='fall':h-=.5
 return x,y,h
def framing(r,s,hero):
 sid=r['sid'];pl=r['place'];n=r['n']
 mv=acts[sid];cast=[speaker(x)for x in r['cast']if speaker(x)in s]
 if hero not in s and s:hero=cast[0]if cast else next(iter(s))
 focuses=cast or list(s)
 near=pl in ['home','inn','deal','guo','shed','stop','bed','last']
 if sid in wide:
  if not s:return [0,-4,1.26],[0,.08,.45],30
  ids=focuses
  if len(cast)<=1:ids=list(s)
 elif sid in pair:ids=focuses[:2]or [hero]
 else:ids=[hero]
 if sid in ('b17','b18','c12','c25','e03','c14','d20','e24','d21','d30','d31','e02','e16','e36'):ids=cast[:3]or [hero]
 if sid in ('b06','b07','a10','d11','d26','d33','e01','e14','a01','c01'):ids=list(s)
 if sid=='a10':return [.08,-2.16,1.69],[-1.12,1.54,1.17],24
 if sid=='a20'or sid=='a17':return [-.7,2.56,1.26],[1,4.16,1.15],45 if sid=='a17'else 32
 if sid in ['a01','a29','a30','b09','c04','d11','d29','e21']:return [(0.95 if n%2 else -.82),(-8.8 if pl in ('bank','raid','snow')else -6.42),2.04 if sid!='c04' else 1.33],[0,{'bank':.08,'grove':.12,'snow':-1.5,'road':-.19,'turn':.22}.get(pl,-1.77),2.02 if sid in ('c04','d11','e21') else 1.22],31
 if sid in ('a35','a34','a33'):ids=[2,3]if sid!='a34' else[4]
 if sid in ('c12','b17','c13','c14','c15','c23','c41','d03'):ids=[a for a in (6,3,2)if a in s][:2]
 if sid in ('c04','c05','e15'):ids=[8]if sid=='c05'else[12]
 if sid=='e21':ids=[6,8]
 if sid=='d06':ids=[8]
 xyz=[framefor(sid,x,s,mv.get(str(x)))for x in ids]
 cx,cy,cz=[sum(x)/len(x)for x in zip(*xyz)]
 low=sid in propsets
 if low:cz-=.31
 full=sid in wide
 dmax=max(dist(tuple(x[:2]),(cx,cy))for x in xyz)
 ride=any(s[k][-1]in ('ride','pillion') for k in ids)
 width=max(2*dmax+1.02,1.08 if len(ids)==1 else 1.86)
 if full:width=max(width+.53,3 if near else 4.38)+(1.48 if ride else 0);cz-=.27 if near else .42
 if not full and ride:width+=.58
 if not full and len(ids)==1 and not ride and not near:width+=.32
 if low:width=max(1.4,width)
 if sid in ('d31','d32','c05','e14','e15','e17','c02','c03','e20','e09','e10','e13','d16','d22','d18'):width+=.9
 if sid=='a41':cz=.42
 if sid in ('b20','b22','b23','b24'):width=max(width,4.43 if sid!='b24'else 2.1)
 az=16 if n%2 else -19
 if len(ids)==1:
  a=s[ids[0]][2]
  az=(a+(-39 if a>10 else 35 if a<-10 else az))%360
  if pl=='inn'and ids[0]==4:az=-128
 if pl in ('journey','turn','market'):az=(-14 if n%2 else 13)
 if pl=='bank' and len(ids)>1:az=73 if sid in ('a03','a07')else -5
 if pl=='home':
  az={2:111,3:-103,7:0,6:8}.get(hero,0)if len(ids)==1 else 16 if n%2 else -15
  if sid in ('c16','c24','c41','c42','d01','d02','d03','b08','b07'):az=165 if n%2 else -167
 if pl=='inn':
  az={2:109,3:-104,1:-22}.get(hero,0)if len(ids)==1 else -172 if n%2 else 171
 if pl in ('grove','raid','snow','pine','yard','shut','road','stop','deal','bed','shed','last','guo'):
  if len(ids)==1 and abs(((az+180)%360)-180)>80:az=45 if n%2 else -41
 if sid=='b02':az=66
 if sid=='e15':az=137
 lens=min(r['lens'],59 if not full else 37)
 distance=width*lens/36
 if near:distance=min(distance,2.3 if not full else 3.5)
 angle=radians(az)
 z=cz+(.45 if low else .11+.1*cos(n*1.86))+(0.24 if full else 0)
 ex=cx+sin(angle)*distance;ey=cy-cos(angle)*distance
 if near:
  if pl in ['home','inn']:
   ex=max(-4.03,min(3.93,ex));ey=max(-3.2,min(3.46 if pl=='inn' else 2.71,ey))
  else:ex=max(-3.9,min(3.9,ex));ey=max(-3.15,min(1.77,ey))
 if not near and pl in ('snow','raid','shut','yard'):ey=min(ey,-.91)
 rr=dist((cx,cy),(ex,ey))
 if rr<.85:
  ey=cy-1.35;ex=cx+(.4 if n%2 else -.42);rr=dist((cx,cy),(ex,ey))
 lens=max(17,min(78,round(rr*36/width)))
 if sid in ['a22','a23','a24','a25','a26']:lens=max(28,lens)
 return [round(x,4)for x in (ex,ey,z)],[round(x,4)for x in(cx,cy,cz)],lens
fixed= get(V/'refine.json') if (V/'refine.json').exists()else{}
for r in seq:
 sid=r['sid']
 s,hero=stage(r)
 if sid=='c11a':s={6:pt(-3.37,-1.723,8)};hero=6
 if sid in ('e11a','e11b','e16a','e16b'):s={3:pt(-.49,-.18,71,'ride'),5:pt(-1.063,.019,71,'pillion')};hero=3
 if sid=='e16a':s[10]=pt(1.438,-.63,-67)
 if sid=='e16b':s[10]=pt(-1.52,-.93,17)
 if sid=='a41':s={2:pt(-.49,-1.74,54,'kneel'),3:pt(.29,-1.74,-54,'kneel')}
 if sid=='c23':
  s.pop(7,None);s[2]=pt(-2.52,.67,145,'sit');s[6]=pt(-1.17,.69,-144,'sit');s[3]=pt(-.1,2.01,-49)
 if sid=='b07':s[7]=pt(.03,3.1,71)
 if sid=='c21':s.pop(7,None);s[7]=pt(1.19,-1.57,97)
 if sid=='d35' or sid=='d36' or sid=='d37':s[2]=pt(-.29,-2.33,-35,'kneel')
 if sid=='d27':s[3]=pt(-.39,-1.7,71,'kneel');s[2]=pt(-1.31,-2.23,96,'kneel')
 if sid in ('d28','d29'):s[3]=pt(-.55,-1.33,65,'kneel')
 if sid=='c15':s.pop(7,None)
 if sid=='e24':s[6]=pt(-.73,1.38,-38,'sit')
 if sid in ('c05','c06','c29','c30','c31','c32'):r['wound']='right'
 if sid in fixed and 'actors'in fixed[sid]:s={int(k):v for k,v in fixed[sid]['actors'].items()}
 e,t,lens=framing(r,s,hero)
 r.update(lead=hero,actors={str(k):v for k,v in s.items()},actorNames={str(k):people[str(k)]for k in s},moves={k:v for k,v in acts[sid].items()if int(k)in s},eye=e,at=t,focal=lens)
 if sid in fixed:r.update(fixed[sid])
 if sid in ('e11a','e11b','e16a','e16b'):r['lead']=3
 assert r['lead'] in s or not s,(sid,r['lead'],s)
dump(V/'timeline.json',seq);dump(V/'places.json',places)
print('places',len(places),len(seq),'frames',sum(r['frames']for r in seq))

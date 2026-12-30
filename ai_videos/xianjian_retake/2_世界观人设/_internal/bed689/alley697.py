"""客栈院落反打的过街接景。沿 EP01 的院墙走向，在远近层次之间保留实景通道。"""
from roomlib import *
from courtdetail694 import age

def alley(R):
 R.group('depth','门前巷后的岔路与借景')
 B=R.box;C=R.C;tile=C['tile'];rng=random.Random(3492);U=rng.uniform
 grey=mat('柳陌背阴青石','77766C',.838,style='stone')
 earth=mat('晒场潮土','716450',.941,style='stone')
 light=mat('折巷石灰','C6B696',.915,style='stone')
 deep=mat('沿街残灰','A59677',.961,style='stone')
 tar=mat('瓦下暗部','443D34',.899,style='stone')
 age(light,'lime');age(deep,'lime');age(grey,'stone')
 B('巷外地坪',-3.4,-53.8,-.178,50.3,30.91,.19,earth)
 B('横街路基',-3.1,-39.734,-.076,45.29,4.017,.113,earth)
 # The two routes meet the north-south lane at a genuine junction.
 B('长巷石基层',-5.639,-52.364,-.085,8.451,23.55,.132,earth)
 shades=[grey,tile]+[mat('青石板脉'+n,c,.871,style='stone')for n,c in [('甲','716854'),('乙','96836C'),('丙','807D70')]]
 for j in range(35):
  y=-41.621-j*.601
  axis=-4.023+.139*(y+41.62)
  for i in range(8):
   x=axis+(i-3.5)*.683+.333*(j%2)
   B('长巷步石',x,y,-.062+U(-.001,.001),.675,.595,.116,rng.choice(shades),.008,(0,0,U(-.003,.003)))
 for j in range(5):
  y=-38.375-j*.648
  for i in range(-18,32):
   if 0<=i<15:continue
   x=-1.142-i*.624
   B('巷后横街石',x,y,-.062+U(-.001,.001),.614,.637,.116,rng.choice(shades),.01)
 # The grey wall stays on the flanks of the alley, with a 5.2 m break in front of the route.
 for a,b,ht in [(-25,-6.605,3.19),(-1.397,25,2.978)]:
  x=(a+b)/2
  B('横街照壁',x,-41.967,ht*.5-.08,b-a,.363,ht+.16,light if a<-2 else deep,.013)
  for j in (-1,1):B('横街滴水',x,-41.95+j*.316,ht+.064,b-a+.41,.698,.122,tile,.011,(-j*.334,0,0))
  B('横街脊瓦',x,-41.95,ht+.19,b-a+.47,.169,.216,tile,.013)
  for i in range(3):B('照壁裙脚',x,-41.765,.091+.204*i,b-a,.112,.202,grey,.004)
  for j in range(int((b-a)/3)+1):
   xx=a+.16+j*(b-a-.32)/int((b-a)/3)
   B('横街立柱',xx,-41.778,ht*.5,.252,.252,ht,deep,.016)
   B('横街柱础',xx,-41.729,.21,.319,.307,.452,tile,.014)
 # Walkable passage and moulded cornices. Individual houses turn with the angle of the lane.
 a=-math.atan(.139);cs=cos(a);sn=sin(a)
 def pt(x,y,z):return (-4.0+cs*x-sn*y,-41.944+sn*x+cs*y,z)
 def box(n,x,y,z,s,t,h,m,be=.005,tilt=0):return B(n,*pt(x,y,z),s,t,h,m,be,(0,tilt,a))
 def pole(n,A,B,r,m):return R.rod(n,pt(*A),pt(*B),r,m,N=9)
 def home(side,cy,L,base,n,hh):
  edge=side*base;cx=edge+side*2.16
  box('长巷小宅',cx,cy,hh/2-.026,4.318,L,hh+.052,light if n%2==0 else deep,.019)
  for j in range(3):box('小宅石基',edge,cy,.106+.198*j,.114,L,.196,grey,.009)
  for y0 in [-L/2+.137,0,L/2-.137]:
   box('长巷檐柱',edge-.079*side,cy+y0,hh/2,.146,.154,hh,'柱',.007)
   box('巷边抱石',edge-.079*side,cy+y0,.201,.259,.26,.415,grey,.018)
  for z in (hh-.11,hh-.527):box('街屋通枋',edge-.017*side,cy,z,.239,L,.152,'柜')
  for sgn in [-1,1]:
   box('街屋瓦面',cx+1.297*sgn,cy,hh+.544,2.787,L+.42,.182,tile,.009,sgn*.369)
   box('街檐椽板',cx+sgn*2.502,cy,hh+.012,.14,L+.467,.209,'沿')
   for j in range(int(L/.294)+1):
    y0=cy-L/2+j*.294
    pole('铺瓦筒',(cx,y0,hh+1.166),(cx+2.615*sgn,y0,hh+.166),.056,tile)
  box('街屋脊瓦',cx,cy,hh+1.161,.257,L+.78,.244,tile,.033)
  for sgn in (-1,1):
   yy=cy+sgn*1.39
   # Entrances and window grilles face the lane, never occupy the throughway.
   if sgn==1 and n in (0,2,4):
    box('窄巷门框',edge-.062*side,yy,1.13,.188,1.594,2.26,'柱',.01)
    for j in range(8):box('巷门板',edge-.19*side,yy+(j-3.5)*.171,1.048,.093,.162,2.062,'旧')
    for q in [-.906,.906]:box('门边条',edge-.19*side,yy+q,1.153,.211,.154,2.312,'沿',.007)
    box('巷门踏石',edge-.209*side,yy,.056,.469,1.913,.124,tile,.021)
   else:
    box('巷中窗影',edge-.058*side,yy,1.947,.139,1.395,1.32,tar)
    for j in range(9):box('直棂',edge-.162*side,yy+(j-4)*.162,1.945,.059,.043,1.325,'柜')
    for j in [-1,0,1]:box('卧棂',edge-.161*side,yy,1.946+.663*j,.074,1.417,.066,'柜')
 for a1 in [(-1,-3.572,6.91,2.565,0,3.907),(1,-2.757,6.041,2.54,1,3.261),(-1,-10.441,6.31,2.208,2,3.256),(1,-9.554,6.323,2.114,3,4.82),(-1,-17.171,5.67,2.494,4,3.284),(1,-16.443,6.47,2.75,5,3.486)]:home(*a1)
 # A framed sunlit second court seen down the lane. The entrance is clear in the centre.
 for x in (-1.704,1.704):
  box('远院门柱',x,-19.503,1.421,.214,.224,2.872,'柜')
  box('远门垂花',x,-19.473,2.507,.347,.34,.369,'柱')
  box('远门抱石',x,-19.39,.26,.369,.46,.534,grey)
 box('远院门楣',0,-19.503,2.871,3.807,.297,.254,'柜')
 box('青瓦远门',0,-19.541,3.16,4.231,1.488,.319,tile)
 box('长巷远院',0,-25.1,1.96,16.435,5.677,3.974,light)
 box('长巷远檐',0,-22.297,4.068,16.911,1.463,.213,tile)
 for i in range(-4,5):box('远院棂',1.638*i,-22.22,1.977,.242,.221,3.964,'沿')
 for x,y,scale in [(-1.96,-1.069,.733),(1.977,-7.26,1.039),(2.199,-2.14,.869),(-1.882,-10.463,1.073)]:
  R.vessel('巷边水罐',*pt(x,y,-.002),scale,'jar',R.iron)
 # Detail on the westward branch, whose turning point is traversed in both directions.
 for x in (-8.996,3.544):
  B('岔口门楣',x,-41.488,2.489,2.184,.647,.218,'柜',.007)
  for sy in (-1,1):
   B('岔门柱',x+.885*sy,-41.611,1.219,.152,.294,2.446,'柱')
   B('岔门石座',x+.882*sy,-41.576,.168,.219,.338,.373,tile,.012)
  for i in range(10):B('街门板',x+(i-4.5)*.163,-41.641,1.19,.161,.15,2.394,'旧',.004)
  B('门边薄阶',x,-41.466,.069,2.264,.618,.149,grey,.014)
  for j in (-1,1):
   R.lathe('窄巷门环座',x+j*.147,-41.544,1.41,[(0,.062),(.024,.063)],R.bronze,14,(pi/2,0,0))
   R.thread('铜扣',[(x+j*.147+.046*cos(i*pi/12),-41.506,1.368+.046*sin(i*pi/12))for i in range(24)],.007,R.bronze,False,True)
 for s in [-1,1]:
  x=(-19.784 if s<0 else 10.528)
  B('横街远铺',x,-39.412,2.091,4.165,5.27,4.21,light)
  B('横街远铺檐',x-2.07*s,-39.412,4.251,1.521,5.806,.158,tile,.01,(0,-.31*s,0))
  for t in range(-4,5):B('横街暗红板门',x-2.108*s,-39.468+t*.231,1.145,.126,.219,2.32,'红')
 for x,y,z in [(-12.365,-41.43,1.1),(-10.943,-41.46,.79),(1.232,-41.485,.877)]:
  R.vessel('晒药罐',x,y,-.008,z,'jar',R.iron)
 from lane698 import detail
 detail(R,pt)
 # Warm sky falls in shafts down the street and bounces from the stones.
 for n,(x,y,z,dest,size,watts) in enumerate([(-2.65,-29.23,6.971,(-2.742,-33.407,.343),2.32,1134),(-4.831,-36.271,8.173,(-3.24,-40.601,.816),3.82,2452),(-9.04,-36.66,7.374,(-9.542,-41.603,1.207),3.3,1417),(-3.218,-43.449,7.831,(-4.8,-44.14,1.877),2.571,1782),(-5.231,-53.26,8.03,(-4.697,-54.883,2.412),2.886,1695),(-6.37,-61.985,7.073,(-7.179,-64.412,2.058),3.137,1862)]):
  R.light('过街日照'+str(n), (x,y,z),dest,watts,(1,.876,.691),size)
 R.scene['长巷']='门外小屋右侧穿过石巷，过横街接长巷和内院门。原片外的远景与建筑为本片借景，只用于院内取景及巷口衔接。'


"""西客房与二楼的真实窗洞、庭院借景。所有构件在主工程内，窗口外没有使用贴图或电影帧。"""
from roomlib import *
from wards691 import fret

def west_wall(r):
 b=r.box;pin=r.pin
 # x=-7.058 for the press, x=-4.595 for bed. Keep the opening clear of both.
 x0=-10.;floor=3.6
 for a,c in [(-10.,-9.258),(-7.602,-6.641),(-5.783,-2.50)]:
  b('西厢北壁',(a+c)*.5,6,5.406,c-a,.132,3.612,'墙B')
 for a in [-9.937,-9.257,-7.602,-6.644,-5.783,-2.59]:
  b('窗间老杉',a,5.993,5.40,.113,.199,3.60,'柱',.006)
 for h in [.093,.887,2.535,3.242]:
  b('北墙通枋',-6.25,5.989,floor+h,7.50,.205,.123,'旧',.006)
 plaster=mat('西客房窗下旧土坯','86715D',.968,style='stone')
 for x,span in [(-8.43,1.656),(-6.212,.858)]:
  b('北壁抹灰' if x>-7 else '板壁裙',x,6,4.055,span,.143,.922,plaster if x>-7 else '墙C')
  b('北墙裙板',x,6,6.655,span,.143,1.132,'墙B')
  for h in (4.548,6.046):
   b('北窗上槛',x,5.979,h,span+.11,.218,.079,'柱',.006)
   b('北窗细枋',x,5.941,h-.042,span+.08,.245,.023,'柜',.004)
 pin('窗格',r.slot(-8.43,6,5.296,1.576,1.501,False,False,'柜'))
 # Eastern leaf hinges outward, clear of the last aisle. Fixed aperture matches the rushes.
 for j in [0,1]:
  theta=-1.38626*j
  pivot=-6.207 if j==0 else -5.836
  def blade(a,h,w,t,name='西厢拐子小棂',depth=.031,m='柜'):
   return b(name,pivot+cos(theta)*(a-.183),5.952+sin(theta)*(a-.183),5.297+h,w,depth,t,m,.002,(0,0,theta))
  for sign in (-1,1):
   o=blade(.172*sign,0,.029,1.422,'窗扇直梃',.067,'柱')
   blade(0,sign*.689,.347,.043,'窗扇横梃',.067,'柱')
   if sign==1:pin('近床开启右扇' if j else '临桌透窗',o)
  fret(blade,.312,1.335)
  for side in [-1,1]:
   r.rod('北窗铜铰',(pivot,5.927,5.231+.466*side),(pivot,5.927,5.367+.466*side),.012,r.bronze,N=12)
 b('北窗分梃',-6.216,6.003,5.298,.047,.107,1.452,'柱',.002)
 # Source is exterior, so the actual chair and lattice cast the shadows.
 r.light('西厢窗外斜照',(-6.569,8.56,6.055),(-5.564,1.569,4.209),10278,(1,.801,.534),.118,kind='SPOT',angle=.588)
 r.light('西厢窗外天光',(-6.205,6.343,5.168),(-5.754,2.027,4.4),219,(1,.969,.855),.83,1.41)

def palm(r,x,y,z):
 # Distinct radial fan leaves in a dark clay planter, shorter than the chest.
 colors=[mat('棕竹'+str(i),c,.687,style='leaf')for i,c in enumerate(['2D4825','4B5826','526C36','334623','617E43'])]
 o=r.lathe('棕竹盆',x,y,z,[(0,.114),(.031,.129),(.041,.134),(.187,.165),(.281,.174),(.302,.186),(.321,.181),(.327,.159),(.316,.155),(.283,.154)],r.iron,52)
 r.lathe('棕竹土',x,y,z+.284,[(0,.157),(.011,.152)],r.C['dark'],32)
 for h,k in [(.042,.135),(.276,.174),(.294,.184)]:
  r.thread('黑陶凸弦',[(x+cos(i*pi/32)*k,y+sin(i*pi/32)*k,z+h) for i in range(64)],.004,r.bronze,False,True)
 for j in range(14):
  a=j*2.392;u=V((cos(a),sin(a),0));v=V((-sin(a),cos(a),0));up=V((0,0,1))
  origin=V((x,y,z+.286))+u*(.017+.013*(j%5))
  t=origin+u*(.044+.029*(j%4))+up*(.298+.069*(j%6))
  r.thread('棕竹节',[origin,origin.lerp(t,.637)+.054*up,t],.004,wood('沿'),True)
  for i in range(-4,5):
   axis=u*cos(i*.276)+v*sin(i*.276)
   line=V((-axis.y,axis.x,0))*.014
   tip=t+(.171-.004*abs(i))*axis-up*(.072+.029*cos(a))
   fold=t.lerp(tip,.59)+up*.052
   blade=[t,fold-line,fold+up*.009,fold+line,tip]
   r.mesh('扇叶',blade,[(0,1,2),(2,3,0),(1,4,2),(2,4,3)],colors[(i+j)%len(colors)])
 return o

def north_press(r,x,y,z):
 b=r.box
 shell=b('高门柜',x,y,z+1.026,.683,.506,1.824,'柜',.011)
 for s in (-1,1):
  for q in (-1,1):b('柜脚',x+.294*s,y+.21*q,z+.086,.063,.064,.172,'柱',.005)
  u=x+s*.161
  b('小柜门',u,y-.284,z+1.018,.309,.064,1.744,'旧',.005)
  b('柜门心板',u,y-.324,z+1.018,.245,.019,1.626,'柜',.004)
  for q in (-1,1):
   b('门框起线',u+q*.123,y-.34,z+1.018,.011,.012,1.64,'暖',.002)
   b('门楣起线',u,y-.34,z+1.018+q*.819,.258,.012,.013,'暖',.002)
  r.lathe('柜门铜饰',x+s*.048,y-.337,z+1.115,[(0,.052),(.005,.048)],r.bronze,32,(pi/2,0,0))
  r.rod('门扣', (x+s*.035,y-.347,z+1.111),(x+s*.035,y-.38,z+1.111),.009,r.bronze)
  r.thread('门环',[(x+s*.035+.021*cos(i*pi/12),y-.381,z+1.087+.024*sin(i*pi/12))for i in range(24)],.0045,r.bronze,False,True)
 b('小柜顶',x,y-.023,z+1.961,.726,.606,.061,'旧',.005)
 return shell

def courtyard(r):
 from forecourt691 import tree
 r.stage('west');r.group('view','北窗借景 · 柳枝与瓦院')
 r.cur.name='逍 · 15 西客房窗外 · 斜巷与瓦院'
 b=r.box;tile=r.C['tile']
 grey=mat('借景旧泥','B9AA91',.88,style='stone')
 # Low courtyard roof backed by another residence. Its eaves are seen below tree crowns.
 def house(x,y,theta):
  def pt(a,c,h):return V((x+cos(theta)*a-sin(theta)*c,y+sin(theta)*a+cos(theta)*c,h))
  def box(n,a,c,h,w,d,t,m,e=.003,rx=0):
   b(n,*pt(a,c,h),w,d,t,m,e,(rx,0,theta))
  box('后巷外墙',0,0,2.24,10.05,4.755,4.48,grey,.012)
  for sign in (-1,1):
   box('后巷檐枋',0,sign*2.462,4.24,10.571,.193,.26,'柱')
   for j in range(9):
    a=-4.929+1.235*j
    box('巷外立柱',a,sign*2.385,2.129,.169,.179,4.258,'柱')
    if j<8:
     for off in [-.45,-.23,0,.23,.45]:box('邻楼花窗',a+.615+off,sign*2.407,3.401,.047,.128,1.204,'柜')
     box('窗外暗部',a+.615,sign*2.389,3.401,.945,.038,1.197,'焦')
   for j in range(12):box('旧滴水瓦',0,sign*(2.852-j*.247),4.411+j*.112,11.116,.324,.051,tile,.004,-sign*.42)
   for j in range(64):
    u=-5.46+j*.173
    r.rod('后屋青瓦筒',pt(u,sign*2.974,4.413),pt(u,0,5.749),.057,tile,N=8)
   for j in range(26):box('屋后椽头',-5.33+.423*j,sign*2.622,4.338,.083,.56,.121,'柜',.004,-sign*.42)
  box('后屋脊背',0,0,5.808,11.4,.269,.254,tile,.022)
 house(-8.101,16.74,.123)
 house(-23.744,-3.294,pi*.452)
 b('北巷地',-9.109,13.291,-.144,12.233,14.625,.13,tile)
 b('西巷地',-20.122,-1.112,-.144,12.111,17.576,.13,tile)
 for i,(x,y)in enumerate([(-7.188,11.443),(-18.83,-4.588)]):
  tree(r,x,y,.237,True,'窗前垂柳'+str(i),7402+i)
 r.light('北巷瓦面借光',(-3.484,12.96,9.356),(-7.401,14.239,4.236),1962,(1,.969,.824),4.423)

def westwing(r):
 # In the game this is a red screen. The film opens the high west gallery toward the willow.
 b=r.box
 for i in range(9):
  yc=-12.5+(i+.5)*18.5/9
  if i not in (1,2,3):
   b('西阁山墙',-14,yc,5.4,.18,18.5/9,3.6,'墙C')
   continue
  for z,h in [(4.057,.914),(6.838,.724)]:b('楼窗壁',-14,yc,z,.18,18.5/9,h,'墙C')
  for dz in (4.507,6.472):b('楼窗通槛',-14,yc,dz,.208,18.5/9,.132,'旧',.004)
  for dx in [-1,1]:b('西窗立柱',-14,yc+dx*1.011,5.42,.201,.091,2.012,'柱',.003)
 r.light('廊西斜窗晨光',(-15.096,-7.613,6.903),(-8.473,-2.013,3.581),18739,(1,.772,.49),.148,kind='SPOT',angle=.758)


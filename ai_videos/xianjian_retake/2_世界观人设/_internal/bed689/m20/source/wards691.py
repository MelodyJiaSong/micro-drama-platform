from roomlib import *
from random import choice
def fret(mk,width,height):
 # Pair of inset squares linked by returning strokes. Proportions from the window beside the bed.
 dx=(width-.023)*.25;dz=height*.125
 mk(0,0,width,.019)
 for sign in (-1,1):
  mk(sign*dx*1.324,0,.016,height)
  for y0 in (-3.74,-1.102,1.102,3.74):mk(sign*dx*.80,y0*dz,dx*1.65,.017)
  for half in (-1,1):
   x=dx*sign*.758
   z=dz*half*1.916
   for hand in (-1,1):
    mk(x+hand*.57*dx,z,.021,dz*1.61)
    mk(x,z+.808*dz*hand,dx*1.157,.021)
    mk(sign*dx*1.523,z+hand*1.376*dz,dx*.916,.020)
    mk(sign*dx*1.098,z+hand*1.116*dz,.019,.58*dz)
  mk(sign*dx*1.736,0,.019,1.85*dz)
  mk(sign*dx*1.064,0,dx*1.391,.02)
  mk(sign*dx*.459,0,.019,2.17*dz)
  mk(sign*dx*.64,-3.736*dz,dx*1.311,.019)
  mk(sign*dx*.64,3.736*dz,dx*1.311,.019)
  mk(sign*dx*.61,-3.26*dz,.02,.88*dz)
  mk(sign*dx*.61,3.26*dz,.02,.88*dz)
  mk(sign*dx*.434,-2.85*dz,.451*dx,.019)
  mk(sign*dx*.434,2.85*dz,.451*dx,.019)
def back_window(R):
 B=R.box;P=R.pin
 plaster=mat('老墙灰泥','AD9376',.876,style='stone')
 for x,a in [(-.43,3.14),(4.476,1.057)]:
  B('床边土墙',x,6,1.793,a,.171,3.624,plaster,.009)
 for z,t in [(.481,.962),(3.158,.884)]:B('后墙裙',2.545,6,z,2.809,.171,t,plaster)
 for sign in [-1,1]:
  x=2.544+sign*1.398
  B('窗边檀柱',x,5.904,1.803,.155,.23,3.62,'旧')
 for z in [.96,2.716]:
  B('老窗坐槛',2.544,5.933,z,2.947,.248,.095,'柱',.008)
  B('外窗挑边',2.544,5.897,z-.055,2.966,.278,.032,'柜')
 for j in range(4):
  x=2.544+.665*(j-1.5)
  for sign in [-1,1]:
   P('窗格',B('窗边木',x+.315*sign,5.973,1.835,.038,.09,1.722,'旧',.003))
   B('窗中楣',x,5.976,1.835+sign*.775,.625,.087,.053,'旧',.003)
  if j<3:
   fret(lambda u,v,a,h:B('回纹小木',x+u,5.977,1.835+v,a,.039,h,'柜',.001),.61,1.505)
  else:
   def awning(u,v,a,h):
    return B('上翻格扇',x+u,6.703+v*cos(.486),2.291-v*sin(.486),a,h,.038,'柜',.002,(-.486,0,0))
   for sign in [-1,1]:
    awning(0,sign*.781,.637,.062);awning(.294*sign,0,.046,1.589)
   fret(awning,.581,1.495)
   for u in [-.29,.29]:
    R.rod('支窗杆',(x+u,6.012,1.629),(x+u,7.298,1.974),.012,'暖',N=8)
 B('木勒脚',1.501,5.919,.148,6.932,.123,.296,'柜')
 B('窗楣贯木',1.501,5.904,2.937,6.991,.145,.188,'柜')
 R.light('窗楣余光',(2.84,6.834,2.941),(2.784,1.364,.165),618,(1,.848,.699),1.833,1.247)
 R.light('后院日光',(5.147,12.237,3.91),(2.183,5.891,1.644),7758,(1,.8,.61),.19,kind='SPOT',angle=.537)
def finish_interior(R):
 B=R.box
 # Restaurant shelf as in the existing shot of the proprietress, against the rear of the counter.
 R.stage('hall');R.group('cabinet','柜台背后 · 陶瓶瓷碗')
 for z in [1.02,1.647,2.246,2.845]:
  B('酒架',-3.239,-12.078,z,4.746,.516,.045,'柜',.006)
 for x in [-5.537,-3.399,-.959]:
  B('酒架立柱',x,-12.056,1.423,.069,.472,2.868,'旧',.006)
 for j,z in enumerate([1.045,1.671,2.271]):
  for i in range(10):
   x=-5.285+.452*i
   if (i+3*j)%7==0:continue
   style=choice([R.clay,R.iron,R.china])
   o=R.vessel('酒坛',x,-12.07,z,U(.307,.399),('jar' if j or i<3 else 'vase'),style)
   if j==1 and i==5:R.pin('掌柜背后陶架',o)
 # Open the high bays over the gallery. The balustrade is unchanged.
 for o in list(R.scene.objects):
  if o.name.startswith('透色绵纸')and o.location.z>4.51 and ((o.location.y<-12.36 and -5.6<o.location.x<11.565)or(o.location.x>12.4 and o.location.y<-2)):
   o.hide_render=True;o.hide_set(True)
 R.stage('loft');R.group('flower','廊上盆花与竹盘')
 for j,x in enumerate([.353,7.647,10.855]):
  B('花架托板',x,-1.964,4.648,.547,.463,.043,'旧',.004)
  for dx in [-.18,.18]:
   R.rod('斜托',(x+dx,-1.854,4.369),(x+dx,-2.082,4.628),.029,'柜',rect=True)
  o=R.flower(x,-1.985,4.67,.804,True)
  if j==1:R.pin('廊上花盆',o)
 R.light('斜过栏杆的晨光',(9.68,-12.263,6.343),(4.246,-1.046,3.852),11104,(1,.746,.497),.214,kind='SPOT',angle=1.091)
 R.light('木梯侧光',(.424,-9.992,6.184),(-4.882,-2.443,1.821),7661,(1,.844,.636),.19,kind='SPOT',angle=.852)
 R.stage('sickbed');R.group('finish','帐边和灰墙')
 plaster=mat('老墙灰泥','AD9376',.876,style='stone')
 B('榻后土墙',6.937,2.537,1.615,.073,6.806,3.271,plaster,.004)
 B('榻边槛',6.871,2.549,.121,.072,6.797,.238,'旧')
 R.scene['大娘卧房']='一层。床、方桌、木椅与花盆保留相邻。按 EP02 实拍沿东墙排床，改用棕绛锦被、米色纱帐和可望见瓦面的后窗。'

 # Two leaves held open at right angles. Keep stops out of the standing envelope.
 R.group('door','向房内开的格扇')
 paper=mat('旧门纸','C9B297',.88,style='paper',glow=.132)
 for side in [-1,1]:
  x=1.52+side*.56;y=-.668
  R.pin('西门扇' if side==-1 else '东门扇',B('门扇下板',x,y,.453,.063,.572,.761,'红',.005))
  B('门扇纸',x,y,1.552,.012,.573,1.351,paper)
  for j in [-1,1]:
   B('门边梃',x,y+.273*j,1.14,.082,.052,2.136,'红',.005)
   B('铜包叶',x,y-.263,1.14+j*.799,.092,.098,.061,R.bronze,.003)
   R.rod('门轴',(x,-.957,1.136+j*.795-.057),(x,-.957,1.136+j*.795+.058),.022,R.bronze,N=14)
   B('门芯边',x,y+.208*j,.462,.076,.035,.587,'柜',.004)
   B('门芯框',x,y,.462+.282*j,.076,.412,.035,'柜',.004)
  for z in [.104,.834,2.173]:B('门抹头',x,y,z,.081,.59,.075,'旧',.003)
  B('门闩铜鼻',x,y+.204,.992,.094,.11,.097,R.bronze,.009)
  for f in [-1,1]:
   R.thread('扣环',[(x+f*.058,y+.201+.045*cos(t),.952+.044*sin(t))for t in [i*pi/13 for i in range(26)]],.007,R.bronze,False,True)
  fret(lambda u,v,a,h:B('门扇回纹',x,y+u,1.503+v,.042,a,h,'柜',.001),.489,1.251)
 B('帐房右墙接缝',6.967,2.502,3.379,.153,6.88,.299,'柜',.005)
 R.group('backyard','后窗外侧 · 滴水瓦与小院')
 R.cur.name='逍 · 15 外景 · 一层背巷'
 # Lower roof and foliage at the first-floor eye line behind the four casements.
 B('滴水下粉墙',1.74,11.896,.689,13.5,.333,1.822,plaster,.012)
 B('檐枋',1.74,11.688,1.526,13.663,.209,.143,'旧')
 for j in range(12):B('檐椽',-4.481+j*1.154,11.667,1.414,.07,.57,.069,'柜',.002)
 for j in range(7):
  B('小院板瓦',1.739,11.447+.266*j,1.576+.106*j,13.921,.304,.051,R.C['tile'],.005,(.365,0,0))
 for j in range(80):
  x=-5.133+j*.174
  R.rod('背巷筒瓦',(x,11.304,1.572),(x,13.251,2.326),.066,R.C['tile'],N=9)
 from forecourt691 import tree
 for x,y,k in [(1.751,8.761,2049),(5.479,9.731,6429),(-1.274,10.541,3507)]:
  prior=set(R.cur.objects[:])
  tree(R,x,y,.167,False,'后窗榉树'+str(k),k)
  pivot=V((x,y,0))
  for o in set(R.cur.objects[:])-prior:
   o.location=pivot+(o.location-pivot)*.485;o.scale*=.485
 R.light('小院透光',(2.634,8.13,4.737),(2.246,10.317,.996),834,(1,.971,.836),1.845)


def bookshelf(R,x,y,z,W,H,low=False):
 """沿西墙。底下双列抽屉，上方开格附旧木内衬。"""
 B=R.box
 for d in (-1,1):
  B('架侧板',x,y+d*(W/2-.023),z+H/2,.51,.046,H,'旧',.005)
  for i in (-1,1):B('架足',x+i*.211,y+d*(W/2-.033),z+.079,.062,.063,.158,'柱')
  for j in range(3 if not low else 1):
   h=z+.179+j*.134
   B('架屉',x+.026,y+d*(W-.116)*.25,h,.451,(W-.124)*.49,.126,'柜',.003)
   R.rod('屉鼻',(x+.252,y+d*W*.25,h),(x+.286,y+d*W*.25,h),.018,R.bronze,N=9)
 lowShelf=.252 if low else .522
 B('架后板',x-.233,y,z+H/2,.036,W-.08,H-.036,'焦')
 o=B('架顶',x,y,z+H-.031,.561,W+.036,.061,'柜',.004)
 for i in range(3):
  h=lowShelf+(H-lowShelf)/3*i
  B('架层板',x,y,z+h,.521,W-.057,.041,'柜',.003)
  if not low and i!=1:
   for k in range(2+i):
    B('架上小册',x+.019,y+(.14 if i else -.182),z+h+.043+k*.043,.336,.209,.035,'旧'if k%2 else'柜',.002,(0,0,.12-.042*k))
  if low and i==1:
   for k in range(5):
    R.lathe('摞碗',x+.075,y-.323,z+h+.022+.029*k,[(0,.052),(.016,.061),(.067,.101),(.071,.093),(.022,.057)],R.china,32)
 return o


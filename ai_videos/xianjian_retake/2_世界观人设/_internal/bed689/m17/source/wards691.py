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
   B('上翻格扇',x,6.52,2.489,.637,1.194,.044,'旧',.002,(-.291,0,0))
   for u in [-.29,.29]:
    R.rod('支窗杆',(x+u,6.012,1.629),(x+u,7.021,2.251),.012,'暖',N=8)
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


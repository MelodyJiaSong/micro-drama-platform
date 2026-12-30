"""G065 — 柴房、柴垛和垂直攀杆。单独构件与卧房在实例中合并。"""
from roomlib import *
STORE='柴房 · 楼下 / G065'
# The visual map changes scale at the scene cut. The top socket is fitted to the hatch in building coordinates.
def xy(a,b):return 2.414+.317*(a-59),6.39-.487*(b-18)
def store_shell(R,C):
 B=R.box;pin=R.pin
 R.group('basement','18 柴房石砖')
 B('旧砖灰浆',4.789,2.5,-3.64,5.448,8.03,.065,C['tile'])
 stones=[mat('青砖'+str(i),s,.69,style='stone')for i,s in enumerate(['6D645F','695C53','756D67','655B52','676464'])]
 for i in range(13):
  for j in range(14):
   col0=random.choice(stones)
   # Finish this floor at the shared bedroom partition. Previously the tile
   # course continued under the bedside path, creating a longitudinal step.
   lo=max(2.072,7.5*i/13);hi=7.5*(i+1)/13
   if hi>lo:B('旧砖',(lo+hi)*.5,8*(j+.5)/14-1.5,-3.599,hi-lo-.0045,8/14-.0045,.024,col0,.004)
 R.group('storewall','19 柴房围护',True)
 for x in [2.081,7.50]:
  for j in range(34):B('柴房杉板',x,-.48+(j+.5)*6.98/34,-1.912,.098,6.98/34-.0015,3.376,'墙'+random.choice('ABBCD'),.0014)
  for z in [-3.495,-1.115,-.41]:B('墙枋',x,3.002,z,.172,7.0,.133,'柱',.005)
  for y in [-.395,1.98,4.76,6.368]:B('柴房壁柱',x,y,-1.91,.186,.164,3.368,'柱',.006)
 # new north wall continues past the auxiliary passage
 for i in range(38):
  x=.099+i*(7.5/38)
  if 3.46<x<4.596 or 5.202<x<6.319:
   B('柴房窗下壁板',x,6.49,-2.891,.196,.107,1.412,'墙'+random.choice('ABBCD'))
   B('柴房窗上壁板',x,6.49,-.646,.196,.107,.852,'墙'+random.choice('ABBCD'))
  else:B('柴房窗间',x,6.49,-1.915,.196,.107,3.374,'墙'+random.choice('ABBCD'),.002)
 for x in (4.038,5.724):
  for j in range(3):
   B('柴房窗框',x+.57*(j-1),6.458,-1.624,.082,.153,1.215,'柜',.003)
  for z in (-2.21,-1.058):B('柴房窗台',x,6.423,z,1.292,.236,.083,'柜',.003)
  for sign in (-1,1):
   mid=x+.285*sign
   o=B('柴房边棂',mid,6.439,-1.64,.024,.048,1.065,'朱',.001)
   pin(('柴垛上' if x<5 else '右侧')+'窗'+str(sign),o)
   for u in (-.244,-.167,-.084,.084,.167,.244):B('柴房直棂',mid+u,6.439,-1.64,.022,.047,1.065,'红',.001)
   for z in (-2.107,-1.991,-1.872,-1.757,-1.64,-1.52,-1.403,-1.283,-1.17):B('柴房横棂',mid,6.44,z,.541,.049,.023,'红',.001)
   for a in (-.108,.108):
    for z in (-1.832,-1.45):
     B('柴房纹样',mid+a,6.442,z,.019,.04,.226,'红',.001)
     B('柴房纹样',mid+a*1.5,6.443,z,.132,.041,.021,'红',.001)
 for x in [2.073,3.216,4.906,6.582]:
  B('过窗斜撑柱',x,6.426,-1.945,.164,.157,3.302,'柱',.005)
 for z in [-3.495,-.318]:B('后枋',3.75,6.462,z,7.56,.192,.147,'柜')
 for y in [.083,1.342,2.639,3.872,4.939]:
  B('柴房楼承',4.59,y,-.309,5.936,.137,.144,'柱',.005)
 for x in [2.13,3.541,5.37,7.33]:
  B('柴房横木',x,2.97,-.433,.176,7.08,.194,'柱',.005)
 # southern doorway to lower level passage. Open red lattice folding leaves.
 R.group('stockentry','20 柴房格扇与短廊',True)
 for x in [3.961,5.306]:B('柴房门枋',x,-.469,-2.452,.094,.147,2.267,'红',.004)
 pin('柴房门',B('柴房门楣',4.629,-.465,-1.332,1.434,.205,.146,'朱',.006))
 B('门槛木',4.63,-.469,-3.571,1.202,.153,.047,'旧')
 for a,b,n in [(2.07,3.979,3),(5.273,7.504,3)]:
  for i in range(n):
   d=(b-a)/n;x=a+(i+.5)*d
   B('柴房裙板',x,-.448,-3.09,d,.081,1.00,'红',.002)
   B('柴房芯板',x,-.437,-3.09,d-.145,.089,.684,'朱',.007)
   B('旧格纸',x,-.456,-2.00,d-.07,.014,1.209,mat('木窗旧纸','D5B887',.8,style='paper',glow=.246))
   for side in [-1,1]:
    B('柴房格梃',x+side*(d/2-.027),-.46,-2.493,.055,.13,2.213,'红',.003)
   for z in [-2.635,-1.41]:B('格扇额枋',x,-.449,z,d,.115,.083,'红',.002)
   from wards691 import fret
   fret(lambda u,v,a,h:B('柴房棂花',x+u,-.451,-2.016+v,a,.046,h,'朱',.001),d-.084,1.187)
 B('门上板',4.79,-.462,-.814,5.43,.12,1.175,'旧',.003)
 for x in (1.047,3.158,5.27,7.377):
  B('过廊梁',x,-.94,-.413,.165,1.09,.183,'柱')
 # 南门直接面向大堂的茶桌。东面山墙由整楼结构围合。
 # 左右各两片折扇，合页向室内折起；前端不会伸到门边的实机可走格。
 for side,pivot in [(1,4.031),(-1,5.241)]:
  for leaf in range(2):
   x=pivot+side*.052*leaf
   def door(n,u,z,w,t,h,m):
    return B(n,x,-.459+u,z,t,w,h,m,.0014)
   for z in (-3.543,-2.617,-1.453):door('柴扉勒子',.144,z,.285,.037,.067,'红')
   for t in (.024,.264):door('柴扉梃',t,-2.491,.043,.038,2.158,'红')
   door('柴扉',.144,-3.084,.237,.025,.873,'红')
   door('柴扉下芯',.144,-3.082,.181,.031,.715,'旧')
   door('柴扉纸',.144,-2.035,.235,.009,1.104,mat('木窗旧纸','D5B887',.8,style='paper',glow=.246))
   for i in range(1,3):door('柴扉直棂',.029+i*.077,-2.035,.013,.027,1.123,'红')
   for t in range(-4,5):door('柴扉横棂',.144,-2.035+t*.127,.209,.027,.016,'红')
  for z in (-3.235,-2.63,-1.701):
   for y,x in [(-.46,pivot-side*.015),(-.171,pivot+side*.026)]:
    R.rod('柴门折轴',(x,y,z-.045),(x,y,z+.045),.009,C['brass'],N=14)
    B('折页环',x,y,z,.052,.022,.059,C['brass'],.001)
 # Direct line into the lower hall.
 R.light('折廊余光',(4.5,-1.148,-.869),(4.6,1.486,-2.631),103,(1,.899,.807),1.58)
 # The adjoining bedroom owns its bounce lighting.
def woodpiles(R,C):
 B=R.box
 R.group('fuel','21 劈柴 / 柴梯',True)
 # 逐根劈柴和踏脚宽板分开建模，木料断面与进深有少量自然差异
 bark=[mat('树皮'+str(i),q,.79,style='wood',axis=1) for i,q in enumerate(['4D4134','654F3B','5D4533','6E5644','4C3827','5B4031','795E48'])]
 grain=[mat('木芯'+str(i),q,.77,style='stone')for i,q in enumerate(['8B7357','8B6648','795944','9B8063'])]
 from grain692 import growth,endgrain
 rng_grain=random.Random(3419)
 for shader in grain:growth(shader)
 def bundle(tag,x0,x1,y0,y1,layers,along=True):
  vv=[];ff=[];idx=[]
  def face(v,id):ff.append(v);idx.append(id)
  # Match every course to the next so the timber actually bears weight. Uneven splits
  # have individual lengths, sapwood and scored bark, not a regular grid of round pegs.
  inside=y1-y0 if along else x1-x0
  log_axis=1 if along else 0
  def point(axis,offset,z):return (x0+axis,y0+offset,z)if along else (x0+offset,y0+axis,z)
  for row in range(layers):
   width=(x1-x0 if along else y1-y0)
   count=max(2,int(width/U(.095,.141)))
   widths=[U(.709,1.49) for j in range(count)]
   W=[width*sum(widths[:i])/sum(widths)for i in range(count+1)]
   for j in range(count):
    a0,b0=W[j],W[j+1];gap=b0-a0
    h1=-3.587+row*.106;h2=h1+.106
    tip=U(.13,.48);W1=U(.14,.33);W2=U(.68,.91)
    form=[(W1,1),(W2,1),(.949,U(.692,.882)),(.996,U(.381,.65)),(.834,.00),(.22,.0),(.019,U(.088,.398)),(.011,U(.511,.77))]
    if random.random()<.49:form.pop(2)
    if random.random()<.37:form.pop(-1)
    # split deep bundles into short cut lengths, uneven seams filled by the opposing billet
    cuts=max(1,round(inside/.626))
    offs=[U(-.012,.032)]+[i*inside/cuts+U(-.080,.075) for i in range(1,cuts)]+[inside+U(-.026,.022)]
    for t,(a,b) in enumerate(zip(offs,offs[1:])):
     n=len(form);base=len(vv)
     color=random.randrange(len(bark));cut=random.randrange(len(grain))+len(bark)
     # perimeter and two broken cut rims. Some split surfaces retain a lighter colour.
     warp=[U(-.010,.010)for i in form]
     for layer,(delta,scale)in enumerate([(a,.89),(a+.005,1),((a+b)/2,1),(b-.004,1),(b,.914)]):
      for v,(u,z)in enumerate(form):
       texture=(.5+scale*(u-.5))*gap
       height=(.5+scale*(z-.5))*.106
       vv.append(point(a0+texture,delta+warp[v]*(1 if layer<2 else -.5),h1+height))
      if layer:
       for k in range(n):
        v=base+(layer-1)*n+k;r=base+(layer-1)*n+(k+1)%n
        face([v,r,r+n,v+n],color if (k+row+j)%7 else (color+3)%len(bark))
     face([base+v for v in range(n-1,-1,-1)],cut);face([base+4*n+v for v in range(n)],cut)
     if t==0 or t==cuts-1:
      # Short end checks on the exposed end faces
      edge=U(.443,.602);side=random.choice([-.38,.38])
      if t==0:
       start=len(vv)
       for u,z in [(edge,.501),(edge+side*.45,.905),(edge+side*.45+.026,.899)]:
        vv.append(point(a0+gap*u,a-.016,h1+.106*z))
       face([start,start+1,start+2],4)
  if not along:ff=[list(reversed(face))for face in ff]
  center=V(((x0+x1)/2,(y0+y1)/2,-3.588+layers*.053));obj=R.mesh(tag,[V(a)-center for a in vv],ff,bark[0],center)
  for m in (bark+grain)[1:]:obj.data.materials.append(m)
  for f,id in zip(obj.data.polygons,idx):f.material_index=id
  endgrain(obj,len(bark),along,rng_grain)
  return obj
 # 半截门槛样木板横向压住每阶。相邻码柴前缘统一，方垫与首阶间露一段整砖。
 treads=[(2.18,2.713,12,'西垛高'),(2.722,3.182,10,'西垛中高'),(3.191,3.510,8,'西垛中'),(3.519,3.875,6,'西垛中低'),(3.884,4.123,4,'西垛低'),(4.132,4.395,2,'柴垛第一步')]
 for j,(a,b,z,label) in enumerate(treads):
  ob=bundle(label,a,b,5.165,6.273,z)
  if j==0:R.pin('柴垛高段',ob)
  if j==5:R.pin('柴垛起步',ob)
  for t in range(4):
   B('柴顶平木',(a+b)/2,5.284+t*.286,-3.588+.106*z+.021,b-a+.003,.283,.045,'暖'if t%3 else '柏',.0042)
   for x in (a+.042,b-.042):
    R.lathe('柴阶木钉',x,5.284+t*.286,-3.588+.106*z+.043,[(0,.0105),(.00096,.0097)],wood('旧',2),N=8)
 # G065, floor-level dark lozenge beside the two split logs. No purpose is assumed.
 grey=mat('旧灰织物','433730',.844,style='rush')
 binder=mat('灰条','594A3E',.818,style='rush')
 # Purpose is unknown. Shallow woven surface, turned edges and three cord
 # courses in the bounds of the low lozenge. Base of the old tiles is z=-3.587.
 x0,y0,z0=3.816,4.473,-3.575
 rx,ry=.2875,.308
 def relief(x,y):
  return .00137*sin(x*29+y*12)+.00087*sin(y*47-x*2)+.00065*sin(x*16+y*43)
 def loop(t):
  a,b=cos(t),sin(t)
  return rx*math.copysign(abs(a)**.107,a),ry*math.copysign(abs(b)**.107,b)
 v=[];ff=[];N=224
 bands=[(.954,-.011),(.983,-.0105),(.996,-.008),(1.,-.003),(.998,.006),(.989,.009),(.973,.011),(.95,.0115),(.75,.0115),(.51,.0115),(.26,.0115)]
 for j,(r,h)in enumerate(bands):
  for i in range(N):
   x1,y1=loop(i*2*pi/N)
   v.append((r*x1,r*y1,h+(0 if j<3 else relief(r*x1,r*y1))))
   q=j*N+i;t=j*N+(i+1)%N
   if j:ff.append((q-N,t-N,t,q))
 ff.extend([tuple(reversed(range(N))),tuple(range(len(v)-N,len(v)))])
 R.pin('灰褐矮方物',R.mesh('灰褐矮方物',v,ff,grey,(x0,y0,z0),smooth=True))
 for k in range(2):
  for i in range(-29,30):
   f=i/31
   a=f*(ry if k else rx);half=(rx if k else ry)*(.952**18-abs(f)**18)**(1/18)
   woven=[]
   for j in range(92):
    b=half*(j/45.5-1)
    x,y=(b,a) if k else (a,b)
    woven.append((x0+x,y0+y,z0+.0119+relief(x,y)+.00072*cos(pi*(b/(rx if k else ry)*31+i+k))))
   R.thread('横编' if k else '细织条',woven,.00241,grey if (i+2*k)%3 else binder)
 for j in range(4):
  edge=[]
  for i in range(768):
   t=i*pi/384;x,y=loop(t);r=.987+.009*sin(104*t+pi*j)+.009*cos(j*1.446)
   edge.append((x0+r*x,y0+r*y,z0-.007+.0061*j+relief(x,y)+.00093*cos(104*t)))
  R.thread('草编包角',edge,.0039,binder if j%2 else grey,False,True)
 # 东墙柴堆顺实机的斜向行走边界缓缓收窄，逐层退码。
 for j in range(23):
  y2=6.288-j*.196
  y1=y2-.196
  x=min(7.097,6.106+(.031 if j>=17 else .005)+.213*(6.05-y1)+.094*max(0,4.682-y1))
  ob=bundle('东墙柴',x,7.34,y1+.003,y2,11-int(j*.403),False)
  if j==1:R.pin('东墙排柴',ob)
 # pole enters top opening on the west side, with unobstructed standing space to its east
 pole=R.lathe('独杆',2.395,5.987,-2.288,[(0,.057),(.051,.057),(.704,.049),(1.451,.046),(2.152,.049),(2.163,.046)],wood('边',2),36)
 R.pin('竖杆',pole)
 B('杆下榫座',2.396,5.987,-2.226,.248,.208,.096,'边',.007)
 R.rod('卡销',(2.279,5.974,-2.218),(2.508,5.974,-2.218),.010,'暖')
 R.group('cellarlight','22 柴房采光')
 R.light('窗外散光',(4.722,7.525,-1.216),(4.43,2.50,-2.26),699,(1,.932,.891),3.555,1.514)
 R.light('柴房晨光',(7.165,12.07,1.961),(4.217,4.033,-3.042),24800,(1,.827,.667),.058,kind='SPOT',angle=1.166)
 R.light('柴房地反射',(4.676,2.973,-3.095),(3.945,3.121,-.904),94,(1,.762,.552),2.50)
 R.light('石墙返光',(6.719,1.775,-1.382),(2.174,4.621,-2.34),108,(1,.796,.682),2.15)
 R.light('暖光入隙',(3.892,5.274,-1.392),(2.346,5.827,-1.407),37,(1,.911,.786),1.5)
 R.light('东柴反光',(5.008,2.693,-1.244),(7.084,3.955,-3.01),56,(1,.924,.848),2.082,2.517)
 R.light('杆侧回光',(3.36,4.771,-1.294),(2.408,5.917,-1.314),13,(1,.795,.62),.963,1.595)
 R.light('门口旧纸回光',(4.972,2.345,-1.282),(4.48,-.867,-2.217),97,(1,.962,.898),2.638,2.173)
def pottery(R,C):
 R.group('jars','23 酒坛 / 箍桶',True);B=R.box
 clay=[mat('釉棕'+str(i),c,.54,style='stone') for i,c in enumerate(['37221B','342321','442D25','392621'])]
 tag=mat('封纸','5A3026',.76,style='paper');hoop=mat('铁箍','595247',.61,.36,'stone')
 def jar(x,y,r,j):
  z=-3.587;h=r*2.21
  prof=[(0,.644),(.042,.693),(.195,.802),(.438,.982),(.594,1.0),(.692,.926),(.818,.622),(.84,.603),(.867,.682),(.904,.681),(.925,.576)]
  o=R.lathe('陶酒坛',x,y,z,[(u*h,v*r)for u,v in prof],clay[j%4])
  if j in (2,9):R.pin('酒坛'+str(j),o)
  R.lathe('坛盖',x,y,z+h*.918,[(0,r*.735),(.021,r*.728),(.037,r*.614),(.043,r*.48)],wood('焦'))
  ang=U(-.74,.104)
  def stamp(a,b):
   u=(a-b)*.47;v=.504+.228*(a+b-1)
   radius=r*(1.018-.725*(v-.555)**2)
   return x+radius*cos(ang+u),y+radius*sin(ang+u),z+v*h
  R.sheet('红封',stamp,tag,9,9,.0013)
  R.lathe('坛颈草绳',x,y,z+h*.863,[(0,r*.677),(.007,r*.712),(.015,r*.683)],wood('旧'),24)
 for t in range(4):
  for j in range(2):jar(2.529+j*.539,(2.806 if j==0 and t==0 else 2.885)+t*.349,.169,2*t+j)
 # PAL98 (G065 门边)，西排两只，东侧错半个坛口。各方向兼顾实机阻挡格。
 for i,(x,y) in enumerate([(2.807,.207),(3.298,.187),(2.814,.683)],8):jar(x,y,.215,i)
 for idx,(x,y,r) in enumerate([(2.672,1.837,.187),(5.949,4.911,.122)]):
  h=2.09*r;n=14
  for i in range(n):
   a=i*pi*2/n
   B('箍桶木条',x+.916*r*cos(a),y+.916*r*sin(a),-3.588+h*.5,.021,r*.407,h,'柜',.0015,(0,.061,a))
  for t in [.21,.802]:
   ring=R.lathe('桶箍',x,y,-3.588+h*t,[(0,r*(.944+.127*t)+.005),(.02,r*(.944+.127*t)+.005)],hoop,40,cap=False)
  R.pin('箍桶'+str(idx+1),ring)
  R.lathe('桶底',x,y,-3.588,[(0,r*.861),(.033,r*.861)],wood('墨'))
  R.thread('提梁',[(x+.934*r*cos(a),y,-3.588+h+.69*r*sin(a)) for a in [i*pi/24 for i in range(25)]],.01,wood('旧'))
def create_store():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene;s.name="柴房 · 竖杆与堆柴"
 random.seed(653)
 R=Room(s,STORE);C=color_set()
 for work in (store_shell,woodpiles,pottery):work(R,C)
 bpy.context.view_layer.update()
 return R


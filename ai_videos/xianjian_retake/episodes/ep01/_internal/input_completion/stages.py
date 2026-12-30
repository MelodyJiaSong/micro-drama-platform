# Blender --background --factory-startup --python stages.py
import bpy,json,sys,math,random,hashlib
from math import sin,cos,pi
from mathutils import Vector
from pathlib import Path
D=Path(__file__).resolve().parent
refs=json.loads((D/'sources.json').read_bytes())
keys=list(refs)
sites={
 'dream':[0],'lane':[1],'port':[2,9,10,11,12,13,14,17,21,22,56,57],'well':[3],'fruit':[4],'dry':[5],'ding':[6,7],
 'pharmacy':[8],'shore':[15,16],'smith':[18],'crossing':[19],'salt':[20],'island':[23,24,25,29,58],
 'maze':[26,27,59,60,61,62,63,64],'mercy':[28],'lotus':[30,65,66,67,68],'hill':[31],'temple':[32],'tomb':[33],
 'suzhou':[34],'sustreet':[35,37],'suinn':[36],'lin':[38,39,40],'cavern':[41,69,70],'baihe':[42,72],
 'han':[43,73],'jade':[44,74],'black':[45],'general':[46,47,76],'altar':[48],'yangzhou':[49],
 'wildinn':[50],'opera':[51],'garden':[52],'canal':[53],'mount':[54],'tower':[55],'rice_store':[71],'cemetery':[75]}
assert sorted(sum(sites.values(),[]))==list(range(77))
def init(tag):
 global scene,palette,folder,rng,items,meta
 bpy.ops.wm.read_factory_settings(use_empty=True)
 scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
 folder=D/tag;folder.mkdir(exist_ok=True);meta={};items=[]
 rng=random.Random(tag);palette={}
 for name,h in dict(灰岩='87877b',砂石='bea586',板岩='4c5756',石灰='d1c9b5',黄土='8e754f',水面='407d85',深水='2c515a',苔地='677347',松叶='324f3e',柳叶='84975b',荷叶='648541',花瓣='e89d90',木材='966040',深木='543628',红漆='8c3025',陶瓦='45474a',青铜='647468',灯火='f1b154',棉麻='dbc397',铁器='393c40',朱砂='b6402c',石像='aaa89a').items():
  m=bpy.data.materials.new(name);m.diffuse_color=tuple((v/255)**2.2 for v in bytes.fromhex(h))+(1,);palette[name]=m
def obj(n,p,d,m='木材',rot=0,shape=0):
 x,y,z=[i/2 for i in d]
 if shape:
  rings=shape if isinstance(shape,list) else [(-1,1),(1,1)]
  N=12
  v=[(x*r*cos(i*pi/6),y*r*sin(i*pi/6),z*t) for t,r in rings for i in range(N)]
  f=[(a+i,a+(i+1)%N,a+(i+1)%N+N,a+i+N) for a in range(0,len(v)-N,N) for i in range(N)]
  f+=[tuple(reversed(range(N))),tuple(range(len(v)-N,len(v)))]
 else:
  v=[(i*x,j*y,k*z) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
  f=[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
 mesh=bpy.data.meshes.new(n);mesh.from_pydata(v,[],f);mesh.update();mesh.materials.append(palette[m])
 o=bpy.data.objects.new(n,mesh);scene.collection.objects.link(o);o.location=p;o.rotation_euler.z=rot
 items.append(o)
 return o
orb=[(-1,.3),(-.6,.85),(0,1),(.6,.85),(1,.3)]
def rocks(x,y,h=2):
 obj('岩壁',(x,y,h*.38),(h*.93,h*.75,h),'板岩' if h>3 else '灰岩',rng.random()*pi,[(-1,1),(.16,.86),(.78,.72),(1,.32)]).rotation_euler.x=rng.uniform(-.15,.15)
def tree(x,y,h=5):
 lean=rng.uniform(-.17,.17)
 obj('树干',(x,y,h*.39),(.38,.39,h*.8),'深木',0,[(-1,1.3),(.4,.7),(1,.38)]).rotation_euler.y=lean
 for i in range(4):
  t=pi*i/2;u=x+h*.7*lean
  obj('树冠',(u+.81*cos(t),y+.83*sin(t),h*(.79+.055*i)),(h*.63,h*.56,h*.37),rng.choice(['柳叶','松叶','苔地']),t,orb)
def table(x,y,width=2,z=0):
 obj('案面',(x,y,z+.86),(width,.99,.13))
 for i in [-1,1]:
  for j in [-1,1]:obj('案足',(x+i*(width/2-.14),y+.33*j,z+.41),(.12,.12,.82),'深木')
def chair(x,y):
 obj('长凳',(x,y,.46),(1.4,.36,.1))
 for i in [-1,1]:obj('凳脚',(x+.55*i,y,.23),(.13,.27,.46),'深木')
def jar(x,y,h=.65,z=0,m='深木'):
 obj('陶罐',(x,y,z+h*.5),(h*.78,h*.78,h),m,0,[(-1,.57),(.15,1),(.65,.83),(.8,.57),(1,.63)])
def house(x,y,w=7,d=5,h=3.4,openroom=False,red=False):
 mat='红漆' if red else '深木'
 obj('房基',(x,y,-.02),(w+.45,d+.35,.12),'灰岩')
 obj('后墙',(x,y+d/2,h/2),(w,.16,h),'砂石')
 for side in (-1,1):
  obj('山墙',(x+side*w/2,y,h/2),(.15,d,h),'砂石')
  for dx in (w*.5,w*.18):
   for dy in (-1,1):
    obj('檐柱',(x+side*dx,y+dy*d*.5,h/2),(.21,.21,h),mat,0,1)
    obj('柱础',(x+side*dx,y+dy*d*.5,.18),(.34,.34,.36),'灰岩',0,1)
  if not openroom:
   u=x+side*w*.339
   obj('窗下板',(u,y-d/2,.49),(w*.31,.16,.98),mat)
   obj('窗纸',(u,y-d/2,1.68),(w*.31,.09,1.4),'棉麻')
   for j in range(8):obj('窗格',(u+w*.038*(j-3.5),y-d/2-.065,1.68),(.038,.05,1.43),mat)
   for j in range(4):obj('横棂',(u,y-d/2-.067,1.06+j*.41),(w*.31,.06,.05),mat)
   obj('门扇',(x+side*w*.084,y-d/2,1.24),(w*.164,.14,2.48),'红漆')
   obj('门环',(x+side*.16,y-d/2-.1,1.31),(.14,.1,.17),'青铜',0,1)
  obj('檐梁',(x,y+side*d*.5,h-.31),(w+.3,.23,.36),mat)
  obj('坡瓦',(x,y+side*d*.295,h+.5),(w+.92,d*.66,.18),'陶瓦').rotation_euler.x=-side*math.atan(1.32/(d*.6))
 for i in range(-8,9):
  for side in [-1,1]:
   obj('瓦垄',(x+i*w*.061,y+side*d*.295,h+.624),(.095,d*.662,.098),'板岩').rotation_euler.x=-side*math.atan(1.32/(d*.6))
 for j in range(7):
  obj('椽木',(x+w*(j-3)/7,y,h-.07),(.125,d+.48,.14),mat)
 for j in range(8):
  obj('墙板',(x+w*((j+.5)/8-.5),y+d/2-.11,1.24),(w/8-.025,.14,2.37),'木材' if not red else '红漆')
 obj('脊瓦',(x,y,h+1.21),(w+1,.31,.32),'板岩')
 if not openroom:obj('门上板',(x,y-d*.5,(h+2.4)/2),(w,.13,h-2.38),mat)
def stair(x,y):
 for j in range(16):
  obj('踏步',(x+2.35-j*.313,y,.1+j*.2),(.32,1.32,.2))
  obj('栏杆',(x+2.35-j*.313,y-.62,.63+j*.2),(.062,.07,.86))
 obj('扶手',(x,y-.62,2.58),(5.97,.12,.11)).rotation_euler.y=.57
def room(x,y,kind):
 house(x,y,10,8,5.6 if kind=='inn' else 3.9,True,kind in ('lin','jade','temple'))
 if kind in ('inn','smith'):
  stair(x,y+2.24);obj('二楼回廊',(x,y+3.38,3.19),(9.9,1.34,.24))
  for i in (-1,1):obj('廊道',(x+i*4.23,y,3.19),(1.46,7.9,.24))
 if kind in ('inn','salt','medicine','smith','rice_store'):
  obj('柜台',(x-3.26,y, .67),(1.15,4.15,1.34),'深木')
  for j in range(5):jar(x-3.3,y+j*.62-1.3,.38,1.34,'青铜')
  if kind=='medicine':
   for row in range(7):
    for column in range(15):
     u=x-4.2+.59*column;v=.38+row*.386
     obj('药屉',(u,y+3.45,v),(.574,.79,.37))
     obj('屉拉手',(u,y+3,v),(.094,.11,.079),'青铜')
 if kind in ('guest','han','salt'):
  obj('床榻',(x+3.3,y+1.47,.37),(2.36,3,.7),'深木');obj('被褥',(x+3.3,y+1.39,.84),(2.21,2.8,.26),'红漆')
  for j in [-1,1]:obj('帐幔',(x+3.3+j,y+1.53,1.94),(.12,2.78,2.4),'朱砂')
 if kind in ('shrine','temple','lin','jade','altar'):
  table(x,y+2.32,4)
  for j in range(-2,3):jar(x+j*.59,y+2.28,.41,.93,'青铜')
  obj('地毯',(x,y,.055),(4.79,4,.026),'红漆')
  for j in [-1,1]:obj('蒲团',(x+j*.97,y,.14),(.82,.71,.15),'朱砂')
 if kind in ('rice','guest','lin','inn','rice_store','han','salt'):
  u=x+1.66 if kind in ('inn','rice_store','salt') else x-.41
  table(u,y-.66);jar(u,y-.66,.31,.93,'棉麻')
  for j in (-1,1):chair(u,y-.66+j)
def boat(x,y):
 obj('船身',(x,y,.16),(1.84,4.8,.78),'深木',0,[(-1,.63),(.46,1),(1,1)])
 obj('舱板',(x,y,.57),(1.28,3.12,.1))
 for i in [-1,1]:obj('船舷',(x+.72*i,y,.62),(.12,3.1,.3))
def bridge(x,y,w=3,d=12):
 obj('桥面',(x,y,.49),(w,d,.39),'灰岩')
 for i in (-1,1):
  for j in range(9):obj('桥柱',(x+i*w*.47,y+d*(j-4)/8,1.13),(.19,.21,1.02),'砂石')
  obj('栏板',(x+i*w*.47,y,1.2),(.12,d,.22),'石灰')
def idol(x,y,z):
 obj('莲座',(x,y,z+.33),(1.5,1.5,.66),'灰岩',0,1)
 obj('立像',(x,y,z+1.87),(1.05,.77,2.45),'石像',0,[(-1,1),(.15,.65),(.66,.79),(1,.29)])
 obj('头冠',(x,y,z+3.34),(.57,.59,.78),'石像',0,orb)
def gate(x,y):
 for i in [-1,1]:
  obj('院墙',(x+5*i,y,1.97),(7,.43,4),'灰岩')
  obj('门柱',(x+1.54*i,y,2.05),(.48,.55,4.1),'石灰')
 obj('牌楼',(x,y,3.74),(3.35,.64,.82),'灰岩')
 obj('瓦檐',(x,y,4.15),(17.2,.86,.24),'陶瓦')
def landscape(tag):
 sea=tag in ('port','shore','island','mercy','lotus','maze','baihe','canal','sustreet','han')
 garden=tag in ('hill','wildinn','tomb','cemetery','garden','suzhou','ding')
 obj('水面' if sea else '地面',(0,0,-.28),(105,110,.52),'水面' if sea else '苔地' if garden else '砂石')
 if tag in ('dream','cavern','general','altar'):
  for i in [-1,1]:
   for j in range(12):rocks(i*rng.uniform(5.6,7.4),j*2.4-12,rng.uniform(4.4,8.1))
  if tag=='general':
   stair(0,3);obj('血池',(0,-5,.012),(5,3,.04),'红漆')
   for j in [-1,1]:obj('墓柱',(j*3,-3,3),(.84,.84,6),'灰岩',0,1)
  elif tag=='altar':room(0,2,'altar')
  else:
   obj('崖道',(0,0,.2),(3,24,.5),'板岩')
   for i in range(12):obj('钟乳石',(rng.uniform(-4,4),rng.uniform(-8,8),7.4),(1,1,rng.uniform(2,6)),'灰岩',0,[(-1,.02),(1,1)])
 elif tag in ('port','sustreet','shore','canal'):
  obj('石岸',(-8,0,.11),(22,70,.42),'灰岩')
  for j in range(-8,9):obj('石驳岸',(2.89,j*3.2,.26),(.47,3.18,.57),'砂石')
  for y in (-16,-8,0,8,16):
   if tag!='canal':house(-5.7,y,7.7,5.6)
   if tag in ('port','sustreet'):
    table(.24,y,2.48,.32)
    for j in range(5):jar(-.65+.45*j,y,.31 if y!=8 else .71,1.25,{-16:'棉麻',-8:'朱砂',0:'荷叶',8:'深木',16:'棉麻'}[y])
   tree(-1.9,y+2.4)
  for j in range(4):
   obj('栈桥',(5.6,-21+j*.91,.52),(6,.89,.2),'木材')
   for i in [3.4,5.7,8.3]:obj('桩',(i,-21+j*.91,.45),(.25,.26,1.13),'深木',0,1)
  for j in [-18,-10,3,14]:boat(5.76,j)
  if tag=='shore':room(-5.8,-25,'shrine')
  if tag=='sustreet':
   obj('擂台',(-.46,11,1),(5,5,1.37),'红漆')
   for j in [-1,1]:
    for i in [-1,1]:obj('彩柱',(-.46+2.4*j,11+i*2.4,3.21),(.21,.21,4),'朱砂',0,1)
 elif tag in ('lotus','maze','mercy','island'):
  if tag=='lotus':
   bridge(0,0,3.6,22);obj('石场',(0,16,.27),(18,10,.8),'灰岩');gate(0,19)
   for x in (-3.4,3.4):idol(x,12,.66)
  if tag=='maze':
   bridge(0,-12,2.35,8)
   for i in range(6):
    for j in range(8):obj('迷阵石桩',((i-3)*3.24+rng.uniform(-.3,.3),j*2.36-5,.49),(.86,.86,1.29),'灰岩',0,1)
   obj('八角台',(0,13,.49),(6.1,6.1,.97),'石灰',0,1);idol(0,13,.98)
   for j in range(19):obj('渡叶',(sin(j*.55)*1.43,j-7,.24),(1.87,1.42,.22),'荷叶',0,1)
  if tag=='mercy':
   obj('石台',(0,2,.38),(6,6,.76),'石灰',0,1);idol(0,2,.8)
   for j in range(11):obj('荷叶',(sin(j*.47)*1.44,j-10,.11),(1.6,1.46,.16),'荷叶',0,1)
  if tag=='island':
   obj('沙洲',(0,7,.08),(33,34,.39),'苔地',0,1);boat(0,-11)
   for j in range(15):
    obj('石径',(sin(.45*j),j*1.82-8,.3),(2.4,2.3,.11),'黄土',0,1)
    for side in [-1,1]:tree(side*rng.uniform(2.3,6),j*1.8-8,rng.uniform(4,8))
   rocks(4,-8,3);tree(6,-7,7)
  for j in range(90):
   x=rng.choice([-1,1])*rng.uniform(2.4 if tag!='island' else 16,19);y=rng.uniform(-12,12)
   obj('莲叶',(x,y,.05),(.82,.69,.07),'荷叶',rng.random(),1)
   if j%4==0:obj('莲花',(x,y,.23),(.31,.29,.31),'花瓣',0,orb)
 elif tag in ('lin','suinn','pharmacy','smith','salt','temple','rice_store'):
  room(0,0,dict(pharmacy='medicine',suinn='inn').get(tag,tag))
  if tag=='lin':
   room(13,0,'guest');gate(3,-16)
   for j in [-3,0,5,10]:tree(j,-12)
 elif tag in ('baihe','han'):
  obj('田岸',(0,6,.13),(34,17,.39),'苔地')
  for j in [-10,0,9]:house(j,6)
  bridge(-3,-4,2.2,8)
  if tag=='han':room(0,16,'han')
  for j in [-7,5,12]:tree(j,1.3)
 elif tag in ('hill','garden','tomb','cemetery','wildinn'):
  for j in range(16):
   obj('山路',(sin(j*.62)*.87,j*1.45-10,0),(3.6,2.5,.085),'黄土',0,1)
   for i in (-1,1):
    x=i*rng.uniform(3,7);y=j*1.47-10
    tree(x,y,rng.uniform(4,7)) if j%3 else rocks(x,y,2.8)
    if tag=='cemetery':obj('碑',(x*.68,y,.67),(.53,.24,1.38),'板岩')
  if tag=='tomb':obj('墓丘',(0,3,.65),(3.47,3,2.14),'苔地',0,orb);obj('碑',(0,1.45,.82),(.81,.26,1.64),'灰岩')
  if tag in ('wildinn','garden'):house(1,8)
 elif tag in ('mount','tower','jade'):
  for j in range(9):obj('石阶',(0,-4+.56*j,.12*j),(10,.57,.25),'灰岩')
  house(0,5,13,8,7,tag=='mount',True)
  if tag=='tower':
   for j in range(1,5):house(0,5,13-j*1.7,8-j*.74,7+j*3.2)
  if tag=='jade':obj('鼎',(0,-5,.8),(1.41,1.36,1.59),'青铜',0,orb)
 else:
  if tag=='ding':
   room(0,6,'rice')
   for j in range(7):
    obj('田垄',(-3.4+j,-3,.14),(.72,6,.29),'黄土')
    for i in range(8):obj('菜',(-3.4+j,-5.4+i*.69,.36),(.29,.27,.35),'柳叶',0,orb)
  else:house(0,4,9 if tag=='opera' else 7,5,4 if tag=='opera' else 3.4,tag=='opera',tag=='opera')
  if tag in ('crossing','black','yangzhou','fruit','suzhou','opera'):
   for j in [-10,-3,4]:
    for i in (-1,1):house(i*8,j)
  if tag=='well':obj('井',(2,-2,.48),(1.68,1.68,.96),'灰岩',0,[(-1,1),(1,1),(1,.7),(-.9,.7)])
  if tag in ('fruit','dry','crossing','lane'):
   table(-2,.28)
   for i in range(6):jar(-2.75+i*.29,.3,.27,.94,'朱砂' if tag=='fruit' else '陶瓦')
   if tag=='dry':obj('晒架',(0,.3,1.3),(3.9,.44,.06),'木材')
  for j in [-1,1]:tree(j*4.52,-2)

 if tag in ('cavern','dream','general','altar'):
  for i in range(-2,3):
   for side in [-1,1]:
    obj('岩柱',(side*3.88,i*5,2.64),(.89,.95,5.3),'板岩',0,1)
    obj('拱肩',(side*2.76,i*5,6.23),(3.23,.95,.69),'灰岩').rotation_euler.y=side*.72
   obj('拱顶',(0,i*5,7.28),(3.62,.89,.62),'板岩')
  if tag=='dream':
   for j in range(-8,9):obj('踏石',(0,j*1.24,.473),(2.61,1.21,.15),'灰岩')
 if tag in ('port','shore','sustreet','canal'):
  for j in range(-3,4):
   house(-14,j*7.6,6,4)
   for side in [-1,1]:
    obj('篷柱',(.22+side*1.27,j*4,.32+1.35),(.09,.09,2.7),'深木')
   obj('布篷',(.22,j*4,3.05),(2.85,1.82,.09),'棉麻').rotation_euler.x=.1
  for j in range(6):
   obj('跳板',(3.85,-15+j*5.4,.39),(1.78,.49,.09))
  obj('桅杆',(5.76,-18,3),(.14,.14,5.4),'深木',0,1)
  obj('船帆',(5.76,-18,3.51),(2.83,.1,3.67),'棉麻')
 if tag in ('maze','lotus','mercy','island','baihe','han'):
  for i in range(13):
   t=i*.48;rocks(27*cos(t),28*sin(t),rng.uniform(5,12))
 if tag in ('wetland','hill','wildinn','garden','tomb','cemetery','suzhou','island','lane','well','dry','fruit'):
  for j in range(36):
   x=rng.choice([-1,1])*rng.uniform(2.2,9);y=rng.uniform(-9,6)
   obj('灌木',(x,y,.43),(1.19,1.13,.92),'柳叶',rng.uniform(0,pi),orb)
   if j%3==0:obj('花丛',(x,y,.8),(.6,.69,.29),'花瓣',0,orb)
 if tag in ('smith','suinn','salt','rice_store','pharmacy','temple','lin','ding','jade','mount'):
  origin=6 if tag=='ding' else 0
  for j in range(-4,5):
   obj('横梁',(j,origin,3.69),(.15,7.91,.17),'深木')
   obj('砖缝',(j,origin,.049),(.012,7.84,.01),'灰岩')
  for j in range(-3,4):obj('砖缝',(0,origin+j,.05),(9.87,.015,.01),'灰岩')
  if tag in ('temple','jade'):idol(0,origin+3,0)
 if tag=='smith':
  obj('砧座',(1.73,0,.47),(.78,.77,.94),'深木')
  obj('砧面',(1.73,0,1.08),(1.17,.71,.27),'铁器')
 if tag=='rice_store':
  for i in range(6):jar(3.97,-2+i*.82,.97,.03,'棉麻')
targets={2:(0,0,28),9:(5,-20,6),10:(0,-16,5),11:(0,-8,5),12:(0,0,5),13:(0,8,5),14:(0,16,5),17:(3,-5,6),21:(1,3,17),22:(8,-19,13),56:(-1,8,3),57:(-1,-16,3),15:(0,-20,12),16:(-5.8,-25,4.6),23:(0,-9,7),24:(0,0,7),25:(4,-6,8),29:(5,-8,7),28:(0,0,7),58:(2,-5,12),26:(0,1,22),27:(0,-2,5),59:(0,-9,8),60:(1,-4,3),61:(-1,0,5),62:(1,5,6),63:(3,6,6),64:(0,13,6),30:(0,12,8),65:(0,1,16),66:(0,16,9),67:(0,10,14),68:(3,-3,5),38:(0,0,5),39:(13,0,5),40:(0,-12,7),41:(0,3,6),69:(0,-7,5),70:(0,-1,4),46:(0,2,5),47:(0,-5,6),76:(1,0,5),6:(0,-2,7),7:(0,6,5),35:(0,0,9),37:(0,11,7),42:(0,3,15),72:(-3,-3,7),43:(0,1,9),73:(0,16,5),44:(0,0,11),74:(0,-5,6),55:(0,3,19)}
existing={'shuiyue':{'palace':(0,.5,6),'palacereverse':(-.7,1.5,5),'palaceincense':(0,-1.4,3),'clearwell':(-9,-2.75,3),'poolside':(-8.6,-2.6,2.55),'pill':(-9,2.75,3),'pillclose':(-9,4,1.8),'vow':(9,-2.75,3),'hallway':(0,-10.5,5.4),'stonegate':(0,-15,8),'morning':(-.8,-15.4,6)},'yuhang':{'inn':(0,-2,13),'hall':(0,0,6),'loft':(3.8,0,4.3,3.6),'kitchen':(-7.5,4,2.6),'lower':(7.5,4,2.6),'annex':(7.5,-4,2.6),'west':(-7.5,-4,2.6,3.6),'middle':(-7.5,0,2.6,3.6),'bed':(7.5,4,2.6,3.6),'sickbed':(7.5,-4,2.6,3.6)}}
def render(tag,rooms,existing_file=None):
 global scene,folder,items
 if existing_file:
  bpy.ops.wm.open_mainfile(filepath=str(existing_file))
  scene=bpy.context.scene;folder=D/tag;folder.mkdir(exist_ok=True)
  items=[o for o in scene.objects if o.type=='MESH']
  scene.timeline_markers.clear()
 if existing_file:
  for m in bpy.data.materials:
   colors={'slate':(.085,.154,.17),'paving':(.52,.43,.34),'lightwash':(.105,.19,.23),'gilt':(.4,.21,.09),'jadeL':(.75,.68,.56),'jadeR':(.75,.68,.56),'brocade':(.36,.016,.021),'darkwood':(.108,.038,.014),'plank':(.23,.082,.041),'timber':(.27,.096,.038),'window':(.84,.54,.26),'panel':(.17,.061,.021),'roofing':(.095,.09,.083),'lacquer':(.19,.055,.021)}
   if m.name in colors:m.diffuse_color=(*colors[m.name],1)
 scene.render.engine='BLENDER_WORKBENCH'
 sh=scene.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_cavity=True;sh.cavity_type='WORLD';sh.show_object_outline=True
 scene.display.render_aa='FXAA';scene.render.resolution_x=960;scene.render.resolution_y=540;scene.render.resolution_percentage=100
 scene.render.image_settings.file_format='PNG'
 scene.render.film_transparent=False
 if not scene.world:scene.world=bpy.data.worlds.new('环境光')
 scene.world.use_nodes=False;scene.world.color=(.25,.33,.39)
 scene.view_settings.view_transform='Standard';scene.view_settings.look='None';scene.view_settings.exposure=0
 shots=[];report={}
 for name,data in rooms.items():
  x,y,r,*layer=data;z=layer[0] if layer else 0
  cen=Vector((x,y,z+min(2.1,r*.22)))
  nearby=sorted(items,key=lambda o:(o.location-cen).length)
  anchors={};materials=[]
  for o in nearby:
   if (o.location-cen).length>r*2.5 and len(anchors)>=4:break
   m=o.data.materials[0].name if o.data.materials else ''
   if m not in materials and m:materials.append(m)
   n=o.name.split('.')[0]
   if n in ('地面','水面','砂岩','石板','地板','地面','棂','格','火光','烛芯','髻纹','枝','叶','窗格','横棂','莲瓣'):continue
   if n not in anchors:anchors[n]=[o.name,*[round(v,3) for v in o.location]]
   if len(anchors)>=12:break
  views={}
  for role,(a,b,h) in dict(front=(0,-1.68,.65),reverse=(.12,1.66,.79),side=(1.66,-.45,.83),wide=(-1.36,-1.68,1.43),plan=(0,0,3.4)).items():
   cam=bpy.data.cameras.new(name+'_'+role);o=bpy.data.objects.new(cam.name,cam);scene.collection.objects.link(o)
   o.location=cen+Vector((a,b,h))*r
   o.rotation_euler=(cen-o.location).to_track_quat('-Z','Y').to_euler()
   if role=='plan':o.rotation_euler=(0,0,0);cam.type='ORTHO';cam.ortho_scale=r*3.83
   cam.lens=25;cam.clip_end=max(32,r*5);cam.clip_start=.04
   shots.append((name,role,o,r,cen,z))
   views[role]=dict(camera=o.name,eye=list(o.location),target=list(cen),lens=cam.lens,span=cam.ortho_scale if role=='plan' else None)
  report[name]=dict(anchors=anchors,materials=materials,views=views)
 scene.camera=shots[0][2]
 if not existing_file:
  sun=bpy.data.lights.new('Sun','SUN');sun.energy=2.1
  ob=bpy.data.objects.new('Sun',sun);scene.collection.objects.link(ob);ob.rotation_euler=(.41,-.55,.28)
  for area in bpy.context.screen.areas:
   if area.type=='VIEW_3D':
    sp=area.spaces.active;sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True
    sp.region_3d.view_distance=18;sp.region_3d.view_location=shots[0][4]
  for i,(_,role,c,*rest) in enumerate(shots):scene.timeline_markers.new(c.name,frame=i+1).camera=c
  scene.frame_end=len(shots);scene.frame_set(1)
  bpy.context.preferences.filepaths.save_version=0
  bpy.ops.wm.save_as_mainfile(filepath=str(folder/(tag+'.blend')),compress=True)
  scene.timeline_markers.clear()
 (folder/'map.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding='utf8')
 for name,role,c,r,cen,z in shots:
  target=folder/(name+'_'+role+'.png')

  d=c.location-cen;d.z=0;d.normalize()
  for o in items:
   p=o.location-cen
   hide=(role in ('plan','wide') or r<6.1) and any(w in o.name for w in ('瓦垄','椽木','横梁','坡瓦','脊瓦','屋顶','筒瓦','檐口','瓦当','脊.'))
   if r<6.1:
    hide=hide or o.location.z>z+3.28 or (d.dot(p)>r*.63 and o.location.z>z+.65) or (abs(p.x)>r*1.55 or abs(p.y)>r*1.66)
   if role=='plan' and o.name.startswith('树冠'):hide=True
   if role!='plan' and d.dot(p)>r*.85 and o.location.z>z+.66:hide=True
   if role=='plan' and o.location.z>z+2.8 and r<=8:hide=True
   if role!='plan' and o.name.startswith('树冠') and d.dot(p)>r*.38:hide=True
   if o.name.startswith(('水面','石岸','地面','沙洲','田岸','桥面','廊板','楼板')) and o.location.z<z+.65:hide=False
   if tag.startswith('yuhang') and r<7:
    if o.location.z>z+3.21 or (z and o.location.z<z-.23):hide=True
    if name=='loft' and role in ('front','reverse') and o.location.x>3.47 and abs(p.y)<5 and o.location.z>z+.25:hide=True
    if name not in ('loft','hall') and o.name.startswith(('山墙','隔墙','门框','楣板','墙裙','格窗','棂','格.','门楣','门槛','房门侧墙','梁','柱','支柱','腰枋')) and d.dot(p)>r*.21:hide=True
    if name in ('annex','sickbed','bed','lower') and role=='side' and o.location.x>8.85 and o.location.z>z+.83:hide=True
   if role!='plan' and o.name.startswith(('椽木','横梁','檐梁')) and r<6.1:hide=True
   if tag in ('port','shore','canal','sustreet') and o.name.startswith(('布篷','篷柱')) and role in ('front','reverse','side') and r<=6:hide=True
   o.hide_render=bool(hide)
  scene.camera=c;scene.render.filepath=str(target);bpy.ops.render.render(write_still=True)
 print('OK',tag,len(shots),flush=True)
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:]
 for tag,ids in sites.items():
  if args and tag not in args:continue
  init(tag);landscape(tag)
  render(tag,{keys[i]:targets.get(i,(0,0,5 if tag in ('salt','pharmacy','smith','suinn','temple','rice_store') else 8)) for i in ids})
 for tag,rooms in existing.items():
  if not args or tag in args:render(tag,rooms,D.parent/'buildings/look'/tag/(tag+'.blend'))


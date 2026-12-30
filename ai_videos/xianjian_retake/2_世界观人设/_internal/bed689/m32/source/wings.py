from lodge import *
import sys
from pathlib import Path
if str(Path.cwd()) not in sys.path:sys.path.insert(0,str(Path.cwd()))
from tools.open_environment import set_inn_plan
class TheatreSet(Theatre):
 def kitchen(self):
  self.stage('kitchen');B=self.box;P=self.pin;C=self.C
  # Kitchen opens onto a tiled cross passage with a door to the hall at its east end.
  P('砖廊',self.tiles('厨廊',-14,-9.56,-6,-7.6))
  P('木地板',self.boards('厨房木板',-12.528,-7.6,-6,-1,0))
  self.tiles('侧廊',-14,-7.6,-12.528,-1)
  P('厨房门',self.grill(-12.528,-6,-7.6,0,-10.503,1.176))
  B('厨廊西墙',-13.98,-6.751,1.78,.146,11.51,3.57,'墙A')
  B('侧隔板',-12.528,-4.305,1.78,.124,6.604,3.57,'墙C')
  B('南储物间',-10.022,-9.56,1.8,8.04,.126,3.6,'墙B')
  self.tiles('南侧角落',-14,-12.5,-6,-9.56)
  B('西下裙',-6,-11.068,1.8,.174,2.897,3.60,'墙C')
  B('西隔扇',-6,-5.592,1.8,.158,3.948,3.6,'墙A')
  for j in range(5):
   Y=-4.095-.732*j
   self.slot(-5.914,Y,1.701,.652,1.415,True,False,'红')
   B('外间腰板',-5.891,Y,.575,.025,.611,.707,'柜',.003)
  B('西部压板',-5.86,-5.557,.963,.126,3.813,.081,'旧',.003)
  B('门头西枋',-5.852,-5.57,2.504,.124,3.895,.123,'柜',.003)
  B('西大门下间',-6,-9.485,1.8,.158,.436,3.60,'墙C')
  B('西大门上间',-6,-7.721,1.8,.158,.441,3.60,'墙C')
  B('厨旁过梁',-6,-8.614,3.03,.206,1.73,1.14,'旧')
  B('楼梯下背',-6,-2.832,1.078,.153,1.598,2.155,'墙B')
  # Timber soffit closes the light leak between the west gallery, the big hall
  # and the head of the kitchen. Keep the handrail on the stair side of the infill.
  for j in range(10):
   y=-3.625+(j+.5)*.158
   self.rod('梯背封板',(-8.275,y,3.345),(-6.035,y,2.169),.158,'柜',.072,rect=True)
  for j in range(18):
   x=-8.251+(j+.5)*.1255
   h=2.114+(-6-x)*.526
   B('梯侧护板',x,-3.691,(3.56+h)/2,.125,.076,3.56-h,'旧',.001)
  self.rod('斜槛收边',(-8.279,-3.676,3.305),(-5.989,-3.676,2.092),.117,'焦',.092,rect=True)
  for j in range(22):
   y=-7.616+(j+.5)*.1797
   B('厨顶内衬',-7.11,y,3.492,2.291,.1797,.098,'柜',.001)
  B('梯后隔断',-6,-1.505,1.802,.161,1.02,3.604,'墙A')
  # Under the stringer, the available height is below the rest of the ceiling
  for i in range(9):
   if i not in (1,2,3):B('厨上楼枋',-9.303,-1.265-i*.72,3.255,7.606,.15,.203,'旧')
   else:B('梯侧横枋',-11.15,-1.265-i*.72,3.255,5.70,.15,.203,'旧')
  P('廊门帽',B('廊门帽',-6,-8.552,2.427,.271,1.72,.165,'红'))
  for y in [-7.862,-9.295]:
   B('红漆立柱',-6,y,1.238,.191,.168,2.471,'朱',.005)
  for ix,i in enumerate([-10.246,-8.012]):
   P('厨后双联窗'+str(1+ix),self.slot(i,-1.183,1.768,2.081,1.219,False,False,'红'))
  self.group('cook','两座双眼灶和案板')
  stone=mat('灶灰','71665B',.84,style='stone')
  brick=mat('灶砖','774F38',.88,style='stone')
  iron=mat('生铁','2B2521',.62,.391,'stone')
  veg=[mat('荠菜'+str(i),c,.782,style='leaf') for i,c in enumerate(('57733F','94A160','3E6827','77944D'))]
  for j,x in enumerate([-10.229,-8.013]):
   P('双眼灶'+str(j+1),B('砖砌炉灶',x,-1.834,.36,1.607,1.161,.714,stone,.035))
   B('积灰灶台',x,-1.834,.745,1.671,1.203,.089,brick,.02)
   for r in range(6):
    for i in range(6):
     u=x+(i-2.5)*.263
     if abs(u-x)<.322 and r<4:continue
     B('灶砖',u,-2.421,.065+r*.106,.257,.061,.097,brick,.005)
   B('灶门',x,-2.42,.195,.555,.071,.348,iron,.065)
   for i in range(6):self.rod('薪枝',(x-.174+i*.061,-2.746+U(-.08,.086),.089),(x-.19+i*.067,-2.429,.145),.032,'沿',N=8)
   for dx in (-.404,.404):
    self.lathe('铸铁锅',x+dx,-1.809,.791,[(0,.323),(.031,.331),(.061,.348),(.071,.341),(.074,.312),(.021,.279),(.01,.061)],iron,48)
    for sign in (-1,1):B('锅耳',x+dx+sign*.351,-1.81,.868,.069,.146,.035,iron,.014)
  P('水缸',self.vessel('老缸',-12.008,-1.766,.001,.873,'jar',self.iron))
  P('中央方桌',self.worktable(-9.245,-4.932,0,1.378,1.357,.822,'暖'))
  P('菜案',self.worktable(-11.974,-3.897,0,.827,1.982,.839,'沿'))
  from fittings693 import press
  P('碗架',press(self,-12.104,-6.345,0,1.575,1.514,4,True))
  for i in range(3):
   P('碗柜顶罐'+str(i+1),self.vessel('碗架陶罐',-12.094,-6.827+i*.51,1.514,.28,'jar',(mat('蓝釉陶','22324E',.364,style='stone'),self.china,self.clay)[i]))
  for i in range(5):
   self.rod('萝卜',(-12.105,-3.756-i*.073,.866),(-11.749,-3.691-i*.073,.889),.063,C['ceramic'],.008,N=14)
   for j in range(3):
    u=V((-12.105,-3.756-i*.073,.866));v=V((U(-.128,.048),U(-.15,.126),U(.08,.296)));q=v.cross(V((0,0,1))).normalized()*.048
    self.mesh('叶菜',[u,u+v*.48+q,u+v,u+v*.64-q],[(0,1,2,3)],veg[i%4])
  for j in range(7):
   u=-12.23+.041*j
   self.rod('葱白',(u,-3.529,.859),(u+.014,-3.68,.866),.016,C['ceramic'],.011,N=9)
   for sign in (-1,1):
    self.rod('葱梢',(u+.014,-3.67,.866),(u+.016+sign*.051,-3.882+j*.017,.942+.011*j),.011,veg[j%4],.003,N=7)
  gourd=mat('冬瓜皮','6C7A43',.534,style='leaf')
  self.lathe('冬瓜',-12.162,-3.286,.959,[(0,.021),(.039,.074),(.164,.106),(.383,.086),(.446,.02)],gourd,36,(0,pi/2,0))
  self.rod('瓜蒂',(-12.193,-3.311,.962),(-12.161,-3.28,.957),.012,'柏')
  self.lathe('菜篮',-11.868,-4.418,.842,[(0,.213),(.143,.253),(.142,.242),(.036,.19)],C['mat'],28)
  for i in range(19):
   a=i*2.4;r=U(.02,.192)
   self.lathe('青菜',-11.868+r*cos(a),-4.418+r*sin(a),.92,[(0,.038),(.053,.065),(.084,.062),(.123,.018)],random.choice(veg),10)
  for i in range(5):
   for j in range(5-(i//2)):
    self.rod('灶旁劈柴',(-6.52+i*.085,-2.397,.06+j*.092),(-6.52+i*.085,-1.469,.067+j*.092),.043,'沿',N=7)
  P('木桶',self.vessel('木桶',-13.545,-9.213,0,.427,'pail',wood('柜',2)))
  self.lamp('吊灯',-9.281,-4.695,2.647,.21,35)
  self.light('廊下暖光',(-9.48,-8.515,2.766),(-9.673,-7.734,.836),110,(1,.837,.632),3.44,.673)
  self.light('灶台窗光',(-9.289,-1.836,2.055),(-9.373,-4.232,.512),429,(1,.877,.744),4.071,.798)
  self.light('厨下软光',(-9.956,-6.453,2.743),(-10.075,-3.542,.488),188,(1,.931,.861),3.22,.907)
  self.light('灶火余烬',(-10.3,-2.589,.24),(-10.28,-3.36,.13),4.8,(1,.39,.065),.133,kind='POINT')
 def outside(self):
  self.stage('inn');B=self.box;P=self.pin;C=self.C
  # Wide gabled timber hall. The courtyard from the original building remains in one piece.
  P('南檐梁',B('额枋',-.75,-12.654,3.451,26.517,.286,.323,'柱'))
  self.wallwin(-14,-6,-12.50,0,4,False,'墙A','旧')
  self.wallwin(-14,-10.058,6.00,3.6,2)
  for t in [-14,12.51]:B('南山墙柱',t,-12.616,3.587,.337,.45,7.177,'旧',.012)
  from vista695 import westwing
  westwing(self)
  B('西阁南间',-11.97,-12.556,5.378,4.036,.115,3.58,'墙A')
  for x in (-13.242,-10.917,-8.706,-6.543,-4.452,-2.246,-.048,6.791,9.149,11.495):
   B('廊外前柱',x,-12.691,3.53,.184,.217,7.06,'柱',.01)
   B('石础',x,-12.691,.132,.315,.325,.263,C['tile'],.028)
   self.rod('门面挑檐',(x,-12.699,6.439),(x,-13.193,7.055),.137,'柜',rect=True)
  for x in [ENTRY-1.194,ENTRY+1.194]:
   P('门廊素纱灯'+str(round(x)),self.lamp('素纱灯',x,-13.01,2.738,.244,17))
  P('门石',B('门石',ENTRY,-12.879,-.015,2.319,.551,.063,C['tile'],.014))
  self.light('院中回光',(3.609,-17.265,7),(3.41,-12.89,3.424),1775,(1,.911,.824),10.11)
  # South and north roof slopes with upturned edges and 3D tile ridges.
  self.group('tile','双坡灰瓦 · 屋脊与檩架')
  tile=[mat('瓦面'+str(i),n,.81,style='stone')for i,n in enumerate(['444544','54504B','454546','524C44','514F4D'])]
  yc=-3.25
  for y in [-11.987,-9.987,-7.481,-4.991,-2.112]:
   B('承椽枋',-.754,y,7.043,26.653,.189,.282,'柜')
  for x in [-13.912,-10.0,-6.05,-2.071,1.712,5.035,8.857,12.382]:
   B('屋架',x,-3.25,7.055,.202,18.657,.26,'旧')
   B('瓜柱',x,-3.25,8.43,.228,.228,2.588,'柜')
   for j in (-1,1):
    self.rod('叉手',(x,yc+j*5.948,7.175),(x,yc,9.656),.198,'柱',rect=True)
  P('屋脊',B('清水正脊',-.75,yc,10.086,28.192,.357,.424,C['tile'],.055))
  def tilepoint(a,b,j,add=0):
   x=-14.794+28.088*a
   return (x,yc+j*10.16*b,7.183+2.751*(1-b)**1.625 + ((2*a-1)**20)*.57*b*b+add)
  for j in (-1,1):
   P('瓦面'+str(j),self.sheet('檐瓦面',lambda a,b:tilepoint(1-a if j<0 else a,b,j),random.choice(tile),101,36,.121))
   for i in range(126):
    a=(i+.5)/126
    self.thread('筒瓦',[tilepoint(a,v/21,j,.041)for v in range(22)],.058,random.choice(tile),True)
    x,y,z=tilepoint(a,1,j,.035)
    self.lathe('勾头',x,y,z,[(-.023,.091),(.012,.103),(.028,.088)],random.choice(tile),16,(pi/2,0,0))
   for v in range(36):
    self.thread('板瓦',[tilepoint(a/60,v/36,j,.008)for a in range(61)],.011,random.choice(tile))
   from tiles692 import course
   course(self,tilepoint,j,tile)
   for y in [0,1]:
    self.thread('排山',[tilepoint(y,v/23,j,.137) for v in range(24)],.126,C['tile'],True)
   P('檐口'+str(j),B('檐口',-.75,yc+j*10.063,7.081,28.033,.174,.209,'焦'))
  for x in (-14.012,12.512):
   v=[(x,yc,7.177)]+[(x,yc+u*9.25/24,7.183+2.751*(1-abs(u*9.25/24)/10.16)**1.625) for u in range(-24,25)]
   self.mesh('山尖',v,[(0,i,i+1)for i in range(1,len(v)-1)],self.plaster)
  P('门头',B('门头挑梁',ENTRY,-12.792,3.436,2.996,.321,.316,'沿',.005))
  self.light('楣间返光',(3.21,-9.481,6.45),(3.21,-10.588,2.248),478,(1,.867,.794),5.35)
  self.light('侧边采光',(9.785,-5.877,6.38),(9.74,-5.73,1.19),532,(1,.89,.817),4.85)

def remodel(s,layout,after):
 from setup_room import view,cameras
 # The original source remains intact on disk. Work solely on the unpublished scene.
 cleared=[];kept=[];remove=[]
 for o in list(s.objects):
  if o.library:continue
  if o.type=='CAMERA':continue
  if o.type=='LIGHT'and o.data.type=='SUN':continue
  # The previous yard's flat covers are fully rebuilt from the measured approach.
  remove.append(o);cleared.append(o.name)
 bpy.data.batch_remove(remove)
 s.world.color=(.4,.4,.4)
 bpy.context.view_layer.update()
 random.seed(7291)
 origin=roomlib.BASE;roomlib.BASE=V((0,0,0))
 try:
  r=TheatreSet(s,after)
  for card in ('sickbed','middle','west','annex','lower'):
   r.guest(card)
   print('dressed',card,len(s.objects),flush=True)
  r.kitchen()
  r.loft()
  r.hall()
  r.outside()
  from forecourt691 import decorate
  decorate(r)
  from wards691 import finish_interior
  finish_interior(r)
  from vista695 import courtyard
  courtyard(r)
  table=r.finish()
  lens=bpy.data.collections.new('客栈 · 实地取景')
  s.collection.children.link(lens)
  axes={}
  for k,(x,X,y,Y,z,d)in GUESTS.items():
   tx=x+(X-x)*.53
   axes[k]={
    'front':((d,y+.394,z+1.442),(tx,Y-1.941,z+1.159),17.89),
    'reverse':((x+.397*(X-x),Y-1.32,z+1.592),(d+.72,y+.76,z+1.171),19.11),
    'wide':((x+1.022,y+.536,z+1.913),(tx+.483,Y-1.827,z+1.104),15.33),
    'side':((x+.424,2.56,z+1.371),(X-.863,3.909,z+1.121),18.12),
    'plan':((tx,(y+Y)/2,z+3.071),(tx,(y+Y)/2,z),26,max(8.8,X-x+1.033))}
  axes['hall']={
   'front':((3.414,-11.991,1.562),(3.026,-1.356,1.755),17.02),
   'reverse':((3.932,-1.282,1.619),(3.278,-11.242,1.594),18.19),
   'side':((11.676,-5.948,1.61),(-4.233,-6.064,1.745),21.43),
   'wide':((11.681,-11.739,2.757),(-.391,-4.087,1.958),15.9),
   'plan':((3.18,-6.749,6.225),(3.18,-6.749,0),23,20.02),
   'from_store':((9.651,-.329,1.467),(9.642,-4.259,1.144),20.1),
   'from_stair':((-1.047,-2.583,1.557),(6.816,-1.133,1.412),18.3),
   'counter':((.28,-8.042,1.707),(-3.18,-10.416,1.02),22),
   'east':((8.046,-6.63,1.659),(7.116,-.988,1.7),18.92),
   'return':((5.535,-8.961,1.711),(-1.387,-3.654,2.287),19.98),
   'floor':((-.73,-3.222,3.07),(-.73,-3.222,0),25,27.82)}
  axes['loft']={
   'front':((11.891,-1.29,5.132),(-2.96,-1.213,4.687),20.18),
   'reverse':((-9.624,-1.209,5.13),(6.064,-1.353,4.846),21.21),
   'wide':((-9.303,-10.912,5.829),(1.17,-2.119,4.16),17.762),
   'side':((-9.372,-7.653,5.216),(-6.941,-2.479,4.85),19.21),
   'plan':((1.027,-6.302,6.527),(1.027,-6.302,3.614),25,23.96),
   'landing':((-9.264,-2.801,5.227),(-2.791,-2.815,1.857),21.4),
   'toward_bed':((5.252,-1.134,5.082),(7.674,-.492,4.716),17.13),
   'west':((-9.348,-4.087,5.074),(-4.688,-.491,4.845),19.56),
   'cross':((-3.271,-1.341,5.291),(5.742,-7.099,1.511),17.2),
   'floor':((-.73,-3.222,6.552),(-.73,-3.222,3.60),25,27.82)}
  axes['kitchen']={
   'front':((-10.57,-7.102,1.54),(-9.83,-1.864,1.123),17.152),
   'reverse':((-9.17,-2.543,1.669),(-10.198,-6.553,1.034),15.98),
   'side':((-6.435,-4.371,1.495),(-11.859,-4.284,1.184),17.696),
   'wide':((-6.45,-7.172,1.969),(-10.445,-3.453,1.057),15.759),
   'plan':((-10.005,-5.246,3.059),(-10.005,-5.246,0),28,9.05),
   'walk':((-5.231,-8.451,1.72),(-10.444,-8.694,1.244),19.25)}
  axes['sickbed'].update(front=((1.332,-.183,1.45),(3.836,4.65,1.246),16.901),
    reverse=((3.583,5.147,1.502),(1.52,-.838,1.115),19.02),
    bedside=((3.69,3.551,1.281),(6.142,4.726,1.075),30.85),
    threshold=((1.495,-1.886,1.421),(3.55,5.535,1.211),21.72))
  for boxname in ('middle','west'):
   sx=-10 if boxname=='west'else -2.5
   axes[boxname].update(
     scrolls=((sx+3.064,2.404,5.203),(sx+.069,2.321,5.155),22.53),
     entrance=((GUESTS[boxname][-1],-1.484,5.15),(GUESTS[boxname][-1]+.011,3.516,4.631),21.08),
     desk=((sx+6.9,.544,4.98),(sx+3.86,2.203,4.23),27.21))
  axes['west'].update(
    tablecut=((-5.383,-.166,4.888),(-5.92,2.812,4.851),40.25),
    cabinet=((-7.309,1.964,4.912),(-7.328,5.637,4.741),24.37),
    back_sill=((-7.632,1.44,4.962),(-7.708,-1.473,4.58),19.714))
  axes['loft'].update(
    passage=((-9.717,-1.449,5.073),(-7.311,-.695,4.832),16.31),
    across=((-6.447,-1.496,5.152),(-8.693,-1.672,4.726),15.646),
    drama=((9.794,-1.394,5.134),(-6.027,-3.096,4.928),33.662))
  axes['kitchen'].update(fire=((-8.737,-3.96,1.638),(-9.31,-1.864,.689),15.439),
     shelves=((-10.172,-5.436,1.562),(-12.118,-5.373,1.024),16.532))
  axes['hall'].update(
    diagonal=((-8.684,-3.105,5.419),(6.735,-7.31,1.105),21.68),
    service=((-4.89,-11.476,1.738),(-2.132,-8.135,.902),18.75))
  axes['sickbed'].update(
    headboard=((5.321,4.372,1.165),(6.035,5.329,.843),41.221),
    exit=((1.48,2.031,1.464),(1.531,-6.482,1.359),29.152))
  axes['inn']={
   'front':((2.938,-25.797,2.384),(1.078,-12.76,3.314),17.14),
   'reverse':((3.40,-11.151,1.748),(3.122,-24.152,1.38),24.323),
   'cut':((.349,-14.254,2.01),(4.492,-26.455,.284),21.256),
   'lane':((-2.084,-22.982,1.583),(-2.624,-30.177,1.531),19.74),
   'street':((-2.572,-30.447,1.667),(-.821,-20.869,1.68),19.871),
   'bend':((-2.372,-35.66,1.611),(-3.748,-39.774,1.37),18.01),
   'side':((10.065,-24.506,2.11),(1.56,-12.91,2.347),18.3),
   'roof':((13.421,-22.653,14.357),(-2.691,-6.88,7.491),28.67),
   'wide':((1.431,-33.872,13.511),(-.832,-10.242,3.138),24.461), 'lintel':((2.953,-19.221,1.88),(3.438,-12.802,2.647),38.6), 'wash':((3.668,-22.988,1.421),(-.414,-20.68,.623),25.14),
   'plan':((1.152,-10.147,21.552),(1.152,-10.147,0),26,42.61)}
  materials={'hall':['木梁','灰砖','茶壶','自然旧木','陶缸','红木格扇','青白瓷'],'inn':['灰瓦','青石','朱红木门','素纱','青砖','陶器'],'loft':['杉木','朱漆','黄铜','纸窗'],'kitchen':['杉木','青砖','陶罐','铸铁','砖灶','食材']}
  for key,views in axes.items():
   frames={}
   for label,(a,b,mm,*extra)in views.items():
    cameras['warehouse_691']=(a,b,mm,*extra)
    pref=('after_' if after else '')+key
    frames[label]=view(s,'warehouse_691',pref+'_'+label,lens)
    if label=='plan':set_inn_plan(s.objects[pref+'_'+label],key)
    if label=='front':view(s,'warehouse_691',pref,lens)
   if key in layout:
    layout[key]=dict(anchors=table[key],materials=materials.get(key,['杉木','棉麻','陶瓷','帷帐','青砖'if key=='sickbed'else'木地板']),views={i:v for i,v in frames.items()if i in ('front','reverse','side','wide','plan')})
    s['取景_'+key]=json.dumps(frames,ensure_ascii=False)
  s['戏路']='庭门向北走到柜前。北墙西侧木梯上楼，向东依次是西客房、中客房和逍遥卧房。一楼梯脚往东依次李大娘房、柴房，西经砖廊去后厨。'
  s['布景改编']='调整东西两轴步幅，保留实机换场和主道顺序。楼下客房和厢房是补景，未证实在游戏中能进入。'
  return dict(kept=kept,removed=cleared,hash='window-court-691',after=after)
 finally:roomlib.BASE=origin


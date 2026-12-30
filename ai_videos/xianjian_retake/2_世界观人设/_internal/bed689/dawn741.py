"""清晨内外光比。窗影从实际格扇投射，夜后翻凳不动灯。"""
import math,bpy
from optics741 import illumin
from balance741 import mathinput,stain
def cylinder(cam,angle):
 c=cam.data
 c.type='PANO';c.panorama_type='CENTRAL_CYLINDRICAL'
 c.central_cylindrical_radius=1.
 span=math.radians(angle)*.5
 c.central_cylindrical_range_u_min=-span;c.central_cylindrical_range_u_max=span
 c.central_cylindrical_range_v_min=-span*.5625;c.central_cylindrical_range_v_max=span*.5625
 return dict(projection=c.panorama_type,degrees=angle,radius=c.central_cylindrical_radius,u=[c.central_cylindrical_range_u_min,c.central_cylindrical_range_u_max],v=[c.central_cylindrical_range_v_min,c.central_cylindrical_range_v_max])
def adjust(s):
 add=[];lights={};materials=[]
 warm=(1.,.731,.501);wood=(1.,.768,.539);sky=(1.,.864,.734)
 def a(*p):add.append(illumin(s,*p))
 # 桌面反射受控。两座阁楼不从南门引入超过院坪照度的光。
 for o in s.objects:
  if o.type!='LIGHT'or o.hide_render or o.library or o.data.library:continue
  name=o.name.split('.')[0]
  q={'余杭 · 门口斜照':.14,'门廊回光':.31,'门内借光':.23,'楼梯散光':.669,'大堂 · 青砖返照':.78,
     '余杭 · 柜角旧木返光':1.38,'余杭 · 南窗纸反照':1.57,'余杭 · 中厢格影':.67,'余杭 · 西厢格影':1.075,
     '余杭 · 灶边格影':.38,'余杭 · 灶窗西斜光':.42,'余杭 · 案边暖光':.78,
     '窗前软光':.768,'灶台窗光':.782,'侧廊 · 纸窗反照':1.724,'门前浮光':.76,'楣间返光':.593,
     '东窗格落影':1.313,'下层东窗斜阳':1.496,'东面斜阳':1.189,'侧边采光':1.065,'西墙返照':1.159,
     '院中回光':.79,'门前树影':1.54,'地面斜光':1.14,'纸罩下光':1.035}.get(name)
  if not q:continue
  if o.data.users>1:o.data=o.data.copy()
  v=o.data.energy;o.data.energy*=q;lights[o.name]=[v,o.data.energy]
 # 南面背阴高窗、收银案，东风带亮上层栏杆。
 a('hall','柜前上层亮衣',(-3.04,-8.512,4.483),(-3.638,-12.375,4.028),551.,3.965,wood)
 a('hall','门右花罩亮木',(6.146,-9.036,4.552),(6.533,-12.388,4.326),567.,3.768,wood)
 a('hall','柜旁纸窗',(1.217,-8.743,2.742),(-2.64,-11.776,1.57),212.,2.559,wood)
 a('hall','门东屏返照',(8.071,-8.172,2.457),(8.926,-12.467,1.428),189.,2.782,wood)
 a('hall','客席晨光',(15.082,-4.451,3.241),(4.851,-6.083,.041),25968.,.036,warm,38.)
 a('hall','厅南格影',(14.826,-8.21,3.073),(5.704,-10.912,.041),19403.,.029,wood,33.)
 a('loft','西栏格影',(-14.337,-3.151,6.391),(-2.016,-1.033,3.532),37270.,.046,warm,38.)
 a('loft','东栏格影',(15.324,-4.917,6.041),(1.62,-1.129,3.531),48813.,.043,wood,35.)
 a('loft','栏板余光',(.495,-4.781,5.846),(-.382,-1.353,4.807),288.,3.563,sky)
 a('loft','西花苞反光',(-6.112,-4.992,5.981),(-7.024,-1.722,4.793),144.,1.93,wood)
 a('loft','东花苞反光',(7.514,-5.128,5.946),(6.01,-1.408,4.686),139.,1.84,wood)
 a('loft','高窗反照',(2.91,-7.777,6.153),(3.664,-11.875,5.109),299.,3.344,sky)
 a('kitchen','灶前晨窗',(-7.343,.93,3.138),(-10.31,-5.871,.043),9582.,.025,warm,43.)
 a('kitchen','柴火暖色',(-10.486,-2.821,2.498),(-12.041,-4.63,1.35),91.,1.84,wood)
 a('kitchen','菜案侧影',(-9.416,.883,3.049),(-12.542,-5.38,.283),6171.,.026,wood,31.)
 a('kitchen','通内厨转角',(-12.84,-1.612,2.12),(-13.781,-2.556,1.204),65.,1.25,(.828,.88,1))
 a('lower','暗廊见天',(-13.793,-1.467,2.455),(-13.468,-1.792,.31),104.,1.083,(.713,.828,1))
 a('annex','支摘窗斜照',(-7.024,8.211,3.052),(-4.069,1.013,.062),7937.,.024,warm,34.)
 a('annex','榻下回光',(-4.558,.703,1.023),(-3.582,3.115,.631),29.,1.04,wood)
 a('west','古画格影',(-6.751,7.793,6.052),(-10.697,2.726,4.528),4826.,.037,warm,32.)
 a('middle','画轴细光',(1.77,8.149,6.332),(-2.31,2.29,4.346),5421.,.032,warm,37.)
 a('sickbed','榻前斜照',(3.551,8.32,3.417),(-.247,1.083,.067),8941.,.037,wood,42.)
 a('sickbed','西壁花影',(3.077,8.041,2.643),(-1.796,2.584,1.404),5140.,.031,wood,29.)
 a('sickbed','褥面反照',(3.563,2.848,1.892),(5.697,4.266,.868),35.,.832,warm)
 a('bed','逍遥西窗',(9.612,8.30,6.416),(6.54,2.87,3.451),9807.,.021,warm,36.)
 a('bed','逍遥东窗',(11.762,8.30,6.381),(8.687,2.964,3.461),10216.,.024,wood,35.)
 a('bed','逍遥西壁亮处',(7.497,2.051,5.988),(5.398,3.018,4.263),52.,1.717,wood)
 a('store','柴房门光',(9.323,-.473,2.589),(9.226,4.072,.843),112.,2.194,sky)
 a('store','封泥反光',(8.326,1.548,1.996),(6.776,2.864,.412),44.,1.533,wood)
 for m in bpy.data.materials:
  if m.library or not m.node_tree:continue
  tr=m.node_tree;n=m.name
  bs=next((q for q in tr.nodes if q.type=='BSDF_PRINCIPLED'),None)
  if not bs:continue
  if n.startswith('余杭内景 · 灰砖'):
   mathinput(tr,bs,'Specular IOR Level','MINIMUM',.081,'退去水光');stain(tr,bs,(.82,.836,.841),'石色')
  elif n.startswith('余杭内景 · 厅砖'):
   stain(tr,bs,(.834,.841,.887),'远处背阴')
  elif any(t in n for t in ('木作·厢房地板','木作·廊板','木作·桌板','木作·案板')):
   mathinput(tr,bs,'Specular IOR Level','MINIMUM',.117,'不积水');mathinput(tr,bs,'Coat Weight','MULTIPLY',.21,'油蜡局部磨失')
   stain(tr,bs,(.93,.844,.807),'时间发色')
  else:continue
  materials.append(n)
 bpy.context.view_layer.update()
 return dict(fixtures=add,lights=lights,materials=materials)


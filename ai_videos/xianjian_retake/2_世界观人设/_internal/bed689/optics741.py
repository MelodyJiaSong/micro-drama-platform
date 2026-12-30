"""按实景窗格、院落和通道标高布光。校正基准机位，额外机位仅供试排。"""
import sys,math,bpy,json
from pathlib import Path
from mathutils import Vector as V
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B))
from balance741 import mathinput,stain
CAM={
 'inn_front':((4.832,-25.568,2.19),(3.065,-13.926,2.371),19.24),
 'inn_wide':((8.642,-26.084,3.682),(.67,-15.213,1.914),18.49),
 'inn_front2':((4.892,-25.934,2.17),(3.082,-13.08,2.371),20.116),
 'inn_side':((10.819,-25.691,2.095),(-1.568,-14.676,2.20),19.136),
 'hall_wide':((-5.386,-2.975,3.981),(2.011,-7.616,1.264),17.77),
 'hall_wide4':((-5.572,-3.508,4.108),(1.245,-7.978,1.294),18.146),
 'hall_front':((3.632,-12.089,1.69),(1.96,-3.653,2.02),16.36),
 'hall_front2':((3.236,-12.199,1.568),(1.354,-3.777,1.93),17.29),
 'loft_side':((-8.568,-5.254,5.265),(-5.265,-2.969,3.733),16.703),
 'loft_side4':((-8.753,-4.906,5.354),(-5.467,-3.206,3.534),15.85),
 'loft_side5':((-8.73,-3.875,5.269),(-4.728,-3.238,3.366),16.921),
 'loft_side6':((-8.82,-3.037,5.294),(-4.288,-3.605,3.426),17.269),
 'west_front':((-7.432,-.343,5.181),(-6.959,4.206,4.337),13.56),
 'middle_front':((.274,-.313,5.136),(.812,4.079,4.391),13.96),
 'annex_front':((-4.402,-.591,1.384),(-4.88,4.268,1.204),20.63),
 'lower_front':((-12.521,-.481,1.452),(-10.862,4.668,1.137),18.914),
 'sickbed_front':((1.421,-.714,1.475),(2.698,4.992,1.252),16.872),
 'bed_front':((7.409,-.195,5.032),(7.351,4.947,4.602),15.964),
 'store_front':((9.443,-.752,1.522),(9.803,4.336,1.165),19.376),
 'kitchen_front':((-10.652,-7.446,1.72),(-11.777,-2.456,1.26),12.534),
 'kitchen_front2':((-10.416,-7.427,1.652),(-11.843,-2.376,1.237),13.529),
 'kitchen_front3':((-10.947,-7.293,1.533),(-11.652,-2.744,1.337),13.027)}
def illumin(s,area,key,where,aim,power,size,color,spread=0.,gloss=.24):
 name='余杭 · '+key
 assert name not in s.objects
 data=bpy.data.lights.new(name,'SPOT'if spread else'AREA');ob=bpy.data.objects.new(name,data)
 group=next((col for col in s.collection.children if col.name.split('.')[0]=='房间 · '+area),s.collection)
 group.objects.link(ob)
 ob.location=where;ob.rotation_euler=(V(aim)-V(where)).to_track_quat('-Z','Y').to_euler()
 data.color=color;data.energy=power;data.specular_factor=gloss
 if spread:
  data.spot_size=math.radians(spread);data.spot_blend=.377;data.shadow_soft_size=size
 else:data.shape='DISK';data.size=size
 ob['作用区域']=area
 return [ob.name,list(ob.location),list(V(aim)),power,size,list(data.color),spread]
def adjust(s):
 paper=[];change={};fixtures=[];mats=[]
 # 先让真正的木棂在地面投下窗影，保留绵纸在主光下的明暗和背面漫反射。
 for o in s.objects:
  if o.library or o.hide_render:continue
  name=o.name.split('.')[0]
  if o.type=='MESH'and name in ('北窗透纸','透色绵纸'):
   centre=o.matrix_world@(sum([V(p)for p in o.bound_box],V((0,0,0)))*.125)
   if (5.88<centre.y<6.09 and -13.96<centre.x<4.82) or o.name in ('透色绵纸.013','透色绵纸.014'):
    o.visible_shadow=False;paper.append(o.name)
  if o.type!='LIGHT'or o.data.library:continue
  # 面光不再整片映在案板和湿砖。用灯及天光分开控制。
  adj={'西厢窗外斜照':.878,'西厢窗外天光':.57,'窗前软光':.43,'窗前软光.001':.72,'窗前软光.002':.77,
       '窗前软光.003':.71,'窗前软光.004':.71,'灶台窗光':.55,'厨门斜入光':.68,
       '东面斜阳':1.122,'东座窗光':1.01,'侧边采光':1.193,'下层东窗斜阳':1.236,'东窗格落影':1.187,
       '窗楣余光':.51,'后院日光':1.165,'小院透光':.73,'西舍墙脚反光':1.157,
       '门前树影':1.201,'井台树影':1.158,'地面斜光':1.132,'晒衣架柔光':1.157,
       'lower · 窗外斜阳':1.185,'annex · 窗外斜阳':1.217,'lower · 窗格漫射':.544,'annex · 窗格漫射':.541}
  if o.name in adj:
   if o.data.users>1:o.data=o.data.copy()
   before=o.data.energy;o.data.energy*=adj[o.name]
   if o.data.type=='SPOT':o.data.shadow_soft_size=.041 if o.location.y>0 else .108
   if o.data.type=='AREA' and o.location.y>0:o.data.specular_factor=.213
   change[o.name]=[before,o.data.energy]
 # 弱反照来自门楣或内墙，定向光经过窗格。限制亮斑在真实落点。
 warm=(1,.776,.534);neutral=(1,.893,.772);sky=(.722,.82,1.)
 add=lambda *a:fixtures.append(illumin(s,*a))
 add('west','西厢门楣回光',(-7.282,.554,6.424),(-7.572,3.649,4.394),152.,2.556,neutral)
 add('middle','中厢门楣回光',(.917,.584,6.397),(.801,3.667,4.398),158.,2.479,neutral)
 add('middle','中厢西轴补光',(-1.213,4.629,6.119),(-2.262,1.825,4.993),41.,1.453,warm)
 add('west','西厢三轴反照',(-8.138,4.679,6.041),(-9.827,1.747,4.91),52.,1.366,warm)
 add('middle','中厢格影',(2.32,8.742,6.817),(-1.947,1.223,3.53),12640.,.049,warm,47)
 add('west','西厢格影',(-7.632,8.141,6.494),(-9.097,1.483,3.53),7621.,.051,warm,41)
 add('lower','西下房门外反照',(-11.781,-.194,2.854),(-10.747,4.79,.631),66.,1.836,neutral)
 add('annex','内下房返光',(-5.169,-.254,2.752),(-4.711,4.491,.801),72.,1.791,neutral)
 add('sickbed','西墙书柜散射',(.038,2.11,2.867),(-1.594,2.733,.931),64.,1.954,warm)
 add('kitchen','灶边格影',(-8.245,-.974,2.392),(-10.274,-5.26,.052),2781.,.051,warm,67)
 add('kitchen','灶窗西斜光',(-10.136,-.978,2.067),(-11.569,-4.9,.076),1186.,.039,warm,54)
 add('kitchen','案边暖光',(-9.951,-6.254,2.767),(-11.293,-4.37,1.069),76.,1.895,warm)
 add('loft','杉板反照',(-7.459,-2.613,6.342),(-7.273,-5.63,4.776),102.,1.694,neutral)
 add('hall','门口斜照',(4.228,-14.079,2.632),(1.813,-9.985,.051),3410.,.091,neutral,47.)
 add('hall','南窗纸反照',(3.287,-10.286,3.258),(5.978,-12.361,1.862),124.,1.953,neutral)
 add('hall','柜角旧木返光',(-4.097,-7.828,2.993),(-3.396,-10.771,1.196),89.,2.146,warm)
 add('inn','梢头晴光',(-1.524,-18.57,11.891),(3.044,-15.831,.013),16394.,.175,neutral,43.)
 for mat in bpy.data.materials:
  if mat.library or not mat.node_tree:continue
  tr=mat.node_tree;n=mat.name
  bs=next((q for q in tr.nodes if q.type=='BSDF_PRINCIPLED'),None)
  if not bs:continue
  if n.startswith(('余杭内景 · 灰砖','余杭内景 · 厅砖')):
   a='灰砖'in n
   mathinput(tr,bs,'Roughness','MAXIMUM',.723 if a else .576,'脚下石面散光')
   mathinput(tr,bs,'Specular IOR Level','MINIMUM',.136 if a else .192,'收掠射高光')
   mathinput(tr,bs,'Coat Weight','MULTIPLY',.186,'无积水')
   if a:stain(tr,bs,(.74,.705,.712),'烟灰砖旧色')
  elif any(t in n for t in ('木作·厢房地板','木作·廊板','木作·油杉','木作·桌板','木作·案板')):
   mathinput(tr,bs,'Roughness','MAXIMUM',.55,'桐油磨毛')
   mathinput(tr,bs,'Coat Weight','MULTIPLY',.399,'薄油')
   mathinput(tr,bs,'Specular IOR Level','MINIMUM',.237,'退浮光')
   stain(tr,bs,(1.067,.938,.867),'日久杉板微红')
  elif n.startswith('院落实景 · 雨后院坪'):
   mathinput(tr,bs,'Roughness','MAXIMUM',.409,'晴后微潮')
   mathinput(tr,bs,'Coat Weight','MULTIPLY',.44,'缝中余湿')
   mathinput(tr,bs,'Specular IOR Level','MINIMUM',.312,'收高光')
  elif '旧绛被'in n:
   stain(tr,bs,(.889,.364,.312),'旧绛丝色')
  else:continue
  mats.append(n)
 bpy.context.view_layer.update()
 return dict(lights=change,fixtures=fixtures,paper=paper,materials=mats)

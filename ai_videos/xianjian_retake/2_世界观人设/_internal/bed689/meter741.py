"""雨歇后阳光照在院子上。以同一套灯具拍摄室内、院落，机位记录相应的摄影曝光值。"""
import sys,bpy,json,math
from pathlib import Path
from mathutils import Vector as V
from optics741 import illumin
from balance741 import mathinput,stain
from dawn741 import cylinder
INNER=-.36;COURT=-2.56
def capture(s):
 # 相机数据块上单个浮点属性，Blender 使用内置“平均值”读取。禁用脚本时同样生效。
 table={}
 for o in list(s.objects):
  if o.type!='CAMERA'or o.library:continue
  key=o.name.removeprefix('after_')
  out=key.startswith(('inn','院落旧侧向'))or o.location.y < -13.19
  if key.startswith(('loft','hall','sickbed','kitchen','lower','annex','bed','store','middle','west')):out=False
  if o.data.users>1 or o.data.library:o.data=o.data.copy()
  o.data['meter']=COURT if out else INNER
  o.data.id_properties_ui('meter').update(min=-8.,max=8.,soft_min=-4.,soft_max=4.,description='机内曝光补偿 EV。院景对地面测光，屋内对木作测光。')
  table[o.name]=o.data['meter']
 s['测光']='相机数据的自定义属性 meter 可单独调整。院景 %.2f EV，室内 %.2f EV。新机位默认室内值。'% (COURT,INNER)
 assert not s.animation_data or not s.animation_data.drivers
 fc=s.view_settings.driver_add('exposure');dr=fc.driver;dr.type='AVERAGE'
 v=dr.variables.new();v.name='meter';v.type='CONTEXT_PROP'
 tar=v.targets[0];tar.context_property='ACTIVE_SCENE';tar.data_path='camera.data["meter"]';tar.use_fallback_value=True;tar.fallback_value=INNER
 s.update_tag();s.frame_set(s.frame_current);bpy.context.view_layer.update()
 return table
def test(s):
 prev=s.camera;ev={}
 for n in ('hall_front','inn_side','inn_reverse','loft_side'):
  cam=s.objects.get(n)or s.objects.get('after_'+n)
  if not cam:continue
  s.camera=cam;bpy.context.view_layer.update()
  if abs(s.view_settings.exposure-cam.data['meter'])>.001:
   s.update_tag();s.frame_set(s.frame_current)
  e=s.view_settings.exposure;ev[n]=round(e,4)
  assert abs(e-cam.data['meter'])<.001,(n,e,cam.data['meter'],s.animation_data.drivers[0].driver.is_valid)
 s.camera=prev;bpy.context.view_layer.update()
 print('EXPOSURE',ev,flush=True)
 return ev
def adjust(s):
 lamps={};paper=[];materials=[];new=[]
 # 东侧两层的旧棂纸允许透光，实体窗栅形成投影。灶后双格与内客房隔墙间距很小，改用东侧内窗。
 for o in list(s.objects):
  if o.type!='MESH' or o.library or o.hide_render:continue
  n=o.name.split('.')[0]
  if n=='透色绵纸':
   c=o.matrix_world @ (sum((V(p)for p in o.bound_box),V())*.125)
   if (c.x>12.31 or c.x<-10.01 or -6.1<c.x<-5.8)and c.y<-1.:
    o.visible_shadow=False;paper.append(o.name)
 assert '透色绵纸.009' in paper and '透色绵纸.022' in paper
 earth=(1.,.711,.446);sky=(1.,.854,.672);chalk=(.773,.884,1.)
 def add(*args):new.append(illumin(s,*args))
 # 屋外与街巷的入射从天空与日光分别给出，照片中的高光仍由相同的瓦面和潮石产生。
 for o in list(s.objects):
  if o.type!='LIGHT'or o.library or o.hide_render or o.data.library:continue
  k=o.name
  outside=(o.location.y< -13.0 and k not in ('过廊窗影','余杭 · 门口斜照','门内借光'))or k in ('楣间返光','晚照','西舍墙脚反光','檐口树影','东口天光','院中回光')
  light={'晚照':3.867,'过廊窗影':.588,'院中回光':3.18,'余杭 · 梢头晴光':5.362,
     '门前树影':5.43,'井台树影':5.76,'檐外柔光':3.726,'楣间返光':3.383,'纸罩下光.007':4.18,'纸罩下光.008':4.18,
     '井边反光':5.284,'门前浮光':4.13,'地面斜光':4.309,'檐口树影':4.101,
     '余杭 · 榻前斜照':.53,'小院透光':.46,'卧 · 柴房门光':.84,'余杭 · 柴房门光':.81,'余杭 · 杉板反照':.77,
     '余杭 · 逍遥西窗':.592,'余杭 · 逍遥东窗':.572,'余杭 · 逍遥西壁亮处':.768,
     '下层东窗斜阳':.572,'余杭 · 厅南格影':.65,'东面斜阳':.61,'东窗格落影':.527,
     '余杭 · 客席晨光':.676,'余杭 · 西栏格影':.43,'余杭 · 东栏格影':.387,
     '余杭 · 门口斜照':.182,'余杭 · 柜前上层亮衣':.831,'余杭 · 门右花罩亮木':.83,
     '余杭 · 灶前晨窗':.0002,'余杭 · 菜案侧影':.0002,'余杭 · 灶边格影':.68,
     '侧边采光':.84,'余杭 · 西花苞反光':.71,'余杭 · 东花苞反光':.753,
     '余杭 · 中厢格影':.637,'余杭 · 西厢格影':.815,'余杭 · 古画格影':.756,
     '余杭 · 支摘窗斜照':.51,'余杭 · 西壁花影':.4,
     '斜过栏杆的晨光':.6}.get(k,4.59 if outside else None)
  if k in ('余杭 · 灶前晨窗','余杭 · 菜案侧影'):o.hide_render=True
  if light is None:continue
  if o.data.users>1:o.data=o.data.copy()
  data=o.data;old=data.energy;data.energy*=light;lamps[k]=[old,data.energy]
  if outside and data.type=='SPOT':data.shadow_soft_size=min(data.shadow_soft_size,.061)
 # 由东向西穿厅堂落在炉前的内窗格光。
 add('kitchen','侧窗斜阳',(-2.693,-3.675,3.083),(-11.629,-5.481,.015),18762.,.028,earth,37.)
 add('kitchen','侧窗低处',(-3.448,-4.622,2.739),(-11.288,-6.634,.027),11904.,.025,earth,23.)
 add('kitchen','灶背补光',(-9.264,-3.53,2.73),(-8.522,-1.872,1.023),34.,1.11,earth)
 add('kitchen','碗架见光',(-10.625,-5.914,1.31),(-12.26,-5.821,.743),25.,1.037,sky)
 add('inn','院树上方',(-3.725,-26.029,10.631),(-3.626,-17.935,.012),92862.,.044,sky,36.)
 add('inn','井架余晖',(1.947,-25.458,9.967),(7.111,-19.839,.201),108711.,.052,sky,44.)
 add('inn','屋脊映光',(5.722,-21.724,10.196),(1.211,-12.617,6.056),13762.,6.441,sky)
 add('inn','门外见墙',(1.871,-20.791,5.411),(2.619,-26.774,2.303),5286.,4.763,sky)
 add('hall','洒进大堂的东窗',(15.66,-6.354,2.982),(4.863,-8.81,.044),39877.,.021,earth,44.)
 add('hall','厅前透亮的旧窗',(15.471,-2.763,2.868),(4.715,-6.381,.018),14861.,.02,earth,31.)
 add('loft','西花盆下的斜光',(-11.676,-1.584,5.735),(-3.998,-1.454,3.536),12418.,.022,earth,30.)
 add('loft','东廊影',(14.164,-2.031,5.832),(5.283,-1.433,3.52),14318.,.018,sky,28.)
 add('sickbed','榻前木格光',(3.841,6.801,2.647),(.724,1.477,.118),7971.,.023,earth,43.)
 add('sickbed','土墙斜格影',(2.834,6.706,2.611),(-1.851,2.653,1.033),3612.,.026,earth,27.)
 add('annex','内下房斜光',(-6.417,6.796,2.548),(-4.089,1.598,.048),5203.,.022,earth,29.)
 add('lower','西下房砖墙',(-11.689,-1.654,2.647),(-13.427,-1.671,1.288),57.,1.413,chalk)
 add('store','柴垛晨窗',(11.868,8.51,3.615),(9.345,2.173,.013),7448.,.022,earth,31.)
 for m in bpy.data.materials:
  if m.library or not m.node_tree:continue
  tr=m.node_tree;n=m.name
  bs=next((q for q in tr.nodes if q.type=='BSDF_PRINCIPLED'),None)
  if not bs:continue
  if n.startswith('余杭内景 · 厅砖'):
   mathinput(tr,bs,'Specular IOR Level','MINIMUM',.095,'灰砖留色')
   mathinput(tr,bs,'Roughness','MAXIMUM',.657,'灰砖粗面')
  elif n.startswith('余杭内景 · 灰砖'):
   mathinput(tr,bs,'Specular IOR Level','MINIMUM',.053,'旧石受光')
   mathinput(tr,bs,'Roughness','MAXIMUM',.824,'粉灰毛面')
  elif n.startswith('院落实景 · 雨后院坪'):
   stain(tr,bs,(1.057,1.044,1.),'石纹层次')
   mathinput(tr,bs,'Roughness','MAXIMUM',.481,'干斑')
   mathinput(tr,bs,'Specular IOR Level','MINIMUM',.223,'潮石背光')
  elif n.startswith('余杭内景 · 楮纸'):
   mathinput(tr,bs,'Emission Strength','MULTIPLY',.74,'楮纸背阴')
  else:continue
  materials.append(n)
 bpy.context.view_layer.update()
 return dict(lights=lamps,fixtures=new,materials=materials,windows=paper,ev=capture(s),checked=test(s))


"""细节修订。以图20和21实机为准，保留与影片差异及实尺状态。"""
from orchard import *
from mathutils import Matrix
def centre(o):return center(o)
def material(o,m):
 if len(o.material_slots):
  o.material_slots[0].link='OBJECT';o.material_slots[0].material=m
def illumination(R):
 s=R.scene;after=R.state=='shuiyue_after';tweaks=set()
 plate=goldstone('磨光照面','9C8265',.142,.951,.28)
 for o in s.objects:
  name=o.name.split('.')[0];part=o.get('part','')
  if o.type=='LIGHT':
   scale={'二道梁':.472,'入口回光':.573,'龛前柔光':.819,'龛前右侧反光':.496,'大殿东部天光':.718,'侧缝顶光':.891,'侧室回光':.667,'池光入室':.783,'照瓶柔光':.724,'层板顶光':.665,'丹房侧光':.917,'水面天光':.714}
   o.data.energy*=scale.get(name,1)
   if name in ('照瓶柔光','层板顶光'):o.data.color=(.876,.923,1)
   if name=='池畔斜光':o.data.color=(.899,.964,1)
   continue
  if o.type!='MESH':continue
  if part=='stonegate.spray'and name=='石隙草与砾':
   xyz=[o.matrix_world@Vec(c)for c in o.bound_box]
   assert max(p.z for p in xyz)<.021 and min(p.z for p in xyz)>-.026
   o['support']='路肩细砾 · 纳入地面高差测量'
  if name=='暗铜面':material(o,plate);continue
  if part not in ('hallway.carpet','palace.rug','palace.kneel','vow.rug','clearwell.water','clearwell.pool','clearwell.steps','stonegate.avenue0','stonegate.avenue1','lotus.landing'):continue
  for slot in o.material_slots:
   m=slot.material
   if m in tweaks or not m or not m.node_tree:continue
   bs=m.node_tree.nodes.get('Principled BSDF')
   if not bs:continue
   code=m.name.split(' · ')[-1].split('.')[0]
   if code in ('朱绒','暗红滚边','跪垫红'):
    bs.inputs['Sheen Weight'].default_value=.068
    bs.inputs['Sheen Tint'].default_value=(.414,.061,.026,1)
    bs.inputs['Specular IOR Level'].default_value=.096
   elif code=='池水':
    bs.inputs['Transmission Weight'].default_value=.84;bs.inputs['Roughness'].default_value=.071
    basecolor=bs.inputs['Base Color']
    for link in list(basecolor.links):m.node_tree.links.remove(link)
    basecolor.default_value=(.132,.228,.196,1)
   elif code in ('光下苍石','莲瓣灰青'):
    from ashlar import temper
    temper(m,(.482,.526,.568),True)
   else:continue
   tweaks.add(m)
 print('修正织物和水体',[m.name for m in tweaks],flush=True)
 # Broad soft reflected daylight keeps both low relief and the lettering legible.
 R.zone('lights','26 · 墓道散射与檐影');R.group('tomb','树荫下透光')
 R.area_light('墓前天光',(-.49,34.642,3.12),(1,37.42,.27),(.809,.91,1),232 if after else 285,3.226,2.713)
 R.area_light('林道回光',(-8.219,35.782,4.171),(-7.187,39.31,.27),(.928,.929,.935),287 if after else 348,6.53,2.613)
 R.area_light('层檐凉光',(4.874,-1.236,6.637),(.81,-7.248,.627),(.71,.828,.911),278 if after else 392,5.49,4.784)
def adjustviews(R):
 s=R.scene
 def aim(name,eye,tgt,lens):
  o=s.objects[name];o.location=eye;o.rotation_euler=(Vec(tgt)-Vec(eye)).to_track_quat('-Z','Y').to_euler();o.data.lens=lens
  R.extra[name].update(eye=list(eye),target=list(tgt),lens=lens)
 p='after_'if R.state=='shuiyue_after'else''
 for name,z in [('palace_plan',12.682),('palacereverse_plan',10.639),('clearwell_plan',13.923),('pill_plan',13.01)]:
  obj=s.objects[p+name];obj.data.clip_start=z;R.extra[p+name]['near']=z
 aim(p+'stonegate_side',(8.82,-6.712,1.781),(2.186,.467,2.024),17.927)
 aim(p+'stonegate_reverse',(-1.132,3.957,1.436),(.312,-.938,1.328),23.45)
 aim('shrine_whole',(-7.271,-35.614,28.712),(.913,10.13,2.76),31)
 aim('tomb_front',(2.173,34.738,1.039),(.869,37.861,.406),33)
 aim('tomb_reverse',(.984,40.136,1.17),(1.182,35.028,.184),25)
 aim('tomb_side',(-1.28,35.176,1.112),(1,37.75,.387),35)
 obj=s.objects['tomb_plan'];obj.data.clip_start=62.113
 R.extra['tomb_plan']['near']=62.113
 R.zone('cameras','27 · 摄影与通行检查');R.group('fresh','入口、梁底、石阶与阵前')
 for tag,eye,tgt,lens in [
 ('forecourt_high',(19.46,-23.87,14.616),(1.1,-3.8,.936),31),
 ('course_portal',(-.141,-1.41,1.564),(.214,7.73,1.518),20),
 ('course_hall',(.071,8.871,1.584),(-6.21,16.43,1.36),18),
 ('course_pill',(-4.312,18.824,1.556),(-4.593,30.374,1.725),28),
 ('course_pool',(5.745,19.727,1.551),(5.294,29.631,1.21),26),
 ('course_vow',(2.732,27.552,1.521),(1.03,24.535,.991),20),
 ('course_pool_step',(6.446,31.767,.678),(4.755,30.644,.143),27),
 ('course_gate_copper',(6.851,-12.154,1.529),(5.496,-10.301,1.492),50),
 ('course_cloth',(-.14,1.713,.726),(.97,4.255,.055),51),
 ('course_tomb',(1.591,36.348,.58),(1,37.317,.254),62),
 ('vow_lamp',(-.164,24.315,1.36),(-1.504,25.923,1.332),38),
 ('vow_through',(1.66,27.096,1.312),(.076,24.32,.994),23),
 ('shrine_elevated',(19.133,-31.25,36.3),(0,14,1.13),31),
 ('shrine_return',(-26.335,49.215,28.711),(0,14,1.013),34)]:
  view(R,tag,eye,tgt,lens)
def altar(R):
 # Restore the actual cushion. The attack does not modify the shrine floor tiles.
 s=R.scene
 if not R.state.endswith('after'):return
 shift=Matrix.Translation((-6.97592,16.53,0))@Matrix.Rotation(.53,4,'Z')@Matrix.Translation((6.38092,-16.728,0))
 for o in list(s.objects):
  if o.get('part')=='palace.kneel'and centre(o).y>15.4:o.matrix_world=shift@o.matrix_world
 s['遇袭证据']='实机 382–388，原位保留铜炉和跪垫。尸身与受伤者属角色，另设排演替身。无倒灯、无坍塌。弱光、残烛与落叶属改编推断。'
 bpy.context.view_layer.update()
 o=s.objects['跪垫.001'];assert (centre(o)-Vec((-6.97592,16.53,.079))).length<.01
 R.zone('aftermath','28 · 遇袭倒地调度（替身，默认关闭）')
 extras=R.areas['aftermath']
 R.group('rest','实机 382 至 388 · 六处伏卧参考')
 body=mat('伏卧替身 · 松青','247D63',.821);skin=mat('伏卧替身 · 暗金','AF8E54',.641)
 positions=[(103,53,-4.53,14.74,.51),(104,59,-3.918,11.482,.795),(106,50,-2.802,16.526,.715),(114,57,1.68,12.604,-2.449),(115,52,2.236,15.396,-2.48),(120,43,5.043,20.427,.19)]
 # Head and heels are 1.64 m apart, aligned with the projected screen axis. The sprite behind the censer is partially occluded.
 for j,(u,v,x,y,angle)in enumerate(positions):
  q=Matrix.Rotation(angle,3,'Z')
  def at(a,b,z):return Vec((x,y,0))+q@Vec((a,b,z))
  name='松青替身 '+str(j+1)
  def lump(where,size,m=body):
   ob=R.ball(name,*at(*where),*size,m,(0,0,angle),20,9);ob['格位']=[u,v];return ob
  lump((.684,0,.109),(.113,.088,.103),skin);lump((.332,.009,.116),(.257,.183,.108))
  lump((.027,0,.12),(.16,.168,.116));lump((-.306,.013,.091),(.36,.175,.084))
  for sign in (-1,1):
   lump((-.671,.081*sign,.069),(.162,.068,.065))
   R.rod(name,at(.438,.161*sign,.11),at(.19,.221*sign,.09),.054,body,.049,N=12)
   R.rod(name,at(.193,.221*sign,.09),at(-.032,.201*sign,.057),.048,body,.034,N=10)
   lump((-.063,.212*sign,.047),(.069,.039,.034),skin)
 R.group('wounded','北墙受伤者与断杖 · 动作余量')
 for j,x in enumerate([-.112,.638]):
  R.ball('北侧搀扶位置',x,20.473,.445,.226,.187,.284,body if j else skin,N=20,K=10)
  R.ball('北侧头部',x+.041,20.452,.791,.098,.091,.119,skin,N=18,K=9)
  for side in (-1,1):
   R.rod('膝下', (x+side*.111,20.42,.267),(x+side*.113,19.987,.133),.106,body,.081,N=14)
   R.rod('脚踝', (x+side*.113,19.987,.133),(x+side*.153,19.632,.077),.083,body,.062,N=14)
 for a,b in [((-.613,19.634,.033),(-.32,19.693,.033)),((-.202,19.694,.033),(.287,19.441,.033))]:R.rod('杖断段',a,b,.027,R.M['leaf'],.021,N=16)
 extras.hide_render=extras.hide_viewport=True
 R.zone('cameras','27 · 摄影与通行检查');R.group('fresh','遇袭俯望')
 view(R,'fallen_wide',(3.647,10.545,3.565),(-.836,16.866,.133),17.2)
 view(R,'fallen_north',(4.417,17.118,1.421),(.426,20.166,.478),32.81)
 view(R,'fallen_top',(.957,15.688,15),(.957,15.688,0),30,22.06).data.clip_start=12.373
 R.extra['fallen_top']['near']=12.373
 return positions
def merge(R):
 s=R.scene
 def group(stem):
  return next(c for c in bpy.data.collections if c.name.startswith(stem+' · '))
 for older,new in [('12','25'),('09','26'),('16','27')]:
  a=group(older);b=group(new)
  for v in list(b.children):
   if v.objects or v.children:a.children.link(v)
   b.children.unlink(v)
  bpy.data.collections.remove(b)
 for c in list(bpy.data.collections):
  if not c.objects and not c.children:bpy.data.collections.remove(c)

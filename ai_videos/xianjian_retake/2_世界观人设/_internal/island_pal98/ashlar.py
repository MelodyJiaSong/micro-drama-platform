"""门殿定尺。石材吸水、滴水积痕和粒径以米控制。无镜前挡板，无相机专属材质。"""
import os,sys;sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(__file__))
from probe import *
from foundation import border
from surface_pass import attach
from habitat import Grove
def temper(m,strength,wet=False):
 if not m or not m.use_nodes or m.get('仙灵岛面层'):return
 bs=m.node_tree.nodes.get('Principled BSDF')
 if not bs:return
 m['仙灵岛面层']=list(strength);n=m.node_tree.nodes;l=m.node_tree.links
 def node(ty,x,y):
  v=n.new('ShaderNode'+ty);v.location=(x,y)
  return v
 old=bs.inputs['Base Color']
 def product(c,mod,x,y):
  m=node('MixRGB',x,y);m.blend_type='MULTIPLY';m.inputs[0].default_value=1
  for z,d in ((1,c),(2,mod)):
   if isinstance(d,tuple):m.inputs[z].default_value=d
   else:l.new(d,m.inputs[z])
  return m.outputs[0]
 def calc(a,b,func,x,y):
  m=node('Math',x,y);m.operation=func
  for k,v in enumerate([a,b]):
   if isinstance(v,(int,float)):m.inputs[k].default_value=v
   else:l.new(v,m.inputs[k])
  return m.outputs[0]
 c=old.links[0].from_socket if old.links else tuple(old.default_value)
 value=product(c,(*strength,1),-119,2216)
 if wet:
  pt=node('NewGeometry',-1876,2624)
  scale=node('VectorMath',-1626,2553);scale.operation='MULTIPLY'
  scale.inputs[1].default_value=(4.11,3.522,.67)
  l.new(pt.outputs['Position'],scale.inputs[0])
  drops=node('TexNoise',-1426,2493);drops.inputs['Scale'].default_value=1.63;drops.inputs['Detail'].default_value=4.8;drops.inputs['Roughness'].default_value=.721
  l.new(scale.outputs[0],drops.inputs[0])
  # Darker moisture next to the earth with irregular capillary front.
  h=node('SeparateXYZ',-1546,2890);l.new(pt.outputs['Position'],h.inputs[0])
  moist=calc(calc(drops.outputs['Fac'],.178,'SUBTRACT',-1122,2962),h.outputs['Z'],'SUBTRACT',-954,2962)
  amp=calc(moist,3.2,'MULTIPLY',-781,2962);amp.node.use_clamp=True
  streaks=node('ValToRGB',-1057,2487)
  ramp=streaks.color_ramp;ramp.elements[0].position=.253;ramp.elements[0].color=(.382,.47,.492,1)
  ramp.elements[1].position=.713;ramp.elements[1].color=(1.155,1.132,1.073,1)
  l.new(drops.outputs[0],streaks.inputs[0])
  mix=node('MixRGB',-528,2633);mix.blend_type='MULTIPLY'
  l.new(amp,mix.inputs[0]);l.new(streaks.outputs[0],mix.inputs[1]);mix.inputs[2].default_value=(.28,.366,.262,1)
  value=product(value,mix.outputs[0],133,2386)
  bump=node('Bump',61,1944);bump.inputs['Strength'].default_value=.297;bump.inputs['Distance'].default_value=.0054
  normal=bs.inputs['Normal']
  if normal.links:l.new(normal.links[0].from_socket,bump.inputs['Normal'])
  l.new(drops.outputs[0],bump.inputs['Height']);l.new(bump.outputs[0],normal)
 l.new(value,old)
def pbr(R):
 s=R.scene
 slate=goldstone('深褐门匾底','231C19',.768,.026,.457)
 basalt=goldstone('微潮石脊','586460',.592,.019,1.361)
 attach(basalt,'mossy_rock',.661,.46,(.851,.911,.993),False,.57,.0076,1.17)
 wall={};changed=set()
 for o in s.objects:
  if o.type!='MESH':continue
  part=o.get('part','')
  if part=='stonegate.tablet'and '青褐石门匾'in o.name:
   o.material_slots[0].link='OBJECT';o.material_slots[0].material=slate
   temper(slate,(.41,.411,.403));continue
  for slot in o.material_slots:
   m=slot.material
   if not m:continue
   k=m.name.split(' · ')[-1].split('.')[0]
   if '浅脊'in k and part.endswith('.roof'):
    slot.link='OBJECT';slot.material=basalt;continue
   if part in ['stonegate.walls','stonegate.doors','stonegate.tablet'] and '金'in o.name:continue
   if part in ['stonegate.walls','stonegate.doors']:
    if m not in wall:
     g=m.copy();g.name='受雨外墙 · '+k;wall[m]=g
     temper(g,(.581,.664,.68),True)
    slot.link='OBJECT';slot.material=wall[m];continue
   if m in changed:continue
   if k.startswith('卵砾'):temper(m,(.294,.296,.271))
   elif k.startswith('金填'):continue
   elif k.startswith(('朱绒','暗红滚边')):temper(m,(.836,.33,.353))
   elif k.startswith(('黑青筒瓦','青瓦侧')):
    attach(m,'mossy_rock',.574,.317,(.81,.86,.983),False,.452,.003,.801)
    temper(m,(.57,.634,.646))
   elif k.startswith('砂岩'):temper(m,(.765,.809,.871))
   else:continue
   changed.add(m)
 print('石板外层',len(wall),'色调',len(changed),flush=True)
 for o in s.objects:
  if o.type=='LIGHT'and o.data.type=='SUN':o.data.energy*=.81;o.data.angle=.24
def limestone(R):
 R.zone('stonegate','24 · 宫门苔石与薄草')
 R.group('spray','苔石根脚与浅草')
 random.seed(98217);n=Grove(R);g=n.geo
 def path(t):
  a=min(1,max(0,(t-2.7)/4.784));a=a*a*(3-2*a)
  return 2.87*a-.048*sin(2.7*t)
 def wd(t):return .864+.32*min(1,max(0,(t-3.07)/4.3))+.066*cos(t*1.64)
 mats=[goldstone('半湿砾'+str(i),a,.718,0,.183)for i,a in enumerate(('383934','5F5242','473E35','594D42','79685B'))]
 for i in range(5378):
  t=U(.244,13.244)
  sign=1 if i%2 else -1
  x=path(t)+sign*(wd(t)+U(-.17,.236))
  r=U(.006,.028)
  g.rock(random.choice(mats),(x,-t,-.002),(r,r*.622,r*.573),5,3,.142)
  if i%21==0:n.grass(x+sign*.15,-t,-.007,13,.12,U(.078,.224))
 for i in range(550):
  t=U(.431,11.866)
  x=path(t)+random.choice((-1,1))*(wd(t)+U(.28,3.332))
  if (abs(t-10.368)<.71 and min(abs(x-1.833),abs(x-5.454))<.561):continue
  n.grass(x,-t,.004,14,.171,U(.096,.273))
 for i in range(116):
  x=U(1.37,6.495)*random.choice((-1,1))
  n.grass(x,-.357,.001,24,.103,U(.132,.283))
 n.flush('石隙草与砾')
 for m in mats:attach(m,'forest_ground_04',.671,.54,None,False,.377,.0047,.49)
 for m in n.lawn:attach(m,'sparse_grass',.812,.752,(.607,1.52,.815),False,.518,.021)
def angles(R):
 for name,eye,tgt,lens in [
  ('stonegate_reverse',(-1.081,3.821,1.487),(.253,-.984,1.195),24.35),
  ('stonegate_side',(8.234,-5.611,1.7),(.45,.117,1.932),22.11),
  ('stonegate_front',(-1.021,-8.043,1.717),(-.497,.16,1.941),26.4),
  ('stonegate_wide',(.926,-9.236,1.671),(.22,.127,1.976),17.632)]:
  k=('after_'if R.state.endswith('after')else'')+name
  o=R.scene.objects[k];o.location=eye;o.rotation_euler=(Vec(tgt)-Vec(eye)).to_track_quat('-Z','Y').to_euler();o.data.lens=lens
  R.extra[k].update(eye=list(eye),target=list(tgt),lens=lens)
 for tag in ('stonegate',''):
  if tag:
   k=('after_'if R.state.endswith('after')else'')+tag
   if k not in R.scene.objects:continue
   o=R.scene.objects[k];k2=k+'_front';src=R.scene.objects[k2]
   o.location=src.location;o.rotation_euler=src.rotation_euler;o.data.lens=src.data.lens;R.extra[k]={**R.extra[k2],'camera':k}
  else:
   k=('after_'if R.state.endswith('after')else'')+'stonegate_plan'
   o=R.scene.objects[k];o.location=(0,1.942,18.3);o.data.ortho_scale=18.151
   R.extra[k].update(eye=[0,1.942,18.3],target=[0,1.942,0],span=18.151)
def walk(R):
 s=R.scene
 # Displaced twigs are not body evidence. They stay inside the alternate set dressing only.
 props=next((c for c in bpy.data.collections if c.name.startswith('倒灯与断烛')),None)
 for o in list(s.objects):
  if o.get('part')=='stonegate.aftermath'and o.name.startswith('枯枝'):
   assert props and props.hide_render
   for c in list(o.users_collection):c.objects.unlink(o)
   props.objects.link(o);o['证据']='旧版改编备选，默认关闭；游戏没有这项阻碍。'
 old=[o for o in s.objects if o.get('part')=='forest.fringe'];assert old
 bpy.data.batch_remove(ids=old)
 border(R)
def organize(R,s,k):
 # Unite additions with the existing areas. Structure remains browsable for linked sets.
 def find(code):
  return next(c for c in bpy.data.collections if c.name.startswith(code+' · ') and not c.name.endswith('.001'))
 for code,nexts in [('03',['24','03.1']),('12',['21']),('14',['20']),('11',['22']),('16',['23'])]:
  parent=find(code)
  for child in nexts:
   candidates=[c for c in bpy.data.collections if (child=='03.1' and c.name.startswith('03 · ')and c.name.endswith('.001'))or(c.name.startswith(child+' · '))]
   for ch in candidates:
    for item in list(ch.children):
     if len(item.objects)or len(item.children):parent.children.link(item)
     ch.children.unlink(item)
    bpy.data.collections.remove(ch)
 for c in list(bpy.data.collections):
  if not c.all_objects and not c.children:bpy.data.collections.remove(c)
 # The foreground collection holds the actual face of every chamber, including the entry shell.
 s['层级']='01主殿；02廊；03石门；04丹房；05清泉；06侧室；10桥；11墓；12花径；13水阵；14远岸；15登岛；18替身。'
 s['方向']='长桥沿 +Y 指向北，门洞中心为本地原点。非米制原作的比例和建筑背面属于勘景推断。'
def make(ver,k):
 dst=D/ver;dst.mkdir(exist_ok=True)
 file=dst/(k+'.blend');assert not file.exists()
 a,m,s=load('v06',k);R=Set(s,'仙灵岛 · 宫门精修',k);R.extra=m['cameras']
 walk(R);pbr(R);limestone(R);angles(R);organize(R,s,k)
 bpy.context.view_layer.update();print('另存',k,flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,check_existing=False)
 m.update(parent=m['project'],project=digest(file),cameras=R.extra,count=len(s.objects))
 save(dst/(k+'_scout.json'),m);print('已保存',k,flush=True)
if __name__=='__main__':
 ver,*keys=sys.argv[sys.argv.index('--')+1:]
 for k in keys:make(ver,k)

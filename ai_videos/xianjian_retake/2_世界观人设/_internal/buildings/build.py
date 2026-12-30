import bpy,math,sys,json,random
from mathutils import Vector
from pathlib import Path
from math import pi,sin,cos
random.seed(18)
out=Path(__file__).parent
def start(id):
 global s,cols,mats,cams,folder,group
 folder=out/id;folder.mkdir(exist_ok=True)
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene;cols={};mats={};cams=[]
 s.render.engine='CYCLES';s.cycles.samples=10;s.cycles.use_denoising=True;s.cycles.max_bounces=4
 prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX';prefs.refresh_devices()
 for dev in prefs.devices:dev.use=dev.type=='OPTIX'
 s.cycles.device='GPU'
 s.render.resolution_x=1152;s.render.resolution_y=648;s.render.resolution_percentage=100
 s.world=bpy.data.worlds.new("Sky");s.world.color=(.45,.58,.7)
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
 for name,h in dict(stone='476367',edge='769394',shadow='304548',tile='394952',sand='af9680',oak='693b25',beam='44251c',wood='935739',cream='e4d7ba',wax='be4624',red='781725',gold='bc894f',patina='49685c',bronze='846043',white='d8caba',water='35716e',fire='ffd690',paper='ffda9c',blue='486380').items():
  m=mats[name]=bpy.data.materials.new(name);m.use_nodes=True
  col=tuple((i/255)**2.2 for i in bytes.fromhex(h))+(1,)
  m.diffuse_color=col;t=m.node_tree;p=t.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=col
  if name in ('gold','bronze','patina'):p.inputs['Metallic'].default_value=.68
  if name in ('fire','paper'):
   p.inputs['Emission Color'].default_value=col;p.inputs['Emission Strength'].default_value=12 if name=='fire' else 1.4
  if name=='water':p.inputs['Roughness'].default_value=.09
  n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=4;n.inputs['Detail'].default_value=6
  tex=t.nodes.new('ShaderNodeTexCoord');t.links.new(tex.outputs['Object'],n.inputs[0])
  ramp=t.nodes.new('ShaderNodeValToRGB')
  for el,k in zip(ramp.color_ramp.elements,[.26,1.72]):el.color=tuple(a*k for a in col[:3])+(1,)
  t.links.new(n.outputs[0],ramp.inputs[0]);t.links.new(ramp.outputs[0],p.inputs['Base Color'])
  bump=t.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.35;bump.inputs['Distance'].default_value=.018
  t.links.new(n.outputs[0],bump.inputs['Height']);t.links.new(bump.outputs[0],p.inputs['Normal'])
def zone(n):
 global group
 if n not in cols:
  cols[n]=bpy.data.collections.new(n);s.collection.children.link(cols[n])
 group=cols[n]
def put(n,data,pos):
 o=bpy.data.objects.new(n,data);group.objects.link(o);o.location=pos;return o
def geo(n,pos,v,f,m,b=0):
 mesh=bpy.data.meshes.new(n);mesh.from_pydata(v,[],f);mesh.update();o=put(n,mesh,pos);mesh.materials.append(mats[m])
 if b:
  mod=o.modifiers.new('倒角','BEVEL');mod.width=b;mod.segments=2
 return o
def box(n,x,y,z,a,b,c,m,r=0):
 v=[(i*a/2,j*b/2,k*c/2) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 o=geo(n,(x,y,z),v,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],m,min(.018,min(a,b,c)*.15));o.rotation_euler.z=r;return o
def lathe(n,x,y,z,profile,m,aspect=1,N=32):
 v=[(r*cos(2*pi*i/N),aspect*r*sin(2*pi*i/N),h) for h,r in profile for i in range(N)]
 f=[(k+i,k+(i+1)%N,k+N+(i+1)%N,k+N+i) for k in range(0,len(v)-N,N) for i in range(N)]
 f.extend([tuple(reversed(range(N))),tuple(range(len(v)-N,len(v)))])
 o=geo(n,(x,y,z),v,f,m)
 for p in o.data.polygons:p.use_smooth=True
 return o
def ball(n,x,y,z,a,b,c,m):
 return lathe(n,x,y,z,[(c*sin(i*pi/14),a*max(.001,cos(i*pi/14))) for i in range(-7,8)],m,b/a,16)
def cam(n,eye,at,lens):
 zone('90 · 机位');c=bpy.data.cameras.new(n);c.lens=lens;c.clip_start=.03
 ob=put(n,c,eye);ob.rotation_euler=(Vector(at)-Vector(eye)).to_track_quat('-Z','Y').to_euler();cams.append(ob)
def light(pos,power,size,color=(1,.87,.7)):
 zone('91 · 布光');l=bpy.data.lights.new("柔光",'AREA');l.energy=power;l.shape='DISK';l.size=size;l.color=color;put("天光",l,pos)
def finish():
 s.camera=cams[0]
 for i,c in enumerate(cams):
  mark=s.timeline_markers.new(c.name,frame=i+1);mark.camera=c
 s.frame_end=len(cams);s.frame_set(1)
 for a in bpy.context.screen.areas:
  if a.type=='VIEW_3D':
   sp=a.spaces.active;sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True;sp.shading.show_shadows=True
   sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=10
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(folder/(folder.name+'.blend')),compress=True)
 bpy.ops.export_scene.fbx(filepath=str(folder/(folder.name+'.fbx')),object_types={'MESH','CAMERA'},bake_anim=False,add_leaf_bones=False)
 for i,c in enumerate(cams):
  if i<4 or c.name=='overview':
   s.frame_set(i+1);s.camera=c;s.render.filepath=str(folder/(c.name+'.png'));bpy.ops.render.render(write_still=True)
def roof(x,y,z,w,d,mat='tile'):
 zone('80 · 屋面与外壳（推定，可隐藏）')
 for sign in [-1,1]:
  for i in range(5):
   t=(i+.5)/5;h=z+1.65*(1-t)**2
   b=box('坡瓦',x,y+sign*d*t/2,h,w,d/10+.12,.13,mat);b.rotation_euler.x=-sign*math.atan(6.6*(1-t)/d)
  box('檐口',x,y+sign*d/2,z,w,.19,.27,mat)
 box('脊',x,y,z+1.72,w,.3,.32,mat)
def wall(x,y,w,h,side=False):
 def block(n,u,z,a,b,c,m,ofs=0):
  box(n,x+(ofs if side else u),y+(u if side else ofs),z,b if side else a,a if side else b,c,m)
 block('石墙',0,h/2,w,.26,h,'stone')
 for z in (.17,1.24,h-.23):block('腰线',0,z,w,.34,.12,'edge')
 count=max(1,round(w/2.4));step=w/count
 for j in range(count):
  u=(j+.5)*step-w/2
  for t in (-1,1):
   block('框',u+t*(step/2-.18),h/2+.38,.062,.32,h-2.26,'edge')
  for z in (1.51,h-.75):block('框',u,z,step-.31,.32,.065,'edge')
def rug(x,y,a,b):
 for k,m in enumerate(['red','gold','red']):
  box('织毯',x,y,.015+k*.004,a-.09*k,b-.09*k,.025,m)
def statue(x,main):
 y=4.27;m='bronze' if main else 'white';a=1 if main else .85
 lathe('莲座',x,y,1.28,[(0,a),(.1,a*1.07),(.2,a*.93),(.27,a)],m,.72)
 if main:
  ball('盘膝',x,y,1.89,1.3,.78,.43,m)
  for sign in (-1,1):ball('膝',x+sign*.72,y-.3,1.95,.54,.56,.36,m)
 else:
  lathe('长裙',x,y,1.54,[(0,.47),(.23,.36),(1.34,.26),(1.64,.33)],m,.87)
 for i in range(16):
  t=2*pi*i/16;ball('莲瓣',x+cos(t)*a*.94,y+sin(t)*a*.66,1.47,.14,.13,.13,m)
 base=2 if main else 2.75;q=1 if main else .66
 lathe('袍',x,y,base,[(0,.85*q),(.5*q,.73*q),(1.18*q,.67*q),(1.42*q,.28*q),(1.55*q,.26*q)],m,.71)
 for sign in [-1,1]:
  ball('袖',x+sign*.59*q,y,base+.8*q,.25*q,.39*q,.6*q,m)
  ball('手',x+sign*.39*q,y-.53*q,base+(.99 if main and sign<0 else .61)*q,.14*q,.16*q,.25*q,m)
 z=base+1.82*q
 ball('面',x,y,z,.39*q,.4*q,.5*q,m);ball('发髻',x,y+.03,z+.43*q,.22*q,.22*q,.2*q,m)
 for sign in [-1,1]:
  ball('眉眼',x+sign*.154*q,y-.373*q,z+.014*q,.096*q,.023*q,.022*q,m)
  ball('耳',x+sign*.38*q,y,z-.06*q,.06*q,.1*q,.17*q,m)
 ball('鼻',x,y-.39*q,z-.055*q,.049*q,.057*q,.094*q,m)
 ball('唇',x,y-.37*q,z-.21*q,.082*q,.026*q,.018*q,m)
 for j in range(4):
  r=.39*q*cos(j*.27)
  for i in range(24):
   t=i*pi/12;ball('髻纹',x+r*cos(t),y+r*sin(t),z+q*(.18+j*.084),.052*q,.052*q,.06*q,m)

def palace():
 start('shuiyue')
 zone('01 · 主供殿')
 for i in range(12):
  for j in range(11):box('砂岩',i-5.5,j-5,-.09,.996,.996,.18,'sand')
 wall(0,5.5,12,5.6)
 for side in [-1,1]:
  wall(side*4,-5.5,4,5.6)
  for y,l in [(-4.25,2.5),(1.25,5.5),(4.75,1.5)]:wall(6*side,y,l,5.6,True)
  for y in [-2.25,3.25]:box('过梁',side*6,y,4.35,.33,1.5,2.5,'stone')
 box('门楣',0,-5.5,4.6,4,.38,2,'stone')
 box('神坛',0,4.41,.64,11.7,1.84,1.28,'stone')
 box('台沿',0,4.41,1.26,11.78,1.91,.09,'edge')
 zone('02 · 造像（体量推定）')
 for x in [-2.96,0,2.96]:statue(x,x==0)
 zone('03 · 供案及香炉')
 box('石座',5.33,2.83,.83,.88,.9,1.66,'edge');box('匣',5.33,2.83,1.84,.54,.43,.36,'oak')
 box('匣扣',5.33,2.6,1.84,.07,.04,.11,'gold')
 for x in [-2.58,2.58]:
  for y in [1.48,2.02]:box('案足',x,y,.49,.16,.17,.98,'beam')
  box('翘头',x*1.14,1.75,1.05,.27,.82,.12,'oak').rotation_euler.y=-x*.2
 box('供案',0,1.75,.97,5.94,.8,.13,'oak');box('牙板',0,1.75,.82,5.51,.69,.2,'beam')
 for num,y,z in [(9,1.64,1.04),(20,3.65,1.31)]:
  for i in range(num):
   x=(i-(num-1)/2)*.52
   lathe('灯台',x,y,z,[(0,.084),(.035,.078),(.083,.033),(.1,.075)],'bronze')
   lathe('红烛',x,y,z+.1,[(0,.032),(.146,.031)],'wax')
   ball('烛芯',x,y,z+.28,.018,.018,.045,'fire')
 rug(0,-.22,6.54,2.77)
 for x in [-1.3,1.3]:box('跪垫',x,-.15,.116,.82,.71,.16,'red')
 y=-2.45
 lathe('三足香炉',0,y,.14,[(0,.26),(.1,.38),(.21,.42),(.31,.39),(.42,.32),(.47,.365),(.51,.37),(.51,.31),(.37,.26)],'patina')
 for z,r in [(.23,.385),(.48,.389),(.618,.37)]:lathe('鎏金',0,y,z,[(0,r),(.017,r)],'gold')
 for x in [-.41,.41]:ball('炉耳',x,y,.58,.073,.068,.13,'bronze')
 for i in range(3):
  t=i*2*pi/3;ball('足',.27*sin(t),y-.27*cos(t),.128,.064,.07,.136,'bronze')
  lathe('线香',i*.07-.07,y,.55,[(0,.006),(.29,.005)],'oak')
 zone('04 · 甬道与石门')
 box('甬道',0,-10.5,-.1,5,10,.2,'sand');rug(0,-10.5,2.38,10)
 for t in [-1,1]:
  wall(2.5*t,-10.5,10,4.2,True);wall(4.2*t,-15.5,5.6,4.2)
  for y in [-5.53,-10.4,-15.49]:box('柱',t*2.23,y,2.1,.44,.53,4.2,'edge')
 box('青石门楣',0,-15.5,3.68,3,.52,1.04,'stone');box('门匾',0,-15.81,3.69,2.6,.14,.77,'shadow')
 box('门外石径',0,-20,-.1,15,9,.2,'sand')
 for x,y,n in [(-9,-2.75,'05 · 清泉室'),(-9,2.75,'06 · 丹房'),(9,-2.75,'07 · 侧室'),(9,2.75,'08 · 附室（推定）')]:
  zone(n);box('地面',x,y,-.1,6,5.5,.2,'sand');wall(x,y+2.75,6,4.6);wall(x*4/3,y,5.5,4.6,True)
  if y<0:wall(x,-5.5,6,4.6)
  if n.startswith('05'):
   box('池水',x,y,.36,3.4,2.6,.2,'water')
   for t in [-1,1]:
    box('池岸',x+1.8*t,y,.27,.22,3,.54,'sand');box('池岸',x,y+1.4*t,.27,3.4,.21,.54,'sand')
   for i in range(6):
    u=x+random.uniform(-1.4,1.4);v=y+random.uniform(-1,1);ball('荷叶',u,v,.465,.28,.22,.017,'patina')
    for j in range(8):ball('莲',u+.08*cos(j*pi/4),v+.08*sin(j*pi/4),.51,.055,.05,.075,'white')
  if n.startswith('06'):
   for z in [1.22,2.02]:
    box('药架',x,5.08,z,5.42,.55,.1,'sand')
    for i in range(16):lathe('丹瓶',x+(i-7.5)*.322,5.02,z+.05,[(0,.077),(.11,.115),(.18,.094),(.23,.04),(.31,.042),(.32,.057)],'white')
  if n.startswith('07'):
   rug(x,y,3.3,2.76);box('榻',x,-.8,.22,2.46,1.36,.44,'edge');box('席',x,-.8,.48,2.43,1.32,.08,'wood')
  light((x,y,4.12),520,3)
 roof(0,0,5.7,12.9,11.86);roof(0,-10.7,4.38,5.84,10.8)
 for x in [-9,9]:roof(x,0,4.68,6.46,11.84)
 for y,p in [(-12,550),(-7,510),(-2,1050),(2.41,1350)]:light((0,y,3.8 if y<-5 else 5.24),p,4)
 light((-4,2,4.6),580,3,(.59,.84,1));light((4,-1,4.6),510,3,(.65,.88,1))
 cam('palace',(0,-5.32,1.59),(0,2,1.39),22)
 cam('palacereverse',(-4.82,-4.4,1.51),(.1,1.48,1.23),21)
 cam('palaceincense',(0,-3.91,.79),(0,-2.45,.59),39)
 cam('hallway',(0,-15.1,1.56),(0,1.6,1.51),32)
 cam('clearwell',(-6.37,-4.84,1.72),(-9,-2.5,.86),23)
 cam('poolside',(-7.07,-3.8,.79),(-9,-2.3,.6),28)
 cam('pill',(-6.41,.51,1.68),(-9.1,4.75,1.5),23)
 cam('pillclose',(-6.78,4.19,1.94),(-8.51,5.05,1.76),31)
 cam('vow',(6.49,-4.93,1.57),(9,-1.7,.99),23)
 cam('stonegate',(0,-23.62,1.67),(0,-15.5,2.29),23)
 cam('morning',(5.3,-21.8,1.62),(0,-15.5,2.06),23)
 cam('reverse',(4.5,3.12,2.84),(0,-4,.94),20)
 cam('overview',(19,-31,26),(0,-4,1),29)
 finish()

def inn():
 start('yuhang')
 zone('01 · 大堂')
 for i in range(20):
  for j in range(12):box('石板',i-9.5,j-5.5,-.1,.995,.995,.2,'sand')
 box('院',0,-13,-.14,28,14,.27,'sand')
 def panel(x,y,z,w):
  box('格窗',x,y,z+1.78,w,.09,1.69,'paper')
  for k in range(11):box('棂',x+w*(k/10-.5),y,z+1.78,.046,.16,1.8,'oak')
  for k in range(5):box('格',x,y,z+.94+k*.42,w,.16,.048,'oak')
 for z in [0,3.6]:
  zone('02 · 梁架与格窗')
  for side in [-1,1]:
   for i in range(-4,5):
    x=i*2.2;y=6*side
    if side==-1 and not i and not z:continue
    box('墙裙',x,y,z+.44,2.2,.22,.88,'oak');panel(x,y,z,2.06)
    box('楣板',x,y,z+3.05,2.2,.22,.87,'wood')
   for x in [-10,-5,5,10]:
    box('柱',x,side*6,z+1.8,.33,.36,3.6,'beam')
   box('横梁',0,side*6,z+3.42,20.4,.42,.35,'beam')
   box('山墙',side*10,0,z+1.8,.26,12,3.6,'wood')
   for y in [-2,2]:box('隔墙',side*7.5,y,z+1.8,5,.22,3.6,'oak')
   for y in [-4,0,4]:
    for d in [-1,1]:
     box('房门侧墙',side*5,y+1.31*d,z+1.8,.2,1.37,3.6,'wood')
     box('门框',side*5,y+.64*d,z+1.8,.26,.13,3.6,'beam')
    box('门楣',side*5,y,z+3.03,.25,1.33,1.14,'beam')
    box('垫脚',side*5,y,z+.035,.25,1.33,.07,'beam')
   for y in [-5.8,-2,2,5.8]:box('支柱',side*3.4,y,z+1.8,.24,.24,3.6,'beam')
   for y in [-4,0,4]:light((side*7.5,y,z+3.12),310,2)
 zone('03 · 楼梯与二层回廊')
 for side in [-1,1]:
  box('楼板',side*6.7,0,3.49,6.6,12,.22,'oak')
  box('廊板',0,side*5.28,3.49,6.8,1.44,.22,'oak')
  for j in range(35):
   y=-5.74+j*.33
   if side<0 and 2.75<y<4.6:continue
   box('栏',side*3.4,y,4.06,.069,.069,.92,'wood')
  for y,l in ([(0,11.7)] if side>0 else [(-1.56,8.7),(5.25,1.4)]):box('扶手',side*3.4,y,4.55,.14,l,.14,'oak')
  for j in range(20):box('栏',-3.23+.34*j,side*4.58,4.06,.07,.07,.92,'wood')
  box('廊栏',0,side*4.58,4.55,6.8,.14,.14,'oak')
 for j in range(20):
  x=3.23-j*.34;h=.18*(j+1)
  box('踏板',x,3.68,h-.09,.35,1.56,.18,'oak')
  box('栏杆',x,2.96,h+.42,.07,.07,.86,'wood')
 box('扶手',0,2.96,2.8,7.63,.12,.12,'beam').rotation_euler.y=math.atan(.18/.34)
 def table(x,y,z):
  box('桌面',x,y,z+.81,1.54,.87,.1,'wood')
  for a in [-1,1]:
   box('板凳',x,y+.76*a,z+.45,1.38,.31,.09,'oak')
   for b in [-1,1]:
    box('凳脚',x+.53*b,y+.76*a,z+.21,.09,.18,.42,'beam')
    box('桌脚',x+.64*b,y+.31*a,z+.41,.11,.11,.82,'beam')
  lathe('壶',x,y,z+.86,[(0,.092),(.14,.14),(.21,.079),(.24,.1)],'patina')
 zone('04 · 大堂及柜台')
 box('柜',-2.96,-.65,.62,1.12,4.45,1.24,'oak');box('台面',-2.96,-.65,1.25,1.26,4.56,.12,'wood')
 for y in [-3.39,-.45]:table(2.33,y,0)
 for x in [-1,1]:
  for y in [-3,1]:light((2*x,y,6.68),740,3)
 for i,(n,x,y,z) in enumerate([('kitchen',-7.5,4,0),('lower',7.5,4,0),('annex',7.5,-4,0),('west',-7.5,-4,3.6),('middle',-7.5,0,3.6),('bed',7.5,4,3.6),('sickbed',7.5,-4,3.6)]):
  zone('房间 · '+n);sign=x/abs(x)
  table(x,y,z)
  if i==0:
   box('灶台',x-1.72,y,z+.51,1.11,3.2,1.02,'sand')
   for d in [-1,1]:ball('铁锅',x-1.72,y+.66*d,z+1.03,.46,.46,.21,'shadow')
  else:
   u=x+sign*1.62;box('床榻',u,y,z+.29,1.32,2.28,.58,'beam')
   box('衾',u,y,z+.64,1.33,2.29,.16,'blue' if i in (2,5) else 'red')
   box('枕',u,y+.8,z+.78,.82,.33,.16,'cream')
   for a in [-1,1]:
    for b in [-1,1]:box('帐柱',u+a*.64,y+b*1.1,z+1.52,.08,.08,2.16,'wood')
   box('帐顶',u,y,z+2.59,1.42,2.38,.12,'oak')
  cam(n,(x-sign*2.14,y-1.66,z+1.52),(x+sign*.42,y+.35,z+1.08),19)
 roof(0,0,7.24,21.66,13.56)
 cam('inn',(0,-19.5,2.1),(0,-5.9,4.14),21)
 cam('hall',(0,-5.84,1.57),(0,2.51,2.37),20)
 cam('loft',(4.02,-5.71,5.12),(3.47,4.21,4.98),19)
 cam('overview',(18,-25,17),(0,0,3.38),31)
 cams[:]=cams[-4:]+cams[:-4]
 finish()
if __name__=='__main__':
 if 'inn' not in sys.argv:palace()
 if 'palace' not in sys.argv:inn()


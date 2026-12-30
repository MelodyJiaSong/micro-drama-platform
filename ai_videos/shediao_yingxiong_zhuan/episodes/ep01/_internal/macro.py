"""可编辑的微距道具场。公制，Cycles，光学景深。"""
from pathlib import Path
import bpy as B,sys,math,random
from mathutils import Vector
from math import sin,cos,pi,radians
I=Path(__file__).resolve().parent;V=I/'v2'/'inserts';V.mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:]
def mat(name,a,b,metal,rough,scale,strength=.23,wood=False):
 m=B.data.materials.new(name);m.use_nodes=True;nodes=m.node_tree.nodes;connect=m.node_tree.links.new
 shader=nodes.get('Principled BSDF');shader.inputs['Roughness'].default_value=rough;shader.inputs['Metallic'].default_value=metal
 tex=nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=scale;tex.inputs['Detail'].default_value=7;tex.inputs['Roughness'].default_value=.68
 tex.inputs['Distortion'].default_value=.42 if wood else .08
 uv=nodes.new('ShaderNodeTexCoord');mp=nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.18,3.2,4.5) if wood else (1,1,1);connect(uv.outputs['Object'],mp.inputs[0]);connect(mp.outputs[0],tex.inputs[0])
 col=nodes.new('ShaderNodeValToRGB')
 for el,c,pos in zip(col.color_ramp.elements,[a,b],[.31,.71]):
  el.position=pos;el.color=(*c,1)
 connect(tex.outputs['Fac'],col.inputs[0]);connect(col.outputs[0],shader.inputs['Base Color'])
 bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=strength;bump.inputs['Distance'].default_value=.00055
 connect(tex.outputs['Fac'],bump.inputs['Height']);connect(bump.outputs[0],shader.inputs['Normal'])
 return m
def empty(name,loc=(0,0,0)):
 o=B.data.objects.new(name,None);B.context.scene.collection.objects.link(o);o.location=loc;return o
def finish(o,name,p,m,r=0):
 o.name=name;o.parent=p;o.data.materials.append(m)
 if r:
  b=o.modifiers.new('手磨倒角','BEVEL');b.width=r;b.segments=3
 return o
def cube(name,p,loc,dim,m,r=.0008):
 B.ops.mesh.primitive_cube_add(size=1,location=loc);o=B.context.object;o.scale=dim;B.ops.object.transform_apply(location=False,rotation=False,scale=True)
 return finish(o,name,p,m,r)
def lathe(name,p,profile,m,loc=(0,0,0),steps=128):
 vs=[];fs=[]
 for r,z in profile:
  for j in range(steps):
   a=j*2*pi/steps;vs.append((r*cos(a),r*sin(a),z))
 for k in range(len(profile)-1):
  for j in range(steps):
   a=k*steps+j;b=k*steps+(j+1)%steps;fs.append((a,b,b+steps,a+steps))
 mesh=B.data.meshes.new(name);mesh.from_pydata(vs,[],fs);mesh.update()
 for f in mesh.polygons:f.use_smooth=True
 o=B.data.objects.new(name,mesh);B.context.scene.collection.objects.link(o);o.location=loc;return finish(o,name,p,m)
def torus(name,p,xyz,r,w,m):
 B.ops.mesh.primitive_torus_add(major_segments=100,minor_segments=10,location=xyz,major_radius=r,minor_radius=w)
 return finish(B.context.object,name,p,m)
def orb(p,xyz,sz,m):
 B.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=xyz);o=B.context.object;o.scale=sz
 for f in o.data.polygons:f.use_smooth=True
 return finish(o,'光点',p,m)
def point(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def light(xyz,aim,power,w,tint):
 B.ops.object.light_add(type='AREA',location=xyz);o=B.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=w;o.data.color=tint;point(o,aim)
def key(o,f,loc=None,rot=None):
 if loc!=None:o.location=loc;o.keyframe_insert('location',frame=f)
 if rot!=None:o.rotation_euler=tuple(map(radians,rot));o.keyframe_insert('rotation_euler',frame=f)
def make(n):
 B.ops.wm.read_factory_settings(use_empty=True);s=B.context.scene;R=random.Random(39);U=R.uniform
 total={8:22,12:18,27:44,33:32,37:26}[n];s.frame_end=total;B.context.preferences.filepaths.save_version=0;s.render.engine='CYCLES';s.cycles.samples=12;s.render.use_persistent_data=True;s.render.threads_mode="FIXED";s.render.threads=8;s.cycles.denoiser="OPTIX";s.cycles.use_denoising=True;s.cycles.max_bounces=5
 pref=B.context.preferences.addons['cycles'].preferences
 try:
  pref.compute_device_type='OPTIX';pref.get_devices()
  for x in pref.devices:x.use=x.type=='OPTIX'
  s.cycles.device='GPU'
  print('SET',s.cycles.device,[(d.name,d.use)for d in pref.devices],flush=True)
 except Exception as exc:print(exc)
 s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.fps=24;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=12
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
 world=B.data.worlds.new('天光');world.use_nodes=True;s.world=world;bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.16,.24,.37,1);bg.inputs[1].default_value=.21
 brass=mat('錾花旧铜',(.045,.023,.008),(.66,.36,.09),.84,.29,184)
 iron=mat('发蓝熟铁',(.013,.019,.02),(.126,.157,.162),.86,.32,113)
 blade=mat('研磨刃口',(.14,.16,.19),(.62,.68,.7),.9,.2,263,.095)
 wood=mat('风干榆木',(.023,.009,.003),(.22,.085,.031),0,.42,47,.47,True)
 black=mat('斑驳漆鞘',(.008,.003,.002),(.09,.021,.013),.13,.34,106,.16,True)
 clay=mat('烧制粗陶',(.032,.012,.004),(.28,.142,.067),.12,.32,481,.34)
 glaze=mat('青灰釉',(.042,.071,.058),(.217,.261,.171),.13,.24,179,.11)
 silk=mat('绛色缠丝',(.025,.004,.001),(.29,.024,.007),0,.61,997)
 mud=mat('湿土',(.009,.004,.002),(.094,.066,.039),.08,.5,61,.8)
 shine=mat('残灯',(.5,.15,.02),(.91,.44,.17),0,.18,4)
 sh=shine.node_tree.nodes.get('Principled BSDF');sh.inputs['Emission Color'].default_value=(1,.29,.06,1);sh.inputs['Emission Strength'].default_value=18
 B.ops.object.camera_add();cam=B.context.object;s.camera=cam;cam.data.lens=66;cam.data.clip_start=.005;cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=4.0;cam.data.dof.aperture_blades=9
 foc=empty('焦平面');cam.data.dof.focus_object=foc
 for j in range(-7,8):
  cube('桌板' if n!=37 else '路面',None,(U(-.14,.14),j*.127,-.024), (2.5,.126,.048),wood if n not in [12,37] else mud,.001)
 for j in range(17):
  x=U(-1,1);y=U(.7,1.2);cube('背景木柱',None,(x,y,.43),(.09,.075,1),wood if n!=12 else iron)
  if j%2==0 and n not in [12,33]:orb(None,(x,y-.12,U(.05,.46)),(.012,.012,.033),shine)
 if n in (8,33):
  cup=empty('酒盏' if n==8 else '空碗')
  lathe('胎体',cup,[(0,0),(.028,0),(.03,.002),(.03,.007),(.047,.015),(.063,.031),(.072,.051),(.071,.053),(.068,.053),(.066,.046),(.058,.031),(.045,.021),(.022,.012),(0,.011)],glaze if n==33 else clay)
  torus('碗沿',cup,(0,0,.052),.0704,.0017,clay)
  if n==8:
   wine=mat('米酒',(.3,.099,.016),(.64,.292,.072),.18,.085,64,.025);glass=wine.node_tree.nodes.get('Principled BSDF');glass.inputs['Transmission Weight'].default_value=.65;glass.inputs['IOR'].default_value=1.333
   liquid=lathe('酒液',cup,[(0,.014),(.041,.022),(.061,.037),(.061,.04),(.056,.039),(0,.039)],wine)
   for f,z,angle in [(1,0,0),(4,0,0),(7,.013,-21),(10,.002,3),(13,.006,12),(16,.001,-6),(19,0,0),(22,0,0)]:key(cup,f,((1-f)*.0015,0,z),(0,angle,0))
   for j in range(65):
    r=U(.00075,.0038);x=U(-.055,.038);y=U(-.043,.044);vx=U(-.27,.04);vy=U(-.25,.26);vz=U(.42,1.57)
    o=orb(None,(x,y,.035),(r,r,r*1.37),wine)
    for f in range(1,total+1):
     t=max(0,f-5)/24;z=.038+vz*t-4.9*t*t;key(o,f,(x+vx*t,y+vy*t,max(.0008,z)))
     o.scale=(r,r,r*1.32)if z>.039 else (r*1.53,r*1.7,.00039)if f>6 else (0,0,0);o.keyframe_insert('scale',frame=f)
  else:
   for j in range(146):
    x=U(-.31,.31);y=U(.09,.36);o=cube('柴草',None,(x,y,U(.002,.058)),(.0017,.19,.002),wood if j%2 else clay,.00035);o.rotation_euler=(U(-.6,.6),0,U(-2.2,2.2))
  for j in range(10):
   o=orb(None,(U(-.25,.25),U(.1,.37),.008),(.018,.01,.006),clay);o.rotation_euler.z=U(-2,2)
  start=(.10,-.43,.18);end=(.051,-.377,.143);aim=(0,0,.047);target=(-.024,0,.045);foc.location=(0,-.029,.05)
 elif n==12:
  hub=empty('铁八卦轨迹');disc=empty('铁八卦');disc.parent=hub
  lathe('铁盘',disc,[(0,-.008),(.077,-.008),(.09,0),(.077,.008),(0,.008)],iron,steps=8)
  for rad in [.021,.026,.066,.071]:torus('铜嵌线',disc,(0,0,.008),rad,.00084,brass)
  for j in range(8):
   q=empty('卦');q.parent=disc;q.rotation_euler.z=pi*j/4
   for line in range(3):
    rr=.038+.009*line
    if j&(1<<line):cube('阳',q,(0,rr,.0085),(.025,.0035,.002),brass)
    else:
     for sign in [-1,1]:cube('阴',q,(.008*sign,rr,.0085),(.009,.0035,.002),brass)
  for f in range(1,total+1):
   u=(f-1)/(total-1);key(hub,f,(-.31+.65*u,.05-.1*u,.22+.034*sin(u*pi)),(69+7*sin(u*pi*2),12,-8));key(disc,f,rot=(0,0,360*u))
  start=(-.13,-.58,.35);end=(.14,-.537,.31);aim=(-.145,0,.23);target=(.19,0,.228);foc.location=(0,-.004,.25);cam.data.dof.aperture_fstop=7
 elif n==27:
  for j in [-1,1]:
   sword=empty('信物',(-.021*j,.043*j,.019));sword.rotation_euler=(0,0,radians(188))
   cube('漆木剑鞘',sword,(.124,0,0),(.254,.032,.023),black,.008)
   for x in [.018,.038,.22,.242]:cube('箍',sword,(x,0,0),(.011,.034,.026),brass,.003)
   cube('剑格',sword,(0,0,0),(.018,.073,.033),brass,.005)
   cube('柄',sword,(-.061,0,0),(.12,.022,.022),wood,.006)
   for h in range(31):
    o=torus('绕丝',sword,(-.014-h*.003,0,0),.013,.0016,silk if j==1 else iron);o.rotation_euler.y=pi*.52
   cube('首',sword,(-.118,0,0),(.024,.033,.031),brass,.005)
  start=(-.075,-.316,.24);end=(.081,-.30,.22);aim=(-.049,.01,.018);target=(.054,0,.018);key(foc,1,(0,.043,.031));key(foc,total,(.055,-.043,.029))
 else:
  for j in range(338):
   x=U(-.38,.38);y=U(-.26,.36);r=U(.001,.011)
   o=orb(None,(x,y,.001),(r,1.38*r,.55*r),mud if j%4 else iron);o.rotation_euler.z=U(0,pi)
  for j in [-1,1]:
   root=empty('弃戟')
   shaft=lathe('戟杆',root,[(0,-.65),(.012,-.65),(.014,.013),(0,.013)],wood);shaft.rotation_euler.y=pi/2
   for x in [-.07,-.05,-.023]:
    o=torus('铜箍',root,(x,0,0),.014,.0022,brass);o.rotation_euler.y=pi/2
   cube('戟头',root,(.032,0,0),(.10,.024,.019),iron)
   for x,y,l,w,a in [(.078,.038,.028,.077,.34),(.114,.07,.078,.017,-.15),(.076,.0,.021,.019,0)]:
    o=cube('侧锋',root,(x,y,0),(l,w,.012),blade,.002);o.rotation_euler.z=a
   mesh=B.data.meshes.new('双脊刃');mesh.from_pydata([(.072,0,.012),(.072,-.009,.001),(.115,-.022,0),(.203,0,0),(.115,.022,0),(.072,.009,0),(.115,0,.013),(.115,0,-.009)],[],[(0,1,2,6),(6,2,3),(6,3,4),(0,6,4,5),(1,7,2),(2,7,3),(3,7,4),(4,7,5)]);mesh.update()
   ob=B.data.objects.new('叶形戟刃',mesh);s.collection.objects.link(ob);finish(ob,'戟尖',root,blade,.00033)
   for f in range(1,total+1):
    t=(f-(3 if j==1 else 7))/24;z=.31-4.9*max(t,0)**2
    if t>.25:z=max(0,.035-4.9*(t-.334)**2)
    key(root,f,(.015*j,-.057*j,.016+z),(0,max(z,0)*52,j*9))
  start=(.09,-.519,.188);end=(.02,-.42,.115);aim=(.04,0,.09);target=(.04,0,.017);foc.location=(.038,-.035,.02)
 for f,pos,to in [(1,start,aim),(total,end,target)]:
  cam.location=pos;point(cam,to);cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
 light((.19,.38,.44),aim,12 if n!=12 else 8,.31,(1,.57,.26)if n not in [12,33]else(.52,.76,1))
 light((-.41,-.21,.38),aim,4,.47,(.51,.69,1))
 light((.43,-.19,.14),aim,2.6,.16,(1,.5,.22) if n!=12 else (.27,.51,1))
 s.frame_set(total//2);folder=V/str(n);folder.mkdir(exist_ok=True)
 s.render.filepath=str(folder)+'/';B.ops.wm.save_as_mainfile(filepath=str(folder/'macro.blend'),compress=True)
 if 'test' in args:
  s.render.resolution_percentage=50;s.render.filepath=str(folder/'test.png');B.ops.render.render(write_still=True)
 else:
  if n==8:s.frame_start=1
  B.ops.render.render(animation=True)
for n in [int(x)for x in args if x.isdigit()]or [8,12,27,33,37]:make(n)
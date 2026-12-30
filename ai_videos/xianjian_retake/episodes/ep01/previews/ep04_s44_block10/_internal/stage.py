import bpy as B, math,json,sys
from math import sin,cos,pi
from mathutils import Vector
from pathlib import Path
w=Path(__file__).resolve().parent
B.ops.wm.read_factory_settings(use_empty=True)
sc=B.context.scene
sc.render.engine='BLENDER_WORKBENCH'
sc.render.resolution_x=1024;sc.render.resolution_y=576;sc.render.resolution_percentage=100
sc.render.fps=12;sc.frame_start=1;sc.frame_end=445
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=94
sh=sc.display.shading;sh.light='STUDIO';sh.color_type='OBJECT';sh.show_cavity=True;sh.cavity_type='WORLD';sh.show_shadows=True;sh.show_specular_highlight=True
sc.display.render_aa='FXAA'
wall=(.055,.12,.15);jade=(.12,.24,.27);brass=(.72,.42,.14);red=(.38,.04,.035);cream=(.95,.8,.55)
def form(name,loc,size,c,shape='box',parent=None):
 if shape=='box':B.ops.mesh.primitive_cube_add(size=1)
 elif shape=='ball':B.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=.5)
 else:B.ops.mesh.primitive_cone_add(vertices=32,radius1=.5,radius2=shape,depth=1)
 ob=B.context.object;ob.name=name;ob.parent=parent;ob.location=loc;ob.scale=size;ob.color=(*c,1)
 if shape!='box':
  for p in ob.data.polygons:p.use_smooth=len(p.vertices)<=4
 return ob
def empty(name,parent,loc):
 ob=B.data.objects.new(name,None);sc.collection.objects.link(ob);ob.parent=parent;ob.location=loc;return ob
for i in range(-5,6):
 for j in range(-5,6):form('青石',(i*1.45,j*1.45,-.055),(1.446,1.446,.1),wall if (i+j)%2 else (.068,.135,.16))
form('朱毯',(0,0,.001),(3.8,12,.012),red)
for sign in (-1,1):
 for x in (1.78,1.84):form('毯边',(x*sign,0,.01),(.024,12,.01),brass)
 form('侧墙',(6*sign,0,3),(.2,14,6),wall)
 form('门墙',(3.85*sign,-5,3),(4.3,.25,6),jade)
 for y in [-4,-1,2,5]:
  for z,r,h,c in [(2.6,.52,5.2,jade),(.22,.82,.44,wall),(.47,.66,.06,brass),(4,.62,.1,brass)]:form('立柱',(sign*4.2,y,z),(r,r,h),c,.5)
  for i in range(7):form('窗棂',(5.8*sign,y+i*.14,2.3),(.07,.065,3),cream)
form('后墙',(0,5.6,3),(12,.2,6),jade)
for z in [1,1.22,4.5]:form('横梁',(0,5.4,z),(12,.16,.1),brass)
form('供案',(0,3.6,.86),(6,1.15,.24),brass)
for x in [-2.5,-1,1,2.5]:form('案脚',(x,3.6,.4),(.27,.8,.8),wall)
for i in range(-7,8):
 x=i*.37
 form('烛台',(x,3.2,1.14),(.09,.09,.32),red,.5);form('灯芯',(x,3.2,1.36),(.068,.068,.16),(1,.85,.36),.05)
for x in [-1.65,0,1.65]:
 h=2.5 if x==0 else 1.85
 form('造像',(x,4.05,1+h*.46),(h*.6,.7,h*.92),brass,.24);form('像首',(x,4.05,1+h),(.56,.55,.68),brass,'ball')
form('铜炉',(0,2,.44),(.9,.9,.76),brass,'ball');form('炉口',(0,2,.8),(.84,.84,.1),wall,.5)
fixed=[a for a in sc.objects]
def key(ob,t,prop):ob.keyframe_insert(data_path=prop,frame=1+round(t*12))
def rot(ob,t,x=0,y=0,z=0):
 ob.rotation_euler=(-x if ob.name.startswith(("肩","肘")) else x,y,z);key(ob,t,'rotation_euler')
def pos(ob,t,x,y,z):
 ob.location=(x,y,z);key(ob,t,'location')
def actor(name,x,y,ang,c,h):
 r=empty(name,None,(x,y,.02));r.rotation_euler.z=ang;r.scale=(h,h,h)
 core=empty('腰',r,(0,0,.86));head=empty('颈',core,(0,0,.585))
 form('胸',(0,0,.27),(.43,.30,.56),c,.58,core)
 form('领',(0,0,.54),(.26,.23,.1),cream,.36,core)
 form('带',(0,0,.04),(.45,.33,.09),brass,.5,core)
 form('衣摆',(0,0,.51),(.61,.46,.72),c,.335,r)
 form('面',(0,-.015,.14),(.284,.285,.37),cream,'ball',head)
 form('鼻',(0,-.15,.123),(.046,.059,.065),cream,'ball',head)
 form('冠',(0,.01,.253),(.30,.31,.18),wall,'ball',head)
 form('发髻',(0,.08,.36),(.135,.138,.14),wall,'ball',head)
 arms=[];feet=[]
 for s in (-1,1):
  form('眼',(s*.055,-.142,.16),(.027,.017,.018),wall,'ball',head)
  a=empty('肩',core,(s*.226,0,.462));b=empty('肘',a,(0,0,-.308))
  form('袖',(0,0,-.14),(.17,.19,.37),c,.42,a)
  form('袖口',(0,0,-.13),(.187,.185,.31),c,.38,b)
  form('手',(0,0,-.31),(.097,.11,.175),cream,'ball',b)
  a.rotation_euler.y=-s*.13;b.rotation_euler.x=-.28;arms.append((a,b))
  f=empty('步',r,(s*.145,0,0));feet.append(f)
  form('靴',(0,-.048,.066),(.15,.29,.13),(.022,.032,.042),'ball',f)
  form('胫',(0,0,.18),(.13,.14,.29),c,.5,f)
 return r,core,head,arms,feet
X=actor('青年',-1.6,-.5,1.88,(.73,.43,.19),1.07)
L=actor('少女',0,0,1.84,(.32,.71,.82),.97)
G=actor('长辈',1.9,.65,-1.15,(.25,.16,.35),1)
for r,core,head,arms,feet in (X,L,G):
 for t in range(0,39,2):rot(core,t,.013*cos(t*1.52))
for t,x,y in [(0,3.65,1.43),(1.65,3.65,1.43),(2.36,3.05,1.16),(3.13,2.46,.92),(3.85,1.9,.65),(37,1.9,.65)]:pos(G[0],t,x,y,.02)
for i,f in enumerate(G[4]):
 for k,t in enumerate([1.65,2.36,3.13,3.85]):
  offset=[0,-.30 if i==0 else .30,.28 if i==0 else -.28,0][k]
  pos(f,t,(2*i-1)*.145,offset,0)
  if k<3 and i==k%2:pos(f,t+.36,(2*i-1)*.145,0,.102)
for who,beats in [(G,[(0,0,0),(4,-.08,-.07),(4.6,.13,.12),(5.1,.03,.09),(6.7,-.08,0),(8,.04,-.04),(11,.01,0),(12,-.07,-.18),(14,.1,-.09),(17,.02,0),(19,-.03,0),(21,.14,.08),(23,.02,0),(25,.1,-.09),(27,.02,0),(30,-.06,.09),(31,.05,.08),(34,-.07,0),(36,.12,0),(37,.08,0)]),(L,[(0,0,-.3),(3,0,-.2),(4.6,-.08,.04),(7,.02,.06),(7.6,.13,0),(9,.02,.06),(10,.05,-.28),(11,-.09,.04),(14,.12,0),(15,-.05,0),(16,.08,0),(18,-.06,0),(21,.03,0),(24,.29,-.23),(26,.28,-.15),(28,.04,-.65),(32,.01,.01),(37,.13,.03)]),(X,[(0,.03,0),(4.8,-.12,0),(6,.08,0),(11,.04,.18),(16,.13,0),(21,.04,0),(26,.13,.12),(28,-.14,0),(30,-.05,0),(34,.04,0),(36,.13,0)])]:
 for t,p,z in beats:rot(who[2],t,p,0,z)
for t,a in [(0,0),(4,0),(4.55,.75),(6.4,.55),(7,0),(11,0),(12,.35),(14,0),(20,0),(22,.4),(25,0),(30,0),(31,.48),(33,.35),(35,.96),(37,.8)]:
 rot(G[3][1][0],t,a,-.18,-.08);rot(G[3][1][1],t,.3+.45*a)
for t,a in [(0,0),(6.8,0),(7.6,1),(9.5,.8),(11,.3),(14,.15),(15.6,.8),(18,.74),(20,.35),(24,0),(37,0)]:
 rot(L[3][0][0],t,.28*a,.18+.5*a);rot(L[3][0][1],t,.35+.65*a)
for t,a in [(26,0),(26.8,0),(27.55,1),(29,.9),(29.75,1),(30,.85),(31,.4),(32,0)]:
 rot(X[1],t,.32*a)
 for i,(arm,elbow) in enumerate(X[3]):
  rot(arm,t,.42*a,(1-i*2)*.14);rot(elbow,t,.28+a*.78,(2*i-1)*.65*a)
cams=[((0,-7.6,2.55),(0,.65,1.24),34),((-.56,-1.85,1.52),(1.73,.6,1.46),64),((1.56,-2.87,1.65),(-.38,0,1.24),45),((.28,-.91,1.5),(1.88,.65,1.59),77),((1.76,-1.16,1.55),(.04,0,1.47),60),((-.52,-2.35,1.58),(1.54,.6,1.39),62),((1.42,-1.63,1.46),(-1.56,-.5,1.26),62),((-.8,-5.7,4.5),(.08,.2,1),33)]
cuts=[0,4.41667,7.08333,11.125,14.5,19.375,26.83333,30.16667]
def camera(eye,aim,lens,name):
 B.ops.object.camera_add(location=eye);cam=B.context.object;cam.name=name;cam.data.lens=lens;cam.rotation_euler=(Vector(aim)-Vector(eye)).to_track_quat('-Z','Y').to_euler();return cam
for i,((eye,aim,lens),t) in enumerate(zip(cams,cuts)):
 cam=camera(eye,aim,lens,'ST%d'%(i+1));sc.timeline_markers.new(cam.name,frame=1+round(t*12)).camera=cam
 if not i:sc.camera=cam
start=[1+round(t*12) for t in cuts]
sc.frame_set(1);sc.render.filepath=str(w/'motion'/'f')
B.ops.wm.save_as_mainfile(filepath=str(w/'hall.blend'))
(w/'cams.json').write_text(json.dumps(cams))
def still(n,label):
 sc.frame_set(n);sc.render.filepath=str(w/(label+'.jpg'));B.ops.render.render(write_still=True)
for i,n in enumerate([44,62,99,153,199,262,334,425]):still(n,'test%d'%(i+1))



import bpy,math,json,sys,hashlib
from pathlib import Path
from mathutils import Vector,Quaternion
from math import sin,cos,pi,sqrt
V=Vector
root=Path(__file__).resolve().parents[2]
skills=json.loads(Path(__file__).with_name('skills.json').read_text(encoding='utf8'))
Y=V((0,1,0));Z=V((0,0,1));X=V((1,0,0))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene;s.render.fps=24
def add(name,data):
 o=bpy.data.objects.new(name,data);s.collection.objects.link(o);return o
def mat(name,rgb):
 m=bpy.data.materials.new(name)
 m.diffuse_color=(*rgb,1);m.node_tree.nodes.get('Principled BSDF').inputs[0].default_value=m.diffuse_color
 return m
mats=[mat(n,rgb)for n,rgb in [('青玉',(.07,.41,.4)),('赭石',(.79,.24,.068)),('缎黑',(.04,.065,.09)),('陶白',(.84,.74,.56)),('铜',(.83,.52,.16)),('台面',(.21,.26,.29))]]
def geom(name,sections,color,parent=None):
 v=[];f=[];n=12
 for j,(y,r) in enumerate(sections):
  v.extend([(r*cos(i*pi/6),y,r*sin(i*pi/6))for i in range(n)])
  if j:
   for i in range(n):
    k=(j-1)*n+i;l=(j-1)*n+(i+1)%n
    f.append((k,k+n,l+n,l))
 f.extend([tuple(range(n)),tuple(reversed(range(len(v)-n,len(v))))])
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.materials.append(mats[color])
 ob=add(name,me)
 if parent:
  ob.parent=rig;ob.parent_type='BONE';ob.parent_bone=parent
  ob.matrix_world=rig.data.bones[parent].matrix_local
 return ob
arm=bpy.data.armatures.new('武戏人偶 · 1.8m');rig=add('动作骨架',arm)
bpy.context.view_layer.objects.active=rig;rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
lens={'pelvis':.13,'chest':.54,'head':.25}
for suffix in ['.L','.R']:
 for n,l in [('arm',.32),('fore',.3),('palm',.145),('thigh',.46),('shin',.43),('foot',.23),('tip',.078),('grip',.2)]:lens[n+suffix]=l
lens.update({**{'flex'+str(i):.101 for i in range(13)},'弦上':1,'弦下':1,'箭':.9})
for n,l in lens.items():
 b=arm.edit_bones.new(n);b.head=(0,0,0);b.tail=(0,l,0)
bpy.ops.object.mode_set(mode='OBJECT')
# Each control is in rig space. The solver locks limb lengths before baking.
for n,l in lens.items():
 t=n.split('.')[0]
 if t=='grip' or t.startswith('flex') or t in ['弦上','弦下','箭']:continue
 c=0 if n.endswith('.L')else 1
 r={'arm':.065,'fore':.053,'palm':.048,'thigh':.092,'shin':.068,'foot':.065,'tip':.015}.get(t,.11)
 profile=[(-r*.54,r*.54),(0,r*.86),(.22*l,r),(.84*l,.73*r),(l,r*.51)]
 if t=='pelvis':profile=[(-.076,.124),(.06,.16),(.13,.106)];c=2
 if t=='head':profile=[(0,.066),(.09,.109),(.19,.097),(.245,.056),(.26,.02)];c=3
 if t=='chest':profile=[(.1,.101),(.17,.12),(.38,.185),(.45,.178),(.51,.075),(.56,.06)];c=2
 geom(n,profile,c,n)
 if t in ['arm','fore','thigh','shin']:geom('关节.'+n,[(-.041,.022),(0,r*.87),(.042,.026)],4,n)
for i in [-1,1]:
 g=geom('目线',[(.087,.023),(.143,.019)],2,'head');g.location.x=i*.038;g.location.z=.092
weapons={}
for typ,l,r,c in [('枪',1.64,.018,4),('旗',1.45,.025,4),('剑',.95,.026,3),('杖',1.25,.037,4),('担',.99,.045,2),('鞭',1.17,.017,4),('桨',1.05,.034,4),('棒',1.12,.024,0),('左剑',.95,.026,3),('左绳',1.36,.012,4),('弓',.79,.02,4)]:
 side='.L'if typ.startswith('左')or typ=='弓'else '.R'
 start=-.11 if '剑'in typ else -.7 if typ in ['枪','担','杖','弓']else -.29
 profile=[(start,r),(0,r),(.12,r)]
 if '剑'in typ:profile+=[(.125,.091),(.16,.091),(.161,.033)]
 if typ=='桨':profile+=[(.65,.03),(.7,.091),(.95,.091)]
 if typ=='枪':profile+=[(l-.23,r),(l-.21,.062)]
 profile+=[(l-.08,r),(l,.003)]
 o=geom(typ,profile,c,'grip'+side)
 if typ=='弓':
  for v in o.data.vertices:v.co.z-=v.co.y**2*.53
 if typ in ('鞭','左绳'):
  for v in o.data.vertices:v.co.y*=.22
 weapons[typ]=o
extras=[]
for j in range(13):
 name=f'flex{j}'
 extras.append((name,geom(name,[(0,.016),(.101,.013)],4,name)))
for m in ['弦上','弦下','箭']:
 extras.append((m,geom(m,[(0,.004),(1,.004)] if m!='箭'else[(0,.01),(.8,.01),(.81,.035),(.9,.001)],2 if m!='箭'else 4,m)))
floor=geom('演武台',[(-.07,3.38),(0,3.38)],5);floor.rotation_euler.x=pi/2
cd=bpy.data.cameras.new('全身');cam=add('全身',cd);s.camera=cam;cam.location=(4.6,-6.4,3.1)
cam.rotation_euler=(V((0,-.16,1.19))-cam.location).to_track_quat('-Z','Y').to_euler();cd.lens=56
s.render.resolution_x=1200;s.render.resolution_y=900
light=bpy.data.lights.new('柔光','AREA');light.energy=960;light.size=5;add('柔光',light).location=(1,-2,5)
s.world=bpy.data.worlds.new('柔灰');s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.42,.49,.57,1)
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.shading.color_type='MATERIAL';sp.overlay.show_overlays=False
arm.display_type='STICK'
def joint(a,b,h,l1,l2):
 u=b-a;d=max(.03,min(u.length,l1+l2-.0001));u.normalize()
 h=h-u*h.dot(u);h.normalize()
 a1=(l1*l1-l2*l2+d*d)/(2*d)
 return a+u*a1+h*sqrt(max(0,l1*l1-a1*a1)),a+u*d
import hashlib
cast=['马钰','谭处端','刘处玄','丘处机','王处一','郝大通','孙不二']
stars=['天枢','天璇','天玑','天权','玉衡','开阳','摇光']
pts=[(-1.86,.65),(-1.77,-.23),(-.92,-.27),(-1,.47),(-.18,.5),(.56,.24),(1.04,-.39)]
neighbors=[1,2,3,4,5,6,5]
target=root/'2_世界观人设/characters/c40_马钰/skills/k123_天罡北斗阵/k123_天罡北斗阵.blend'
if target.exists():raise FileExistsError(target)
target.parent.mkdir(exist_ok=True,parents=True)
for ob in list(weapons.values())+[o for _,o in extras]:bpy.data.objects.remove(ob,do_unlink=True)
cam.location=(.5,-4.31,5.83);cam.rotation_euler=(V((-.39,0,.34))-cam.location).to_track_quat('-Z','Y').to_euler()
cd.lens=51
s.frame_end=96
origin=list(rig.children)
def setkey(n,a,b):
 bone=o.pose.bones[n];bone.location=a;bone.rotation_quaternion=Y.rotation_difference((b-a).normalized())
 for m in ['location','rotation_quaternion']:bone.keyframe_insert(m,frame=f)
for j,(x,y) in enumerate(pts):
 o=rig if j==0 else add(stars[j],arm)
 o.name=stars[j]+' · '+cast[j]
 if j:
  for part in origin:
   child=part.copy();s.collection.objects.link(child);child.parent=o
 bpy.context.view_layer.update()
 o.animation_data_create();act=bpy.data.actions.new('北斗·'+o.name);o.animation_data.action=act;act.asset_mark()
 o.location=(x,y,0)
 phi=math.atan2(pts[neighbors[j]][1]-y,pts[neighbors[j]][0]-x)
 o.rotation_euler.z=phi
 dist=math.dist(pts[j],pts[neighbors[j]])
 geom(stars[j],[(0,.31),(.051,.3)],4).rotation_euler.x=pi/2
 seat=bpy.data.objects[stars[j]]
 seat.location=(x,y,0)
 for f in range(1,97):
  t=max(0,1-abs(f-15-j*8)/12);u=sin(t*pi*.5)**2
  center=V((0,0,.241))
  setkey('pelvis',center,center+Z);setkey('chest',center,center+Z);setkey('head',center+.54*Z,center+Z)
  for a,suf in [(1,'.L'),(-1,'.R')]:
   sh=center+.43*Z+a*.183*X
   pt=V((dist-.079,0,sh.z+.038))if a==1 else sh-.14*Z*(1-u)+V((-.16*cos(j*.91)*(1-u),-.23-.36*u,.12*sin(j*1.2)*u))
   elbow,hand=joint(sh,pt,-Z-a*.16*X,.32,.30)
   setkey('arm'+suf,sh,elbow);setkey('fore'+suf,elbow,hand);setkey('palm'+suf,hand,hand+(X if a==1 else Z));setkey('tip'+suf,hand+.14*(X if a==1 else Z),hand+.2*(X if a==1 else Z))
   hip=center+.096*a*X
   knee,foot=joint(hip,V((-.10*a,-.285,.121)),X*a-Z*.31,.46,.43)
   setkey('thigh'+suf,hip,knee);setkey('shin'+suf,knee,foot);setkey('foot'+suf,foot,foot-X*a)
 s.timeline_markers.new(o.name,frame=15+j*8)
s.frame_set(39)
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(target),load_ui=False)
s=bpy.context.scene
rigs=[o for o in s.objects if o.type=='ARMATURE']
assert len(rigs)==7
samples={o.name:[]for o in rigs}
for i in range(1,97):
 s.frame_set(i)
 for o in rigs:samples[o.name].append(tuple(o.pose.bones['palm.R'].head))
assert min(len(set(x))for x in samples.values())>=10
s.frame_set(39);s.render.engine='CYCLES';s.cycles.samples=3;s.render.resolution_percentage=50
s.render.filepath=str(Path(__file__).with_name('北斗站位.png'));bpy.ops.render.render(write_still=True)
Path(__file__).with_name('formation.json').write_text(json.dumps(dict(file=target.relative_to(root).as_posix(),sha=hashlib.sha256(target.read_bytes()).hexdigest(),tracks=list(samples),frames=96),ensure_ascii=False),encoding='utf8')

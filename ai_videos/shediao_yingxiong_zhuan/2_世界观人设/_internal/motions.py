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
for typ,l,r,c in [('枪',1.64,.018,4),('旗',1.45,.025,4),('刀',.82,.038,3),('剑',.95,.026,3),('杖',1.25,.037,4),('担',.99,.045,2),('鞭',1.17,.017,4),('桨',1.05,.034,4),('棒',1.12,.024,0),('左剑',.95,.026,3),('左绳',1.36,.012,4),('弓',.79,.02,4)]:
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
hands={'u':(.39,.28,-.36),'c':(-.071,.17,-.21),'g':(-.06,.32,.04),'m':(-.07,.45,-.17),'f':(0,.617,.01),'t':(.12,.28,.53),'d':(.04,.28,-.53),'s':(.58,.13,.02),'x':(-.456,.394,.02),'b':(.24,-.49,.025),'h':(.28,.23,.29),'k':(-.35,.31,.34),'i':(.26,.48,-.29),'r':(.56,.05,.17),'l':(-.35,.46,-.16)}
def bake(item):
 global last
 beats=item['beats'];tool=item['tool'];name=item['id']+'_'+item['person']+'_'+item['name']
 cam.location=(6.1,2.11,2.64)if tool=='弓'else (4.6,-6.4,3.1)
 cam.rotation_euler=(V((0,-.16,1.0 if tool=='弓' else 1.19))-cam.location).to_track_quat('-Z','Y').to_euler()
 cd.lens=55 if tool=='弓'else 42 if tool in weapons else 62
 s.name=name;s['原著行']=item['line'];s['动作']=item['design']
 for n,o in weapons.items():o.hide_viewport=o.hide_render=n!=tool
 for typ,o in extras:o.hide_render=o.hide_viewport=not ((typ.startswith('flex')and tool in ['左绳','鞭'])or (typ in ['弦上','弦下','箭']and tool=='弓'))
 rig.animation_data_create()
 act=bpy.data.actions.new(name);rig.animation_data.action=act;act.asset_mark();act.asset_data.description=item['design']
 last={};s.timeline_markers.clear()
 def place(n,p,d,f):
  b=rig.pose.bones[n];q=Y.rotation_difference(d.normalized())
  if n in last and q.dot(last[n])<0:q.negate()
  last[n]=q;b.location=p;b.rotation_quaternion=q
  b.keyframe_insert('location',frame=f);b.keyframe_insert('rotation_quaternion',frame=f)
 def target(code,spin=0,roll=0):
  l,r,t=code
  turn={'q':-.18,'r':-1.14,'l':1.05,'b':.32,'t':2.45,'o':-.47,'p':.25,'L':1.34,'J':-.52,'K':.56}.get(t,0)+spin
  tilt={'w':.84,'p':.31,'b':-.18,'u':.12,'L':.65,'j':.18,'K':-.21,'J':-.23}.get(t,.064)
  if item['id']=='k029' and t=='b':tilt=-.27
  if item['name']=='蛤蟆功'and t=='w':tilt=1.13
  lift=.52 if t in 'jJD' or roll else 0
  h={'q':.735,'w':.486,'L':.45,'u':.22,'p':.785,'a':.88}.get(t,.82)
  center=V(({'l':.24,'r':-.24,'a':-.18}.get(t,0),{'b':.16,'p':-.22,'j':-.29,'w':-.095}.get(t,0),h+lift))
  R=Quaternion(Z,turn)@Quaternion(X,tilt+roll)
  goals=[]
  for a,b in [(1,l),(-1,r)]:
   x,y,z=hands[b]
   vec=V((a*x,-y,z))
   foot=V((a*(.386 if t in 'qw' else .245),-a*.196,.067))
   if t=='u':foot=V((-a*.19,-.51,.079))
   if item['name']=='蛇行狸翻':
    center.z=.45 if t=='O' else .5
   if lift:foot=center+R@V((a*.113,-.23*a,-.65))
   if a<0 and t=='B':foot=center-R@V((.113,-.81,.084))
   if (a==1 and t in 'JLa')or(a==-1 and t=='K'):foot=center+R@V((a*.113,-.86,.08)if t!='a'else(a*.113,-.29,-.38))
   goals.append((vec,foot))
  return R,center,goals
 prev=None
 def pose(code,f,spin=0,roll=0):
  nonlocal prev
  curr=target(code,spin,roll)
  if prev:
   frame,(aa,cc,gg)=prev
   for i in range(frame+1,f):
    t=(i-frame)/(f-frame)
    t=t*t*(3-2*t)
    solve(i,aa.slerp(curr[0],t),cc.lerp(curr[1],t),[(x.lerp(z,t),y.lerp(w,t))for (x,y),(z,w)in zip(gg,curr[2])])
  solve(f,*curr)
  prev=f,curr
 def solve(f,R,center,goals):
  if tool=='弓':
   center=V((0,0,.504));R=Quaternion(Z,.36)
   goals=[(V((-.13,-.49,.31)),V((.29,-.6,.074))),(V((.07,-.22,.22)),V((-.24,.46,.074)))]
  up=R@Z;right=R@X;front=R@(-Y)
  place('pelvis',center,up,f);place('chest',center,up,f);place('head',center+up*.54,up+front*.091,f)
  two=tool in ('枪','担','桨','旗','杖')
  if two:
   lt,rt=[R@pair[0] for pair in goals]
   pole=(rt.normalized()+.21*right).normalized() if tool!='担' else right
   gripmid=center+.43*up+.207*front+.157*rt+.179*lt
   if item['id']=='k001':
    phi=2*pi*min(1,max(0,(f-10)/25))
    pole=(front+.23*right+.13*cos(phi)*right+.13*sin(phi)*up).normalized()
    gripmid=center+up*.424+front*(.22+.207*min(1,max(0,(f-33)/8)))
   spacing=.182
   for test in range(16):
    if max((gripmid+a*spacing*pole-(center+.43*up+.183*a*right)).length for a in [-1,1])<.58:break
    gripmid=gripmid.lerp(center+.43*up+.14*front,.19)
  for (a,suf),(v,foot) in zip([(1,'.L'),(-1,'.R')],goals):
   sh=center+.43*up+.183*a*right
   v=R@v
   if two:
    contact=gripmid+a*spacing*pole
    palm=(front*.84+up*.19+a*.08*right).normalized()
    v=contact-sh-.084*palm
   if tool=='弓':
    draw=min(1,max(0,(f-7)/19))
    release=min(1,max(0,(f-33)/4))
    aim=(front+.55*up).normalized()
    wd=(up-.55*front).normalized()
    socket=center+up*.43+right*.064
    bow=socket+aim*(.29+draw*.31)
    nock=socket+aim*(.145-.24*draw)
    palm=aim if a==1 else (aim+.36*right).normalized()
    v=(bow if a==1 else nock-.13*release*right)-sh-.084*palm
    if a==1:
     knot=nock.lerp(bow-.064*aim,release)
     for sign,key in [(1,'弦上'),(-1,'弦下')]:
      y=.79 if sign==1 else -.7
      cable=bow+wd*y-aim*y*y*.53-knot
      place(key,knot,cable,f)
      pb=rig.pose.bones[key];pb.scale=(1,cable.length,1);pb.keyframe_insert('scale',frame=f)
     place('箭',knot+.044*wd+aim*max(f-37,0)*.29,aim,f)
   elbow,hand=joint(sh,sh+v,a*right*.58-up*.98-front*.13,.32,.3)
   place('arm'+suf,sh,elbow-sh,f);place('fore'+suf,elbow,hand-elbow,f)
   direct=palm if two or tool=='弓' else (hand-elbow).normalized()
   place('palm'+suf,hand,direct,f)
   finger=direct if tool=='指' else -up if tool=='爪' else direct*.18+up*.21
   place('tip'+suf,hand+.119*direct,finger,f)
   wd=v.normalized()
   if two:wd=pole
   if tool=='弓':wd=(up-.55*front).normalized()
   place('grip'+suf,hand+.084*direct,wd,f)
   if (tool=='鞭' and a==-1)or(tool=='左绳'and a==1):
    p=hand+.084*direct+wd*.217
    for n in range(13):
     tail=(wd+right*.75*sin(n*.39-f*.32)+up*(.52*sin(.29*f-.27*n)-n*.056)).normalized()
     if p.z<.114 and tail.z<0:tail.z=0;tail.normalize()
     place('flex'+str(n),p,tail,f);p+=tail*.101
   hip=center+a*.113*right
   foot.z=max(.069,foot.z)
   knee,foot=joint(hip,foot,front+a*.38*right,.46,.43)
   if tool=='弓'and a<0:
    knee=hip+V((-.06,.025,-.455)).normalized()*.46;foot=knee+V((0,.43,.017)).normalized()*.43
   place('thigh'+suf,hip,knee-hip,f);place('shin'+suf,knee,foot-knee,f);place('foot'+suf,foot,front if foot.z>.32 else -Y+a*.18*X,f)
 f=1
 for j,b in enumerate([('ggu'if 'u'in ''.join(beats)else 'ggq')]+beats+['ggu'if 'u'in ''.join(beats)else 'ggq']):
  s.timeline_markers.new('起'if j==0 else '收'if j>len(beats)else '势'+str(j),frame=f)
  if b[2]in 'OD':
   for i in range(17):
    pose(b,f,i*pi/4 if b[2]=='D'else 0,i*pi/8 if b[2]=='O'else 0);f+=3
  else:pose(b,f)
  f+=10 if j==0 or j==len(beats)else (13 if item['id'] in ('k072','k116','k111','k113','k074','k100','k047','k045','k025','k073','k032','k110') else 9)
 s.frame_start=1;s.frame_end=f-9;s.frame_set(10)
 path=root/item['model']
 bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
 rig.animation_data_clear();bpy.data.actions.remove(act)
for item in skills:
 if not (root/item['model']).exists():bake(item)

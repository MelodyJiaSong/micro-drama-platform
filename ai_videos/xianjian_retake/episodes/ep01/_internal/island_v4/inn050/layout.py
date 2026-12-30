import bpy,sys,math
from mathutils import Vector as V
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
root=Path(__file__).resolve().parent
out=root/'positions';out.mkdir(exist_ok=True)
s.render.engine='BLENDER_WORKBENCH'
s.render.resolution_x=960;s.render.resolution_y=540;s.render.resolution_percentage=100
s.display.render_aa='8'
q=s.display.shading;q.light='STUDIO';q.color_type='OBJECT';q.show_cavity=True;q.cavity_type='BOTH';q.show_specular_highlight=False
q.background_type='WORLD'
s.world=bpy.data.worlds.new('morning');s.world.color=(.65,.79,.9)
s.view_settings.view_transform='AgX'
s.render.image_settings.file_format='PNG'
def collection(n):
 c=bpy.data.collections.new(n);s.collection.children.link(c);return c
c=collection('INN · locked')
meshes={}
for kind,cmd,kw in [('box','cube',{}),('cyl','cylinder',dict(vertices=32)),('ball','uv_sphere',dict(segments=24,ring_count=12)),('ring','torus',dict(major_radius=.085,minor_radius=.015))]:
 getattr(bpy.ops.mesh,'primitive_'+cmd+'_add')(**kw)
 ob=bpy.context.object;meshes[kind]=ob.data;bpy.data.objects.remove(ob,do_unlink=True)
def obj(k,a,d,m,n=''):
 o=bpy.data.objects.new(n or k,meshes[k]);c.objects.link(o);o.location=a;o.scale=d
 o.color=tuple((int(m[i:i+2],16)/255)**2.2 for i in [0,2,4])+(1,)
 return o
def box(a,d,m,n=''):return obj('box',a,[x/2 for x in d],m,n)
def ball(a,r,m):return obj('ball',a,(r,r,r) if type(r)!=tuple else r,m)
def rod(a,b,r,m,n=''):
 a,b=V(a),V(b);o=obj('cyl',(a+b)/2,(r,r,(a-b).length/2),m,n)
 o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
wood='815436';dark='51372B';gold='DB973E';rock='ADA79E';iron='31363A';cream='FFF3D2';jade='26896B';blue='237EDA';skin='F7CB8F';ivory='FFFEF8'
box((0,-2.85,-.12),(12,7,.24),'BC966E','Floor')
for j in range(15):box((0,.45-j*.4,.001),(11,.009,.002),'966F53')
box((0,.57,.05),(2.72,.14,.1),wood,'T1 · threshold')
box((0,.9,-.15),(3.6,.55,.15),rock)
box((0,6,-.27),(22,12,.18),'D3C2A7')
for side in [-1,1]:
 x=side*1.50
 box((x,0,.12),(.51,.51,.24),rock,'stone')
 rod((x,0,.24),(x,0,3.35),.225,wood,'P1' if side>0 else 'P2')
 rod((x,0,.24),(x,0,.285),.24,dark)
 box((side*1.39,1.18,1.38),(.09,1.32,2.76),'A67649','D1' if side>0 else 'D2')
 for z in [.24,1.18,2.52]:box((side*1.33,1.18,z),(.05,1.32,.09),wood)
 obj('ring',(side*1.275,1.48,1.10),(1,1,1),iron).rotation_euler.y=1.571
 box((side*3.45,.13,1.5),(3.5,.16,3),'DBC497')
 for j in range(15):box((side*(1.79+j*.21),.012,1.77),(.039,.06,1.9),dark)
 for z in [.8,1.22,2.25,2.75]:box((side*3.45,-.02,z),(3.5,.05,.062),dark)
 box((side*3.45,.015,.4),(3.5,.1,.8),wood)
box((0,.05,2.98),(11,.44,.42),dark)
box((.1,8.4,1.1),(6,.3,2.6),'E5C28E')
box((.05,8.22,.95),(1.3,.1,2.25),wood)
for z in [1.1,2.06]:box((.05,8.12,z),(1.5,.15,.09),dark)
box((0,8.23,2.77),(6.6,2,.25),'514F4A').rotation_euler.x=.43
for x in [.96,2.83]:rod((x,6.9,-.18),(x,6.9,1.8),.045,wood)
rod((.82,6.9,1.72),(3,6.9,1.72),.042,wood)
for x,col in [(1.47,'A64439'),(2.25,'344E78')]:box((x,6.9,1.23),(.64,.055,.96),col)
rod((2.24,4.32,-.18),(2.24,4.32,.52),.71,rock,'W1')
rod((2.24,4.32,.52),(2.24,4.32,.53),.55,iron)
for z in [.23,.5]:rod((2.24,4.32,z-.04),(2.24,4.32,z),.74,'918675')
for j in range(23):rod((-3,1+j*.31,-.18),(-3,1+j*.31,1.37),.07,wood)
rod((-2.52,4,-.2),(-2.2,4,3.3),.18,dark)
for j in range(20):ball((-2.7+j%7*.4,4+j//7*.35,3.22+.25*math.cos(j)),(.61,.51,.75),'8EA151')
box((-3,-1.67,.48),(.94,2.9,.96),wood)
box((-3,-1.67,.97),(1.06,3,.09),dark)
box((0,-5.98,1.66),(12,.2,3.5),'D6B483')
for j in range(8):
 box((-4+j*1.15,-5.78,1.48),(.148,.17,3.36),dark)
for xx in [-1,1.8]:
 box((xx,-4.89,.8),(1.35,.82,.08),wood)
 for dx in [-.56,.56]:
  for dy in [-.31,.31]:box((xx+dx,-4.89+dy,.4),(.075,.075,.8),dark)
def figure(o,turn,pose,col,hands,tilt=0,leg=False,look=0):
 def pt(x,y,z):
  a,b=math.cos(turn),math.sin(turn)
  return V(o)+V((x*a-y*b,x*b+y*a,z))
 seated=pose=='sit'; crouch=pose=='low'; z=.15 if seated else .51 if crouch else .93
 back=-.21 if seated else .13 if crouch else .0
 hip=pt(0,0,z);neck=pt(back,0,z+.53)
 rod(hip,neck,.17,col);ball(hip,(.18,.18,.155),col)
 rod(pt(.15*back,0,z+.078),pt(.21*back,0,z+.112),.18,dark)
 head=pt(back+tilt,0,z+.715)
 ball(head,(.125,.125,.152),skin);ball(head+V((0,0,.104)),(.126,.126,.083),dark)
 ball(head+V((0,0,.2)),.056,dark)
 ball(head+V((.124*math.cos(turn+look),.124*math.sin(turn+look),.004)),.03,skin)
 for sign in [-1,1]:
  if seated:
   k,f=(.37,.33),(.74,.075) if not leg else (.77,.26)
   if sign==1:k,f=(.44,.125),(.87,.07)
  elif crouch:k,f=(.33,.55),(.09,.085)
  else:k,f=(.047,.52),(.012,.09)
  knee=pt(k[0],sign*.148,k[1]);foot=pt(f[0],sign*.148,f[1])
  rod(pt(0,.106*sign,z),knee,.106,col);ball(knee,.105,col);rod(knee,foot,.082,col)
  rod(foot,foot+pt(.15,0,0)-V(o),.067,iron)
  sh=pt(back*.87,.15*sign,z+.46);h=hands[(sign+1)//2]
  hand=pt(.12,sign*.23,z-.045) if h is None else V(h)
  elbow=sh.lerp(hand,.5)+V((0,.045*sign,-.11))
  ball(sh,.09,col);rod(sh,elbow,.086,col);ball(elbow,.086,col);rod(elbow,hand,.076,col);ball(hand,.066,skin)
 if col==jade:
  g=pt(.02,.232,z+.045);ball(g,.091,gold);ball(g+V((0,0,.119)),.059,gold)
 else:rod(pt(back,-.147,z+.55),pt(back+.15,-.145,z+.26),.055,cream)
def pot(pos,angle):
 a=V(pos);v=V((math.sin(angle),0,math.cos(angle)))
 ball(a,(.106,.106,.119),ivory);rod(a,a+v*.193,.041,ivory);rod(a+v*.18,a+v*.20,.059,cream)
 rod(a+v*.057,a+v*.07,.1,'4A6891')
shots=['s2_st21','s2_st22']+[f's{i}_st{j}' for i,start,end in [(3,1,9),(5,3,9),(6,1,10)] for j in range(start,end+1)]
scenes=[]
for i,key in enumerate(shots,1):
 c=collection('%02d · '%i+key)
 low=14<=i<=24
 x,y={1:(-1.58,-1.58),2:(-.85,-.94),3:(-.55,-.37),7:(-.74,-.58),8:(-.81,-.62),9:(-.82,-.55),10:(-.82,-.55),11:(-.82,-.55),12:(-1.32,-1.65),13:(-.79,-.92),25:(-.53,-.51),26:(-.32,-.33),27:(.08,.18),28:(.11,.27)}.get(i,(-.31,-.395) if low else (-.5,-.36))
 turn={7:-1.07,9:-1.86,10:-1.84,11:-.59,8:-.54,25:-2.6,26:1.1,27:1.29,28:1.21}.get(i,.35 if i<14 else .16)
 a=[None,None];b=[None,(.7,-.33,.3)]
 if i in (4,8):a[0]=(.02,-.44,1.41) if i==4 else (-.38,-.65,1.41)
 if i==5:b=[(.61,.13,.71),(.59,-.24,.72)]
 if i in (6,10,13,14):b[1]=(.62,-.23,.79)
 if i in (21,23):b[1]=(.63,-.24,.67)
 if i>=12:
  jug={12:(x+.29,y-.1,1.18),13:(x+.33,y-.1,1.12),14:(.14,-.35,.76),15:(.38,-.244,.76),16:(.82,-.048,.972),17:(.39,-.248,.65),18:(.17,-.35,.77)}.get(i,(.07,-.39,.68) if low else (x+.12,y-.33,.88))
  if i>=21:jug=(-.94,-.29,.123)
  pot(jug,2.17 if i==16 else 3.14 if i==18 else 0)
  if i<=20:a[0]=V(jug)+V((-.119,0,0)) if i!=16 else (.36,-.34,.83)
  if i>=20 or i<=14:rod(V(jug)+V((0,0,.2)),V(jug)+V((0,0,.236)),.048,ivory)
  if i in (15,16,17):b[1]=V(jug)+V((.09,-.044,-.03))
 if i in (22,24):a[1]=(.17,-.02,1.02)
 if i!=1:figure((x,y,0),turn,'low' if low else 'up',blue,a,.035,look=1.12 if i in [7,10,11] else .76 if i==8 else 0)
 if i<25:figure((.895,0,0),math.pi,'sit',jade,b,-.033 if i==16 else .0,i==7)
 if i==25:figure((.88,.0,0),2.08,'up',jade,[None,(1.26,-.09,.94)])
 if i==26:figure((.66,.91,-.07),1.95,'up',jade,[None,None])
 cam=bpy.data.objects.new(key,bpy.data.cameras.new(key));c.objects.link(cam)
 wide=i in [2,12,13,25,26,27,28];close=i in [5,6,10,16,17,19,21,23]
 at=(.82 if i==1 else .28 if i==10 else .52 if close else .21 if not wide else 0,0,.61 if low or i==1 else .9)
 cam.location=(-1.08+((i*7)%13)*.127,-5.25 if wide else -3.39 if close else -4.36,1.27+i%4*.26 if not wide else 2.01)
 if i==28:cam.location=(1.0,4.22,1.71);at=(0,-.12,1.05)
 if i in [7,8,9,10,11,12,13]:
  at=(-.06,0,1.0);cam.location.y=-5.55
 if i==26:cam.location.x=-1.42
 cam.rotation_euler=(V(at)-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=34 if wide else 34 if close and low else 31 if close else 34
 c.hide_render=True;c.hide_viewport=True;scenes.append((key,c,cam))
def show(row):
 key,sel,cam=row
 for _,group,_ in scenes:group.hide_render=group.hide_viewport=group!=sel
 s.camera=cam
show(scenes[2])
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'inn.blend'))
wanted=sys.argv[sys.argv.index('--')+1:]
for j,row in enumerate(scenes,1):
 if wanted and str(j) not in wanted:continue
 show(row);s.render.filepath=str(out/(row[0]+'.png'));bpy.ops.render.render(write_still=True)

# -*- coding: utf-8 -*-
from pathlib import Path
import bpy,bmesh,json,math,random,hashlib,sys
from mathutils import Vector as V
W=Path(__file__).resolve().parent
d=json.loads((W/'draft.json').read_text('utf8'))
q=json.loads((W.parent/'ferry112/geometry.json').read_text('utf8'))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='BLENDER_WORKBENCH'
h=scene.display.shading
h.light='STUDIO';h.color_type='OBJECT';h.show_shadows=True;h.show_cavity=True;h.cavity_type='WORLD'
scene.display.render_aa='8';scene.render.resolution_x=768;scene.render.resolution_y=432;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
scene.world=bpy.data.worlds.new('Mist');scene.world.color=(.51,.61,.63)
out=W/'blocking';out.mkdir(exist_ok=True)
def pt(x,y):return V(((x-1024)*.05,(912-y)*.1,0))
Z=V((0,0,1));X=V((1,0,0));Y=V((0,1,0))
iv=(.93,.91,.82,1);stone=(.42,.50,.51,1);jade=(.10,.42,.22,1);ash=(.15,.20,.23,1);wood=(.38,.22,.10,1);gold=(.73,.45,.16,1);sea=(.09,.24,.30,1);pink=(.8,.31,.35,1)
def group(name):
 c=bpy.data.collections.new(name);scene.collection.children.link(c);return c
fixed=group('00 | 水阵 · 固定布景');current=fixed
meshes={}
def obj(name,pos,dim,col=stone,shape='box',ang=0):
 if shape not in meshes:
  b=bmesh.new()
  if shape=='box':bmesh.ops.create_cube(b,size=1)
  elif shape=='ball':bmesh.ops.create_uvsphere(b,u_segments=16,v_segments=12,radius=.5)
  else:bmesh.ops.create_cone(b,cap_ends=True,cap_tris=False,segments=int(shape),radius1=.5,radius2=.5,depth=1)
  m=bpy.data.meshes.new(str(shape));b.to_mesh(m);b.free();meshes[shape]=m
 o=bpy.data.objects.new(name,meshes[shape]);current.objects.link(o)
 o.location=pos;o.scale=dim;o.color=col;o.rotation_euler.z=ang
 return o
def beam(id,a,b,width,color,shape=12):
 v=b-a;o=obj(id,(a+b)/2,(width,width,v.length),color,shape);o.rotation_euler=v.to_track_quat('Z','Y').to_euler();return o
def pad(id,p,r=2.1,c=stone):obj(id,p-.54*Z,(2*r,2*r,1.08),c,8,math.pi/8)
def path(id,a,b,w=1.8,c=stone):
 v=b-a;obj(id,(a+b)/2-.55*Z,(v.length+.05,w,1.1),c,'box',math.atan2(v.y,v.x))
def disc(id,p,c,r=1.05):
 obj(id,p-.084*Z,(2*r,2*r,.168),c,24)
 for j in range(6):
  v=V((math.cos(j*1.047),math.sin(j*1.047),0));beam(id+'.脉',p,p+v*r*.91,.023,tuple(k*.8 for k in c[:3])+(1,))
def mix(a,b,f):return a+(b-a)*f
def person(id,p,f,kind='still',color=iv,size=1):
 f=f.normalized();r=f.cross(Z);u=Z*size
 bent=kind in ['bend','reach','kneel','seat'];move=kind in ['step','run','test']
 height=.53 if bent else .93;root=p+height*u
 head=p+u*(height+.725 if not bent else height+.64)+f*(.32 if bent else .04)*size
 shoulder=mix(root,head,.71)
 limb=.137*size
 obj(id+'.髋',root,(.34*size,.31*size,.32*size),color,'ball')
 beam(id+'.身',root,shoulder,.33*size,color);obj(id+'.头',head,(.27*size,.27*size,.32*size),color,'ball')
 obj(id+'.面',head+f*.11*size,(.13*size,.13*size,.11*size),color,'ball')
 for side in [-1,1]:
  b=r*side*size;hip=root+b*.104;foot=p+u*.073+b*(.135 if not move else .16)+f*size*(.36*side if move else .13 if bent else .04*side)
  knee=mix(hip,foot,.48)+f*(.31 if bent else .10 if move else .03)*size
  beam(id+'.腿',hip,knee,limb*1.27,color);beam(id+'.胫',knee,foot,limb,color)
  beam(id+'.足',foot-f*.07*size,foot+f*.16*size,.137*size,color)
  upper=shoulder+b*.21;beam(id+'.肩',shoulder,upper,.183*size,color)
  hand=upper-u*.57+f*.12*size
  if kind=='balance':hand=upper+b*.54-u*.03
  if kind in ['reach','test','bend','kneel']:hand=upper+f*.38*size-u*.43
  if kind=='raise':hand=upper+f*.28*size+u*.35-b*.16
  if kind=='hit':hand=upper+f*.49*size-u*.29-b*.13
  if kind=='hold':hand=upper+f*.33*size-u*.37-b*.115
  if id=='白色人偶' and side==-1 and n in (30,49):
   hand=upper+f*.5-u*.26
   obj('掌中莲子',hand+Z*.106,(.125,)*3,iv,'ball')
  if move:hand+=f*side*(-.22)*size
  elbow=mix(upper,hand,.49)-f*.073*size-u*(.12 if kind in ('raise','hold')else .02)
  beam(id+'.臂',upper,elbow,limb,color);beam(id+'.小臂',elbow,hand,.116*size,color)
  obj(id+'.手',hand,(limb,)*3,color,'ball')
  if side==1 and kind in ('raise','hit','hold','carry'):
   tip=hand+({'raise':u*.51-f*.18,'hit':f*.53-u*.09,'hold':u*.21+f*.38,'carry':f*.33-u*.33}[kind])
   beam('破天锤.柄',hand-(tip-hand)*.28,tip,.057,wood)
   beam('破天锤.头',tip-r*.16,tip+r*.16,.17,ash,8)
def vis(objs,start,end):
 for o in objs:
  for fr,val in [(1,True),(start,False),(end+1,True)]:
   o.hide_render=val;o.hide_viewport=val
   o.keyframe_insert(data_path='hide_render',frame=fr);o.keyframe_insert(data_path='hide_viewport',frame=fr)
def separate(name):return group(name)
# Geometric anchors are projected from actual game screen coordinates.
O=pt(1024,912);A=pt(576,1152);B=pt(54,1413);B0=B-7*V((1,1,0));U=pt(1808,680);G=pt(832,240);K=pt(1392,424);P=pt(2048,400)
obj('池水',V((0,0,-.7)),(260,260,.1),sea)
pad('八角台',O,4.15);path('堤头',B,A,3);pad('林口',B,8,jade);path('林间小路',B0-X*3-Y*3,B,5,(.23,.32,.21,1));pad('桃林',P+5*X+5*Y,9,jade);path('桃路',P-X-Y,P+10*X+10*Y,3.4)
for sign in [-1,1]:
 for b0 in [-1,1]:obj('砖心',O+V((sign*.68,b0*.68,.015)),(1.32,1.32,.03),(.65,.7,.69,1))
Dg=V((1,1,0)).normalized()
for j in range(1,14):disc('青叶%02d'%j,A+Dg*(j*2.03-(.68 if j==1 else .33)),jade,1.12)
random.seed(43)
for i in range(22):
 for point,dir,color in [(B,-1,jade),(P,1,pink)]:
  x=point+dir*V((1,1,0))*random.uniform(.25,8)+V((1,-1,0))*random.choice([-1,1])*random.uniform(3.5,5.25)
  obj('树干',x+Z*1.1,(.35,.35,3),wood,9);obj('树冠',x+Z*3.15,(2.65,2.65,2.27),color,'ball')
obj('桃林石刻',P+X*4+Y*.8+Z*.84,(1,.65,1.87),ash,8)
for j,(x,y) in enumerate([(1050,1050),(975,1100),(792,1160),(889,952),(742,845),(668,923),(984,744),(1136,786),(863,666),(752,523),(430,769),(1755,630),(1856,732),(1328,917),(1632,770),(755,356),(875,389),(645,376),(820,479),(1426,382),(1342,473)]):
 p=pt(x,y);obj('白柱%02d'%j,p+Z*1.55,(1.28,1.28,4.8),stone,8);obj('柱冠%02d'%j,p+Z*3.96,(1.45,1.45,.18),iv,8)
S=[None]+[pt(*a)for a in q['guards']]
for i,b in enumerate([0,5,10,11,14,16,18]):
 if i==0:continue
 p=S[i];pad('石像台%d'%i,p,4.0 if i in [4,5] else 2.1)
 if i in (1,2,3,6):
  a0=pt(*q['steps'][b-1]['path'][-2]);path('折堤%d'%i,a0,p,2.04);pad('石角%d'%i,a0,1.5)
  path('折段%d'%i,pt(*q['steps'][b-1]['path'][-3]),a0,2)
pad('观音台',G,3.1);obj('白玉座',G+.57*Z,(1.68,1.68,1.2),iv,8)
obj('观音衣',G+Z*2.32,(1.44,1.44,2.55),iv,12);obj('观音首',G+Z*3.8,(.69,.69,.84),iv,'ball')
obj('光轮',G+Z*3.7+Y*.4,(1.94,.16,1.94),iv,'ball')
obj('裂柱',U+Y*.8+Z*.75,(1.33,1.33,2.85),stone,8);obj('一瓣粉色',U+Y*.1+Z*1.5,(.19,.1,.34),pink,'ball')
beam('莲茎',U-Z*.65,U+Z*.68,.085,jade)
obj('莲蓬',U+Z*.67,(.39,.39,.2),jade,12)
obj('藏符白柱',K+Y*1.3+Z*.8,(1.15,1.15,3.08),stone,8)
disc('藏符青叶',K,jade,1.07)

# Stand-ins use the same 3.25 m overall height and the 1.78 m adult actor.
ends=[None,27,38,41,53,62,72]
for i in range(1,7):
 p=S[i];current=separate('石武士%d'%i)
 person('石武士%d'%i,p,-X if i in (1,2,3)else X,'still',(.27,.33,.37,1),3.25/1.815)
 vis(list(current.objects),1,ends[i]-1)
 current=separate('残石%d'%i)
 for j in range(11):
  v=.18+random.uniform(0,.39)
  obj('碎甲',p+V((random.uniform(-.54,.54),random.uniform(-.68,.68),v/2)),(v,v*.8,v),ash,'box',random.uniform(-1,1))
 vis(list(current.objects),ends[i],95)
current=fixed
Dg=V((1,1,0)).normalized();R0=V((1,-1,0)).normalized()
l0=O-5.17*X+Y
transfer=pt(1008,776)
for j in range(2):disc('换叶点'+str(j),transfer+j*1.97*X,jade,1.0)
disc('换乘左',transfer-2.29*X,gold,1.31);disc('换乘右',transfer+4.25*X,gold,1.3)
bed=V((86,-18,0));obj('客栈',bed-Z*.3,(9,8,.6),wood);obj('床',bed+Z*.35,(2.4,1.45,.72),wood)
obj('病人',bed+Z*.89,(1.8,.62,.35),iv,'ball');obj('枕上',bed-X*.76+Z*.98,(.35,.35,.35),iv,'ball')
for j in range(34):
 current=separate('桥柱%d'%j)
 p=O+Dg*(4.48+j*2.032)
 obj('升起的白石柱',p-Z*.54,(2.22,2.22,1.07),iv,8,math.pi/8)
 vis(list(current.objects),87 if j==0 else 88,95)

record=[];cams=[];scene.frame_start=1;scene.frame_end=95
for row in d['order']:
 n=row['n'];i=row['original'];current=separate('镜%03d'%n)
 kind='still';f=Dg;zoom=6;direction=R0-Dg*.54;high=.51;focus=None;gnd=True;support='';change='';floating=False
 def pos(s,v,c=''):
  global support,p,change
  support=s;p=v;change=c
 if n<=2:pos('林道',B0+Dg*(n-1)*4);kind='bend' if n==1 else 'run'
 elif n<=5:pos('石堤',B+Dg*2 if n==3 else A-Dg*(2 if n==4 else .16),'顺林道跑上石堤');direction=-Dg+R0*.44;zoom=16 if n in (3,5)else 5;gnd=n!=3
 elif n<=11:
  j=[.65,1,1,1,2,5][n-6];pos('青叶道',A+Dg*(j*2.03-(.68 if j==1 else .33)),'前脚试压，后脚离开石堤');kind='balance' if n in(7,8)else 'test' if n==6 else 'step'
  if n==6:p=A+Dg*.242;support='石堤与首片青叶';change='后脚仍在石堤，只把前脚伸向绿叶'
 elif n<=16 or n in (81,82):
  p0={12:O-2.84*Dg,13:O,14:O,15:O-3.28*X+Y,16:O-3.82*X+Y,81:O-2.84*Dg,82:O}
  pos('八角台',p0[n]+Z*.025,'沿青叶登上台面' if n<=16 else '回忆初次踏上灰砖')
  if n in (12,81):zoom=14;high=2.6;focus=O
  if n in (15,16):f=-X;kind='bend' if n==15 else 'test'
  if n==16:support='台沿与铜褐叶';change='后脚留在台沿，前脚轻触褐叶'
  disc('待渡褐叶',l0,gold,1.4)
 elif n<=22:
  trail=[l0,l0+Y*2,pt(909,800),pt(980,765),pt(700,536),pt(570,754)]
  pos('西口褐叶',trail[n-17],'将另一只脚从台上收回，落在褐叶内');floating=True;kind='balance' if n<21 else 'still';f=Y if n<20 else -X
  if n==21:high=1.5;zoom=14
 elif n<=27 or n==38 or n in (40,41,53) or 60<=n<=64 or 69<=n<=75:
  a=1 if n<=27 else 2 if n==38 else 3 if n<=41 else 4 if n==53 else 5 if n<=64 else 6
  f=X if a<4 else -X
  pos('石台'+str(a),S[a]-f*(1.24 if n not in (23,60,69) else 1.72),'省略中途行程，他已离叶登上这座石台')
  kind='carry' if n in [24,25,38,53,60,62,63,69] else 'hit' if n in (26,40,61,71)else 'hold' if n==64 else 'raise' if n==70 else 'kneel' if n in (73,74)else 'still'
  direction=V((.28,-1,0));focus=(p+S[a])/2+Z*1.52;zoom=7.45;high=.32
  if n in (27,38,41,53,62):focus=S[a]+Z*.57;zoom=5
  if n==69:zoom=11.5;high=1.85
  if n>=72:
   beam('断柄',p+.35*f+.07*Z,p+.35*f+.07*Z+.37*Y,.07,wood)
   beam('锤头',p+.71*f+.1*Z,p+.71*f+.1*Z+.33*Y,.17,ash)
   if n<=74:focus=p+.51*f+.32*Z;zoom=2.73;high=1.18
 elif n<=34 or n==80:
  pos('裂柱褐叶',U-Y*(1.28 if n not in (31,32)else 2.9),'沿支路换乘至裂柱边'if n!=80 else '闪回先前绕回的水口')
  f=Y;floating=True;kind='reach' if n in(29,30,32,33,80)else 'still'
  if n==29:obj('莲子',U+Z*.81,(.14,.14,.14),iv,'ball')
  if n in(29,30,33,80):focus=U+Z*.94;zoom=2.77;direction=V((1,-.55,0));high=.61
 elif n in (35,36,37,39,42,43,52,56,59,76,77,78,83,84):
  pts={35:pt(1600,815),36:pt(1264,808),37:pt(1570,924),39:pt(1230,1400),42:pt(1110,507),43:pt(916,410),52:pt(653,322),56:transfer-X*2.29,59:transfer+X*4.25,76:pt(880,474),77:pt(900,442),78:pt(911,414),83:U-Y*2.55,84:O+Dg*4.95}
  supp={35:'东岔褐叶',36:'转向褐叶',37:'转向褐叶',39:'南口褐叶',42:'北口褐叶',43:'北口褐叶',52:'大台褐叶',56:'左褐叶',59:'右褐叶',76:'返程褐叶',77:'返程褐叶',78:'返程褐叶',83:'回程褐叶',84:'回程褐叶'}
  pos(supp[n],pts[n],{36:'等叶缘相接后跨上另一片',59:'自第二片固定青叶跨上右侧褐叶',76:'离开断锤，空手踏回褐叶',83:'回忆结束，继续乘叶返回'}.get(n,'切去中途路程，他已沿原路换乘褐叶'))
  floating=n not in (56,59);f=X if n<76 else -Dg;kind='step' if n in(36,59)else 'still'
  high=1.15;zoom=11.8
  if n in(37,39,52):
   focus=(p+S[{37:2,39:3,52:4}[n]])*.5;zoom=(p-focus).length*2.6+5;direction=Y*.2+X if n==39 else -Y
  if n in(43,77,78):focus=(G+p)*.5;high=1.5;zoom=25
  if n in (56,59):direction=-Y;zoom=11;high=1.47
 elif n<=51 or n==79:
  pos('观音台',G-Y*1.57,'离叶靠岸，踏上白玉座前的石台' if n!=79 else '闪回白玉台座')
  f=Y;kind='raise' if n in(44,45) else 'carry'
  focus=G+1.76*Z;zoom=8.5;direction=X*.73-Y
  if n in(46,79):gnd=False;focus=G+.63*Z;direction=-Y+X*.13;zoom=3.6;high=.16
  if n==50:pos('病榻',bed,'');focus=bed+Z;direction=-Y;gnd=False;zoom=4.1
 elif n in(54,55):
  pos('石台4',S[4]-Y*3.26);f=-Y;kind='carry'
  if n==54:focus=(S[4]+S[5])*.5;zoom=36;high=2.3;direction=X+Y*.2
 elif n in (57,58):
  pos('固定叶'+str(n-56),transfer+X*1.97*(n-57),'向右跨步，重心落到下一片青叶');f=X;kind='step';high=1.63;zoom=10.44;direction=-Y
 elif n in (65,66,67,68):
  pos('藏符褐叶',K-Y*1.45,'从下层石台离岸，沿柱道换叶入支路');floating=True;f=Y;kind='reach'if n<=66 else 'still'
  if n<68:focus=K+.4*Z;zoom=4.5;high=.95
  else:focus=(K+S[6])*.5;direction=X*.67-Y;zoom=23;high=.8
 elif n in (85,86,87,88):
  pos('八角台',O+(Dg*2.9 if n==85 else Z*.03),'褐叶贴上台沿，抬脚登台')
  if n==85:f=-Dg
  if n>=86:
   for v in [X,Y]:beam('发光缝',O-v*1.35+Z*.044,O+v*1.35+Z*.044,.04,gold)
  if n>=87:zoom=15 if n==87 else 30;direction=-Dg+R0*.6;focus=O+Dg*(3 if n==87 else 11);high=.82
 elif n in (89,90,91):
  pos('白柱桥',O+Dg*{89:4.48,90:25,91:60}[n],'首柱升至齐平后跨上桥面');kind='run';direction=-Dg+R0*.45;zoom=14
 else:
  pos('桃林石径',P+Dg*(2.85+(n-92)*.81),'沿桥跑到尽头，踏上石岸');direction=R0-.22*Dg;zoom=6.8
  if n==92:focus=P+3*X+1.6*Y+Z;zoom=8.45
 if floating:disc('本镜移动褐叶',p,gold,1.4)
 if gnd:person('白色人偶',p,f,kind)
 if n in (6,9,13,55,82,86,89):focus=p+Z*.2;high=1.26;zoom=2.85;direction=R0-Dg*.22
 if n in (8,10,18,20,25,34,45,48,51,63,64,94,95):focus=p+Z*1.39;zoom=3.22;direction=f+.53*f.cross(Z);high=.26
 if n in (8,10,18,20,34,63,64):zoom=3.93
 if n==19:focus=p;zoom=3.76;high=3
 if n==49:focus=p+Z*1.36;zoom=3.4;high=.77;direction=X*.42+Y
 if n==84:zoom=16;focus=O+Dg*1.65;high=1.24
 if focus is None:focus=p+Z*.92
 if n in (1,2,3,92,93,94,95):
  direction=-Dg+R0*.19 if n in(2,3,92,93)else Dg-R0*.15
  high=.68
  zoom={1:4.35,2:7.45,3:16,92:9.5,93:6.35,94:4.4,95:5.9}[n]
  if n in (92,93):focus=P+X*3.32+Y*2.01+Z
 if n==6:focus=A+Dg*.94+Z*.3;zoom=4.4
 if n==15:zoom=4.35;direction=Y+.2*X
 if n==16:focus=p+Z*.19-.26*X;high=1.65;zoom=3.5
 if n in(23,24,25,26,40,61,70,71):
  direction=V((.24,-1,0))
  if n in(24,25,26,40,61,71):
   zoom=4.45;focus=p+.62*f+Z*1.23;high=.22
  if n==25:focus=p+Z*1.47;direction=X*.47-Y;zoom=3.05
  if n==40:direction=X*.47+Y;zoom=5.68;high=.1
  if n==71:direction=-X*.35-Y;zoom=4.85;high=.53
 if n in(29,30,33,80):
  zoom={29:3.2,30:2.14,33:3.41,80:2.78}[n]
  if n==30:focus=p+Y*.62+Z*.756;direction=-X+.32*Y
  if n==80:direction=X*.79-Y;high=.88
 if n in(37,39,52):zoom*=1.27;high=.92
 if n in (43,77,78):
  direction=-Y+.25*X;zoom=39;high=1.29
  if n==77:direction=-Y-.14*X;zoom=44;high=2.25
  if n==78:direction=-Y+.10*X;zoom=41;high=1.68
 if n in (44,45,48,49,51):
  direction=X-.34*Y;zoom=4.1 if n!=44 else 7.3;high=.32;focus=p+Z*1.34+.33*Y
  if n==48:direction=-X-.46*Y;zoom=5.3
  if n==49:zoom=3.1;high=.95;direction=-X-.13*Y
  if n==51:high=.43;direction=-X-.13*Y
 if n==54:zoom=39;high=1.41;direction=Y*.12+X
 if n==57:zoom=12.35;focus=transfer+X
 if n==58:zoom=9;focus=transfer+1.09*X
 if n==65:
  zoom=2.48;direction=X*.5-Y;high=2.25
  for j in range(5):obj('符',K+.025*Z+.14*j*X,(.12,.33,.03),gold,'box',j*.1)
 if n==66:
  direction=X-.47*Y;zoom=3.65;high=.6
  for j in range(5):obj('符',p+.4*Y+.60*Z+(.12*j-.24)*X,(.12,.33,.03),gold,'box',j*.1)
 if n==67:direction=-X+.52*Y;focus=p+Z*1.13;zoom=3.6;high=.5
 if n==68:zoom=30;direction=X+.09*Y
 if n==69:zoom=13.7;direction=X*.85-Y
 if n==74:zoom=3.96;direction=X*.12-Y;high=.59
 if n==79:zoom=2.93;focus=G+.48*Z;direction=-Y-.13*X
 if n==81:zoom=15.6;direction=R0-.62*Dg
 if n==82:zoom=2.69;high=1.66
 if n==85:zoom=9.6;focus=O+Dg*.95;high=1.73
 if n==88:direction=R0-Dg*.57;focus=O+Dg*31;zoom=78;high=1.22
 if n in(65,68):pass
 if n==91:zoom=24;direction=R0-Dg;focus=p+Z+Dg*3.7
 # Kept neutral so the location reference doesn't dictate a final pose or face.
 vis(list(current.objects),n,n)
 camdat=bpy.data.cameras.new('位置图 %02d'%n);camdat.type='ORTHO';camdat.ortho_scale=zoom
 cam=bpy.data.objects.new('机位%02d'%n,camdat);fixed.objects.link(cam)
 cam.location=focus+(direction.normalized()+Z*high).normalized()*(zoom*1.15+2.2)
 cam.rotation_euler=(focus-cam.location).to_track_quat('-Z','Y').to_euler()
 camdat.clip_start=.03;camdat.clip_end=(cam.location-focus).length+zoom*1.62+2.0
 mark=scene.timeline_markers.new('镜%02d'%n,frame=n);mark.camera=cam;cams.append(cam)
 record.append(dict(n=n,original=i,anchor=list(p),toward=list(f),contact=support,change=change,cam=list(cam.location),target=list(focus),zoom=zoom,high=high,pose=kind,visible=gnd))
scene.frame_set(1);scene.camera=cams[0]
scene.render.filepath=str(out/'###')
bpy.ops.wm.save_as_mainfile(filepath=str(W/'lotus.blend'),compress=True)
(W/'layout.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf8')
for n in [4,5,6,7,8,9,10,11,12,13,16,17,18,19,20,81,82,84,85,86,87,88]:
 scene.frame_set(n);scene.camera=cams[n-1];scene.render.filepath=str(out/f'{n:03d}.png')
 bpy.ops.render.render(write_still=True)


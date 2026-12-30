from pathlib import Path
import bpy,bmesh,json,math,random,hashlib,copy,sys
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
from math import pi,sin,cos,atan2,degrees
root=Path(__file__).resolve().parent
view=root/'views';view.mkdir(exist_ok=True)
src=root.parents[2]/'previews/ep03_lotus_take115/preview.json'
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
dump=lambda p,d:p.write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n','utf8')
q=read(root.parent/'ferry112/geometry.json')
items=read(src)['items']
assert len(items)==95
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene;s.name='荷叶水阵 · PAL98 S18 · 摄影棚 116'
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
s.display.render_aa='8';s.view_settings.view_transform='Standard'
h=s.display.shading;h.light='FLAT';h.color_type='OBJECT';h.show_shadows=False;h.show_cavity=False;h.show_specular_highlight=False;h.background_type='WORLD'
s.world=bpy.data.worlds.new('中性');s.world.color=(.871,.912,.93)
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.frame_start=1;s.frame_end=95;s.render.fps=1
def coll(n):
 c=bpy.data.collections.new(n);s.collection.children.link(c);return c
fixed=coll('01 · 固定布景');water=coll('02 · 固定荷叶与池岸');cols=coll('03 · 水道与柱阵');land=coll('04 · 林口与桃林');alt=coll('05 · 插叙客栈')
stat=coll('06 · 石武士与残石');lift=coll('07 · 白柱桥与机关');prop=coll('08 · 莲子与灵符');actors=coll('09 · 演员与随身物');rafts=coll('10 · 褐叶');cams=coll('11 · 逐镜摄影机');maps=coll('12 · 场记总图')
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
D=(X+Y).normalized();R=(X-Y).normalized()
def pt(x,y):return V(((x-1024)*.05,(912-y)*.1,0))
def arr(v):return [round(a,5)for a in v]
def tint(m):
 if len(m)==2:m=m*3
 return tuple(((int(m[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
stone='ACB6BA';slab='C5CED1';dark='78878E';plinth='8E9DA3';guard='455463';rim='D2DDDE';chisel='303C4C'
blue='2366CB';green='469D77';gold='C78037';pink='DD678E';ivory='FFFDF4';iron='AC4241';wood='873E2B';yellow='EDB324';teal='3AC9C5';sea='83AEB7'
meshes={};c=fixed
def obj(name,v,d,col=stone,k='box',a=0):
 if k not in meshes:
  b=bmesh.new()
  if k=='box':bmesh.ops.create_cube(b,size=1)
  elif k=='ball':bmesh.ops.create_uvsphere(b,u_segments=24,v_segments=12,radius=.5)
  elif k=='unit':
   bmesh.ops.create_cube(b,size=1)
  else:bmesh.ops.create_cone(b,cap_ends=True,cap_tris=False,segments=int(k),radius1=.5,radius2=.5,depth=1)
  m=bpy.data.meshes.new(str(k));b.to_mesh(m);b.free();meshes[k]=m
 o=bpy.data.objects.new(name,meshes[k]);c.objects.link(o)
 o.location=v;o.scale=d;o.color=tint(col);o.rotation_euler.z=a
 return o
def rod(id,a,b,w,col,k=16):
 v=b-a;o=obj(id,(a+b)/2,(w,w,v.length),col,k);o.rotation_euler=v.to_track_quat('Z','Y').to_euler();return o
def wall(id,a,b,w=2.05,clr=stone):
 t=b-a;return obj(id,(a+b)/2-.585*Z,(t.length,w,1.16),clr,'box',atan2(t.y,t.x))
def pad(id,p,r=2.8,cl=slab):
 for j,(dep,ht,cc,f)in enumerate([(.68,1,plinth,.98),(.139,.10,dark,1),(.047,.094,cl,1)]):
  obj(id+'.'+str(j),p-dep*Z,(2*r*f,2*r*f,ht),cc,8,pi/8)
def disk(id,p,r,color=green):
 obj(id+'.缘',p-.105*Z,(2*r,2*r,.16),'2D7159' if color==green else '875637',36)
 return obj(id,p-.016*Z,(r*1.976,r*1.976,.032),color,36)
def track(ob,start,end):
 for fr,hide in ((0,True),(start,False),(end+1,True)):
  for key in ('hide_viewport','hide_render'):
   setattr(ob,key,hide);ob.keyframe_insert(data_path=key,frame=fr)
def segment(c,pre,a,b):
 for ob in list(c.objects)[pre:]:track(ob,a,b)
O=pt(1024,912);A=pt(576,1152);B=pt(54,1413);U=pt(1808,680);G=pt(832,240);K=pt(1392,424);P=pt(2048,400);shore=pt(1792,528)
T=pt(1008,776);F=pt(1600,816);bed=V((175,20,0))
S=[None]+[pt(*v)for v in q['guards']]
joints={1:[pt(576,752),pt(352,864)],2:[pt(1776,1016),pt(1584,920)],3:[pt(992,1280),pt(1232,1400)],6:[pt(1472,488),pt(1696,384)]}
Oedge=4.15*cos(pi/8);L0=O-X*(Oedge+1.32)+Y*.54
anchors={'八角台':O,'堤头':A,'林口':B,'裂柱':U,'观音':G,'符叶':K,'桥头岸':shore,'桃林':P,'双青叶':T,'东岔':F,**{f'石像{i}':v for i,v in enumerate(S)if i}}
obj('莲池',-.295*Z,(280,275,.16),sea)
pad('八角台',O,4.15);pad('白玉台',G,3.35)
for i in range(1,7):
 pad('石台'+str(i),S[i],{4:6.9,5:7.65}.get(i,2.85))
 if i in joints:
  a,b=joints[i];pad('折堤口'+str(i),a);pad('转角'+str(i),b);wall('折堤'+str(i)+'A',a,b);wall('折堤'+str(i)+'B',b,S[i])
wall('入阵石堤',B,A,3.05);wall('出阵石路',shore,P+D*10,3.3);wall('林道',B-16*D,B,4,'A2AEA9')
for dx in [-1,1]:
 for dy in [-1,1]:obj('暗砖',V((dx*.7,dy*.7,.015)),(1.34,1.34,.03),'68757B')
obj('暗缝',.005*Z,(2.77,2.77,.008),'35404E')
obj('观音台座',G+.625*Z,(1.88,1.88,1.25),'C1CCC9',8,pi/8)
obj('石刻面',G+.63*Z-Y*.882,(1.20,.032,.57),'849493')
obj('莲台',G+1.32*Z,(2.02,2.02,.16),ivory,12)
obj('白衣',G+2.56*Z,(1.21,1.22,2.32),ivory,16)
obj('白玉',G+4*Z,(.7,.7,.76),ivory,'ball');obj('背光',G+Y*.56+Z*3.82,(1.88,.17,1.88),'D5DEDA','ball')
obj('裂柱',U+.84*Y+.67*Z,(1.3,1.3,2.47),stone,8,pi/8)
obj('裂柱冠',U+.84*Y+Z*1.94,(1.52,1.52,.16),rim,8,pi/8)
for a,b in [((-.18,1.69),(.08,1.35)),((.08,1.35),(-.12,1.21)),((-.12,1.21),(.11,1.03))]:
 rod('裂口',U+.224*Y+a[0]*X+a[1]*Z,U+.224*Y+b[0]*X+b[1]*Z,.05,chisel)
obj('花瓣',U+.176*Y+Z*1.34,(.183,.11,.285),pink,'ball')
rod('莲茎',U-.25*Z,U+.665*Z,.069,'306B55');obj('莲蓬',U+.675*Z,(.425,.425,.19),'457454',16);obj('空孔',U+.772*Z,(.14,.14,.012),'213D36',20)
for sgn in (-1,1):obj('符柱',K+sgn*1.64*X+.85*Y+Z*1.52,(1.1,1.1,4),stone,8)
obj('仙灵洞天',P+R*1.44+.94*Z,(1.03,.84,1.88),dark,8,pi/8);obj('碑面',P+R*1.44-D*.479+1.06*Z,(.53,.07,1.15),stone,'box',-pi/4)
c=water
entry=(O-A).normalized();dr=(O-A).length-Oedge
pads=[A+entry*((i+.5)*dr/14)-Z*.068 for i in range(14)]
for j,u in enumerate(pads):disk('青叶%02d'%(j+1),u,dr/28-.004)
for t in (T,F):
 for j in (0,1):disk(('双青叶'if t==T else '东岔青叶')+str(j+1),t+X*j*1.96-Z*.068,.975)
disk('藏符叶',K-Z*.068,1.08)
for i,(a,b,j) in enumerate([((684,534),(754,489),3),((1465,1152),(1620,1075),6),((1620,1075),(1721,1026),4),((558,551),(714,626),6),((612,431),(757,360),6),((901,412),(1008,356),4),((780,328),(898,269),5),((1296,581),(1425,518),5),((1037,440),(1242,542),8)]):
 u,v=pt(*a),pt(*b)
 for k in range(j):
  v0=u+(v-u)*(k+.5)/j
  if any((v0-n0).length<d0 for n0,d0 in [(G,9.1),(pt(690,557),2.47),(pt(1412,506),2.48),(pt(1148,521),2.43)]):continue
  
  disk('侧径%02d.%d'%(i,k),u+(v-u)*(k+.5)/j-.068*Z,min(.97,(v-u).length/(2*j)))
sidepads=[o.location.copy() for o in water.objects if o.name.startswith("侧径")]
c=cols
pillars=[]
def post(v,ht=3.56,rad=.59):
 if any((v-k).length<1.62 for k in sidepads):return
 if (v-pt(690,557)).length<3.15 or (v-pt(1780,711)).length<2.13:return
 if abs(v.dot(R))<2.25 and -33<v.dot(D)<56:return
 if any((v-z).length<r+rad for z,r in [(U,3.6),(K,4.4),(O,5.7),(L0,2.1),(G,4.1),(T,5.9),(F,5.85),(S[4],7.3),(S[5],8.1),*[(v,1.5) for v in sum(joints.values(),[])]]):return
 if any((v-z).length<1.20 for z in pillars):return
 pillars.append(v);key='C%03d'%len(pillars)
 obj(key,v+(ht/2-.32)*Z,(rad*2,rad*2,ht+.64),stone,8,pi/8)
 obj(key+'.顶',v+Z*(ht+.08),(rad*2.18,rad*2.18,.16),rim,8,pi/8)
for a,b,x,y in [(216,380,330,438),(540,440,644,388),(220,606,326,554),(750,328,884,396),(770,468,985,362),(1068,422,1192,484),(670,522,728,493),(850,530,1110,660),(1180,596,1268,640),(1298,806,1398,756),(1500,624,1604,676),(1620,633,1780,553),(711,506,580,570),(607,605,736,542)]:
 u,v=pt(a,b),pt(x,y);j=round((u-v).length/1.45)
 for k in range(j+1):post(u+(v-u)*k/j)
for x,y in [(604,580),(688,1048),(750,1008),(800,677),(1276,900),(1360,935),(1488,912),(1568,724),(950,465),(984,442),(1208,1008),(1222,875),(1046,489),(1610,1072),(880,945),(894,1012),(695,842),(1060,775),(1045,818),(858,759),(1765,732),(1705,684),(1828,746),(1658,772),(1877,724),(1602,662),(1390,530),(1053,758),(1820,586)]:
 post(pt(x,y),3.05,.70)
c=water;random.seed(63)
for x,y in [(554,1110),(670,1193),(760,960),(797,820),(752,658),(979,1040),(1414,1134),(1860,660),(1160,432),(1764,1146),(1620,560),(820,300),(706,436),(1320,481),(1220,761),(1511,305),(385,326),(370,535),(206,1270),(1527,1320),(864,1199),(500,950),(1005,1006)]:
 for j in range(8):
  a=j*2.41;v=pt(x,y)+(X*cos(a)+Y*sin(a))*math.sqrt(j)*1.38
  if any((v-n0).length<d0 for n0,d0 in [(G,9.9),(U,4.69),(pt(690,557),2.9),(pt(1412,506),2.55),(pt(1148,521),2.4)]):continue
  if abs(v.dot(R))<2.75 or any((v-w).length<1.45 for w in pillars) or any((v-w).length<3.5 for w in S[1:]):continue
  obj('小荷',v-Z*.207,(1.61,1.61,.054),'568E80',16)
  if j==0:obj('花',v-Z*.04,(.56,.56,.38),'D696AB','ball')
c=land
for base,sign in [(B,-1),(P,1)]:
 obj('林岸',base+sign*D*8-Z*.81,(35,22,1.6),'99ACA5',16,-pi/4)
 for side in (-1,1):
  for j in range(12):
   pos=base+sign*D*(1.61*j-1.83)+side*R*random.uniform(3.6,6.1)
   rod('树',pos-.4*Z,pos+4.45*Z,.525,'746E68')
   obj('树冠',pos+4.1*Z,(4.6,4.2,3.6),'D79BA9'if sign==1 else '547668','ball')
for a in [B-7.4*D+R*2.95,B-6.8*D-R*.7]:obj('伏地枯叶',a+Z*.14,(.66,.53,.28),'655541','ball')
c=alt
obj('客房',bed-.33*Z,(10,10,.66),'9A8E81');obj('床',bed+Z*.36,(2.3,1.35,.72),dark)
obj('枕',bed-X*.82+Z*.813,(.48,.91,.185),ivory,'unit');obj('婶婶',bed+Z*.966,(1.67,.54,.31),'DEAC4A','unit')
obj('床头',bed-X*1.1+Z*.86,(.14,1.4,.69),chisel)
c=stat;dead=[0,27,38,41,53,62,72]
for j in range(1,7):
 u=S[j];k=len(c.objects)
 for name,mid,dim,clr,typ in [('座',.14,(1.25,1.25,.28),dark,8),('膝甲',.945,(.818,.818,1.33),guard,8),('腰甲',1.58,(1.04,1.04,.18),chisel,8),('身',2.07,(1.17,1.17,.87),guard,8),('肩甲',2.54,(1.34,1.34,.23),chisel,8),('冠',2.9525,(.69,.69,.595),guard,8)]:
  obj(f'武士{j}.{name}',u+mid*Z,dim,clr,typ,pi/8)
 segment(c,k,1,dead[j]-1);k=len(c.objects)
 for m in range(9):
  h0=random.uniform(.2,.53);v=m*2.4
  obj('残石%d'%j,u+V((cos(v)*.66*math.sqrt(m/9),sin(v)*.66*math.sqrt(m/9),h0/2)),(.48,.42,h0),guard if m%2 else dark,'box',v)
 segment(c,k,dead[j],95)
 k=len(c.objects);away={1:R,2:D,3:D,4:-R,5:-D,6:-R}[j]
 for m in range(3):
  v=u+away*(.43+m*.43)+Z*(.64+m*.34)
  o=obj('塌落%d'%j,v,[(.69,.69,.68),(.83,.87,.57),(.53,.53,.49)][m],guard if m!=1 else chisel,8,pi/8);o.rotation_euler=(away+Z*(1.3-m*.29)).to_track_quat('Z','Y').to_euler()
 segment(c,k,dead[j],dead[j])
c=lift;span=shore.length-Oedge;pitch=span/26
for i in range(26):
 a=Oedge+(i+.5)*pitch;v=D*a;k=len(c.objects)
 obj('柱路%02d'%i,v-Z*.61,(pitch-.018,2.31,1.14),plinth,'box',pi/4)
 obj('柱路%02d.顶'%i,v-Z*.085,(pitch-.036,2.34,.17),rim if i%2 else slab,'box',pi/4)
 segment(c,k,87 if i==0 else 88,95)
for j in (85,86):
 k=len(c.objects)
 for w in (X,Y):obj('机关缝',w*0+.017*Z,(2.78,.05,.024),teal if j==85 else yellow,'box',0 if w==X else pi/2)
 segment(c,k,j,j if j==85 else 95)
c=prop
track(obj('莲子.蓬',U+.84*Z,(.14,)*3,ivory,'ball'),1,29)
def charms(v):
 for j in range(5):obj('五灵符',v+j*(.026*X+.009*Z),(.112,.26,.009),yellow if j%2==0 else 'B17528','box',j*.12)
k=len(c.objects);charms(K-Y*1.138-X*.192-Z*.119);segment(c,k,1,65)
def cam(name,eye,target,lens,owner=cams,ortho=0):
 ca=bpy.data.objects.new(name,bpy.data.cameras.new(name));owner.objects.link(ca)
 ca.location=eye;ca.rotation_euler=(target-eye).to_track_quat('-Z','Y').to_euler()
 ca.data.lens=lens;ca.data.sensor_width=36;ca.data.clip_start=.016;ca.data.clip_end=480
 if ortho:ca.data.type='ORTHO';ca.data.ortho_scale=ortho
 return ca
top=cam('总图 · 正北',V((1,10,180)),V((1,10,0)),50,maps,164)
ax=cam('鸟瞰 · 南望北',V((14,-112,116)),V((0,9,0)),50,maps,155)
if 'base' in sys.argv:
 s.camera=ax;s.frame_set(1)
 bpy.ops.wm.save_as_mainfile(filepath=str(root/'base.blend'))
 for tag,o in [('top',top),('ax',ax)]:
  s.camera=o;s.render.resolution_x=1540;s.render.resolution_y=1270;s.render.filepath=str(root/(tag+'.png'));bpy.ops.render.render(write_still=True)
 print('BASE',len(pillars));sys.exit(0)
# Frame i is a single setup, not an interpolated performance.
records=[];state={};allcams=[]
def fingerprint():
 return hashlib.sha256(json.dumps([(o.name,arr(o.location),arr(o.rotation_euler),arr(o.scale),arr(o.color))for g in (fixed,cols,water,land,alt)for o in g.objects],ensure_ascii=False).encode()).hexdigest()
stamp=fingerprint()
for n,item in enumerate(items,1):
 key=item['chapter']+'_'+item['shot'];tag=key+'.'
 flash=n in [50,79,80,81,82];moment={79:46,80:33,81:12,82:13}.get(n,n)
 f=D;p=B;hold='';spot='';leaf=None;side=R;lean=1.78;extra=[];cue='';hero=True
 def place(pos,ground,reason='',face=None):
  global p,hold,cue,f
  p=pos;hold=ground;cue=reason
  if face is not None:f=face.normalized()
 def raft(v,ground,reason,face,diff=None):
  global leaf
  leaf=v-.068*Z;place(leaf+(diff if diff is not None else X*0),ground,reason,face)
 def shot(m,center,az,el,width,mm=38):
  global size,target,eye,lens
  size=m;target=center;eye=target+(az.normalized()+Z*el).normalized()*width*mm/36;lens=mm
 if n<=2:
  place(B-D*(10 if n==1 else 6.2),'林道','俯身确认路面' if n==1 else '收刀，沿林道跑向堤口')
  lean=1.26 if n==1 else 1.78
  shot('中全景',p+D*1.16+Z*.56,-D+R*.48,.55,6.6,32) if n==1 else shot('全景',p+D*1.3+.94*Z,-D+R*.55,.29,7.45,36)
 elif n<=5:
  place(B+D*1.6 if n==3 else A-D*(1.42 if n==4 else .19),'入阵石堤','从林道接上石堤，镜头先越过人看池面' if n==3 else '沿石堤来到堤头' if n==4 else '在石堤尽头停住',entry)
  if n==3:shot('远景',p+D*11,-D,.4,19,26)
  if n==4:shot('中全景',p+entry*1.29+Z*.64,R-D*.34,.53,6.3)
  if n==5:shot('越肩全景',p+entry*4,-entry+R*.26,.46,10.8,29)
 elif n<=11:
  j={6:0,7:0,8:0,9:0,10:1,11:4}[n]
  if n==6:place(A-D*.10,'入阵石堤','后脚仍在石堤，前脚试压首叶',entry)
  else:place(pads[j],'青叶%02d'%(j+1),{7:'后脚从石堤收上第一片叶',10:'沿叶道迈到第二片',11:'再踏几片青叶，望向八角台'}.get(n,''),entry)
  if n in (6,9):shot('落点特写',p+entry*(.39 if n==6 else .11)+Z*.073,R+entry*.26,.64 if n==6 else 1.52,1.9 if n==6 else 2.35,56)
  if n==7:shot('全景',p+Z*.7,R-entry*.4,.69,5.43,42)
  if n==8:shot('近景',p+Z*1.37,entry+R*.75,.19,1.92,58)
  if n==10:shot('中全景',p+Z*.9+entry*.53,R+entry*.48,.32,4.86,46)
  if n==11:shot('远景',p+entry*6.16,-entry+R*.84,1.33,22.9,32)
 elif n in (12,13,14,15,16,81,82,85,86,87,88):
  loc={12:-entry*3.35,13:Z*.03,14:Z*.03,15:-X*3.2+Y*.54,16:-X*3.68+Y*.54,81:-entry*3.35,82:Z*.03,85:R*3.34,86:Z*.03,87:Z*.03,88:Z*.03}
  place(loc[n],'八角台'if n not in [13,14,82,86,87,88]else '四砖交点',{12:'省略中段，从末片青叶登上台沿',13:'走到正中，踩上四砖交点',15:'转向西侧，走到台边蹲下',16:'沿台边试探褐叶',81:'闪回初到台边',82:'闪回第一次踏在暗砖上',85:'从东南侧褐叶迈上外圈',86:'走到四砖交点，再次踩实'}.get(n,''),-X if n in [15,16] else (-R if n==85 else D))
  if n in (12,81):shot('斜俯全景',O,-D+R*.45,2.23,18.4 if n==12 else 16.5,46)
  if n in (13,82,86):shot('同轴特写',O+Z*.058,R-D*.61,1.98,3.2 if n!=82 else 2.6,55)
  if n==14:shot('全景',D*3.35+Z*.59,-D+R*.47,.32,11,32)
  if n==15:lean=1.04;shot('中景',p-X*.68+Z*.48,Y+X*.22,.62,4)
  if n==16:shot('落点特写',p-X*.49+Z*.16,Y+X*.06,.79,2.4,51)
  if n==85:shot('高位全景',O,-D+R*.39,1.64,14,37)
  if n==87:shot('侧面全景',D*2.85+Z*.4,R-D*.29,.66,10.5)
  if n==88:shot('大远景',D*26,R*.87-D,.86,71,45)
 elif n<=22:
  v={17:L0-X*.57,18:L0+Y*3-X*2,19:pt(894,831),20:pt(941,794),21:pt(690,557),22:joints[1][0]+D*3.98}[n]
  raft(v,'西线褐叶',{17:'后脚登上褐叶，离开八角台',18:'沿西口退离台边',19:'随叶滑过白柱',20:'沿白柱间转向',21:'折入西北一段柱墙',22:'沿西线水道抵近第一折堤'}[n],(-X if n==17 else -D if n>=21 else -X+Y))
  if n==17:shot('全景',p+X*1.03+.67*Z,Y+.3*X,.48,7.12)
  if n==18:shot('后望全景',p*.57+Z*.33,-X+.35*Y,.66,17.2,46)
  if n==19:shot('俯拍特写',p+.08*Z,X-Y*.24,2.1,2.55,50)
  if n==20:shot('中景',p+Z*1.09,-X-Y*.36,.19,3.38,48)
  if n==21:shot('俯视远景',(p+joints[1][0])/2,-Y+X*.24,2.92,46.9,33)
  if n==22:shot('斜俯全景',p-D*1.83+Z*.42,R+D*.37,1.03,9.1)
 elif 23<=n<=27 or n in (38,40,41,53,54,55) or 60<=n<=64 or 69<=n<=75:
  a=1 if n<=27 else 2 if n==38 else 3 if n<=41 else 4 if n<=55 else 5 if n<=64 else 6
  u=S[a];f={1:R,2:D,3:D,4:-R,5:-D,6:-D}[a]
  if a==6:f=-R
  sep={23:2.07,24:1.46,25:1.18,38:1.52,53:1.55,60:1.68,62:1.49,63:1.49,64:1.49,69:8.4,70:1.18,75:1.49}.get(n,1.18)
  place(u-f*sep,'石台'+str(a),{23:'从西口登上折堤，转过弯来到第一尊前',24:'靠近石靴，从右胯包抽锤',25:'向石膝再近一步',26:'锤头触及石膝',27:'石像向外倒下',38:'略去上堤，沿东折堤赶到第二尊，锤落后石甲散开',40:'略去上堤，沿南堤逼近第三尊横击',41:'第三尊崩落',53:'在宽台登岸，第四尊倒下',60:'沿换叶路线抵达西侧下层石台',61:'迎上一步击膝，握柄出现细裂',62:'让开碎石后收锤',69:'上岸绕到东北窄堤，望向尽头',70:'顺堤到第六尊跟前，举起裂柄锤',71:'锤击石膝，石甲先裂',72:'石像坍落后锤柄离手',73:'俯身拾起断柄',74:'把断柄放回锤头旁',75:'起身，退开碎石，等候开路'}.get(n,''),f)
  if n==69:hold='东北折堤'
  right=f.cross(Z);sd=right if a in (1,2,3) else -right
  if n==23:shot('全景',u-f*.88+1.56*Z,sd*.8-f,.29,8.73,38)
  if n==24:shot('道具近景',p+right*.317+f*.24+.88*Z,sd+.065*f,.35,1.93,57)
  if n==25:shot('侧面中景',p+.59*f+1.26*Z,sd+.42*f,.18,3.52,55)
  if n in (26,40,61,71):shot('侧面接触近景',u-f*.57+Z*(1.5 if n==40 else .98),sd+f*{26:.1,40:-.38,61:.32,71:-.13}[n],.18 if n!=61 else .38,{26:2.63,40:3.1,61:2.09,71:3.82}[n],53)
  if n in (27,38,41,53,62):shot('中全景',u+Z*.53-f*.19,sd+f*{27:-.37,38:.68,41:.21,53:-.79,62:.05}[n],{27:.46,38:.83,41:.54,53:1.10,62:.21}[n],{27:5.36,38:6.69,41:4.62,53:7.51,62:4.9}[n],43)
  if n in (54,55):
   f=(S[5]-u).normalized();p=u+f*(6.06 if n==54 else 6.29);cue='走到宽台临水一侧' if n==54 else '在台边停住，隔水看第五尊'
   if n==54:shot('斜俯大远景',(u+S[5])/2,X+Y*.36,2.28,51.5,42)
   else:shot('落点特写',p+f*.4+Z*.1,X+Y*.22,1.15,2.98,46)
  if n==60:shot('中全景',u-f*.88+Z*1.6,sd-f*.67,.29,7.79,42)
  if n in (63,64):shot('道具近景'if n==63 else '中近景',p+f*.47+Z*(1.15 if n==63 else 1.31),sd+f*.73,.78 if n==63 else .11,1.92 if n==63 else 2.78,60)
  if n==69:shot('斜后远景',u-f*6+Z*.76,-f-right*.42,1.04,22.8,37)
  if n==70:shot('低位中景',p+f*.41+Z*1.31,sd-f*.29,-.075,4.25,46)
  if n in (72,73,74):
   if n>=73:lean=1.09
   shot('断柄近景',p+f*.25+right*.45+Z*(.36 if n==73 else .16),right*.48-f,3.83 if n==72 else 2.86,{72:3.74,73:2.21,74:2.8}[n],58)
  if n==75:shot('远景',p+f*1.4+.6*Z,-f+right*.17,.69,11,35)
 elif 28<=n<=34 or n==80:
  v={28:U-2.95*Y-X*1.35,31:U-5.75*X+Y*2,32:U-Y*3.56+X*.66}.get(n,U-Y*1.535)
  raft(v,'裂柱褐叶',{28:'把锤收回包中，登叶沿水道绕行到东侧裂柱',29:'叶缘挨近莲茎，俯身探看',30:'摘下唯一一颗莲子',31:'收进右胯包，随叶离开裂柱，穿到柱列背后',32:'略去绕行，褐叶从柱间回到原来的裂柱南侧',33:'回到同一莲蓬前俯身',34:'起身看见那瓣粉色',80:'闪回莲蓬已空的瞬间'}[n],Y if n!=31 else -X,Y*.79 if moment in (29,30,33,34) else None)
  if moment in (29,30,33):lean=1.13
  if n==28:shot('中全景',U-Y*1.33-X*.72+Z*.74,X*.48-Y,1.32,8.36)
  if n in (29,33,80):shot('莲蓬特写',U+1.018*Z,X-Y*.57,.6 if n!=80 else .83,{29:1.87,33:1.79,80:2.05}[n],54)
  if n==30:shot('道具特写',p-X*.18+.4*Y+Z*.836,X*.6-Y,1.39,1.05,61)
  if n==31:shot('高位全景',(U+p)/2,-Y+X*.42,2.88,15.5,38)
  if n==32:shot('中全景',U-Y*1.2+Z*.71,X-.20*Y,1.16,7.61,41)
  if n==34:shot('侧面中景',p+Y*.41+Z*1.14,X-.11*Y,.33,3.2,53)
 elif n in (35,36,57,58,59):
  t=F if n<37 else T
  line='东岔' if t==F else '双青叶'
  left,right=t-X*2.32,t+X*4.28
  if n in (35,36):raft(left if n==35 else right,('裂柱褐叶' if n==35 else '东线褐叶'),'随原叶退回东岔' if n==35 else '借两片固定青叶跨到右边的另一片褐叶',X)
  elif n==59:raft(right,'下台褐叶','从第二片青叶跨到下台褐叶',X)
  else:place(t+(n-57)*1.96*X-.068*Z,line+str(n-56),'由左侧褐叶踏上第一片青叶' if n==57 else '继续向右踏上第二片青叶',X)
  extra=[x for x in [left,right]if leaf is None or (x-leaf).length>1]
  shot('斜俯全景',t+X*{35:.51,36:1.91,57:.97,58:1.54,59:2.22}[n]+Z*.2,-Y+X*(.23 if n==35 else -.12),{35:1.39,36:.79,57:1.65,58:1.19,59:.86}[n],{35:15,36:12.8,57:14.5,58:12.88,59:11.9}[n],42)
 elif n in (37,39,42,43,52,56,76,77,78,83,84):
  v={37:joints[2][0]+R*3.98,39:joints[3][0]-R*3.98,42:pt(1148,521),43:G-Y*6.35,52:S[4]+R*9.25,56:S[4]+R*13.22,76:pt(1412,506),77:G-Y*6.34+X*.8,78:G-Y*6.18,83:U-Y*7.5-X*3.48,84:R*(Oedge+1.33)}[n]
  name,msg,face={37:('东线褐叶','经过东侧水道，抵近东折堤',-R),39:('南线褐叶','离开第二尊，沿南线换叶到南折堤',R),42:('北线褐叶','收锤贴身，离开南堤转向柱墙',-R),43:('北线褐叶','绕过柱墙，靠近白玉台',Y),52:('上台褐叶','从白玉台原路退回，穿过柱列抵近上层宽台',-R),56:('上台褐叶','退回原来靠岸处，乘叶反向驶离宽台',R),76:('返程褐叶','把两截锤留在东北堤，空手回到褐叶',-D),77:('返程褐叶','沿柱道回到白玉台前，低头看水',Y),78:('返程褐叶','随叶缓慢接近白玉台，认出倒影',Y),83:('返程褐叶','回到现在。省略中途水道，经过裂柱南面',Y),84:('返程褐叶','经过东岔回到八角台东南侧',-R)}[n]
  raft(v,name,msg,face)
  if n in (37,39,52):
   u=S[{37:2,39:3,52:4}[n]];shot('斜俯远景',(p+u)*.5+Z*.24,X-Y*.35 if n==37 else -Y+X*.12 if n==39 else -Y+X*.77,1.31 if n!=52 else .93,{37:36,39:43,52:22}[n],45)
  if n==42:shot('高位远景',p-R*5,-Y*.7+X,1.32,24,37)
  if n==43:shot('水面特写',G-Y*3.98-.205*Z,X+.11*Y,3.2,2.16,42)
  if n==56:shot('后望全景',(S[4]+p)*.5,R+X*.58,1.14,33.4,38)
  if n==76:shot('斜俯远景',p-D*1.16,-Y+.18*X,1.39,14.7,42)
  if n==77:shot('俯拍近景',p+Y*1.86-.1*Z,X+.18*Y,3.37,4.43,44)
  if n==78:shot('俯拍中景',G-Y*4.12-.18*Z,X+Y*.06,4.6,3.7,48)
  if n==83:shot('后侧全景',(U+p)*.5+Z*.43,-Y+X*1.22,1.12,14.1,41)
  if n==84:shot('斜俯全景',R*1.1,-D+R*.62,1.23,16.2,34)
 elif 44<=n<=51 or n==79:
  place(G-Y*(1.64 if n<48 or n==79 else 1.94),'白玉台',{44:'踏上白玉台，按习惯举锤',45:'看清白玉，停锤',48:'后撤半步，放低锤头',49:'左手从包里取莲子',51:'回到原处，收起莲子转身',79:'闪回白玉台座'}.get(n,''),Y)
  if n==44:shot('全景',p+.8*Y+1.74*Z,X*.28-Y,.42,11.39,39)
  if n==45:shot('中景',p+Y*.59+1.54*Z,X-Y*.51,.49,4.27,50)
  if n in (46,79):shot('碑面特写',G-Y*.904+Z*.64+X*(.255 if n==79 else 0),-Y+X*.07,.08,1.86 if n==46 else 1.18,11 if n==46 else 13)
  if n==47:shot('低位全景',G+Z*2.46,-Y+X*.71,-.14,7.84,44)
  if n==48:shot('中景',p+.24*Y+Z*1.18,X+Y*.71,.26,3.44,53)
  if n==49:shot('俯拍特写',p+.42*Y-X*.26+1.05*Z,-X+.32*Y,1.54,1.15,62)
  if n==50:hero=False;place(bed+.81*Z,'客栈病榻','插叙病榻。水阵中原有站位和锤子保留',X);shot('近景',bed+Z*.98-X*.24,-Y-X*.32,.61,2.97,50)
  if n==51:shot('中全景',p+.4*Y+Z*1.03,X-Y*.77,.48,5.55,40)
 elif 65<=n<=68:
  raft(K-Y*2.414 if n<68 else K+X*4.36+Y*2.64,'藏符褐叶',{65:'从下台乘叶靠近藏符青叶',66:'俯身用左手抽出一叠符纸',67:'五张一起放入右胯包',68:'离开支岔，绕到东北折堤前'}[n],Y if n<68 else D,Y*.91 if n<68 else None)
  if n in (65,66):lean=1.04
  if n==65:shot('俯拍近景',K-Y*1.027+.12*Z,-X+Y*.11,.34,2.28,51)
  if n==66:shot('道具特写',p-X*.23+.34*Y+Z*.74,-X+Y*.79,1.42,1.35,55)
  if n==67:shot('中近景',p+X*.21+Z*.92,X+Y*.5,.4,2.3,51)
  if n==68:shot('斜俯远景',(S[6]+p)/2+Z*.79,X-Y*.69,.95,31,35)
 elif 89<=n<=91:
  place(D*{89:Oedge+.39,90:23.46,91:51.28}[n],'白柱桥',{89:'踏到齐平台面的第一根柱顶',90:'顺已升起的柱顶向桃林跑去',91:'临近对岸，抬头看桃林'}[n])
  if n==89:shot('落点近景',p+.03*Z,R+.26*D,.91,3.39,51)
  if n==90:shot('侧面远景',p+D*2,R-.56*D,.64,17.46,41)
  if n==91:shot('越肩远景',p+D*5+Z*.38,-D+R*.18,.39,15.38,31)
 else:
  place(P+D*{92:-1.63,93:-.71,94:.65,95:.76}[n],'桃林石径',{92:'沿石路踏上岸，回望桥面',93:'走到苔石前',94:'向林中走一步，闻声停下',95:'原地转向林子深处'}[n],-D if n==92 else R if n==93 else D if n==94 else X)
  if n==92:shot('回望全景',p-D*1.1+Z*.68,D-R*.12,.23,9.33,28)
  if n==93:shot('石刻近景',P+R*1.35-D*.46+Z*1.05,-D-R*.44,.13,2.78,49)
  if n==94:shot('中景',p+1.04*Z,-R+D*.37,.23,3.5,43)
  if n==95:shot('近景',p+1.29*Z,-R+D*.8,.055,2.63,53)
 right=f.cross(Z);m=moment
 c=rafts;k=len(c.objects)
 if m<17:extra.append(L0)
 if leaf is not None:disk(tag+'褐叶',leaf,1.31,gold)
 for v in extra:disk(tag+'候叶',v-Z*.068,1.31,gold)
 segment(c,k,n,n)
 c=actors;k=len(c.objects)
 origin=p.copy();tools={}
 if hero:
  obj(tag+'少年',p+lean/2*Z,(.47,.36,lean),blue,'unit',atan2(f.y,f.x)-pi/2)
  bag=p+right*.263-f*.112+lean*.48*Z
  obj(tag+'行囊',bag,(.19,.205,.24),'796252','unit')
  if m==1:rod(tag+'刀',p+right*.35+Z*.78,p+right*.67+f*.71+Z*.07,.059,chisel)
  else:rod(tag+'刀鞘',p-right*.251+f*.14+Z*.54*lean,p-right*.38-f*.63+Z*.12*lean,.059,chisel)
 if n in (43,77,78):
  a=G-Y*3.24-.21*Z
  obj(tag+'水中白影',a-Y*.545,(.82,1.05,.009),ivory,'unit');obj(tag+'水中白影.冠',a-1.28*Y,(.41,.41,.009),ivory,20)
  if n==77:obj(tag+'水中蓝影',p+Y*1.78-Z*.139,(.43,.79,.01),blue,'unit')
 if n in (30,49):
  v=p-X*(.18 if n==30 else .26)+Y*.42+Z*(.84 if n==30 else 1.05)
  obj(tag+'掌中莲子',v,(.115,)*3,ivory,'ball');tools['莲子']=arr(v)
 if n==66:charms(p-X*.28+Y*.33+Z*.74)
 if n==67:charms(bag+.114*Z-X*.05)
 if n in [24,25,26,27,38,40,41,42,43,44,45,46,47,48,49,51,52,53,54,55,56,57,58,59,*range(60,72)]:
  b=p+right*.33+Z*.88+f*.19;v=b+f*.33-Z*.32
  if n in [24,25,63,64]:b=p+right*.31+Z*(.98 if n in [63,64] else .85)+f*.21;v=b+f*.41+.25*Z
  if n in [26,40,61,71]:
   v=S[a]-f*.48+Z*(1.5 if n==40 else .98);b=v-f*.50+Z*.18
  if n in [44,45,46,47,70]:b=p+right*.135+f*.37+1.48*Z;v=b+.49*Z+f*.15
  if n in [65,66]:b=p+right*.34+.68*Z;v=b+f*.23-.41*Z
  rod(tag+'柄',b-(v-b)*.17,v,.066,wood)
  obj(tag+'锤头',v,(.32,.199,.198),iron,'unit',atan2(f.y,f.x)-pi/2)
  if n>=61:rod(tag+'裂纹',b+(v-b)*.401,b+(v-b)*.467,.071,'3B2622')
  tools['锤头']=arr(v)
 if n>=72 and not flash:
  v=S[6]+R*.90+D*.61+Z*.104;b=v+R*.34+D*.34-Z*.065
  if n==73:b=p+f*.1+right*.27+Z*.59
  obj(tag+'落地锤头',v,(.32,.199,.198),iron,'unit',pi/4)
  rod(tag+'断柄',b,b+.32*f,.078,wood);tools.update(锤头=arr(v),断柄=arr(b))
 segment(c,k,n,n)
 hammer='右胯包内' if m<24 or 28<=m<=37 or m==39 else '右手·完好' if m<61 else '右手·裂柄' if m<=71 else '锤头在堤，拾起断柄'if m==73 else '两截留在东北折堤'
 seed='蓬中'if m<=29 else '左手'if m in (30,49)else '包内'
 if n==50:hammer='画外';seed='画外'
 layer=dict(p=arr(p),face=arr(f),height=lean,support=hold,hammer=hammer,seed=seed,talismans='叶下'if m<66 else '左手' if m==66 else '包内',down=sum(m>=d for d in dead[1:]),bridge=0 if m<87 else 1 if m==87 else 26,slot='回忆'if flash else '现在',tools=tools)
 old=copy.deepcopy(state)
 if not flash:state=copy.deepcopy(layer)
 if old!=layer and not cue:cue=item['note']
 ca=cam('CAM.%03d.'%n+key,eye,target,lens)
 mark=s.timeline_markers.new(key,frame=n);mark.camera=ca;allcams.append(ca)
 az=degrees(atan2((target-eye).x,(target-eye).y))%360;tilt=degrees(atan2(eye.z-target.z,(eye-target).xy.length))
 ca['镜号']=key;ca['落点']=hold;ca['动作']=item['note'];ca['景别']=size
 records.append(dict(shot=key,index=n,camera=ca.name,enter=old,view=layer,exit=copy.deepcopy(state),event=cue,eye=arr(eye),target=arr(target),lens=lens,az=round(az,1),tilt=round(tilt,1),size=size,fixed=stamp,contacts={'婶婶'if n==50 else '少年':hold},leaf=arr(leaf)if leaf is not None else None))
s['说明']='时间线每格一镜，1–95。总图相机单列。蓝色为少年，绿叶固定，褐叶移动，红色为锤头。倒影只标水面落区。'
s.frame_set(12);s.camera=allcams[11];bpy.context.view_layer.update()
for scr in bpy.data.screens:
 for area in scr.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.overlay.show_overlays=False;sp.shading.light='FLAT';sp.shading.color_type='OBJECT';sp.shading.background_type='WORLD'
out=root/'maze.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out))
doc=dict(layoutSha256=sha(out),geometry=stamp,anchors={k:arr(v)for k,v in anchors.items()},pillars=[arr(v)for v in pillars],shots=records,gameSource=q['source'],worldUnits='m',projection='x=(u-1024)*.05, y=(912-v)*.10',camera='36mm horizontal, north=+Y, clockwise, positive tilt=down')
dump(root/'stage.json',doc)
for i,r in enumerate(records,1):
 s.frame_set(i);bpy.context.view_layer.update()
 assert s.camera==allcams[i-1] and stamp==fingerprint(),i
 file=view/(r['shot']+'.png')
 s.render.filepath=str(file);bpy.ops.render.render(write_still=True);r['imageSha256']=sha(file)
dump(root/'calibration.json',doc);print('EXPORT OK',len(records),stamp)

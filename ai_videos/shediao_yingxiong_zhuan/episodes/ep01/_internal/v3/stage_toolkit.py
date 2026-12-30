import random
from mathutils import Matrix
def lamp(n,xyz,strength,colour,size=1,target=None,kind='AREA'):
 light=bpy.data.lights.new(n,kind);light.energy=strength;light.color=colour
 if kind=='AREA':light.size=size;light.shape='DISK'
 if kind=='POINT':light.shadow_soft_size=size
 if kind=='SUN':light.angle=.18
 obj=add(n,light,None,xyz)
 if target:obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
 return obj
def firelight(n,xyz,watts=14):
 pos=Vector(xyz)
 rod('灯脚',None,xyz,(pos.x,pos.y,pos.z+.14),.058,'A66732',.03)
 loft('油盘',None,pos,[(.13,.036,.036),(.158,.096,.096),(.17,.099,.099),(.169,.083,.083)],'A16036',24)
 o=oval('灯芯',None,tuple(pos+Vector((0,0,.206))),(.012,.014,.043),'FFBA48')
 m=mat('FFBA48');bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(1,.38,.06,1);bs.inputs['Emission Strength'].default_value=12
 lamp(n,tuple(pos+Vector((0,0,.26))),watts,(1,.461,.153),.117,None,'POINT')
def tea(P,pt,colour='807A65',soup=True):
 stem=bone('陶碗',P,pt)
 loft('釉陶',stem,(0,0,0),[(0,.04,.04),(.013,.045,.045),(.022,.054,.054),(.052,.088,.088),(.071,.104,.104),(.084,.108,.108),(.089,.104,.104),(.089,.099,.099),(.072,.097,.097),(.036,.056,.056),(.028,.004,.004)],colour,36)
 loft('碗沿',stem,(0,0,0),[(.084,.1085,.1085),(.088,.106,.106)],'493E30',36)
 if soup:rod('汤面',stem,(0,0,.065),(0,0,.07),.096,'BD995A'if soup==True else 'D7C4AE',N=36)
 return stem
def table(cx,cy,z,width=1.24,depth=.78):
 for j in [-1,1]:
  for k in [-1,1]:
   block('案足',None,(cx+j*(width/2-.11),cy+k*(depth/2-.101),z*.489),(.078,.078,z*.977),'412512')
 block('桌面',None,(cx,cy,z-.057),(width-.035,depth-.035,.063),'452D1E')
 for j in range(5):
  block('桌面',None,(cx,cy+depth*(j-2)/5,z-.017),(width,depth/5-.003,.033),'755137'if j%2 else'68442C')
def lattice(x,y,z,width,height,large=0):
 block('后墙',None,(x,y+.056,z),(width+.15,.107,height+.053),'67503A')
 block('纸窗',None,(x,y-.015,z),(width,.023,height),'E3BF87' if not large else 'A1A2A0')
 for i in range(11):
  u=x-.5*width+i*width*.1
  block('窗棂',None,(u,y-.037,z),(.026,.035,height+.021),'4E3222')
 for j in (-.49,-.365,-.276,.276,.365,.49):
  block('窗棂',None,(x,y-.047,z+height*j),(width+.071,.045,.033),'4E3222')
def branch(x,y,z,amount,seed,willow=False):
 rng=random.Random(seed);tr='382B21';lit='645038'
 for j in range(7):
  a=j*2.375
  d=rng.uniform(.7,1.55)
  cable('老干',None,[(x+.18*cos(a),y+.162*sin(a),-.1),(x+.106*cos(a),y+.115*sin(a),z*.55),(x-.19+.13*cos(a),y+.09*sin(a),z),(x-.42+.69*cos(a),y+.63*sin(a),z+.61)],.127,tr if j%2 else lit,[1.03,.76,.62,.23])
 leaves=[];faces=[];palette=[]
 for j in range(amount):
  a=j*2.3999;d=rng.uniform(1.6,3.83)
  tail=Vector((x+cos(a)*d-.27,y+sin(a)*d,z+rng.uniform(.41,1.94)))
  cable('枝杈',None,[(x-.2,y,z-.2),(x+.73*cos(a),y+.6*sin(a),z+.51),(x+d*.7*cos(a),y+d*.75*sin(a),z+.65),tail],rng.uniform(.048,.114),tr,[1,.78,.411,.065])
  for l in range(7):
   t=rng.uniform(.18,.97);w=a+(1 if l%2 else -1)*rng.uniform(.65,1.65)
   b=Vector((x+cos(a)*d*t-.15,y+sin(a)*d*t,z+.45+t*t*(tail.z-z-.45)))
   ext=b+Vector((cos(w)*rng.uniform(.4,.93),sin(w)*rng.uniform(.4,.88),rng.uniform(-.11,.72)))
   cable('小枝',None,[b,b*.3+ext*.7+Vector((0,0,.186)),ext],.026,lit,[1,.5,.083])
   if not willow:continue
   length=rng.uniform(1.4,3.66)
   for h in range(3):
    xx=rng.uniform(-.23,.29);yy=rng.uniform(-.23,.29)
    cable('柳丝',None,[ext,ext+Vector((xx*.51,yy*.91,-length*.38)),ext+Vector((xx,yy,-length))],.006,'525039',[.87,.74,.12])
    for q in range(19):
     p=rng.random();a1=p*12*pi+3*h;leaf=ext+Vector((p*xx,p*yy,-p*length))
     a2=Vector((.012*cos(a1),.012*sin(a1),0));b2=Vector((-.042*sin(a1),.042*cos(a1),-.144))
     i=len(leaves);leaves.extend([leaf,leaf+a2+b2*.28,leaf+b2,leaf-a2+b2*.28]);faces.append((i,i+1,i+2,i+3));palette.append(rng.randrange(3))
 if leaves:
  me=bpy.data.meshes.new('柳叶');me.from_pydata(leaves,[],faces)
  for h in ('535836','6F6B3D','727952'):me.materials.append(mat(h))
  me.polygons.foreach_set('material_index',palette);add('柳叶',me)
def wardrobe_stage(pl):
 # reference models remain intact. Dress this episode's working copies.
 for o in list(s.objects):
  if o.type=='LIGHT' or o.name.startswith('标志树') and pl in ('turn','road','grove') or o.name.startswith('陈设')and pl in ('bed','last','stop','deal','guo') or o.name.startswith('实景校订')and pl in ('deal','last'):
   bpy.data.objects.remove(o,do_unlink=True);continue
  if o.type!='MESH':continue
  for sl in o.material_slots:
   h=sl.material.name[:6].upper()if sl.material else ''
   if len(h)!=6 or set(h)-set('0123456789ABCDEF'):continue
   if o.name.startswith('地形'):sl.material=textile('554938'if pl in ('road','turn','raid','yard','shut','grove','market','bank')else h,'earth')
   if o.name.startswith(('室内','陈设','茅舍','楼','宅','实景校订')) and h in ('693E29','966D48','8A5435','A47B54','9E724D','352720','DAC49B','B4966B','CEB68A','AF8951','85523A','EEDCBC','DDAB5A'):
    if pl in ('snow','shut')and '瓦面'in o.name:h='B5C0C7'
    elif '瓦面' in o.name:h='5A4436'if '茅'in o.name else'4E4A46'
    elif h=='EEDCBC':h='B49E7F'
    sl.material=textile(h,'wood')
   if o.name.startswith('山系'):
    sl.material=textile('657276','stone');o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
   if o.name.startswith('近景 · 林木'):o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
 if pl in ('grove','turn','road','journey'):
  branch(.32 if pl!='journey'else -4.46,2.63,2.1,13,35,pl in ('turn','road','journey'))
 if pl in ('turn','road'):
  root=bone('岔路口路标',None,(-2.91,1.77,0))
  block('木柱',root,(0,0,.98),(.128,.125,1.96),'57412B')
  a=block('木墙',root,(.27,0,1.78),(1.1,.16,.184),'60442C');a.rotation_euler.z=.4
  b=block('木墙',root,(-.21,0,1.55),(.92,.175,.148),'715337');b.rotation_euler.z=-.55
  for k in range(31):
   x=-1.52+.119*k;y=.105*sin(k)+.08
   for a in [-1,1]:oval('蹄印',None,(x,y+.62*a,-.012),(.087,.054,.016),'3C3026')
 if pl in ('yard','snow','raid','shut'):
  # one pair of threshold lanterns and shared timber fence
  for x in (-3.6,3.6):
   for a in (-1,1):lattice(x+a*1.51,-1.186,1.35,1.13,1.42,False)
   for t in range(13):block('木墙',None,(x-.63+.105*t,-1.196,1.138),(.103,.14,2.269),'5E402C' if t%3 else '714C2E')
   for z in (.31,1.72):block('板条',None,(x,-1.275,z),(1.34,.085,.105),'3B2619')
   for j in (-.14,.14):oval('铜环',None,(x+j,-1.33,1.23),(.045,.029,.071),'A48A5B')
   lx=x+(1 if x<0 else -1)*.91
   loft('灯笼',None,(lx,-1.391,2.12),[(-.23,.087,.087),(-.16,.159,.159),(.14,.159,.159),(.23,.087,.087)],'E5A45A',24)
   lamp('门灯',(lx,-1.6,2.15),19,(1,.4,.13),.24,None,'POINT')
  for t in range(7):block('板条',None,(-.72+.245*t,-.532,.37),(.095,.075,.83+.136*sin(t)),'59402B')
  for j in (.213,.611):block('围栏',None,(0,-.572,j),(1.88,.06,.064),'685238')
  if pl=='snow':
   branch(-1.48,-1.076,2.51,9,61)
   rod('立足处',None,(-1.47,-1.14,.72),(-1.3,-1.86,.642),.137,'4F3C29',.08)
 if pl in ('bed','guo','stop','deal','shed','last'):
  if pl not in ('last','shed'):lattice(.27,2.25,1.74,3.05,1.9,pl in('bed','guo'))
  if pl in ('bed','stop'):
   cy=.74 if pl=='bed'else .84
   if pl=='stop':
    block('床架',None,(-1.08,cy,.217),(1.28,2,.428),'4E3423')
    block('被褥',None,(-1.08,cy,.456),(1.26,1.96,.08),'837365')
   for xx in (-1.34,-.22):
    for yy in (cy-.97,cy+.97):rod('木柱',None,(xx,yy,.015),(xx,yy,2.46),.038,'5C3921')
   oval('枕头',None,(-.8,cy+.57,.53),(.396,.161,.093),'CAAC91')
   for j in range(8):
    cable('帐子',None,[(-1.37+.162*j,1.72,2.48),(-1.36+.143*j,1.66,1.71),(-1.31+.156*j,1.68,.591)],.123,'897F69' if j%2 else 'ADA28C')
   if pl=='stop':
    rng=random.Random(801)
    for j in range(150):
     a=rng.uniform(.48,1.58);z=.012+rng.random()*.071;dy=rng.uniform(-.62,.5)
     rod('稻草',None,(a,dy-.76,z),(a+rng.uniform(-.21,.21),dy+.89,z),.011,rng.choice(['937A4B','9D784C','765A2C']),.004,5)
  if pl in ('deal','last','shed','guo'):
   for a in [-1,1]:
    if pl!='shed':block('坐凳',None,(a*.62,.269,.213),(.44,.4,.421),'6B4224')
   if pl!='guo':
    table(0,.06,.728,.72,1.18)
    firelight('夜灯',(-.123,.495,.731),29)
    if pl=='last':
     tea(None,(.131,.073,.732),soup=False)
    elif pl=='deal':
     for j in range(4):
      x=.016+.116*(j%2);y=.113+.092*(j//2)
      o=loft('银锭',None,(x,y,.729),[(0,.038,.023),(.044,.056,.029),(.053,.041,.027)],'BCB6A9')
      for e in [-1,1]:oval('银锭',o,(.039*e,0,.052),(.016,.028,.014),'C1BAAC')
     block('公文',None,(-.14,-.197,.738),(.231,.321,.012),'BEA77E')
   if pl=='guo':
    block('坐凳',None,(.081,.135,.21),(.425,.412,.42),'71553E')
    table(-.44,-.37,.68,.92,.5);firelight('郭家灯',(-.811,-.39,.683))
 if pl=='home':
  firelight('灯火',(-2.55,1.63,.811),16)
  # hanging spare sandals and plain coats distinguish Yang's living room
  for j in (0,1):
   for a in (-1,1):
    x=.145+.59*j+.085*a
    cord=cable('草鞋带',None,[(x-.08,2.718,2.38),(x,2.685,2.62),(x+.07,2.72,2.38)],.012,'A68955')
    oval('草鞋',None,(x,2.741,2.248),(.067,.041,.167),'8A6B40')
    for m in range(7):rod('草鞋带',None,(x-.058,2.692,2.17+m*.027),(x+.058,2.692,2.16+m*.027),.007,'A38B53')
 if pl=='pine':
  for j in range(27):
   a=2*pi*j/27;cable('鸡笼竹篾',None,[(2+.44*cos(a),.69+.44*sin(a),.03),(2+.38*cos(a),.69+.38*sin(a),.51),(2+.2*cos(a),.69+.2*sin(a),.721)],.018,'936740')

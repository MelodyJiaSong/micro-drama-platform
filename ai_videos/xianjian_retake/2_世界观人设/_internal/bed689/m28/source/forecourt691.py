"""庭前实景。保持 EP02 跑入的井位与 EP01 门内望出去的反向关系。"""
from roomlib import *
from math import hypot
from random import choice
from lodge import ENTRY,WALL
def sky(s):
 world=s.world
 if not world:world=bpy.data.worlds.new('余杭 · 春早');s.world=world
 world.use_nodes=True
 tree=world.node_tree;n=tree.nodes;l=tree.links
 output=next(o for o in n if o.type=='OUTPUT_WORLD')
 old=next(iter(output.inputs['Surface'].links),None)
 tex=n.new('ShaderNodeTexCoord');tex.location=(-1180,-240)
 dot=n.new('ShaderNodeSeparateXYZ');dot.location=(-980,-240)
 l.new(tex.outputs['Normal'],dot.inputs[0])
 rng=n.new('ShaderNodeMapRange');rng.location=(-780,-240);rng.inputs[1].default_value=-.8;rng.inputs[2].default_value=.04
 l.new(dot.outputs['Z'],rng.inputs[0])
 r=n.new('ShaderNodeValToRGB');r.location=(-530,-260)
 ramp=r.color_ramp;ramp.elements[0].color=(.47,.656,.875,1);ramp.elements[1].color=(.971,.898,.77,1)
 ramp.elements.new(.69).color=(.711,.813,.906,1)
 l.new(rng.outputs[0],r.inputs[0])
 b=n.new('ShaderNodeBackground');b.location=(-215,-240);b.inputs[1].default_value=1.749
 l.new(r.outputs[0],b.inputs['Color'])
 mix=n.new('ShaderNodeMixShader');mix.location=(63,-380)
 path=n.new('ShaderNodeLightPath');path.location=(-200,-600)
 l.new(path.outputs['Is Camera Ray'],mix.inputs[0])
 ambient=n.new('ShaderNodeBackground');ambient.location=(-240,-73)
 ambient.inputs[0].default_value=(.451,.506,.59,1);ambient.inputs[1].default_value=.594
 l.new(ambient.outputs[0],mix.inputs[1])
 l.new(b.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],output.inputs['Surface'])
 output.location=(320,-380)
def plaque(R):
 B=R.box;P=R.pin
 x=ENTRY;y=WALL-.418;z=3.101
 frame=wood('焦');gold=mat('旧泥金','C9984C',.423,.381,style='stone')
 P('客栈匾',B('横匾',x,y,z,2.34,.144,.789,wood('墨'),.024))
 for sign in (-1,1):
  B('包边',x,y-.078,z+sign*.379,2.385,.052,.066,frame,.012)
  B('包边',x+sign*1.151,y-.078,z,.064,.052,.788,wood('焦',2),.012)
  B('金线',x,y-.075,z+sign*.309,2.174,.006,.008,gold)
  B('金线',x+sign*1.086,y-.075,z,.009,.006,.628,gold)
  for k in [-1,1]:
   B('如意角',x+sign*1.032,y-.08,z+k*.275,.103,.013,.013,gold)
   B('如意角',x+sign*.98,y-.08,z+k*.292,.013,.013,.046,gold)
   R.lathe('铜钉',x+sign*1.032,y-.077,z+k*.23,[(0,.017),(.012,.016),(.017,.014)],gold,18,(pi/2,0,0))
 font=bpy.data.fonts.load('C:/Windows/Fonts/simkai.ttf')
 for i,c in enumerate('棧客'):
  data=bpy.data.curves.new('客栈题字','FONT')
  data.font=font;data.body=c;data.align_x='CENTER';data.align_y='CENTER'
  data.size=.74;data.extrude=.010;data.bevel_depth=.002;data.bevel_resolution=2
  o=R.new('匾字',data);o.location=(x+(.5 if i else -.5),y-.088,z);o.rotation_euler=(pi/2,0,0)
  bpy.context.view_layer.update();eg=bpy.context.evaluated_depsgraph_get()
  mesh=bpy.data.meshes.new_from_object(o.evaluated_get(eg))
  assert len(mesh.vertices)>78,c
  mo=R.new('匾字 · '+c,mesh);mesh.materials.append(gold)
  mo.matrix_world=o.matrix_world.copy()
  bpy.data.objects.remove(o,do_unlink=True);bpy.data.curves.remove(data)
 if not font.users:bpy.data.fonts.remove(font)
 for dx in [-1,1]:
  # Hand rubbed rings on the open inner face.
  cx=x+dx*.994;cy=-11.824
  R.lathe('门环背饰',cx,cy,1.059,[(-.012,.078),(.01,.082),(.027,.051)],R.bronze,20,(0,-pi/2*dx,0))
  R.thread('铜门环',[(cx-dx*.033,cy+.093*sin(i*pi/22),.989+.093*cos(i*pi/22))for i in range(44)],.011,R.bronze,True,True)
def stonewell(R,x,y):
 R.group('well','井栏与洗濯用具')
 rng=random.Random(326)
 rocks=[mat('井石'+str(i),k,.72,style='stone')for i,k in enumerate(('76715D','5C6056','696954','656050','827B67','535448','655E52'))]
 moss=mat('青苔','53552B',.93,style='leaf')
 water=mat('井水','18302A',.082,.18)
 for j in range(5):
  count=[15,14,15,14,10][j]
  step=2*pi/count
  for i in range(count):
   r=.885 if j<4 else .937
   r+=rng.uniform(-.013,.013); a=step*(i+.497*(j%2))+.018*j
   top=j*.173+.177+rng.uniform(-.005,.003);bottom=j*.173+.001
   v=[];f=[]
   for h in (bottom,top):
    for p in (.613+rng.uniform(-.008,.005),r):
     for k in range(5):
      phi=a+.004+k*(step-.008)/4;v.append((p*cos(phi),p*sin(phi),h))
   for k in range(4):
    f.extend([(k,k+1,k+6,k+5),(10+k,15+k,16+k,11+k),(k,k+10,k+11,k+1),(k+5,k+6,k+16,k+15)])
   f.extend([(0,5,15,10),(4,14,19,9)])
   ob=R.mesh('叠砌井砖',v,f,rng.choice(rocks),(x,y,0),b=.009)
   if i==0 and j==4:R.pin('井栏',ob)
   if j<3 and rng.random()<.64:
    R.thread('背阴苔缝',[(x+(r+.001)*cos(a+step*i/9),y+(r+.001)*sin(a+step*i/9),top+rng.uniform(-.009,.009))for i in range(10)],.012,moss,True)
 R.pin('井心',R.lathe('水面',x,y,.202,[(0,.625),(.006,.625)],water,64))
 flax=mat('旧麻绳','98784D',.836,style='rush')
 R.vessel('汲水桶',x+.284,y+.69,.866,.386,'pail',wood('暖',2))
 for i in range(3):
  pts=[(x+.284+.189*cos(t),y+.69+.189*sin(t),1.142+i*.013)for t in [j*pi/30 for j in range(60)]]
  R.thread('麻绳圈',pts,.007,flax,False,True)
 R.thread('井绳',[(x+.471,y+.69,1.149),(x+.638,y+.59,.893),(x+.678,y+.655,.873),(x+.754,y+.726,.627),(x+.848,y+.801,.033),(x+1.115,y+.541,.024)],.012,flax,True)
 for j in range(4):
  R.thread('盘绳',[(x+1.166+.28*cos(t),y+.272+.235*sin(t),.021+j*.019+.006*sin(5*t))for t in [q*pi/22 for q in range(44)]],.01,flax,True,True)
 def tub(x,y,span,h,num):
  R.lathe('洗衣盆',x,y,0,[(0,.42*span),(.91*h,.503*span),(h,.51*span),(h,.468*span),(.123*h,.365*span)],wood('柜',2),num)
  for j in range(num):
   a=j*2*pi/num
   R.rod('桶缝',(x+.422*span*cos(a),y+.422*span*sin(a),.004),(x+.512*span*cos(a),y+.512*span*sin(a),h-.003),.0026,'墨',N=5)
  for z in [.16,.79]:
   R.lathe('桶箍',x,y,h*z,[(0,(.43+.081*z)*span),(.031,(.438+.082*z)*span)],R.bronze,num)
  R.lathe('盆中水',x,y,h*.684,[(0,.434*span),(.008,.434*span)],water,num)
 for i,(dx,dy,t)in enumerate(((-1.467,.684,'85614E'),(1.435,-.222,'3C525B'))):
  tx=x+dx;ty=y+dy;tub(tx,ty,.866,.27,20)
  R.sheet('洗衣布',lambda u,v:(tx+(u-.5)*.514,ty+.18+v*.429,.171+.062*v+.123*sin(3.049*v)+.019*sin(21*u+v*3)-.17*v**6),mat('湿布'+t,t,.74,style='linen'),32,14,.008)
 R.pin('洗衣桶',R.vessel('洗衣桶',x-.522,y+1.227,.0,.526,'pail',wood('柜',2)))
 tub(11.227,-17.426,.766,.294,23)
 R.pin('东门水桶',R.vessel('院东木桶',12.688,-18.611,0,.573,'pail',wood('旧',2)))

def tree(R,x,y,radius,fall,tag,seed):
 rng=random.Random(seed);u=rng.uniform
 bark=mat('树干褐黑','513C2A',.924,style='wood',axis=2)
 leaves=[mat('春柳'+str(k),t,.604,style='leaf',glow=.15) for k,t in enumerate(['61742C','8A9639','475723','78823A','B1AB4F','A7AB52','617033'])]
 foliage=[];faces=[];ids=[];twigs=[];stem=[]
 def ends(p,q):
  t=len(twigs);l=(q-p).normalized();k=V((0,0,1)).cross(l).normalized()*.0045;v=l.cross(k)
  twigs.extend([p-k,p+k,p+v,q]);stem.extend([(t,t+1,t+3),(t+1,t+2,t+3),(t+2,t,t+3)])
 centre=V((x,y,0));root=centre+V((radius*.42,-radius*.47,1.73));heart=root+V((radius*.79,radius*.28,1.721))
 R.pin(tag,R.rod(tag,centre,root+V((0,0,.064)),radius*1.36,bark,radius*.963,22))
 R.rod('曲木',root-V((0,0,.067)),heart,radius,bark,radius*.74,19)
 for j in range(8):
  a=pi*j/4
  R.rod('根须',centre+V((.04,.01,.52)),centre+V((cos(a)*radius*2.72,sin(a)*radius*2.72,.02)),radius*.543,bark,.027,8)
 def leaf(p,a,stretch):
  w=u(.018,.033) if fall else u(.04,.087); l=w*stretch
  side=V((-sin(a),cos(a),u(-.24,.24)))*w
  along=V((cos(a),sin(a),u(-2.2,-.65)if fall else u(-.63,.37)))*l
  off=len(foliage);mid=p+.52*along
  foliage.extend((p,mid+side,mid+V((0,0,w*.58)),mid-side,p+along))
  faces.extend([(off,off+1,off+2),(off,off+2,off+3),(off+1,off+4,off+2),(off+2,off+4,off+3)])
  ids.extend([rng.randrange(len(leaves))]*4)
 for j in range(11):
  a=j*pi*.765+u(-.47,.47)
  axis=V((cos(a),sin(a),0));off=V((-sin(a),cos(a),0))
  p=heart.lerp(root,u(0,.66));v=p+axis*u(.81,1.53)+V((0,0,u(1.1,2.36)))
  R.rod('主枝',p,v,radius*u(.34,.57),bark,radius*.187,10)
  for k in range(5):
   target=v+axis*u(.54,2.845)+off*u(-1.36,1.36)+V((0,0,u(-.39,1.69)))
   mid=v.lerp(target,.518)+V((0,0,.35))
   R.rod('侧枝',v,mid,radius*.205,bark,.043,8)
   R.rod('树梢',mid,target,.045,bark,.012,7)
   for i in range(6):
    tip=target.lerp(mid,u(.01,.84))
    bend=axis*u(-.24,.64)+off*u(-.88,.88)+V((0,0,u(.35,.92)))
    if fall:
     reach=u(1.278,min(tip.z-.48,4.337))
     if -.65<tip.x+bend.x<2.68 and -18.395<tip.y+bend.y< -14.21:
      reach=min(reach,max(.21,tip.z+bend.z-2.22))
     def pos(t):return tip+bend*(1-exp(-7*t))+V((.063*sin(9*t+a),.039*sin(5*t+i),-reach*t))
     R.thread('柳梢',[pos(t/11)for t in range(12)],.0083,leaves[2],True)
     for h in range(25):
      t=(h+.25)/25;leaf(pos(t),h*2.265+a,u(3.7,5.64))
    else:
     R.rod('树梢',tip,tip+bend,.017,bark,.004,7)
     for q in range(8):
      vec=V((u(-1,1),u(-1,1),u(-.57,.57))).normalized()*u(.186,.575)
      start=tip+bend*u(.342,1.0);ends(start,start+vec)
      for ix in range(5):leaf(start+vec*(.278+.177*ix),u(0,6.28),u(2.32,3.486))
 if twigs:R.mesh('樟树末梢',twigs,stem,bark)
 o=R.mesh('垂柳' if fall else '冠叶',foliage,faces,leaves[0],smooth=True)
 for m in leaves[1:]:o.data.materials.append(m)
 for a,i in zip(o.data.polygons,ids):a.material_index=i

def drying(R):
 R.group('air','晒衣与沿街竹篱')
 B=R.box;T=R.thread
 bamboo=mat('老竹','97805D',.73,style='wood',axis=2)
 rope=mat('绑绳','645032',.85,style='rush')
 for i in range(82):
  x=13.72+U(-.039,.039);y=-13.508-i*.134;h=U(1.64,1.89)
  R.rod('竹篱立竿',(x,y,0),(x+U(-.056,.046),y,h),.058,bamboo,.053,9)
  if i%3==0:
   for z in (.441,1.414):
    T('草绳扎结',[(x+.057*cos(a),y+.074*sin(a),z+.083*sin(a+.26)) for a in [q*pi/9 for q in range(18)]],.008,rope,False,True)
 for z in [.441,1.414]:R.rod('横竹',(13.664,-13.42,z),(13.664,-24.57,z),.049,wood('暖',2),N=10)
 for x in (-3.5,1.342):
  R.rod('晒衣架',(x,-24.95,0),(x,-24.95,2.283),.049,bamboo,N=12)
  for i in (-1,1):R.rod('衣架脚',(x,-24.95+i*.54,0),(x,-24.95,.581),.038,bamboo,N=8)
 R.pin('晾衣架',R.rod('晾衣竿',(-3.86,-24.95,2.06),(1.71,-24.95,2.06),.032,bamboo,N=12))
 for i,(x,w,h,c)in enumerate([(-3.238,.762,1.18,'6C5947'),(-2.393,.77,1.384,'9C4247'),(-1.537,.479,1.115,'B1816E'),(-.893,.772,1.297,'42556A'),(.037,.628,1.162,'566570'),(.729,.468,.81,'B59C7A')]):
  m=mat('浣布'+c,c,.803,style='linen')
  def drape(a,b):
   y=-24.95+.046*sin(b*pi*1.87-2.94)+.043*sin(a*26+i)*min(1,abs(b-.5)*16)+.115*sin(4*a)*abs(b-.5)*1.75
   return (x+w*a,y,2.104-2*h*abs(b-.5)**1.08+.044*cos(a*24+i)*abs(b-.5))
  R.sheet('晾布',drape,m,44,32,.006)
 R.pin('檐下陶缸',R.vessel('大陶缸',7.331,-25.48,-.011,1.302,'jar',R.iron))
 R.vessel('小瓮',8.348,-25.479,-.009,.844,'jar',R.clay)
 R.vessel('门槛边竹筐',9.3,-25.479,-.009,.822,'pail',wood('暖'))
 # backdrop elevation across the alley, registered as set dressing
 R.group('alley','对巷与门外斜照')
 salt=mat('白泥墙','B8A282',.93,style='stone')
 for xa,xb in ((-9.7,2.405),(4.519,12.998)):
  B('对街粉墙',(xa+xb)/2,-26.771,1.681,xb-xa,.344,3.412,salt,.022)
  for i in range(3):B('墙脚砖',(xa+xb)/2,-26.596,.083+.113*i,xb-xa,.141,.119,R.C['tile'],.006)
 for x in [2.39,4.53]:B('门边木',x,-26.604,1.686,.155,.25,3.427,'柱',.011)
 B('檐下门楣',3.459,-26.617,2.638,2.295,.27,.278,'柜')
 B('楣顶粉墙',3.459,-26.725,3.05,2.139,.335,.586,salt)
 for j in range(15):
  B('对门板',2.51+.135*j,-26.654,1.226,.132,.14,2.526,'旧')
 for z in [.27,1.22,2.24]:B('门箍',3.467,-26.551,z,2.048,.162,.093,'焦')
 for x in (6.722,10.711,-.589,-6.131):
  B('对门暗窗',x,-26.563,1.779,1.64,.033,1.235,'墨')
  R.slot(x,-26.498,1.779,1.622,1.228,trans=True)
 for j in (-1,1):
  B('对巷瓦坡',1.71,-27.328+j*.889,3.566,23.937,1.953,.184,R.C['tile'],.013,(-j*.295,0,0))
  for i in range(106):
   x=-10.041+.223*i
   R.rod('檐瓦',(x,-27.327,3.96),(x,-27.327+j*1.816,3.426),.071,R.C['tile'],N=9)
 B('小脊',1.71,-27.328,3.966,24.13,.174,.226,R.C['tile'],.018)
 B('边枋',1.71,-25.552,3.228,23.78,.129,.243,'柱')
 for i in range(83):
  x=-9.766+i*.279
  B('小檐椽',x,-25.998,3.323,.089,1.09,.109,'柜',.004,(-.296,0,0))
 R.light('对街日光',(-4,-15,11),(2,-26.4,1.5),2670,(1,.818,.593),7.57)


def granite(R):
 # Narrow joints, varying thickness and staggered stones. Keep the entire entrance level.
 R.group('court','门前青石与碎砖')
 base=mat('河岸土','74644C',.902,style='stone')
 R.box('庭前灰缝',.845,-19.742,-.114,29.719,14.516,.119,base,0)
 flags=[mat('老青石'+str(i),c,.79,style='stone')for i,c in enumerate(('877967','796E5D','746C60','786E60','665E54','8D8170','877D6D','817564'))]
 for j in range(20):
  y=-12.864-j*.716
  for i in range(25):
   x=-13.51+i*1.159+.575*(j%2)
   if hypot(x+.72,y+20.731)<.64:continue
   b=R.box('青石街砖',x,y,-.057+U(-.004,.003),1.143+U(-.01,.004),.702+U(-.007,.003),.109,choice(flags),U(.007,.019),(U(-.004,.004),U(-.004,.004),U(-.008,.008)))
   if i==14 and j==1:R.pin('门前灰砖',b)
 # Residual soil, ferns and moss in joints by the wall, time worn footpath stays empty.
 grass=[mat('草叶'+str(j),c,.89,style='leaf')for j,c in enumerate(['6C6F39','4C5329','647136','546537','85854A'])]
 v=[];faces=[];ix=[]
 for i in range(1458):
  x,y=choice([(U(-9.3,11.61),U(-26.06,-25.758)),(U(12.36,13.76),U(-24.95,-13.31)),(U(-12.26,-6.463),U(-24.52,-13.461)),(U(-1.85,.36),U(-21.924,-19.514)),(U(-9.376,11.244),U(-12.923,-12.646))])
  if abs(x-3.4)<1.73 or hypot(x+.72,y+20.731)<.875:continue
  for j in range(6):
   X=x+U(-.114,.114);Y=y+U(-.117,.117)
   h=U(.032,.198)*(.423 if y>-13 else 1.)
   # The south apron of the well is the working side. Grass worn down in the footway.
   if -2<X<.83 and -22.05<Y<-21.616:Y+=.26;h*=.39
   w=.007;off=len(v);a=U(0,2*pi)
   vx=cos(a);vy=sin(a)
   v.extend([(X-w*vy,Y+w*vx,-.024),(X+w*vy,Y-w*vx,-.024),(X+.23*h*vx,Y+.23*h*vy,.59*h),(X+.69*h*vx,Y+.69*h*vy,.79*h)])
   faces.extend([(off,off+1,off+2),(off+2,off+1,off+3)]);ix.extend([choice(range(5))]*2)
 o=R.mesh('砖隙春草',v,faces,grass[0])
 for m in grass[1:]:o.data.materials.append(m)
 for a,i in zip(o.data.polygons,ix):a.material_index=i

def decorate(R):
 sky(R.scene)
 random.seed(92755)
 B=R.box
 # Keep the building in the instance's inn collection. Site and street have their own envelope.
 R.group('gate','门额 · 木匾与五金')
 plaque(R)
 for z in [2.598,3.438,5.987,6.858]:
  B('外墙挑枋',-.742,-12.728,z,26.942,.219,.147 if z!=3.438 else .276,'墨',.006)
 for x in [-5.92,-1.948,2.224,4.576,8.921,12.363]:
  B('堂前护柱',x,-12.903,3.454,.217,.225,6.914,'柜',.012)
  R.lathe('门柱青石墩',x,-12.907,.016,[(0,.234),(.079,.231),(.115,.208),(.233,.197),(.26,.202),(.302,.183)],R.C['tile'],10)
  for top in [3.312,6.797]:
   B('斗拱昂头',x,-13.032,top,.495,.423,.15,'枣',.013)
   B('栱底',x,-12.993,top-.153,.32,.278,.174,'旧',.009)
   for j in [-1,1]:
    R.rod('抱柱雀替',(x+j*.08,-12.889,top-.471),(x+j*.71,-12.889,top-.047),.084,'柜',rect=True)
 for i in range(76):
  x=-14.594+i*.369
  B('挑出椽头',x,-13.065,7.015+(.47*(abs(x+.75)/14.1)**20),.118,.724,.122,'柱',.009,(.072,0,0))
 # Contrast the narrower western side wing against the main timber inn.
 lime=mat('旧石灰墙','A89273',.912,style='stone')
 for x in [-5.957,12.209]:
  B('立面粉墙',x,-12.898,3.586,.685,.176,6.998,lime,.018)
 for x in [-11.344,-8.731]:
  B('厨廊粉墙',x,-12.899,1.661,2.112,.153,3.316,lime,.008)
 for i in range(4):
  B('山墙基座',-6.042,-12.957,.116+i*.162,1.042,.187,.15,R.C['tile'],.006)
  B('东墙基座',12.279,-12.957,.116+i*.162,.888,.187,.15,R.C['tile'],.006)
 # dark mouldings around the exterior windows define the separate bays
 for x in (-4.987,-2.36,.365,6.713,9.497,11.134):
  B('门面压条',x,-12.689,.406,1.609,.096,.473,'旧',.011)
 for z in (3.268,6.739):
  for i in range(44):
   x=-5.786+i*.421
   if z<5 and abs(x-ENTRY)<1.61:continue
   B('小挂落',x,-12.811,z-.125,.383,.132,.066,'墨',.007)
   for side in [-1,1]:
    B('小挂落',x+side*.166,-12.816,z,.048,.146,.211,'柜',.006)
 R.group('land','庭前、洗衣与巷口')
 granite(R);stonewell(R,-.72,-20.731);drying(R)
 R.group('grove','院树与垂柳')
 tree(R,-4.35,-21.241,.366,False,'西侧老樟',4538)
 tree(R,11.136,-20.272,.255,True,'东边垂柳',1678)
 tree(R,-3.784,-25.766,.195,True,'井旁垂柳',5081)
 tree(R,-2.364,-17.557,.197,True,'檐外新柳',8162)
 R.light('檐外柔光',(-7.456,-23.553,9.609),(2.754,-12.699,3.446),1948,(1,.832,.578),7.997)
 R.light('地面斜光',(17.311,-24.62,12.593),(3.443,-18.328,.14),1532,(1,.845,.623),1.455)
 for (card,id),group in R.groups.items():
  if card=='inn'and id in ('land','well','air','alley','court','grove'):
   group.name='05 · '+group.name
 landscape(R)
 R.scene['井台与晾衣架']='片中井位在大门的西南侧，入门时在画左，向街反拍时在画右。实机另记，门前石板、桶盆、土路和晾衣为两类证据合成。'


def landscape(R):
 B=R.box
 R.group('scenery','接景 · 对街树冠和巷口')
 R.cur.name='逍 · 15 借景 · 街巷和树影'
 grey=mat('老泥灰外街','8A7D68',.967,style='stone')
 dark=mat('青砖外街','5F574D',.937,style='stone')
 for u in (-1,1):
  # A short extension for shooting the forecourt obliquely. No street entry added.
  x=-14.03 if u<0 else 15.723
  B('巷口地',x+u*8.432,-16.124,-.128,17.052,24.216,.173,dark)
  B('巷口背墙',x+u*6.105,-9.94,1.34,17.424,.333,2.724,grey,.019)
  B('巷口侧墙',x+u*10.656,-19.233,1.34,.231,18.609,2.724,grey,.021)
  B('巷口压瓦',x+u*6.105,-10.061,2.714,17.484,.837,.134,R.C['tile'],.014,(.151,0,0))
  B('巷口斜瓦',x+u*10.695,-19.243,2.739,.95,18.66,.137,R.C['tile'],.013,(0,-u*.218,0))
  for k in range(7):
   xk=x+u*(.31+1.628*k)
   B('巷口墙柱',xk,-10.046,1.419,.229,.429,2.828,'柜',.01)
   B('巷柱石脚',xk,-10.127,.255,.418,.48,.54,R.C['tile'],.014)
  for i in range(88):
   xk=x+u*(i*.153-.832)
   R.rod('压瓦筒',(xk,-10.524,2.71),(xk,-9.716,2.861),.067,R.C['tile'],N=8)
 for i,(x,y,r) in enumerate([(-11.136,-16.643,.25),(-16.149,-22.64,.286),(15.518,-13.764,.278),(16.313,-21.215,.259),(-5.882,-30.919,.33),(6.146,-31.615,.27),(1.549,-30.719,.286)]):
  tree(R,x,y,r,i in [1,6],'巷尾乔木'+str(i+1),1343+100*i)
 B('照壁后景',0,-31.404,1.546,50,.383,3.469,grey,.013)
 B('照壁远瓦',0,-31.11,3.263,50,1.873,.141,dark,.013,(-.243,0,0))
 # Same sunlight direction as in the room. Sharpen ground silhouettes without blowing out the lintel.
 sun=next((a for a in R.scene.objects if a.type=='LIGHT' and a.data.type=='SUN'),None)
 if sun:
  sun.data.angle=.048;sun.data.energy=4.23;sun.data.color=(1,.838,.658)
 R.light('门前树影',(-14.1,-28.86,14.122),(-.31,-19.445,.663),22584,(1,.882,.708),.372,kind='SPOT',angle=1.07)
 R.light('井台树影',(-16.41,-22.91,12.387),(-.424,-20.331,.019),4126,(1,.85,.665),.238,kind='SPOT',angle=.636)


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
 R.pin('井沿提桶',R.vessel('汲水桶',x+.284,y+.69,.867,.386,'pail',wood('暖',2)))
 for i in range(3):
  pts=[(x+.284+.189*cos(t),y+.69+.189*sin(t),1.142+i*.013)for t in [j*pi/30 for j in range(60)]]
  R.thread('麻绳圈',pts,.007,flax,False,True)
 R.thread('井绳',[(x+.471,y+.69,1.149),(x+.638,y+.59,.893),(x+.678,y+.655,.873),(x+.754,y+.726,.627),(x+.848,y+.801,.033),(x+1.115,y+.541,.024)],.012,flax,True)
 for j in range(4):
  R.thread('盘绳',[(x+1.166+.28*cos(t),y+.272+.235*sin(t),.021+j*.019+.006*sin(5*t))for t in [q*pi/22 for q in range(44)]],.01,flax,True,True)
 def tub(x,y,span,h,num):
  obj=R.lathe('洗衣盆',x,y,-.001,[(0,.42*span),(.91*h,.503*span),(h,.51*span),(h,.468*span),(.123*h,.365*span)],wood('柜',2),num)
  if abs(x-.715)<.01:R.pin('蓝布洗衣盆',obj)
  for j in range(num):
   a=j*2*pi/num
   R.rod('桶缝',(x+.422*span*cos(a),y+.422*span*sin(a),.004),(x+.512*span*cos(a),y+.512*span*sin(a),h-.003),.0026,'墨',N=5)
  for z in [.16,.79]:
   R.lathe('桶箍',x,y,h*z,[(0,(.43+.081*z)*span),(.031,(.438+.082*z)*span)],R.bronze,num)
  R.lathe('盆中水',x,y,h*.684,[(0,.434*span),(.008,.434*span)],water,num)
 for i,(dx,dy,t)in enumerate(((-1.467,.684,'85614E'),(1.435,-.222,'3C525B'))):
  tx=x+dx;ty=y+dy;span=.863;h=.568
  tub(tx,ty,span,h,23)
  # Curved contact over the circular lip, a wet end in the water and a free hem.
  def over(u,v):
   a=(u-.5)*1.275+.026*sin(4*pi*v+.27*i)+.171
   rib=.008*sin(28*u+2*v)+.008*cos(17*u+v)
   prof=[(.0,.314,.336),(.24,.355,.523),(.33,.38,.582),(.397,.412,.585),
         (.476,.447,.581),(.54,.458,.559),(.764,.477,.367),(1,.496,.148)]
   for (r1,w,z),(r2,w2,z2)in zip(prof,prof[1:]):
    if v<=r2:
     f=(v-r1)/(r2-r1);rad=w+f*(w2-w)+rib
     height=z+(z2-z)*f+.006*cos(u*23+3*v)+(.063*sin(3.14*u)-.02)*v**7
     return tx+sin(a)*rad,ty+cos(a)*rad,height
  cloth=R.sheet('洗衣布',over,mat('湿布'+t,t,.74,style='linen'),44,45,.005)
  if i==1:R.pin('蓝灰搭布',cloth)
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
     # Keep real foliage above the practical paths and the south-facing sightlines
     # used for the existing sequence. Trim low twigs, do not disable shadows.
     end=tip+bend
     if tag=='檐外新柳':
      reach=min(reach,max(.12,end.z-(4.37 if end.x>-2.49 else 3.48)))
     if tag=='井旁垂柳'and end.x<6.716:reach=min(reach,max(.16,end.z-4.655))
     if -4.99<end.x<.24 and -41<end.y<-25:reach=min(reach,max(.16,end.z-3.94))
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
 for x in (-.706,2.136):
  for sign in (-1,1):
   R.rod('衣架脚',(x,-24.95+sign*.482,0),(x,-24.95-sign*.051,2.248),.042,bamboo,.028,11)
  for z in [2.05,2.089,2.128]:
   R.thread('竹节麻绳',[(x+.069*cos(a),-24.95+.081*sin(a),z+.014*sin(a)) for a in [q*pi/9 for q in range(18)]],.013,rope,False,True)
 R.pin('晾衣架',R.rod('晾衣竿',(-1.014,-24.95,2.06),(2.413,-24.95,2.06),.034,bamboo,N=12))
 for i,(x,w,h,c)in enumerate([(.711,1.035,1.357,'944047'),(-.363,.965,1.244,'42556A')]):
  m=mat('浣布'+c,c,.803,style='linen')
  def drape(a,b):
   y=-24.95+.056*math.tanh((b-.5)*66)+.038*sin(a*22+i)*min(1,abs(b-.5)*16)+.072*cos(4*a)*abs(b-.5)*1.75
   return (x+w*a,y,2.102-2*h*abs(b-.5)**1.08+.044*cos(a*24+i)*abs(b-.5))
  R.pin('红晒布' if i==0 else '蓝晒布',R.sheet('晾布',drape,m,48,80,.006))
 R.pin('檐下陶缸',R.vessel('大陶缸',6.562,-25.783,-.003,1.157,'jar',R.iron))
 R.vessel('小瓮',5.565,-25.966,-.003,.802,'jar',R.clay)
 R.vessel('门槛边竹筐',.964,-25.479,-.001,.534,'pail',wood('暖'))
 opposite(R)

def opposite(R):
 """EP01 340.375s. Independent cottage, not a wall. West lane bends behind it."""
 R.group('alley','对巷小宅 · 檐口、院门与通街')
 B=R.box;P=R.pin;tile=R.C['tile'];rng=random.Random(27514);U=rng.uniform
 mortar=mat('旧姜黄泥灰','B8A282',.93,style='stone')
 ochre=mat('风雨侵入的墙脚','8C775A',.971,style='stone')
 dark=mat('深凹门洞','170F0B',.83,style='wood')
 grey=mat('石巷泥墙','A9A085',.92,style='stone')
 hemp=mat('竹篱扎绳','705338',.94,style='rush')
 bamboo=mat('细篱','958457',.821,style='wood',axis=2)
 slate=[mat('巷内瓦'+str(i),k,.832,style='stone')for i,k in enumerate(('52524C','494940','615E53','484943'))]
 # The front wall stops past the washing line. The side wall runs away from the inn.
 for xa,xb in [(-.982,2.632),(4.283,6.942)]:
  part=B('对街粉墙',(xa+xb)/2,-26.777,1.685,xb-xa,.344,3.379,mortar,.016)
  if xa<0:P('巷口东侧屋角',part)
  for i in range(3):
   B('墙脚砖',(xa+xb)/2,-26.596,.058+.108*i,xb-xa,.115,.114,slate[i],.009)
  for i in range(38):
   x=U(xa+.15,xb-.15)
   B('旧粉残迹',x,-26.604,U(.323,.61),U(.036,.244),.005,U(.016,.083),ochre,.002,(0,U(-.34,.34),0))
 for x in (-.874,6.835):
  B('山墙石灰',x,-29.082,1.652,.21,4.59,3.37,mortar,.014)
  for i in range(3):B('屋脚条石',x,-29.1,.061+.119*i,.285,4.61,.119,slate[i],.007)
  R.mesh('山墙尖',[(x+v,y,z)for v in (-.105,.105)for y,z in [(-26.797,3.26),(-29.097,4.42),(-31.397,3.26)]],[(2,1,0),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],mortar)
 B('对街后墙',2.982,-31.384,1.638,7.852,.218,3.387,mortar,.012)
 B('檐下门楣',3.46,-26.617,2.755,1.955,.264,.224,'柜',.009)
 B('楣顶粉墙',3.46,-26.761,3.056,1.772,.34,.562,mortar)
 for x in (2.618,4.298):B('门边木',x,-26.586,1.461,.125,.251,2.722,'柱',.009)
 P('对门正中',B('对门深影',3.458,-26.728,1.408,1.66,.129,2.568,dark,.005))
 for s in (-1,1):
  x=3.458+s*.385
  B('对面门裙',x,-26.562,.716,.747,.119,1.077,'旧',.003)
  R.slot(x,-26.497,1.931,.739,1.299,trans=True,style='旧',name='对街门心棂')
  for h in (.236,1.144,1.253,2.574):B('闩门绦环',x,-26.466,h,.776,.068,.081,'焦',.004)
  for dx in [-.348,.348]:B('侧挺',x+dx,-26.484,1.403,.063,.063,2.466,'柜',.003)
  for i in range(3):B('拼门纹',x+(i-1)*.193,-26.499,.684,.006,.004,.842,'焦')
  R.lathe('铜门钮',3.458+s*.121,-26.411,1.171,[(0,.033),(.022,.049),(.048,.032)],R.bronze,18,(pi/2,0,0))
 for i in range(2):B('小屋踏石',3.46,-26.144-.159*i,.047+i*.112,2.178-.18*i,.733-i*.267,.121,slate[2],.014)
 for j in (-1,1):
  for i in range(31):
   x=-1.259+.282*i; height=.189*((x-2.975)/4.3)**8
   R.rod('对檐椽',(x,-29.092,4.337),(x,-29.092+j*3.053,3.239+height),.063,'柜',rect=True)
  # Mesh by continuous strips. Individual tile toes and rounded pan covers remain visible at the eave.
  for i in range(41):
   x=-1.348+i*.215
   def pos(a,b):
    return (a,-29.092+j*3.105*b,4.55-1.282*b+.171*b*b+.226*((a-2.974)/4.41)**8*(.597+.403*b))
   coords=[pos(x+u,b/12)for b in range(13)for u in (-.11,.11)]
   faces=[(2*b,2*b+1,2*b+3,2*b+2)for b in range(12)]
   if j<0:faces=[tuple(reversed(f))for f in faces]
   o=R.mesh('鱼鳞瓦坡',coords,faces,slate[(i*7)%4],smooth=True)
   o.modifiers.new('檐瓦厚度','SOLIDIFY').thickness=.119
   for h in [0,.34,.68]:
    a,b=pos(x-.098,h),pos(x-.098,min(h+.346,1.015))
    R.rod('筒瓦扣脊',a,b,.061,slate[i%3],.07,12)
   a,b=pos(x-.098,1.017),pos(x-.098,1.031)
   R.rod('灰瓦当',a,b,.075,slate[1],N=14)
  B('斑驳檐枋',2.965,-29.092+j*2.959,3.239,8.773,.113,.184,'柱',.009)
 for i in range(41):
  x=-1.41+i*.213
  B('弧形小脊',x,-29.092,4.634+.176*((x-2.974)/4.41)**8,.223,.218,.228,slate[i%4],.017)
 # Bamboo and string, left of the house seen from the hall.
 for j in range(50):
  x=6.978+j*.126;z=U(1.104,1.456)
  R.rod('小屋篱笆',(x,-26.633,-.03),(x+U(-.04,.042),-26.61,z),U(.028,.043),bamboo,N=9)
  if not j%4:R.thread('篱墙扎绳',[(x+.069*cos(a),-26.577+.091*sin(a),.954+.061*cos(a))for a in [t*pi/6 for t in range(12)]],.009,hemp,False,True)
 for h in (.291,.951):R.rod('编篱竹',(6.936,-26.551,h),(13.264,-26.551,h),.04,bamboo,N=9)
 # Looking south, the street on screen right must show sky behind the next corner.
 R.group('backlane','晒衣架西侧 · 巷道转角接景')
 P('巷口西墙',B('巷墙',-4.428,-31.364,1.268,.262,13.278,2.597,grey,.016))
 B('巷墙外伸',-9.356,-24.781,1.249,9.775,.238,2.557,grey,.015)
 for j in (-1,1):
  B('墙帽',-4.428+.203*j,-31.364,2.634,.42,13.57,.087,slate[2],.013,(0,j*.291,0))
  B('沿巷墙瓦',-9.37,-24.781+j*.22,2.658,9.825,.48,.097,slate[2],.009,(-j*.297,0,0))
 for i in range(4):
  y=-25.142-3.411*i
  B('巷墙壁柱',-4.288,y,1.352,.331,.436,2.714,grey,.019)
  B('柱脚条石',-4.262,y,.314,.437,.549,.641,slate[2],.015)
 B('巷道泥底',-2.566,-32.616,-.091,4.548,13.342,.102,ochre)
 for j in range(19):
  for i in range(5):
   x=-4.19+.786*i+.391*(j%2);y=-27.171-.589*j
   B('巷底青石',x,y,-.059+U(-.002,.001),.771,.579,.108,slate[(j+i)%4],.008,(0,0,U(-.006,.006)))
 B('后院粉墙',-.576,-35.457,1.543,.25,8.26,3.158,grey,.014)
 B('巷后小檐',-.742,-35.415,3.136,.91,8.397,.182,slate[1],.014,(0,-.177,0))
 for j in range(26):
  for side in [1,-1]:
   x=-4.106 if side==1 else -.992
   B('巷墙错缝石',x,-25.64-j*.488,.137+U(-.029,.04),.183,.48,.277,slate[(j+1)%4],.017)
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
  if abs(x-3.4)<1.73 or hypot(x+.72,y+20.731)<.875 or (y<-24 and -3.86<x<-1.57):continue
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
 tree(R,8.372,-25.787,.195,True,'井旁垂柳',5081)
 tree(R,-2.364,-17.557,.197,True,'檐外新柳',8162)
 R.light('檐外柔光',(-7.456,-23.553,9.609),(2.754,-12.699,3.446),1948,(1,.832,.578),7.997)
 R.light('地面斜光',(17.311,-24.62,12.593),(3.443,-18.328,.14),1532,(1,.845,.623),1.455)
 for (card,id),group in R.groups.items():
  if card=='inn'and id in ('land','well','air','alley','court','grove'):
   group.name='05 · '+group.name
 landscape(R)
 from courtdetail694 import dress
 dress(R)
 from alley697 import alley
 old_seed=random.getstate()
 try:alley(R)
 finally:random.setstate(old_seed)
 R.scene['井台与晾衣架']='片中井位在大门的西南侧，入门时在画左，向街反拍时在画右。实机另记，门前石板、桶盆、土路和晾衣为两类证据合成。'


def landscape(R):
 B=R.box
 R.group('scenery','接景 · 对街树冠和巷口')
 R.cur.name='逍 · 15 借景 · 街巷和树影'
 grey=mat('老泥灰外街','8A7D68',.967,style='stone')
 dark=mat('青砖外街','5F574D',.937,style='stone')
 for u in (-1,1):
  # Beyond the gate these are edge backdrops. The practical alley lies west of the small house.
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
 for i,(x,y,r) in enumerate([(-11.136,-16.643,.25),(-16.149,-22.64,.286),(15.518,-13.764,.278),(16.313,-21.215,.259),(-7.866,-31.48,.33),(8.946,-31.615,.27),(-8.22,-35.513,.256)]):
  tree(R,x,y,r,i in [1,6],'巷尾乔木'+str(i+1),1343+100*i)
 # 远巷留实洞，横街两翼交给接景组。
 B('曲巷尽头',-1.41,-39.417,-.106,26.149,6.111,.165,dark)

 # Same sunlight direction as in the room. Sharpen ground silhouettes without blowing out the lintel.
 sun=next((a for a in R.scene.objects if a.type=='LIGHT' and a.data.type=='SUN'),None)
 if sun:
  sun.data.angle=.048;sun.data.energy=4.23;sun.data.color=(1,.838,.658)
 R.light('门前树影',(-14.1,-28.86,14.122),(-.31,-19.445,.663),22584,(1,.882,.708),.372,kind='SPOT',angle=1.07)
 R.light('井台树影',(-16.41,-22.91,12.387),(-.424,-20.331,.019),4126,(1,.85,.665),.238,kind='SPOT',angle=.636)


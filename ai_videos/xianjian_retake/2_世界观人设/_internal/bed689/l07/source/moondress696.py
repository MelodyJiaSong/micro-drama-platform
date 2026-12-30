from moonlib696 import *
def medication(R):
 R.zone('pill','04 · 丹房与西甬道')
 B=R.block; y=Y(22.4)-.359;M=R.M
 R.group('pharmacy','三组药架 · 三十只白瓷瓶',True)
 for i in (-1,0,1):
  x=X(102)+i*3.1716
  for j in (0,1):
   z=1.339+j*.584
   table=B('悬挑搁板',x,y,z-.033,2.524,.327,.066,'wood',.008)
   if i==0:R.pin('上层药架' if j else '下层药架',table)
   B('板底线',x,y-.16,z-.04,2.46,.012,.008,'edge',.001)
   for d in (-1,1):
    B('托座',x+d*1.113,y+.114,z-.143,.069,.122,.169,'旧')
    R.rod('托架斜撑',(x+d*1.113,y+.146,z-.239),(x+d*1.113,y-.101,z-.086),.043,'柜',.039,rect=True)
   for k in range(-2,3):
    v=vial(R,x+k*.436,y+U(-.008,.007),z,1.31)
    v['编号']=f'{i+2}-{j+1}-{k+3}'
    if i==0 and j==0 and k==0:R.pin('白釉药瓶',v)
 if R.state=='shuiyue_cut':
  R.zone('clearwell','05 · 清泉室与东甬道')
  R.group('pharmacy','第 3 集 · 池边临时取药台',True)
  # 临时搬到北面水阶后方。左右两间的可走通道不变。
  for row in range(3):
   x=X(119.65)+(row-1)*2.63
   for j in [0,1]:
    h=1.28+j*.518
    y=Y(21.5)-.358
    B('临设药板',x,y,h-.026,2.308,.279,.052,'wood',.007)
    for t in [-1,1]:B('搁板座',x+.942*t,y+.085,h-.11,.098,.162,.171,'旧')
    for k in range(-2,3):
     v=vial(R,x+k*.431,y,h,1.182);v['片场']='EP03 · 临架'
     if row==1 and not j and not k:R.pin('接戏药瓶',v)
def side_room(R):
 R.zone('vow','06 · 榻前侧室')
 B=R.block;M=R.M
 x0=X(106.3)+.272; y1=Y(32.81)-.229
 x1=X(116.6)-.225;y0=Y(39.56)+.239
 xx=x0+1.195;yy=y1-.659
 R.group('rug','房内红毯 · 沿榻收边')
 # contour follows the bed and the narrow altar; no detached seams in front.
 start=x0+.608;foot=x0+2.483;head=y1-1.402
 points=[(start,y0),(x1,y0),(x1,y1),(foot,y1),(foot,head),(start,head)]
 def quilt(z):return [(x,y,z)for x,y in points]
 a=R.mesh('席前红毯',quilt(.012),[(0,1,2,3,4,5)],M['red'])
 a.modifiers.new('织毯底','SOLIDIFY').thickness=.011
 R.pin('红毯',a)
 for d,t in [(.026,.004),(.048,.003),(.063,.002)]:
  delta=[(1,1),(-1,1),(-1,-1),(1,-1),(1,-1),(1,-1)]
  for i in range(6):
   def pt(k):
    (x,y),(a,b)=points[k],delta[k]
    return (x+a*d,y+b*d,.014)
   R.rod('窄金线',pt(i),pt((i+1)%6),t,M['gold'],N=7)
 R.group('mat','竹席与硬枕',True)
 for n,z,w,d,h,c in [('石榻趾线',.044,2.39,1.318,.088,'base'),('青石榻',.255,2.368,1.30,.372,'cool'),('盖石',.444,2.393,1.322,.066,'base'),('竹簟',.491,2.362,1.306,.028,'muslin')]:
  ob=B(n,xx,yy,z,w,d,h,c,.011)
  if n in ('青石榻','竹簟'):R.pin(n,ob)
 for i in range(136):
  x=xx-1.15+i*2.30/135
  B('竹篾',x,yy,.505,.0154,1.217,.0028,'muslin',.0006)
 for i in range(26):
  y=yy-.604+i*1.207/25
  B('横绳',xx,y,.506,2.289,.004,.0032,'沿',.0009)
 for s in [-1,1]:
  B('竹席包边',xx,yy+.627*s,.507,2.347,.04,.009,'柜')
  B('竹席包边',xx+1.166*s,yy,.507,.024,1.276,.007,'柜')
 x=xx-.957
 R.pin('棕色硬枕',R.rod('皮枕',(x,yy-.506,.601),(x,yy+.506,.601),.094,M['cedar'],N=60))
 for s in [-1,1]:
  R.rim('枕边',x,yy+s*.502,.601,.087,.006,'沿',(pi/2,0,0))
  R.rim('枕边',x,yy+s*.507,.601,.072,.002,'柏',(pi/2,0,0))
 R.group('night','烛架与双瓶花几',True)
 z=1.669
 R.mesh('角烛架',[(x0,y1,z),(x0+.347,y1,z),(x0,y1-.347,z)],[(0,2,1)],M['cedar']).modifiers.new('板深','SOLIDIFY').thickness=.04
 B('烛架托',x0+.049,y1-.061,z-.079,.108,.107,.146,'旧')
 R.pin('角烛',candle(R,x0+.096,y1-.118,z,.172,True,23))
 tx=x0+.261;ty=yy-1.618
 R.pin('花几',B('花几面',tx,ty,.54,.518,1.748,.063,'cedar',.006))
 for s in (-1,1):
  B('几足',tx,ty+.817*s,.26,.486,.056,.52,'柜')
  B('几裙',tx+.213*s,ty,.488,.028,1.59,.049,'柜')
 for index,d in enumerate([-.342,.375]):
  y=ty+d;z=.5725
  R.pin('瓶花' if not index else '兰叶瓶',vial(R,tx,y,z,1.782,False))
  O=V((tx,y,z+.243))
  if not index:
   tip=O+V((.032,-.081,.229))
   R.thread('月季枝',[O,O+V((.015,.016,.12)),tip],.0038,M['stem'],True)
   flower(R,tip,.09,True)
   for k in range(4):
    h=.046+.031*k;off=-1 if k%2 else 1
    root=O+V((.017,-.018,h))
    def leaf(u,v):
     return root+V((.077*u,v*.081*sin(u*pi)-.028*off*sin(u*pi),.052*u*(1.5-u)+.006*sin(v*pi)))+V((0,off*.09*u,0))
    R.sheet('萼叶',leaf,M['teal'],7,4,.0008)
  else:
   for j in range(11):
    a=U(0,2*pi);L=U(.32,.58);r=U(.092,.239);k=U(0,.66)
    def orchid(s,h):
     return O+V((cos(a)*r*s**1.93-sin(a)*.023*(h-.5)*(1-s**3),sin(a)*r*s**1.93+cos(a)*.023*(h-.5)*(1-s**3),L*(s-k*s**3)-.003*sin(h*pi)))
    R.sheet('兰叶',orchid,M['stem'],14,4,.0008)
def pool(R):
 R.zone('clearwell','05 · 清泉室与东甬道')
 M=R.M;B=R.block
 R.group('pool','石池 · 北侧两级水阶',True)
 x=X(118.65);y=Y(25.797);w=3.576;d=3.079
 # The low curb is above the dressed floor. The shallow pool is lined stone.
 R.pin('石池底',B('石池底',x,y,.017,w-.23,d-.23,.033,'teal',.005))['support']='pool bed'
 for sign in (-1,1):
  for n,xx,yy,a,b in [('两岸',x+sign*(w/2-.102),y,.204,d),('入水口',x+sign*(w/4+.376-.102),y+d/2-.102,w/2-.752-.204,.204)]:
   B(n,xx,yy,.142,a,b,.284,'rim',.011)
   B('石沿线',xx,yy,.279,a+.004,b+.002,.041,'rim',.008)
 R.pin('池岸',B('前沿',x,y-d/2+.102,.142,w-.409,.204,.284,'rim',.009))
 B('唇边',x,y-d/2+.102,.279,w-.409,.207,.041,'rim',.009)
 R.group('steps','池北入水 · 可站立踏面')
 for i,h in enumerate([.109,.215,.215,.132]):
  o=B('水阶',x,y+d/2+.037-i*.338,h/2,1.502,.339,h,'rim',.009)
  o['support']='tread'
  if i==1:R.pin('水阶',o)
 R.group('water','清水、白莲与垂蕊')
 water=mat('池水','377A70',.133)
 bs=water.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Transmission Weight'].default_value=.57;bs.inputs['IOR'].default_value=1.333
 def ripples(u,v):
  a=(u-.5)*(w-.405);b=(v-.5)*(d-.406)
  return (x+a,y+b,.128+.0025*sin(36*(a+.284*b))*sin(21*b+.9)+.0029*sin(27*math.hypot(a+.57,b-.28))+.001*sin(99*a+21*b)*sin(12*b))
 R.pin('池水',R.sheet('水光',ripples,water,181,147))
 flowers=((-1.001,.413,.173,False,False),(.883,-.715,.191,False,False),(-.748,.22,.106,True,False),(-.578,.102,.097,True,False),(-1.362,-.677,.068,False,True),(1.164,.491,.067,False,True))
 for i,(dx,dy,width,isred,bud) in enumerate(flowers):
  z=.128+(.143 if bud else .013)
  o=R.rod('花茎',(x+dx-.029,y+dy+.052,.021),(x+dx,y+dy,z+.006),.0063,M['stem'])
  if i==0:R.pin('白莲',o)
  flower(R,(x+dx,y+dy,z),width,isred,bud)
  for j in range(2):
   a=U(0,6.28);r=U(.079,.143)
   ox=x+dx+cos(a)*.235;oy=y+dy+sin(a)*.235
   def pad(t,v):
    th=a+t*6.06;rho=(v+.001)*r*(1+.047*sin(11*th)+.035*cos(8*th))
    return (ox+rho*cos(th),oy+rho*sin(th),.134+v*.006*cos(4*th)+.011*v**5)
   R.sheet('浮叶',pad,M['lotusleaf'],34,6,.0011)
 R.group('mirror',('池南 · 临挂铜镜' if R.state=='shuiyue_cut' else '池北 · 铜镜'),True)
 zz=1.491;yy=Y(21.5)-.229
 sign=-1
 if R.state=='shuiyue_cut':
  x=X(116.986);yy=Y(32.5)+.227;sign=1
 R.pin('铜镜',R.rod('暗铜面',(x,yy,zz),(x,yy+sign*.041,zz),.313,M['leaf'],N=84))
 R.rim('铜扣边',x,yy+sign*.046,zz,.317,.019,'bronze',(pi/2,0,0),76,11)
 R.rim('窄边线',x,yy+sign*.052,zz,.298,.006,'leaf',(pi/2,0,0),76)

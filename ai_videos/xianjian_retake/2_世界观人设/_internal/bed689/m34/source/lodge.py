"""余杭客栈 · 连续布景。由本机四向复走和实拍空间推定。同一地点两种状态共享尺度。"""
from roomlib import *
import roomlib
from contextlib import contextmanager
# Door centre, floor and room extents / Blender world
ENTRY=3.40
WALL=-12.5
pole=-1
GUESTS={
 'west':(-10,-2.50,-.50,6,3.6,-7.59),
 'middle':(-2.50,5,-.50,6,3.6,.355),
 'sickbed':(-2,7.08,-1,6,0,1.52),
 'lower':(-14,-8,-1,6,0,-13.239),
 'annex':(-8,-2,-1,6,0,-4.15),
}
class Theatre(Room):
 def __init__(self,scene,after):
  self.scene=scene;self.after=after;self.name='客栈'
  self.cur=None;self.tag='';self.pins={};self.groups={};self.collision={};self.roots={};self.anchors={}
  self.C=color_set()
  self.china=mat('米青釉','AFB6A5',.28,style='stone');self.iron=mat('粗陶','382D25',.52,style='stone')
  self.bronze=mat('旧铜','796042',.57,.58,style='stone')
  self.paper=mat('光纸','F3DFC3',.79,style='paper',glow=.77)
  self.clay=mat('赭石花钵','905D44',.59,style='stone')
  self.tea=mat('茶液','895B28',.194)
  self.plaster=mat('暖灰灰泥','AB9D87',.93,style='stone')
  self.beam=mat('漆枋','5B342A',.75,style='wood')
  self.flag=[mat('青砖细砂'+str(i),hex,.74,style='stone') for i,hex in enumerate(('70655B','605753','635A52','68615B','666053','716455','59534E'))]
  self.floorTone=tuple('地'+i for i in 'ABCDBCAC')
 def stage(self,c):
  self.card=c
  if c not in self.roots:
   name='房间 · '+c+('.001'if self.after else '')
   root=self.scene.collection.children.get(name)
   if not root:
    root=bpy.data.collections.new(name);self.scene.collection.children.link(root)
   self.roots[c]=root;self.anchors[c]={}
  self.root=self.roots[c]
  self.group(c,'. 构架与地坪')
 def group(self,key,desc,block=False):
  code=(self.card,key)
  if code not in self.groups:
   c=bpy.data.collections.new(self.card+' · '+desc)
   self.root.children.link(c);self.groups[code]=c
  self.cur=self.groups[code];self.tag=key;self.collision[key]=block
  return self.cur
 def new(self,label,data):
  o=bpy.data.objects.new(label,data);self.cur.objects.link(o);o['part']='inn_'+self.card;o['area']=self.card
  return o
 def pin(self,tag,o):
  self.anchors[self.card][tag]=o
  return o
 def lamp(self,n,x,y,z,r=.228,power=23):
  H=self.box; C=self.C
  for k in (-1,1):H('灯榫',x+k*r*.56,y,z+r*1.45,.032,.038,r*.39,'旧')
  self.rod('灯吊线',(x,y,z+r*1.55),(x,y,z+r*2.55),.009,'焦',N=7)
  sh=mat('灯笼暖光','EEC286',.88,style='paper',glow=1.05)
  o=self.lathe(n,x,y,z,[(k*r,r*s)for k,s in [(-1.27,.67),(-1,.91),(0,1),(1,.91),(1.27,.67)]],sh,16)
  for i in range(12):
   a=i*pi/6;self.thread('笼骨',[(x+cos(a)*r*u,y+sin(a)*r*u,z+k*r)for k,u in [(-1.27,.68),(-1,.93),(0,1.01),(1,.93),(1.27,.68)]],.006,wood('柱',2),True)
  for k in [-1,1]:self.lathe('笼口',x,y,z+k*1.27*r,[(-.024,r*.78),(.027,r*.78)],wood('墨'),24)
  self.light('纸罩下光',(x,y,z-r*1.38),(x,y,z-2),power,(1,.66,.375),r*1.38)
  return o
 def tiles(self,tag,x,y,u,v,s=.60,base=0):
  nx=round((u-x)/s);ny=round((v-y)/s);dx=(u-x)/nx;dy=(v-y)/ny
  self.box(tag+'灰缝',(x+u)/2,(y+v)/2,base-.092,u-x,v-y,.15,self.C['tile'],.0)
  for j in range(ny):
   for i in range(nx):o=self.box(tag,x+dx*(i+.5),y+dy*(j+.5),base-.0225+U(-.0015,.0015),dx-.0038,dy-.0038,.045,random.choice(self.flag),.0031)
  return o
 def boards(self,n,x,y,u,v,base,vertical=False):
  self.box('木搁栅',(x+u)/2,(y+v)/2,base-.132,u-x,v-y,.176,'焦',0)
  k=max(1,round(((u-x)if vertical else(v-y))/.21));l=((u-x) if vertical else(v-y))/k
  for i in range(k):
   if vertical:o=self.box(n,x+l*(i+.5),(v+y)/2,base-.022,l-.0018,v-y,.044,random.choice(self.floorTone),.001)
   else:o=self.box(n,(x+u)/2,y+l*(i+.5),base-.022,u-x,l-.0018,.044,random.choice(self.floorTone),.001)
  return o
 def finish(self):
  self.scene.update_tag();bpy.context.view_layer.update()
  result={}
  for card,anchors in self.anchors.items():
   pins={}
   for tag,o in anchors.items():
    if o.type=='MESH':
     # Pins on cloth meshes may have been turned with the entire bed. Their
     # frame is then an affine transform (not a point on the photographed surface).
     box=[V(v)for v in o.bound_box]
     if o.location.length < .001 or any(min(v[j] for v in box)>.01 or max(v[j]for v in box)<-.01 for j in range(3)):
      center=sum(box,V((0,0,0)))/8
      before=o.matrix_world.copy()
      assert o.parent is None and not o.children and o.data.users==1,o.name
      o.data.transform(Matrix.Translation(-center))
      o.matrix_world=before@Matrix.Translation(center)
      assert max((before@v-o.matrix_world@(v-center)).length for v in box)<.0001,o.name
    pins[tag]=[o.name,*[round(v,5)for v in o.location]]
   result[card]=pins
  return result
 def slot(self,x,y,z,w=1.62,h=1.55,rot=False,trans=False,style='旧',name='窗棂'):
  def piece(n,a,b,c,d,e,f,m):
   return self.box(n,x+(b if rot else a),y+(a if rot else b),z+c,e if rot else d,d if rot else e,f,m,.002)
  if not trans:piece('透色绵纸',0,0,0,w,.009,h,self.paper)
  for a in (-w/2,0,w/2):o=piece(name,a,0,0,.072,.149,h+.04,style)
  for side in (-1,1):piece('窗槛',0,0,side*h/2,w+.11,.205,.095,style)
  for d in (-1,1):
   for i in range(1,6):piece('窗竖棂',d*i*w/12,0,0,.016,.043,h-.06,style)
  for j in range(1,11):piece('窗横棂',0,.001,h*(j/11-.5),w-.04,.04,.016,style)
  for a in (-1,1):
   for b in (-1,1):
    for k in (-1,1):
     piece('如意回折',a*w*.249,0,b*h*.319+k*.082,w*.338,.051,.017,style)
     piece('回纹格心',a*w*.249+k*w*.078,.002,b*h*.319,.019,.051,.163,style)
  return o
 def wallwin(self,lo,hi,at,z,n,rot=False,tone='墙B',bars='柜',open=False):
  dx=(hi-lo)/n
  def panel(label,x,p,w,h,m,t=.122):
   return self.box(label,at if rot else x,x if rot else at,z+p,t if rot else w,w if rot else t,h,m,.002)
  for i in range(n):
   x=lo+(i+.5)*dx
   panel('墙裙',x,.455,dx,.91,tone)
   panel('墙腰',x,3.02,dx,1.16,tone)
   if (bw:=dx-1.77)>.01:
    for sign in (-1,1):panel('窗间',x+sign*(.885+bw/4),1.675,bw/2,1.53,tone)
   if self.card=='loft' and rot and at==-10.11 and i in (1,2,3):
    for side in [-1,1]:
     panel('西廊格扇抱框',x+side*.852,1.675,.08,1.56,'朱')
     panel('西廊通横枋',x,1.675+side*.722,1.772,.1,'柱',.183)
    for ix in range(11):panel('西廊护窗',x+(ix-5)*.146,1.14,.045,.39,'红',.058)
    panel('西廊槛窗横撑',x,1.345,1.722,.08,'柜',.138)
    continue
   o=self.slot(at if rot else x,x if rot else at,z+1.675,min(dx-.03,1.77),1.54,rot,open,bars)
   for x1 in [x-dx/2,x+dx/2]:
    panel('贯柱',x1,1.8,.127,3.60,'柱',.18)
  for h in [.107,.861,2.54,3.28]:panel('槛枋',(lo+hi)/2,h,hi-lo,.109,'旧',.22)
  return o
 def grill(self,a,b,y,Z,door,width=1.21,frame='朱'):
  B=self.box
  for side,(l,r) in enumerate([(a,door-width/2-.053),(door+width/2+.053,b)]):
   n=max(1,round((r-l)/.723));step=(r-l)/n
   for i in range(n):
    x=l+(i+.5)*step
    if step<.248:
     B("抱框",x,y,Z+1.146,step,.087,2.293,"柜")
     continue
    B('红格裙板',x,y,Z+.446,step-.007,.078,.831,'红',.003)
    B('格扇绦环板',x,y,Z+.443,step-.157,.093,.582,frame,.004)
    B('扇心棉纸',x,y,Z+1.564,step-.055,.012,1.387,mat('室内旧纸','CCB48D',.86,style='paper',glow=.192))
    for sign in (-1,1):B('扇边',x+sign*(step/2-.025),y,Z+1.145,.046,.104,2.29,frame)
    for z in (.066,.867,2.207):B('抹头',x,y,Z+z,step,.126,.066,'红')
    from wards691 import fret
    fret(lambda u,v,a,h:B('如意花格',x+u,y,Z+1.547+v,a,.054,h,frame,.001),step-.077,1.299)
  B('门上杉板',(a+b)/2,y,Z+2.918,b-a,.115,1.28,'墙C')
  B('檐下槛',(a+b)/2,y,Z+2.346,b-a,.184,.136,'柜')
  B('扇顶额枋',(a+b)/2,y,Z+3.169,b-a,.217,.168,'旧',.005)
  for sign in (-1,1):
   B('门枋',door+sign*(width/2+.018),y,Z+1.174,.108,.192,2.348,'红',.005)
   for z in (.443,1.932):B('门铜包角',door+sign*(width/2+.018),y,Z+z,.116,.20,.054,self.bronze,.001)
  if self.card!='sickbed':
   for side in [-1,1]:
    x=door+side*(width/2-.112)
    for end in [-1,1]:
     u=x+end*.045;span=width/4-.014
     q=y+.086+span*.5+.011*end
     B('折门下板',u,q,Z+.448,.054,span,.778,'红',.004)
     B('折门纸',u,q,Z+1.52,.012,span,1.329,self.paper)
     for k in [-1,1]:B('扇挺',u,q+k*(span*.5-.018),Z+1.136,.059,.033,2.132,'红',.003)
     for zz in [.107,.833,2.172]:B('门边横梃',u,q,Z+zz,.068,span,.063,'旧',.004)
     fret(lambda i,j,a,h:B('折门花棂',u,q+i,Z+1.5+j,.037,a,h,'柜',.001),span-.045,1.251)
     for zz in [.422,1.781]:B('叶铰',u,q+span/2-.039,Z+zz,.069,.082,.043,self.bronze,.003)
  o=B('木门槛',door,y,Z+.022,width,.158,.044,'旧')
  return o
 def rail(self,x1,y1,x2,y2,z,top=1.02):
  v=V((x2-x1,y2-y1,0));L=v.length
  for t in (top-.03,.14,top-.179):
   o=self.rod('栏杆', (x1,y1,z+t),(x2,y2,z+t),.058,'柜',rect=True)
  for i in range(round(L/.202)):
   x,y,d=V((x1,y1,z))+v*((i+.5)/round(L/.202))
   self.box('立棂',x,y,d+top/2,.035,.035,top-.12,'旧',.001)
  posts=math.ceil(L/2.0)
  for i in range(posts+1):
   x,y,d=V((x1,y1,z))+v*i/posts
   self.box('望柱',x,y,d+.536,.106,.106,1.079,'柱',.007)
   self.lathe('柱头',x,y,d+1.063,[(0,.043),(.032,.057),(.061,.027),(.076,.013)],wood('暖'),12)
  return o

 def vessel(self,n,x,y,z,S=.2,kind='vase',m=None):
  p={
   'cup':[(0,.31),(.12,.34),(.31,.63),(.71,.82),(.84,.81),(.85,.755),(.74,.74),(.26,.39)],
   'jar':[(0,.29),(.18,.365),(.48,.445),(.68,.413),(.78,.278),(.82,.29),(.84,.299),(.857,.246),(.72,.24)],
   'vase':[(0,.228),(.103,.31),(.362,.343),(.59,.238),(.68,.118),(.918,.11),(1,.158),(.999,.132),(.82,.085),(.776,.082)],
   'pot':[(0,.31),(.07,.35),(.35,.51),(.63,.49),(.735,.27),(.81,.248),(.822,.208)],
   'pail':[(0,.41),(.92,.5),(.941,.473),(.09,.378)]}[kind]
  o=self.lathe(n,x,y,z,[(a*S,u*S)for a,u in p],m if m else self.china,28)
  if kind=='cup':self.lathe('茶水',x,y,z+.68*S,[(0,.718*S),(.004,.718*S)],self.tea,26)
  if kind=='jar':
   self.lathe('坛盖',x,y,z+.853*S,[(0,.316*S),(.071*S,.344*S),(.108*S,.26*S)],wood('旧'),24)
  if kind=='pail':
   for u in (.16,.81):self.lathe('箍',x,y,z+u*S,[(0,(.42+u*.101)*S),(.046*S,(.42+u*.101)*S)],self.bronze,24)
   for i in range(14):
    a=i*pi/7;self.rod('桶板缝',(x+cos(a)*S*.41,y+sin(a)*S*.41,z+.015),(x+cos(a)*S*.5,y+sin(a)*S*.5,z+.93*S),.0023,'焦',N=6)
  if kind=='pot':
   self.lathe('壶盖',x,y,z+.784*S,[(0,.271*S),(.069*S,.265*S),(.114*S,.061*S),(.146*S,.064*S),(.181*S,.04*S)],o.data.materials[0],26)
   self.rod('壶嘴',(x-S*.356,y,z+S*.465),(x-S*.775,y,z+S*.835),.136*S,o.data.materials[0],.082*S,16)
   if n=='乌陶提壶':
    for side in (-1,1):
     self.rod('提梁耳',(x+.386*S*side,y,z+.656*S),(x+.43*S*side,y,z+.804*S),.042*S,o.data.materials[0])
    self.thread('陶提梁',[(x+cos(t)*S*.429,y,z+.797*S+sin(t)*S*.682)for t in [j*pi/26 for j in range(27)]],.047*S,o.data.materials[0],True)
   else:self.thread('壶把',[(x+cos(t)*S*.321+S*.441,y,z+.475*S+sin(t)*S*.267)for t in [-1.94+j*3.88/24 for j in range(25)]],.061*S,o.data.materials[0],True)
  return o
 def flower(self,x,y,z,scale=1,peach=False):
  C=self.C
  palette=[mat('叶色'+str(i),hex,.709,style='leaf')for i,hex in enumerate(('4B542E','365233','606234','375132','31462D','657039','38512B'))]
  pink=mat('桃色','A44C48',.67,style='linen')
  o=self.lathe('陶盆',x,y,z,[(h*scale,r*scale) for h,r in [(0,.105),(.044,.139),(.117,.173),(.188,.162),(.216,.135),(.233,.14),(.239,.117),(.181,.109)]],self.clay,32)
  self.lathe('泥土',x,y,z+.19*scale,[(0,.112*scale),(.005,.117*scale)],C['dark'],24)
  for j in range(13):
   a=U(0,2*pi);u=V((cos(a),sin(a),0));t=V((-sin(a),cos(a),0));up=V((0,0,1))
   l,h,d=U(.061,.248),U(.14,.422),U(-.14,.18)
   def at(v):return V((x,y,z+.198*scale))+scale*(l*u*(v**1.3)+d*t*v+up*(v*h+.067*sin(v*pi)))
   self.thread('折枝',[at(v/6)for v in range(7)],.0024*scale,wood('沿'),True)
   for i in range(6):
    b=a+(-1)**i*U(.71,2.36);st=at(.26+.133*i)
    axis=V((cos(b),sin(b),U(-.66,.37)))*scale*U(.055,.119);cross=V((-sin(b),cos(b),0))*scale*.02
    self.mesh('翠叶',[st,st+axis*.4+cross,st+axis*.46+up*.011,st+axis*.4-cross,st+axis,st+axis*.773+cross*.62,st+axis*.773-cross*.62],[(0,1,2),(0,2,3),(1,5,4,2),(2,4,6,3)],random.choice(palette))
   if peach and j%3==0:
    for petal in range(5):
     b=petal*2*pi/5;u1=V((cos(b),sin(b),0))*.057*scale;u2=V((-sin(b),cos(b),0))*.018*scale
     self.mesh('粉花',[at(1),at(1)+.75*u1+u2+up*.021,at(1)+u1+up*.035,at(1)+.77*u1-u2+up*.022],[(0,1,2,3)],pink)
  return o
 def worktable(self,x,y,z,a=1.46,b=1.14,h=.81,m='柜'):
  B=self.box
  o=B('桌面',x,y,z+h-.052,a,b,.104,m,.01)
  for i in (-1,1):
   for j in (-1,1):
    u=x+i*(a*.5-.105);v=y+j*(b*.5-.105)
    B('桌脚',u,v,z+(h-.103)*.5,.082,.082,h-.103,'柜',.005)
    B('桌足',u,v,z+.048,.094,.094,.086,'柱',.006)
   for h1 in [h-.164,h-.226]:
    B('牙板',x,y+i*(b*.5-.111),z+h1,a-.25,.062,.058,'沿'if h1<h-.19 else '柜',.003)
    B('耳枋',x+i*(a*.5-.11),y,z+h1,.066,b-.248,.058,'柜',.003)
   B('横枨',x+i*(a*.5-.108),y,z+.205,.053,b-.225,.049,'柜')
  return o
 def bench(self,x,y,z,angle=0,L=1.30,chair=False,fallen=False):
  B=self.box
  start=set(self.cur.objects.keys());D=.374 if chair else .285
  p=B('座面',x,y,z+.43,L,D,.061,'暖',.008)
  for i in (-1,1):
   for j in (-1,1):
    X=x+i*(L*.5-.068);Y=y+j*(D*.5-.052)
    h=.926 if chair and j==1 else .415
    B('座脚',X,Y,z+h/2,.055,.055,h,'柜',.003)
   for h in [.16,.371]:B('凳枨',x,y+i*(D*.5-.052),z+h,L-.1,.043,.042,'旧',.002)
   B('椅侧',X,y,z+.288,.045,D-.039,.056,'柜',.002)
  if chair:
   for i in [-1,0,1]:B('椅棂',x+i*.08,y+D*.5-.05,z+.689,.032,.027,.40,'柜')
   B('椅背',x,y+D*.5-.05,z+.942,L+.04,.069,.088,'暖',.01)
  if angle or fallen:
   O=V((x,y,z));F=Matrix.Rotation(angle,4,'Z')
   if fallen:F=F@Matrix.Translation((0,D*.5, D*.5))@Matrix.Rotation(pi/2,4,'X')
   bpy.context.view_layer.update()
   for k in set(self.cur.objects.keys())-start:
    obj=self.cur.objects[k];obj.matrix_world=Matrix.Translation(O)@F@Matrix.Translation(-O)@obj.matrix_world
  return p
 def cabinet(self,x,y,z,a=.94,b=.504,h=1.05,side=False):
  B=self.box
  def box(n,dx,dy,h0,u,v,t,k):
   return B(n,x+(-dy if side else dx),y+(dx if side else dy),z+h0,v if side else u,u if side else v,t,k,.004)
  for i in (-1,1):
   for j in (-1,1):box('柜腿',i*(a*.5-.056),j*(b*.5-.054),.076,.067,.066,.152,'旧')
  o=box('屉柜',0,0,(h+.073)*.5,a-.05,b-.02,h-.15,'柜')
  box('柜额',0,0,h-.033,a,b,.066,'沿')
  for j in range(3):
   h0=.126+(h-.219)*(j+.51)/3
   box('抽屉芯',0,-b*.5,h0,a-.127,.043,(h-.218)/3-.021,'暖')
   for i in (-1,1):
    X=x+(b*.5+.053 if side else i*a*.201)
    Y=y+(i*a*.201 if side else -b*.5-.056)
    self.thread('铜环',[(X+(0 if side else cos(t)*.034),Y+(cos(t)*.034 if side else 0),z+h0+.031*sin(t))for t in [n*pi/8 for n in range(16)]],.0056,self.bronze,False,True)
    box('铜扣',i*a*.201,-b*.5-.036,h0+.035,.039,.054,.037,self.bronze)
  return o

 def canopy(self,x,y,z,theme):
  B=self.box
  rose=mat('赭红素纱','A66E5C' if theme!='sickbed' else 'C9A780',.86,style='linen')
  hemp=mat('褪色茶白','CDBCA3',.90,style='linen')
  rust=mat('姜黄提花','B78C5D',.832,style='linen')
  indigo=mat('蓝棉被','596571',.75,style='linen')
  if theme in ('middle','west'):
   rose=mat('中厢粉纱','C58E84',.806,style='linen') if theme=='middle' else mat('西厢绛红纱','A95A4C',.807,style='linen')
   hemp=mat('厢房旧棕布套','795038',.862,style='linen')
  if theme=='lower':
   rose=mat('下房旧蓝布','30435A',.883,style='linen')
   indigo=mat('下房原色絮被','CCBCA7',.822,style='linen')
  elif theme=='annex':
   rose=mat('厢房米麻帐','D7C6AA',.891,style='linen')
  for i in (-1,1):
   for j in (-1,1):
    B('床柱',x+i*1.067,y+j*.718,z+1.17,.106,.099,2.343,'柱',.012)
    B('床屉包脚',x+i*1.067,y+j*.718,z+.149,.137,.137,.28,'柜',.012)
   B('床围牙',x,y+i*.723,z+.372,2.117,.075,.147,'柜',.004)
   B('床额枋',x,y+i*.718,z+2.189,2.132,.078,.176,'柜',.006)
   B('床侧板',x+i*1.064,y,z+.591,.069,1.372,.498,'柜',.006)
   B('床角围',x+i*1.033,y,z+.864,.096,1.399,.067,'暖',.009)
   B('帐架',x+i*1.071,y,z+2.211,.087,1.39,.1,'柜',.004)
  base=B('帐榻',x,y,z+.479,2.178,1.51,.102,'柜',.011)
  B('床褥',x,y,z+.568,2.08,1.349,.104,mat('褥布','C8AF93',.86,style='linen'),.046)
  B('苇席',x,y,z+.62,2.071,1.324,.021,rust,.005)
  B('帐顶',x,y,z+2.34,2.302,1.626,.079,'旧',.014)
  B('床背',x,y+.731,z+(.682 if theme=='sickbed'else 1.233),2.1,.057,.701 if theme=='sickbed'else 1.807,'墙B')
  for dx in (-1,1):
   def wing(u,v):
    width=.283+.255*v**3+.077*(.83-v)**2-.121*exp(-54*(v-.376)**2)
    if theme in ('west','middle','annex','lower'):
     width=.161+.09*(1-v)**3+.832*max(0,(v-.312)/.688)**1.479-.053*exp(-75*(v-.322)**2)
    f=5.5 if theme!='sickbed'else 12
    return (x+dx*(1.058-u*width),y-.753+.015*cos(f*pi*u)-.056*sin(pi*v),z+.596+1.606*v+.017*(1-v)*sin(f*pi*u))
   self.sheet('掖起的帐幔',wing,rose,54,29,.011)
   def side(u,v):return (x+dx*(1.028+.031*sin(u*pi*26)),y-.672+1.38*u,z+.71+1.455*v)
   self.sheet('两侧幔纱',side,rose,70,14,.004)
   self.thread('帐带',[V(wing(u/25,.356))+V((0,-.014,0))for u in range(26)],.021,rust,True)
  def top(u,v):return x-1.081+2.162*u,y-.826+.017*sin(u*52*pi),z+2.206-(1-v)*((.183+.006*sin(u*34))if theme=='sickbed'else(.138+.011*sin(2*pi*u)**2))
  self.pin('帐幔',self.sheet('纱幔额边',top,rose,164,7,.012))
  if theme!='sickbed':self.thread('帐沿缀带',[top(i/164,0)for i in range(165)],.012,rust,True)
  for i in range(0 if theme=='sickbed'else 24):B('床雕花齿',x-1.0+i*.087,y-.787,z+2.233,.043,.023,.063,'暖',.009)
  if theme=='sickbed':
   from restform691 import bolster
   bolster(self,x,y,z)
  else:
   px=x+.692
   def pillow(a,b):
    t=a*pi*2;r=.112*(1+.021*sin(5*t)+.048*cos(13*b))
    return px+cos(t)*r,y-.433+b*.852,z+.739+sin(t)*r*.92
   self.sheet('床头圆枕',pillow,hemp,48,26,.005)
   for b in [0,1]:
    self.thread('枕缘',[pillow(i/48,b)for i in range(48)],.006,rust,True,True)
    self.rod('枕芯',(px,y-.435+.852*b,z+.739),(px,y-.43+.852*b,z+.739),.104,hemp,N=26)
  def quilt(u,v):
   if theme=='sickbed':
    # A draped quilt with the folded border near the pillow; keep the bed centred.
    r=abs(v-.51)
    seam=.006*cos(35*v+7*u)*exp(-5*r)
    crinkle=.0042*sin(26*u+9*v+sin(18*v))+.0031*cos(31*v-7*u)
    crease=.017*exp(-237*(u-.232-.194*v)**2)-.012*exp(-262*(u-.252-.201*v)**2)
    contour=.029*sin(pi*v)+.035*exp(-114*(u-.043)**2)-.127*exp(-v*26)
    return (x-.368+u*1.376+.016*sin(v*8+u*2),y-.701+v*1.372,z+.723+seam+crinkle+crease+contour)
   return (x-1.01+u*1.32+.024*sin(v*14+u*3),y-.702+v*1.285,z+.734+.018*cos(u*24+v*5)+.021*sin(29*v)*sin(8*u+v)+.047*u**7-.121*exp(-v*23))
  self.sheet('锦被',quilt,(indigo if theme!='west' else mat('西厢朱衾','843729',.798,style='linen')) if theme!='sickbed'else mat('旧绛被','7E3027',.764,style='linen'),92,61,.096)
  self.thread('衾边',[quilt(i/70,.01)for i in range(71)],.011,rust,True)
  self.thread('衾脚',[quilt(.001 if theme=='sickbed' else .999,i/70)for i in range(71)],.008,hemp,True)
  if theme=='sickbed':
   self.sheet('衾口杏色封边',lambda u,v:V(quilt(.064*u,v))+V((0,0,.005)),hemp,7,84,.004)
  return base
 def guest(self,card):
  self.stage(card)
  x,X,y,Y,z,d=GUESTS[card];B=self.box;P=self.pin;W=X-x;L=Y-y;C=self.C
  color='墙A'
  # Outer walls are shared. On the north side each room has its own pair of windows.
  if card=='sickbed':
   P('地砖',self.tiles('房中灰砖',x,y,X,Y,.58))
  else:P('地板',self.boards('枞木',x,y,X,Y,z))
  if card!='middle':
   B('西墙',(x-.027), (y+Y)/2,z+1.8,.113,L,3.6,color)
  if card=='middle':
   B('隔墙',x,(y+Y)/2,z+1.8,.132,L,3.6,'墙B')
   # Separate lining covers the seam between the eaves and the east room boards.
   for i in range(26):
    B('中厢东壁衬板',X-.062,y+(i+.5)*L/26,z+1.79,.039,L/26+.001,3.575,'墙'+('C' if i%3 else 'B'),.001)
  if card in ['sickbed','middle']:pass # walls of store and east bedroom form the other side
  # Two groups of northern window bays
  if card=='sickbed':
   from wards691 import back_window
   back_window(self)
  elif card=='west':
   from vista695 import west_wall
   west_wall(self)
  else:P('窗格',self.wallwin(x,X,Y,z,3 if W>6.2 else 2))
  P('房门',self.grill(x,X,y,z,d,1.086 if card=='lower'else 1.286))
  for a in [x+.113,X-.13]:
   for b in (y+.113,Y-.17):B('角柱',a,b,z+1.769,.168,.165,3.538,'柱',.006)
  for t in [.101,2.62,3.236]:
   for a in [x+.08,X-.08]:B('壁枋',a,(y+Y)/2,z+t,.145,L,.11,'柜')
  for j in range(1,6):
   u=x+W*j/6
   B('顶檩',u,(y+Y)/2,z+3.302,.118,L,.211,'旧')
  for j in range(12):B('顶板',x+W*(j+.5)/12,(y+Y)/2,z+3.507,W/12-.009,L,.101,'墙B')
  if card=='west':
   for j in range(2):
    B('西窗间柱',x+.09,1.83+j*2.23,z+1.76,.166,.174,3.45,'柱')
  self.group('bedroom','帐床与左右陈设')
  top=card in ('west','middle')
  # Beds run along the far north wall. The shelf and pot are on the western end.
  cy=Y-.993
  bx=X-(2.095 if top or card=='sickbed' else 1.67)
  if card=='sickbed':
   bx,cy=6.049,4.604
   before=set(self.cur.objects[:]);P('帐床',self.canopy(bx,cy,z,card))
   bpy.context.view_layer.update()
   rt=Matrix.Translation((bx,cy,z))@Matrix.Rotation(-pi/2,4,'Z')@Matrix.Translation((-bx,-cy,-z))
   for obj in set(self.cur.objects[:])-before:obj.matrix_world=rt@obj.matrix_world
  else:P('帐床',self.canopy(bx,cy,z,card))
  sx=bx-(1.452 if card=='sickbed'else 1.625)
  if top:
   if card=='west':
    from vista695 import north_press,palm
    P('西北抽屉柜',self.cabinet(-9.137,5.741,z,1.313,.341,.944))
    P('柜上花盆',self.flower(-8.689,5.734,z+.944,.829))
    for i,h in enumerate((.293,.206)):
     self.vessel('客房茶罐',-9.559+.278*i,5.743,z+.944,h,'jar',self.clay if i else self.iron)
    from wards691 import bookshelf
    for i,py in enumerate([y+.738,Y-1.886]):
     P(('门边书架','后书架')[i],bookshelf(self,x+.396,py,z,1.161 if not i else 1.045,1.72))
   else:
    P('西北抽屉柜',self.cabinet(x+.414,Y-.568,z,.827,.618,1.109,True))
    P('柜上花盆',self.flower(x+.41,Y-.568,z+1.109,.78))
    P('近门屉柜',self.cabinet(x+.412,y+.755,z,1.026,.607,1.09,True))
    self.flower(x+.445,y+.785,z+1.09,.82)
  else:
   P('抽屉柜',self.cabinet(sx,Y-.523,z,.886,.703,1.088))
   P('床边花盆',self.flower(sx+.023,Y-.58,z+1.088,.80))
   if card=='sickbed':
    from fittings693 import press
    P('西北两格架',press(self,x+.318,Y-.826,z,1.149,1.627,2))
    P('近门四格架',press(self,x+.318,y+1.432,z,2.312,1.627,4))
   else:P('壁柜',self.cabinet(x+.399,Y-.87,z,1.14,.578,1.038,True))
  # Two uncharted guest rooms are film extensions. Reuse the old wardrobe cues only here.
  if card in ('lower','annex'):
   k=1 if card=='lower' else -1
   vx=x if k>0 else X
   u=vx+.167*k; v=y+(2.629 if k>0 else 1.472)
   for a in (-.368,.368):
    self.rod('巾架壁钉',(vx+.037*k,v+a,1.652),(u,v+a,1.773),.027,'暖')
   P('棉巾杆',self.rod('巾架',(u,v-.412,1.773),(u,v+.412,1.773),.022,'柜'))
   def washcloth(a,b):
    t=pi*max(0,min(1,(b-.375)*5.));j=.031+.007*cos(a*16*pi)
    return u-k*j*cos(t)+.009*sin(9*b+a*11)*k,v-.213+.388*a+.006*cos(b*21),1.775+j*sin(t)-1.484*max(.375-b,b-.575,0)+.003*sin(31*a)
   P('挂巾',self.sheet('旧麻面巾',washcloth,mat('洗旧麻巾','CCBEA6',.851,style='linen'),52,48,.005))
   if card=='annex':
    wu=X-.419
    for j in range(4):
     a=(j+.5)*pi/2
     self.rod('面架支脚',(wu+.317*cos(a),v+.317*sin(a),.002),(wu+.275*cos(a),v+.275*sin(a),.806),.027,'柱')
    P('木面架',self.lathe('面架框',wu,v,.732,[(0,.31),(.053,.308),(.053,.264),(.002,.264)],wood('暖')))
    self.lathe('面架下盘',wu,v,.193,[(0,.309),(.022,.309),(.023,.001)],wood('旧'))
    P('铜盆',self.lathe('熟铜面盆',wu,v,.674,[(0,.003),(.006,.161),(.106,.278),(.168,.316),(.174,.321),(.18,.319),(.179,.304),(.113,.268),(.019,.162),(.019,.001)],self.bronze))
   else:
    pu=x+.136;pv=v+.837
    self.rod('挂笠钉',(x+.038,pv,1.986),(x+.287,pv,1.986),.012,'柜')
    for j in range(28):
     a=j*pi/14
     self.rod('笠筋',(pu,pv+.358*cos(a),1.664+.358*sin(a)),(pu+.194,pv,1.664),.009,'暖')
    straw=mat('晒黄竹篾','C49B64',.831,style='linen')
    for j in range(1,27):
     r=.36*j/26
     edge=self.thread('篾编圈',[(pu+.194*(1-r/.36)+.002*cos(i*pi+j*pi),pv+r*cos(i*pi/28),1.664+r*sin(i*pi/28))for i in range(56)],.0074,straw,True,True)
     if j==26:P('竹笠',edge)
  if top:
   from fittings693 import wallart
   wallart(self,card,x,y,z)
  if card=='west':
   P('床头双开立柜',north_press(self,x+2.942,Y-.427,z))
   P('地上棕竹',palm(self,x+1.797,Y-.413,z))
  if card=='sickbed':
   P('床前灯架',self.rod('木灯柱',(bx-1.068,cy+.304,.085),(bx-1.068,cy+.304,.284),.043,'暖'))
   self.lathe('灯座',bx-1.068,cy+.304,.006,[(0,.187),(.05,.179),(.112,.105)],wood('柜'))
   profile=[(0,.095),(.018,.129),(.063,.144),(.16,.149),(.242,.139),(.282,.113),(.296,.087)]
   self.lathe('纱罩',bx-1.068,cy+.304,.148,profile,mat('素绢灯纱','E5AD6B',.76,style='paper',glow=1.243))
   for k in range(10):
    t=k*pi/5
    self.thread('蒙绢竹骨',[(bx-1.068+cos(t)*r,cy+.304+sin(t)*r,.148+h) for h,r in profile],.004,wood('柜'),True)
   for h in [.134,.444]:self.lathe('灯盏木圈',bx-1.068,cy+.304,h,[(0,.115),(.021,.12)],wood('墨'))
   self.light('灯影',(bx-1.191,cy+.18,.27),(bx-.629,cy+.342,.11),4.6,(1,.537,.267),.091,kind='POINT')
  self.group('supper','桌椅与盏')
  tx,ty=(x+.570*W,y+.428*L) if top else ((X-2.12,y+2.69) if card=='sickbed'else (x+W*.551,y+2.385))
  # Give the three seats on the west guest-room table the walkable perimeter
  # seen in the game. Preserve the wall axis and separate all three chairs.
  if card=='west':ty-=.429
  P('桌面',self.worktable(tx,ty,z,1.323,1.105 if card=='west' else 1.216))
  if card=='sickbed':
   P('木椅',self.bench(tx-1.406,ty+.475,z,pi/2,.481,True))
   self.vessel('粗陶执壶',tx+.072,ty+.111,z+.810,.265,'pot',self.clay)
   self.vessel('药盏',tx-.25,ty+.073,z+.810,.097,'cup')
  else:
   if card!='middle':P('西椅',self.bench(tx-1.493 if card=='west' else tx-.965,ty+.231 if card=='west' else ty,z,pi/2,.481,True))
   if card=='west':P('北椅',self.bench(tx-.259,ty+1.292,z,0,.481,True))
   P('木椅',self.bench(tx-(.203 if card=='annex' else 0),ty-(1.255 if card=='west'else .961),z,pi,.481,True))
   if card=='middle':P('东椅',self.bench(tx+.991,ty,z,-pi/2,.481,True))
   P('白瓷壶',self.vessel('白瓷壶',tx+.08,ty+.126,z+.81,.21,'pot'))
   for dx,dy in [(-.234,.121),(.216,-.16),(-.217,-.258)]:self.vessel('茶盅',tx+dx,ty+dy,z+.81,.077,'cup')
   if card=='west':
    self.vessel('小花瓶',tx+.309,ty+.406,z+.81,.211)
    for j in [-1,0,1]:
     self.rod('花枝',(tx+.309,ty+.406,z+1),(tx+.309+j*.102,ty+.401,z+1.267+.043*cos(j*3)),.004,'焦')
     for i in range(4):
      a=i*pi*.5;self.rod('花瓣',(tx+.309+j*.102,ty+.401,z+1.267+.043*cos(j*3)),(tx+.309+j*.102+cos(a)*.036,ty+.401+sin(a)*.02,z+1.292+.043*cos(j*3)),.011,self.C['ceramic'])
  if card=='sickbed':
   from inn_finish692 import pendant
   P('竹灯',pendant(self,x+W*.482,2.946,z+2.718))
  else:P('竹灯',self.lamp('挂灯',x+W*.482,2.946,z+2.718,.207))
  self.light('窗前软光',(x+.456*W,5.557,z+2.427),(x+.476*W,.408,z+.434),195,(1,.877,.716),2.574,1.132)
  self.light('近门回光',(d,y+.811,z+2.661),(tx,ty+.848,z+1.131),84,(1,.935,.844),1.314)
  self.light('床头回光',(X-1.648,2.96,z+2.56),(bx,cy,z+.642),45,(1,.863,.708),1.181)

 def loft(self):
  self.stage('loft');P=self.pin;B=self.box
  P('北廊地板',self.boards('北廊',-10.1,-2,5,-.5,3.6))
  P('西廊地板',self.boards('西廊',-10.1,-12.5,-8.25,-2,3.6,True))
  # West wing has a small returning mezzanine. Its timber lining keeps the kitchen and prop storeroom separate.
  self.boards('西阁',-14,-12.5,-10.1,6,3.6)
  self.boards('廊侧',-10.1,-.5,-10,6,3.6)
  P('廊下格窗',self.wallwin(-12.5,6,-10.11,3.6,9,True,'墙A','红'))
  P('扶手',self.rail(-8.249,-1.803,4.992,-1.803,3.6))
  self.rail(-8.25,-12.3,-8.25,-3.62,3.6)
  for j in range(11):B('廊檐檩',-9.54+1.391*j,-1.21,6.735,.132,1.58,.23,'柱')
  for j in range(7):B('西廊檩',-9.211,-2.295-j*1.556,6.82,1.92,.154,.21,'旧')
  B('廊道顶板',-2.525,-1.228,7.057,15.16,1.624,.17,'旧')
  B('西廊顶板',-9.223,-7.209,7.057,1.97,10.61,.17,'柜')
  for x in [-8.143,-5.122,-1.956,2.223,4.955]:
   B('老杉转柱',x,-1.907,5.362,.137,.145,3.511,'柱',.009)
   for sign in [-1,1]:
    self.rod('倒挂雀替',(x,-1.907,6.406),(x+sign*.536,-1.907,6.92),.075,'旧',rect=True)
  for y in [-4.011,-6.98,-9.916,-12.158]:
   B('西廊转柱',-8.311,y,5.376,.141,.161,3.54,'柱',.009)
  # Shade the exposed edges of the gallery in relief.
  P('边梁',B('北廊边梁',1.25,-1.961,3.477,22.54,.127,.298,'暖',.006))
  for h in [3.352,3.579]:
   B('水磨栏脚',1.25,-2.018,h,22.52,.054,.039,'墨',.005)
  B('北廊挂枋',1.25,-1.924,6.89,22.539,.187,.25,'柜',.006)
  B('西廊挂枋',-8.25,-7.271,6.89,.142,10.529,.25,'柜',.006)
  P('东端花盆',self.flower(12.044,-1.166,3.6,1.29,True))
  P('南端花盆',self.flower(-9.087,-12.091,3.6,1.263))
  self.lamp('回廊灯',-6.062,-1.292,6.481,.183,20)
  self.lamp('回廊灯',2.639,-1.232,6.438,.2,22)
  self.light('红扇反光',(-2.22,-2.731,6.187),(-2.32,-.487,4.41),247,(1,.886,.803),5.22,1.61)
  self.light('楼上反光',(3.466,-2.681,6.106),(2.957,-.618,4.712),273,(1,.865,.804),5.48,1.65)
  self.light('转角天光',(-8.73,-3.071,6.28),(-8.84,-1.12,4.27),161,(1,.912,.82),2.471)
  self.light('廊外日光',(-8.69,-10.7,6.291),(-8.571,-6.26,4.271),245,(1,.863,.779),3.61,1.37)
  P('廊端木柱',B('转角榫柱',-8.291,-3.688,5.338,.176,.176,3.541,'旧'))
  P('转角地槛',B('楼梯上槛',-8.30,-2.814,3.6,.12,1.561,.029,'柜'))
 def staircase(self):
  self.group('stairs','楼梯 · 西上东下')
  B=self.box;P=self.pin
  a,b=-1.45,-8.25;yc=-2.835;half=.783
  # Stair pitch, width and handrail are continuous up to the west landing.
  for i in range(20):
   h=(i+1)*.18;x=a-(i+.5)*.34
   o=B('老榆踏步',x,yc,h-.04,.349,1.565,.08,'暖',.006)
   B('踏鼻',x+.158,yc,h-.026,.047,1.582,.053,'沿',.006)
   B('踢面',x+.134,yc,h-.136,.058,1.539,.132,'旧',.003)
   if i in (0,19):P('梯脚'if not i else '梯口',o)
   for sign in [-1,1]:
    yy=yc+sign*(half-.036)
    if not i%2:B('楼梯立栏',x,yy,h+.478,.062,.062,.984,'柜',.003)
  for sign in [-1,1]:
   yy=yc+sign*(half-.039)
   P('木梯扶手'+str(sign),self.rod('净手扶栏',(a,yy,.996),(b,yy,4.596),.09,'沿',rect=True))
   self.rod('侧边骨',(a,yy,-.021),(b,yy,3.524),.167,'柜',rect=True)
   B('梯口抱柱',a-.024,yy,.592,.119,.131,1.184,'柱',.011)
   self.lathe('荷叶柱头',a-.024,yy,1.162,[(0,.058),(.024,.085),(.084,.039),(.115,.021)],wood('暖'),20)
  for i in range(20):
   x=a-(i+.5)*.34;h=.18*i
   if x<-6:continue
   for j in range(2):B('梯下板',x+(j-.5)*.17,yc-half+.02,max(.032,h*.5),.168,.075,max(.062,h),'墙A')
  B('西檐支撑',-6.04,-3.801,1.636,.216,.201,3.274,'柱',.006)
  B('梯边承枋',-8.072,-3.801,3.266,4.298,.23,.235,'墙B',.006)
  P('梯下花盆',self.flower(-4.782,-3.976,0,1.138))
  P('梯下器皿',self.vessel('储水瓮',-3.536,-4.083,0,.64,'pail',wood('暖',2)))
  B('箍边木箱',-5.396,-5.334,.395,.827,.737,.784,'暖')
  for t in (.034,.67,.752):B('木箱边',-5.396,-5.334,t,.881,.789,.062,'柜')
 def hall(self):
  B=self.box;P=self.pin;C=self.C
  self.stage('hall')
  P('石砖地坪',self.tiles('大堂石板',-6,-12.5,12.5,-2.0))
  self.tiles('廊下石板',-6,-2.0,7.08,-1)
  self.staircase()
  self.group('front','庭门与格窗')
  P('东窗格',self.wallwin(-12.5,-1,12.464,0,6,True,'墙A'))
  self.wallwin(-12.5,-1.978,12.464,3.6,5,True,'墙A')
  P('南格窗',self.wallwin(-6,ENTRY-1.14,WALL,0,4))
  self.wallwin(ENTRY+1.14,12.504,WALL,0,4)
  self.wallwin(-14,12.50,WALL,3.6,12)
  B('大门上板',ENTRY,WALL,3.081,2.268,.163,1.042,'柜')
  B('大门额枋',ENTRY,WALL,2.619,2.338,.21,.193,'柱')
  for j in [-1,1]:
   P('门前柱'+str(j),B('前柱',ENTRY+j*1.14,WALL-.18,3.54,.234,.35,7.08,'柱',.007))
   # Open folded leaves against the inner jamb
   X=ENTRY+j*1.081
   for t in range(6):
    B('堂门直板',X,WALL+.057+.157*t+.078,1.277,.088,.155,2.478,['旧','柜','柱','柜','旧','柜'][t],.004)
   for zz in [.319,1.173,2.242]:
    B('穿闩横枋',X,WALL+.511,zz,.157,1.012,.117,'焦',.005)
    for dy in [.098,.876]:
     R0=X-j*.081
     self.rod('包头铜钉',(R0,WALL+dy,zz),(R0-j*.014,WALL+dy,zz),.016,self.bronze,N=14)
   for y0 in [WALL+.028,WALL+1.017]:
    B('门梃',X,y0,1.269,.131,.079,2.531,'旧')
   B('铜角',X,WALL+.499,.163,.104,.982,.092,self.bronze)
  P('堂门槛',B('庭门地槛',ENTRY,WALL,.028,2.085,.261,.056,'沿',.005))
  for x in [-5.91,-1.91,2.061,7.963,12.284]:
   for y in [-12.309,-1.912]:
    if y>-5 and (x>0 or x<-2):continue
    B('承梁柱',x,y,3.48,.212,.223,6.96,'旧')
    B('青石磉',x,y,.122,.353,.352,.244,C['tile'],.018)
  self.group('halltables','一壶、一盏、一瓶 · 三席')
  for idx,(x,y)in enumerate([(9.603,-4.534),(1.728,-6.204),(9.712,-8.821)]):
   P(('北席','中席','南席')[idx],self.worktable(x,y,0,1.49,1.332,.811))
   for j in range(4):
    t=(j+.5)*pi/2
    dx,dy=[(0,.928),(1.019,0),(0,-.928),(-1.019,0)][j]
    fallen=self.after and idx==1 and j==2
    if fallen:dx+=.487;dy-=.352
    o=self.bench(x+dx,y+dy,0,pi/2*(j%2)+(.36 if fallen else 0),1.243,False,fallen)
    if not j and idx==0:P('长条凳',o)
   if idx==0:P('北席黑陶壶',self.vessel('乌陶提壶',x,y,.811,.305,'pot',self.iron))
   if idx==1:
    P('中席白壶',self.vessel('中席白壶',x+.058,y,.811,.199,'pot'))
    for j,(dx,dy) in enumerate([(-.217,-.159),(.287,.174),(-.249,.204),(.265,-.196)]):
     if self.after and not j:
      self.lathe('泼茶',x-.263,y-.25,.813,[(0,.153),(.001,.164)],self.tea,24)
      # Two support points, rim and foot ring, must meet the same tabletop.
      tilt=math.atan2(.066,.060-.025)
      self.lathe('翻茶杯',x-.383,y-.086,.811+.025*sin(tilt),[(0,.025),(.01,.025),(.057,.054),(.066,.060),(.066,.055),(.058,.052),(.012,.02)],self.china,28,(tilt,0,.35))
     else:
      o=self.vessel('中席茶杯',x+dx,y+dy,.811,.08,'cup')
      if j==2:P('茶盏',o)
   if idx==2:P('南席白瓶',self.vessel('南席净瓶',x,y,.811,.27))
  self.group('counter','账房 · 红果与算盘')
  P('柜台',B('柜身',-3.072,-9.79,.481,3.266,.881,.963,'旧'))
  B('台沿',-3.072,-9.79,1.002,3.375,.985,.09,'暖',.009)
  B('转柜',-1.838,-11.271,.495,.859,2.163,.99,'旧')
  B('侧沿',-1.838,-11.284,1.002,.965,2.173,.09,'暖',.007)
  for j in range(5):
   x=-4.381+j*.654;B('柜芯板',x,-9.342,.474,.583,.073,.724,'柜',.002)
   B('柜面绦环',x,-9.299,.474,.517,.027,.586,'暖',.004)
  P('柜角盆栽',self.flower(-1.852,-9.76,1.048,.837))
  P('果盘',self.lathe('果盘',-4.337,-9.68,1.047,[(0,.197),(.021,.269),(.068,.33),(.08,.319),(.073,.306),(.023,.272)],wood('旧'),48))
  red=[mat('朱果'+str(i),t,.47)for i,t in enumerate(['802719','9F3523','99321B','B64D27'])]
  # Two hexagonally packed layers on a flat serving dish. Each upper fruit sits on three lower ones.
  pitch=.101;ring={(i,j)for i in range(-2,3) for j in range(-2,3) if abs(i+j)<=2}
  for tier in (0,1):
   for i,j in sorted(ring):
    if tier and not {(i+1,j),(i,j+1)}<=ring:continue
    dx=pitch*(i+.5*j+.5*tier);dy=pitch*sqrt(3)/2*(j+tier/3)
    a=-4.337+dx;c=-9.68+dy;h=1.070+.0803*tier
    self.lathe('红果',a,c,h,[(0,.008),(.007,.026),(.019,.04),(.036,.049),(.048,.0504),(.061,.049),(.077,.042),(.091,.027),(.094,.011),(.089,.005)],red[(i+2*j+tier)%4],20)
    self.rod('果蒂',(a,c,h+.088),(a+.006,c+.004,h+.105),.0025,'焦',.002,N=7)
  P('账卷',B('旧册',-3.46,-9.672,1.066,.418,.296,.035,C['paper'],.005))
  for i in range(3):B('书线',-3.632,-9.791+.113*i,1.087,.046,.009,.008,C['dark'])
  P('算盘',B('木算盘',-2.867,-9.717,1.067,.484,.281,.037,'焦'))
  for i in range(11):
   x=-3.076+i*.042
   self.rod('算盘档',(x,-9.84,1.101),(x,-9.591,1.101),.003,'沿',N=8)
   for j in range(7):
    y=-9.804+j*.026+.015*(j>=5)+.027*(j>=1+i%4)
    self.lathe('珠',x,y,1.101,[(-.012,.011),(0,.017),(.012,.011)],wood('柜'),10,(pi/2,0,0))
  for j in range(2):
   o=self.vessel('柜后大瓮',-3.088+.556*j,-10.635,.007,.544,'jar',self.iron)
   if not j:P('后柜陶坛',o)
  P('账房木桶',self.vessel('柜后箍桶',-4.109,-10.652,0,.422,'pail',wood('旧',2)))
  bluecloth=mat('褪色手布','4B6272',.831,style='linen')
  def rag(u,v):
   x=-2.561+u*.328+.0032*sin(15*v)
   f=.513*min(1,v/.654)
   y=-9.809+f+.039*sin(min(1,max(0,(v-.654)/.092))*pi/2)
   z=1.057-.038*(1-cos(min(1,max(0,(v-.654)/.092))*pi/2))-.223*max(0,(v-.746)/.254)
   return x,y+.012*sin(u*17+.8*v)*max(0,v-.65)*2,z+.003*sin(u*17+.8*v)+.003*cos(v*15)
  P('柜上蓝巾',self.sheet('蓝手布',rag,bluecloth,32,52,.006))
  P('浅口盘',self.lathe('柜面小盘',-3.84,-9.56,1.047,[(0,.063),(.017,.076),(.039,.103),(.044,.09),(.024,.057)],self.china))
  P('酒提',self.rod('酒提手柄',(-3.933,-9.592,1.102),(-3.756,-9.721,1.102),.011,'暖',N=12))
  P('廊口方箱',B('方木斗',-5.704,-10.093,.282,.419,.451,.561,'柏',.006))
  for z in [.086,.494]:B('斗箍',-5.704,-10.093,z,.445,.475,.056,'墨',.004)
  P('西门花盆',self.flower(-5.519,-6.987,.0,1.39,True))
  self.lamp('账房灯',-3.582,-9.85,2.773,.271,27)
  self.light('大堂天光',(2.688,-6.346,6.563),(2.882,-5.869,.333),1238,(1,.905,.799),7.19,5.47)
  self.light('门廊回光',(3.675,-11.746,3.075),(3.394,-6.28,.84),499,(1,.934,.814),3.572,1.993)
  self.light('东座窗光',(11.114,-6.648,3.47),(8.058,-5.899,.886),646,(1,.923,.815),4.342,2.681)
  self.light('柜面回光',(-2.484,-8.559,4.005),(-3.087,-10,1),268,(1,.804,.612),3.54)
  self.light('楼梯散光',(-1.86,-4.1,4.75),(-4.555,-2.633,1.53),339,(1,.889,.794),3.266)
  self.light('柴门落光',(8.77,-3.357,3.043),(9.076,-5.265,.844),228,(1,.886,.777),2.389,1.072)


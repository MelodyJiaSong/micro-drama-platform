"""电影水月宫的静态实景工具。以出入门洞中点为米制原点，向北为 +Y。原作只提供观察证据，不导入游戏网格或纹理。"""
from roomlib import *
import roomlib as lib
lib.BASE=V((0,0,0))
span=.56
def X(u):return round((u-111)*span,7)
def Y(v):return round((79.5-v)*span,7)
def point(u,v,z=0):return (X(u),Y(v),z)
def ext(u,v,z=0):return ((u-71.5)*.61,(5.5-v)*.65,z)
def goldstone(n,c,rough=.57,metal=0,scale=1.):
 m=mat(n,c,rough,metal,'stone')
 T=m.node_tree; N=T.nodes
 if not N.get('细凿'):
  bs=N.get('Principled BSDF')
  tc=next(q for q in N if q.type=='TEX_COORD')
  old=next(q for q in N if q.type=='BUMP')
  n=N.new('ShaderNodeTexNoise');n.name='细凿';n.location=(-426,-694)
  n.inputs['Scale'].default_value=176/scale;n.inputs['Detail'].default_value=3.3;n.inputs['Roughness'].default_value=.59
  t=N.new('ShaderNodeBump');t.location=(-89,-610);t.inputs['Strength'].default_value=.31;t.inputs['Distance'].default_value=.0033*scale
  a=N.new('ShaderNodeMapRange');a.location=(-167,-890)
  a.inputs['To Min'].default_value=rough*.752;a.inputs['To Max'].default_value=min(.995,rough*1.264)
  for x,i,y,j in [(tc,'Object',n,'Vector'),(n,'Fac',t,'Height'),(t,'Normal',old,'Normal'),(n,'Fac',a,'Value'),(a,0,bs,'Roughness')]:T.links.new(x.outputs[i],y.inputs[j])
  # Fine weathering deepens only the corners of the stone and patinated bronze.
  base=bs.inputs['Base Color']
  previous=base.links[0].from_socket
  if metal>.26 or c in ('5E6668','545C5A','374448','AFA18E','707577'):
   flecks=N.new('ShaderNodeTexNoise');flecks.location=(-930,-1220);flecks.inputs['Scale'].default_value=9 if metal>.26 else 3.717
   flecks.inputs['Detail'].default_value=7.44;flecks.inputs['Roughness'].default_value=.723
   geo=N.new('ShaderNodeNewGeometry');geo.location=(-1410,-1220)
   gain=N.new('ShaderNodeValToRGB');gain.location=(-692,-1220)
   gain.color_ramp.elements[0].position=.39;gain.color_ramp.elements[0].color=(0,0,0,1)
   gain.color_ramp.elements[1].position=.607;gain.color_ramp.elements[1].color=(.59,.59,.59,1) if metal>.26 else (.176,.176,.176,1)
   mix=N.new('ShaderNodeMixRGB');mix.location=(167,270)
   mix.inputs[2].default_value=(*col('5C826C'if c=='4F6457'else'6D5D42'if metal>.26 else '5E5950' if c=='AFA18E'else '242922'),1)
   T.links.new(geo.outputs['Position'],flecks.inputs['Vector']);T.links.new(flecks.outputs['Fac'],gain.inputs['Fac']);T.links.new(gain.outputs['Color'],mix.inputs[0]);T.links.new(previous,mix.inputs[1])
   T.links.new(mix.outputs['Color'],base)
  if c=='374448':
   # Cast the focus of the moving water onto the two adjacent walls only.
   tex=N.new('ShaderNodeTexVoronoi');tex.feature='DISTANCE_TO_EDGE';tex.voronoi_dimensions='3D';tex.location=(-640,821)
   tex.inputs['Scale'].default_value=2.47
   position=N.new('ShaderNodeNewGeometry');position.location=(-1750,856)
   warp=N.new('ShaderNodeTexNoise');warp.location=(-1433,1024);warp.inputs['Scale'].default_value=1.651;warp.inputs['Detail'].default_value=2.29
   add=N.new('ShaderNodeVectorMath');add.operation='SCALE';add.location=(-1183,1024);add.inputs['Scale'].default_value=.575
   comb=N.new('ShaderNodeVectorMath');comb.operation='ADD';comb.location=(-883,818)
   rule=N.new('ShaderNodeValToRGB');rule.location=(-343,861)
   rule.color_ramp.elements[0].position=.001;rule.color_ramp.elements[0].color=(.022,.039,.044,1)
   rule.color_ramp.elements[1].position=.081;rule.color_ramp.elements[1].color=(0,0,0,1)
   dist=N.new('ShaderNodeVectorMath');dist.operation='DISTANCE';dist.location=(-508,548)
   dist.inputs[1].default_value=(X(118.65),Y(24.278),.12)
   m0=N.new('ShaderNodeMapRange');m0.location=(-211,593);m0.inputs['From Min'].default_value=1.49;m0.inputs['From Max'].default_value=4.29;m0.inputs['To Min'].default_value=1;m0.inputs['To Max'].default_value=0
   for e,i,f,j in [(position,'Position',warp,'Vector'),(warp,'Color',add,0),(position,'Position',comb,0),(add,0,comb,1),(comb,0,tex,'Vector'),(tex,'Distance',rule,0),(rule,'Color',bs,'Emission Color'),(position,'Position',dist,0),(dist,'Value',m0,0),(m0,0,bs,'Emission Strength')]:T.links.new(e.outputs[i],f.inputs[j])
 return m
def palette():
 return dict(
  wall=goldstone('石青大板','5E6668',.538),trim=goldstone('砌口','707577'),base=goldstone('台基','545C5A',.56),dark=goldstone('带阴青石','403D3A'),joint=goldstone('框线','303F40'),
  floor=goldstone('砂岩','AFA18E',.359),rim=goldstone('池缘','B5A18B',.486),cool=goldstone('水室','374448',.353),
  pale=goldstone('素玉','D8C8B2',.421,.038,.8),cast=goldstone('旧铜','644E3C',.583,.374),ore=goldstone('旧铜深棕','4E4333',.445,.519),brow=goldstone('发髻','392D25',.529,.28),
  red=mat('朱绒','781922',.77,style='linen'),seat=mat('跪垫红','9D2B30',.86,style='linen'),edge=mat('暗红滚边','6D1B17',.76,style='linen'),gold=mat('捻金','C38F48',.435,.57,style='linen'),
  leaf=mat('铜叶','A68449',.395,.66),bronze=goldstone('铜胎','524736',.423,.62),green=goldstone('器身铜绿','4F6457',.473,.34),
  oil=mat('朱漆','842D26',.36,.05,style='wood'),wax=mat('红蜡','B43328',.368),waxHot=mat('蜡口','FB8E51',.47,glow=1.3),wick=mat('灯芯','261F17'),flame=mat('烛火','FF9453',.33,glow=12),ember=mat('烛焰','FFEC94',.42,glow=19),
  vial=mat('白瓷釉','E9DFC6',.222,.044),seal=mat('瓶塞','885832',.777,style='wood',axis=2),wood=mat('白蜡木层板','BF9A68',.49,style='wood'),cedar=mat('漆木','5D3225',.39,style='wood',axis=1),
  tile=goldstone('黑青筒瓦','364950',.47,.032),pan=goldstone('青瓦侧','4B5D62',.39),crest=goldstone('浅脊','C0A983'),
  muslin=mat('席','BD8042',.79,style='rush'),teal=mat('石藻','354C40',.81,style='leaf'),peach=mat('茶花','D97563',.676,style='leaf'),lotus=mat('白莲','FFF2D9',.735,style='leaf'),blush=mat('莲尖','E9A492',.62,style='leaf'),rose=mat('赤莲','CF4451',.654,style='leaf'),lotusleaf=mat('浮叶','4C6241',.671,style='leaf'),stamen=mat('蕊','F8C962',.554),stem=mat('青蒂','50663A',.654,style='leaf'))
class Set(lib.Room):
 def __init__(self,scene,name,state):
  super().__init__(scene,name);self.M=palette();self.state=state;self.meta={};self.interior=[];self.links={};self.areas={};self.limits={};self.sockets={}
  self.cameras={};self.stages={};self.anchors={};self.lightings={};self.cuts={}
 def zone(self,key,desc):
  self.area=key
  if key not in self.areas:
   self.areas[key]=bpy.data.collections.new(desc)
   self.root.children.link(self.areas[key]);self.anchors[key]={}
  self.main=self.areas[key]
  return self
 def group(self,key,desc,block=False):
  k=self.area+'.'+key
  if k not in self.groups:
   self.groups[k]=bpy.data.collections.new(desc)
   self.main.children.link(self.groups[k]);self.collision[k]=block
  self.cur=self.groups[k];self.tag=k
  return self.cur
 def new(self,label,data):
  o=bpy.data.objects.new(label,data);self.cur.objects.link(o);o['part']=self.tag
  if self.collision[self.tag]:o['circulation']=True
  return o
 def pin(self,tag,o):
  if not o.location.length and o.type=='MESH':
   bbox=[v.co for v in o.data.vertices]
   center=V([(min(q[i]for q in bbox)+max(q[i]for q in bbox))*.5 for i in range(3)])
   if center.length>.2:
    assert o.data.users==1
    o.data.transform(Matrix.Translation(-center));o.location=center
  assert tag not in self.anchors[self.area],(self.area,tag)
  self.anchors[self.area][tag]=[o.name,*[round(v,5)for v in o.location]]
  o['anchor']=tag
  return o
 def color(self,m):return self.M.get(m,m)if isinstance(m,str)else m
 def block(self,n,x,y,z,a,b,c,m,edge=.003,rot=None):
  return self.box(n,x,y,z,a,b,c,self.color(m),edge,rot)
 def ball(self,n,x,y,z,a,b,c,m,rot=None,N=22,K=14):
  verts=[(0,0,-c)]
  for j in range(1,K):
   t=pi*(j/K-.5)
   for i in range(N):
    v=i*math.tau/N;verts.append((a*cos(v)*cos(t),b*sin(v)*cos(t),c*sin(t)))
  verts.append((0,0,c));faces=[]
  for i in range(N):
   l=(i+1)%N+1;r=i+1
   faces+=[(0,l,r),(r+N*(K-2),l+N*(K-2),len(verts)-1)]
   for j in range(K-2):faces.append((r+j*N,l+j*N,l+(j+1)*N,r+(j+1)*N))
  return self.mesh(n,verts,faces,self.color(m),(x,y,z),True,rot=rot)
 def rim(self,n,x,y,z,r,d,m,rot=None,N=40,K=9):
  prof=[(d*sin(i*math.tau/K),r+d*cos(i*math.tau/K)) for i in range(K+1)]
  return self.lathe(n,x,y,z,prof,wood(m) if isinstance(m,str) and m in lib.palette else self.color(m),N,rot,cap=False)
 def area_light(self,n,eye,focus,tint,power,size,sy=None):
  l=bpy.data.lights.new(n,'AREA');l.shape='RECTANGLE' if sy else 'DISK';l.size=size
  if sy:l.size_y=sy
  l.color=tint;l.energy=power
  o=self.new(n,l);o.location=eye;o.rotation_euler=(V(focus)-V(eye)).to_track_quat('-Z','Y').to_euler();return o
 def glow(self,n,at,power,col=(1,.38,.102),r=.08):
  l=bpy.data.lights.new(n,'POINT');l.color=col;l.shadow_soft_size=r;l.energy=power
  o=self.new(n,l);o.location=at;return o
 def portal(self,a,b,label,centre,axis,width,height):
  self.links[label]=dict(start=a,end=b,origin=list(centre),axis=axis,width=width,height=height)
 def camera(self,card,angle,eye,target,lens=28,span=None,near=.025,ratio=None):
  code=('after_' if self.state=='shuiyue_after' else 'cut_' if self.state=='shuiyue_cut' else '')+card
  key=code+'_'+angle
  c=bpy.data.cameras.new(key);c.lens=lens;c.sensor_width=36;c.sensor_fit='HORIZONTAL';c.clip_start=near;c.clip_end=380
  if span:c.type='ORTHO';c.ortho_scale=span
  o=self.new(key,c);o.location=eye;o.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler();c.passepartout_alpha=1
  self.cameras.setdefault(card,{})[angle]=dict(camera=o.name,eye=list(eye),target=list(target),lens=lens,span=span,near=near,ratio=ratio or .5625)
  return o
def candle(R,x,y,z,h=.21,on=True,power=.0):
 M=R.M;r=.021 if h>.17 else .016
 R.lathe('烛承',x,y,z,[(0,r*1.49),(.003,r*1.63),(.014,r*1.64),(.017,r*1.31)],M['bronze'],24)
 o=R.lathe('朱烛',x,y,z,[(.007,r),(.022,r*1.012),(h-.016,r*1.0),(h-.003,r*1.028),(h,r*.933),(h-.016,r*.611),(h-.012,.001)],M['wax'],23)
 R.rod('灯芯',(x,y,z+h-.011),(x+.001,y,z+h+.019),.0018,M['wick'],N=7)
 for j in range(2):
  t=U(0,6.28);R.ball('蜡泪',x+r*cos(t),y+r*sin(t),z+h-.021,.0029,.003,U(.008,.035),M['wax'],N=8,K=6)
 if on:
  R.lathe('火心',x,y,z+h,[(.003,.003),(.014,.009),(.024,.008),(.045,.003),(.058,.0003)],M['flame'],13,(.064,-.05,0))
  R.ball('亮芯',x,y,z+h+.018,.007,.007,.014,M['ember'],N=9,K=6)
  R.lathe('烛油',x,y,z+h-.012,[(0,r*.78),(.005,r*.78)],M['waxHot'],22)
  if power:R.glow("微焰反光",(x,y,z+h+.047),power)
 return o
def carpet(R,label,x,y,w,h,skew=0):
 B=R.block
 centre=B(label,x,y,.009,w,h,.015,'red',.006,(0,0,skew))
 for s in (-1,1):
  for gap,wide,c in [(.009,.012,'edge'),(.045,.007,'gold'),(.062,.003,'gold'),(.081,.005,'gold')]:
   B('毯竖边',x+(w/2-gap)*s,y,.017,wide,h-2*gap,.0018,c,.0004)
   B('毯横边',x,y+(h/2-gap)*s,.017,w-2*gap+wide,wide,.0018,c,.0004)
 return centre
def vial(R,x,y,z,scale=1,cap=True,angle=0):
 pr=[(0,.038),(.006,.039),(.014,.036),(.028,.057),(.043,.063),(.06,.064),(.078,.061),(.098,.05),(.112,.024),(.132,.023),(.144,.024),(.146,.027),(.152,.027),(.154,.025),(.154,.019),(.142,.019),(.114,.02)]
 o=R.lathe("白玉药瓶",x,y,z,[(u*scale,v*scale)for u,v in pr],R.M['vial'],36,rot=(0,angle,0))
 R.rim("细釉圈",x,y,z+.01*scale,.037*scale,.0016*scale,'vial')
 if cap:R.lathe("木塞",x,y,z+.143*scale,[(u*scale,v*scale)for u,v in [(0,.018),(.012,.02),(.013,.024),(.03,.024),(.031,.022)]],R.M['seal'],20)
 return o
def flower(R,p,width,red=False,bud=False):
 a=V(p);tint='rose' if red else 'lotus'
 count=7 if bud else 13
 for ring in range(2 if bud else 3):
  r=width*(.925-ring*.21)
  for j in range(count):
   t=2*pi*(j+ring*.43)/count;d=V((cos(t),sin(t),0));v=V((-sin(t),cos(t),0))
   def petal(s,h):
    f=sin(s*pi)**.83;zz=s**2*(.244+.113*ring)+s*.164+s*.11*ring+(h-.5)**2*.22*f
    return a+(d*s*(.28 if bud else .88)+v*(h-.5)*f*.49+V((0,0,zz*(1.91 if bud else 1))))*r
   R.sheet('莲瓣',petal,R.M[tint if ring>0 or red else 'blush'],8,4,.0008)
 if not bud:
  R.ball('莲心',*p,width*.184,width*.184,width*.15,'stamen')
  for j in range(18):
   d=j*2*pi/18;z=a+V((.195*cos(d),.195*sin(d),.178))*width
   R.ball('蕊点',*z,.0035,.0035,.012,'stamen',N=8,K=4)


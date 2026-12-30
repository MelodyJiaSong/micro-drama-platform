"""院景实物的局部材质。米制世界坐标连续，材质按所服务对象分开，不影响室内原件。"""
import bpy,math,random
from mathutils import Vector as V
from math import cos,sin,pi
def rgb(col):
 raw=bytes.fromhex(col)
 return tuple((x/255/12.92 if x<11 else ((x/255+.055)/1.055)**2.4)for x in raw)+(1.,)
class P:
 def __init__(self,key,copy=None):
  if copy:m=copy.copy();m.name='院落实景 · '+key+' · '+copy.name
  else:
   m=bpy.data.materials.new('院落实景 · '+key)
   m.use_nodes=True
  self.m=m;g=m.node_tree;self.g=g
  self.bs=next(n for n in g.nodes if n.type=='BSDF_PRINCIPLED')
  self.bs.location=(1820,300)
  for n in g.nodes:
   if n.type=='OUTPUT_MATERIAL':n.location=(2180,300)
  self.row={}
  self.xyz=self.node('NewGeometry',-9).outputs['Position']
  self.obj=self.node('ObjectInfo',-9).outputs['Random']
 def node(self,kind,c=0):
  row=self.row.get(c,0);self.row[c]=row+1
  u=self.g.nodes.new('ShaderNode'+kind);u.location=(c*234,-1700-440*row);return u
 def set(self,port,val):
  if isinstance(val,bpy.types.NodeSocket):self.g.links.new(val,port)
  else:
   for z in list(port.links):self.g.links.remove(z)
   if isinstance(val,str):val=rgb(val)
   if type(val)in (int,float)and port.type=='RGBA':val=(val,val,val,1.)
   port.default_value=val
 def prop(self,n,val):self.set(self.bs.inputs[n],val)
 def inp(self,n='Base Color'):
  u=self.bs.inputs[n]
  return u.links[0].from_socket if u.is_linked else u.default_value[:]
 def op(self,op,x,y,c=0):
  u=self.node('Math',c);u.operation=op
  self.set(u.inputs[0],x);self.set(u.inputs[1],y);return u.outputs[0]
 def add(self,x,y,c=0):return self.op('ADD',x,y,c)
 def mul(self,x,y,c=0):return self.op('MULTIPLY',x,y,c)
 def vec(self,a,v,c=-7):
  u=self.node('VectorMath',c);u.operation='MULTIPLY';self.set(u.inputs[0],a);self.set(u.inputs[1],v);return u.outputs[0]
 def axis(self,i):
  u=self.node('SeparateXYZ',-8);self.set(u.inputs[0],self.xyz);return u.outputs[i]
 def distance(self,pt,plane=False):
  u=self.node('VectorMath',-6);u.operation='DISTANCE'
  self.set(u.inputs[0],self.vec(self.xyz,(1,1,0))if plane else self.xyz)
  self.set(u.inputs[1],pt);return u.outputs['Value']
 def noise(self,scale,det=4.7,rough=.655,dist=.18,vec=None,c=-5):
  n=self.node('TexNoise',c)
  self.set(n.inputs[0],self.xyz if vec is None else vec)
  for key,v in [('Scale',scale),('Detail',det),('Roughness',rough),('Distortion',dist)]:n.inputs[key].default_value=v
  return n.outputs['Fac']
 def ramp(self,x,l,c=-2):
  n=self.node('ValToRGB',c);r=n.color_ramp;r.interpolation='EASE'
  e=r.elements;e[0].position=l[0][0];e[1].position=l[-1][0]
  for j,(p,v)in enumerate(l):
   it=e[0] if not j else (e[-1] if j==len(l)-1 else e.new(p))
   it.color=rgb(v)if isinstance(v,str)else (v,v,v,1.)if isinstance(v,(float,int))else v
  self.set(n.inputs[0],x);return n.outputs[0]
 def mix(self,a,b,t,mode='MIX',c=2):
  m=self.node('MixRGB',c);m.blend_type=mode
  for i,x in enumerate((t,a,b)):self.set(m.inputs[i],x)
  return m.outputs[0]
 def bump(self,x,dist,strength,c=3,layer=True):
  n=self.node('Bump',c);n.inputs['Distance'].default_value=dist;n.inputs['Strength'].default_value=strength
  self.set(n.inputs['Height'],x)
  if layer and self.bs.inputs['Normal'].links:self.set(n.inputs['Normal'],self.inp('Normal'))
  self.prop('Normal',n.outputs['Normal'])
 def hue(self,mul,sat):
  n=self.node('HueSaturation',-3);self.set(n.inputs['Color'],self.inp());n.inputs['Value'].default_value=mul;n.inputs['Saturation'].default_value=sat;return n.outputs[0]
 def coat(self,w,r):
  self.prop('Coat Weight',w);self.prop('Coat Roughness',r)
def stones(base,well=False):
 p=P('湿井岩'if well else '雨后院坪',base)
 gran=p.noise(36.8,5.3,.713,.196)
 pores=p.noise(249.,3.24,.733,.135)
 if well:
  hue=p.hue(.708,.636)
  cl=p.ramp(gran,[(.28,'49473C'),(.43,'827D68'),(.574,'A59D89'),(.705,'C6B69C')])
  color=p.mix(hue,cl,.354)
  damp=p.add(p.mul(p.noise(3.715,6.04,.696,.383),.83),p.mul(p.axis(2),-.346))
  damp=p.add(damp,p.mul(gran,.277),1)
  age=p.ramp(damp,[(.368,0),(.482,.854),(.55,.982)],2)
  lichen=p.ramp(p.noise(146,3.016,.684,.24),[(.298,'172018'),(.416,'354023'),(.584,'596034'),(.72,'869048')])
  p.prop('Base Color',p.mix(color,lichen,age,c=3))
  p.prop('Roughness',p.ramp(p.noise(6.66),[(.312,.32),(.51,.487),(.692,.806)]))
  p.bump(gran,.008,.712,3,False);p.bump(pores,.00119,.576,4)
  p.coat(.087,.293)
 else:
  hue=p.hue(.742,.636)
  chips=p.ramp(gran,[(.222,.128),(.413,.57),(.548,.989),(.73,1.41)])
  hue=p.mix(hue,chips,.84,'MULTIPLY')
  tint=p.ramp(p.obj,[(0,'878269'),(.46,'B6B2A5'),(.735,'ADB2B4'),(1,'BDC1C0')])
  hue=p.mix(hue,tint,.42,'MULTIPLY')
  wash=p.noise(.577,6.62,.692,.24,vec=p.vec(p.xyz,(1,.761,1)))
  near=p.distance((7.52,-20.731,0),True)
  wet=p.add(p.add(wash,p.mul(gran,.19),-1),p.ramp(p.mul(near,.157,-4),[(0,.155),(.352,.078),(.723,.0)]),1)
  wet=p.ramp(wet,[(.508,0.),(.571,.087),(.619,.731),(.673,1.)],2)
  col=p.mix(hue,(.34,.389,.446,1.),wet,'MULTIPLY',3)
  p.prop('Base Color',col)
  refl=p.mix(.686,.153,wet,c=3)
  p.prop('Roughness',refl);p.prop('Specular IOR Level',.488)
  p.coat(p.mul(.65,wet,4),.146)
  p.bump(gran,.0067,.485,3,False);p.bump(pores,.0013,.62,4)
 return p.m
def timber(base,mode):
 p=P(mode,base)
 amt,sat={'门面旧杉':(.39,.709),'西舍板壁':(.694,.787),'湿桶木':(.592,.787),'旧竹':(.722,.826),'深色树皮':(.413,.768),'横梁旧木':(.447,.673),'窗格':(.418,.714),'皂边踏板':(.662,.624)}[mode]
 hue=p.hue(amt,sat)
 axis=(.132,1,1)if mode=='横梁旧木'else(1,1,.127)
 vec=p.vec(p.xyz,axis)
 dark=p.noise(7.415,5.58,.647,.65,vec=vec)
 fibre=p.noise(91.232,4.02,.704,.714,vec=vec)
 broken=p.noise(19.456,6.582,.692,.397)
 stroke=p.ramp(fibre,[(.232,.102),(.378,.399),(.528,.878),(.616,1.236),(.782,1.713)])
 val=p.mix(hue,stroke,.688,'MULTIPLY',1)
 stain=p.ramp(dark,[(.381,.182),(.472,.588),(.653,1.258)])
 val=p.mix(val,stain,.423,'MULTIPLY',2)
 if mode in ('深色树皮','湿桶木','门面旧杉','西舍板壁','横梁旧木'):
  dust=p.ramp(p.add(broken,p.mul(dark,.434)),[(.785,.0),(.879,.438),(.953,.622)],1)
  val=p.mix(val,'887962'if mode!='深色树皮'else '655D41',dust,c=4)
 if mode=='湿桶木':
  damp=p.ramp(p.axis(2),[(.0,.91),(.142,.53),(.364,0.)])
  val=p.mix(val,(.239,.278,.23,1.),damp,'MULTIPLY',4)
 if mode=='深色树皮':
  wrinkle=p.noise(22.7,4.62,.75,.438,vec=vec)
  val=p.mix(val,p.ramp(wrinkle,[(.357,.096),(.406,.281),(.556,1.),(.698,1.476)]),.8,'MULTIPLY',5)
  p.bump(wrinkle,.0281,.812,2,False)
 p.prop('Base Color',val);p.prop('Roughness',p.ramp(dark,[(.294,.397),(.522,.581),(.717,.84)]))
 p.prop('Specular IOR Level',.28 if mode!='湿桶木'else .437)
 p.bump(fibre,.0026,.632,4);p.bump(broken,.0016,.353,5)
 return p.m
def paper(base):
 p=P('温灰旧纸',base)
 aged=p.ramp(p.noise(16.894,4.,.687,.147),[(.18,'71634D'),(.446,'A6957C'),(.685,'BFB298'),(.796,'CDBD9D')])
 p.prop('Base Color',aged);p.prop('Emission Strength',.053);p.prop('Emission Color','8A7956')
 p.prop('Specular IOR Level',.178);p.prop('Roughness',.786)
 p.bump(p.noise(331.12,2.1,.694),.00035,.336)
 return p.m
def water():
 p=P('井水微漪')
 n=p.noise(19.17,4.8,.588,.87,vec=p.vec(p.xyz,(1,1.627,1)))
 n2=p.noise(53.824,2.98,.639,.394)
 color=p.ramp(p.noise(4.14,5.7,.633),[(.25,'0D1616'),(.52,'263735'),(.739,'415141')])
 p.prop('Base Color',color);p.prop('IOR',1.333);p.prop('Roughness',.102)
 p.prop('Specular IOR Level',.832);p.prop('Metallic',.139)
 p.prop('Transmission Weight',.161);p.coat(.59,.061)
 p.bump(n,.0054,.374,3,False);p.bump(n2,.00125,.286,4)
 return p.m
def cloth(blue,hem):
 p=P(('靛青'if blue else '赭红')+('布缘'if hem else '家织棉布'))
 uneven=p.noise(7.39,5.211,.68,.348)
 if hem:stripe=[(.3,'847962'),(.53,'C1AF8C'),(.69,'ECE1CA')]
 elif blue:stripe=[(.23,'1D2937'),(.482,'384B60'),(.639,'566B82'),(.785,'697A8E')]
 else:stripe=[(.23,'361D14'),(.482,'713423'),(.639,'86482B'),(.785,'9F5C3F')]
 c=p.ramp(uneven,stripe)
 wet=p.ramp(p.axis(2),[(0,.862),(.219,.681),(.482,.182),(.559,.036)])
 p.prop('Base Color',p.mix(c,(.44,.498,.55,1.),wet,'MULTIPLY'));p.prop('Roughness',.728);p.prop('Sheen Weight',.312);p.prop('Sheen Roughness',.627)
 p.bump(p.noise(430,1.88,.639,.187),.00056,.541)
 return p.m
def straw():
 mats=[]
 for c in ['796342','928062','58462A','695430','816C46','AC905C','B59C6B']:
  p=P('晒苇'+c);p.prop('Base Color',p.mix(c,p.ramp(p.noise(68.271),[(.323,.403),(.587,1.21),(.72,1.57)]),.72,'MULTIPLY'))
  p.prop('Roughness',.822);p.bump(p.noise(88.1),.001,.548);mats.append(p.m)
 return mats


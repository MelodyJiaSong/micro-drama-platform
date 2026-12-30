"""地图 20 两岸与宫后实景。只读 l08 存档及其冻结的水月宫工具。"""
from pathlib import Path
import sys,json,hashlib,math,random
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
base=D.parent/'bed689/l08'
sys.path.insert(0,str(base/'source'))
from moonlib696 import *
from moonsculpt696 import carving
from mathutils import Vector as Vec
U=random.uniform
T=math.tau
def center(o):
 return o.matrix_world@(sum((Vec(q) for q in o.bound_box),Vec())/8)
def view(R,name,eye,target,lens=32,ortho=None):
 c=bpy.data.cameras.new(name);c.lens=lens;c.sensor_width=36;c.clip_start=.025;c.clip_end=410
 if ortho:c.type='ORTHO';c.ortho_scale=ortho
 o=R.new(name,c);o.location=eye;o.rotation_euler=(Vec(target)-Vec(eye)).to_track_quat('-Z','Y').to_euler()
 R.extra[name]=dict(camera=o.name,eye=eye,target=target,lens=lens,span=ortho,near=.025,ratio=.5625)
 return o
def cameras(R):
 R.zone('cameras','16 · 两岸与墓道机位')
 R.group('scout','勘景 · 镜位')
 R.extra={}
 def five(key,front,rev,side,wide,plan):
  for tag,c in zip(['front','reverse','side','wide'],[front,rev,side,wide]):view(R,key+'_'+tag,*c)
  x,y,sz=plan
  view(R,key+'_plan',(x,y,64),(x,y,0),32,sz)
 five('courtyard',((4.14,-15.95,1.72),(2.93,-8.73,1.372),25),((3.351,-5.31,1.64),(3.618,-13,1.335),27),((-1.58,-11.74,1.62),(2.85,-10.4,1.15),24),((3.8,-18,3),(1.3,-6,1.6),22),(1.2,-7,31))
 five('stonepair',((3.911,-14.7,1.57),(3.468,-10.5,1.12),25),((3.433,-6.25,1.52),(3.53,-10.5,1.13),24),((3.23,-12.67,1.35),(1.82,-10.43,1.17),36),((2.91,-16.1,1.29),(3,-10.2,1.25),25),(3.35,-10.5,13.1))
 five('lotuslake',((3.79,-34,1.62),(3.372,-4,1.91),42),((3.473,-18.82,1.72),(3.51,-43,.93),36),((-10.31,-31.2,2.26),(2.87,-25,.78),26),((-14.6,-41.1,8.2),(2,-21,.65),26),(2.87,-28,63))
 five('bridgeback',((3.436,-10.5,1.67),(3.437,-37,1.3),32),((2.87,-45.15,1.61),(2.87,-23,.85),31),((6.13,-41.13,1.7),(2.87,-36,1.04),33),((2.9,-46,3.8),(2.87,-24,.37),22),(2.87,-41,20))
 five('lotusclose',((.26,-22,.01),(2.44,-17,.52),35),((5.7,-27,.14),(3.7,-30,.47),36),((-3.21,-30,.36),(2.75,-29,.26),27),((-6.5,-34,1.14),(2.78,-22,.67),25),(-.2,-25,14))
 five('tomb',((2,33.6,1.48),(1,38,.61),35),((1.08,40.5,1.73),(.84,34,.58),24),((-2.5,36.4,1.36),(1.06,38,.65),32),((5.175,33.812,2.17),(.55,37.634,.926),19),(0,37.4,18))
 view(R,'isles_survey',(42,-57,47),(0,1,0),29)
 view(R,'isles_plan',(-.105,.171,121),(-.105,.171,0),32,181)
 view(R,'east_path',(13.94,6.25,1.67),(13.9,23,1.4),33)
 view(R,'shrine_entry',(0,-3.11,1.53),(0,6,1.45),27)
def shore(R,objects):
 R.zone('lotus','10 · 宫外长桥、两岸与莲潭')
 R.group('span','花岗岩桥 · 连续桥面与栏板',True)
 B=R.block
 more=16
 pitch=1.431
 delta=more*pitch
 y1=-14.464-20*pitch
 end=-20.288-delta
 R.end=end
 # Lift the grove behind the head of the bridge onto the south bank. Keep the north bank intact.
 for o in objects:
  part=o.get('part')
  if part not in ['stonegate.forest','stonegate.foothills']:continue
  if o.name.startswith(('远山','青芒')):continue
  pt=center(o)
  if o.name=='彼岸':
   o.location.y-=delta+.5
  elif pt.y<-17:
   o.location.y-=delta+(9 if pt.y>-28 else 5)
  elif pt.y>39:o.location.y+=5
 for o in objects:
  if o.get('part')!='stonegate.bridge':continue
  if o.name.startswith(('石栏望柱','莲苞柱头','莲苞托')) and o.location.y>-15 or o.name.startswith(('团草','云栏')) and o.location.y>-16:
   for j in range(4,20):
    clone=o.copy();R.cur.objects.link(clone)
    clone.location.y-=pitch*(j+int(o.name.startswith(('石栏望柱','莲苞柱头','莲苞托'))))
    clone['part']=R.tag;clone['circulation']=True
 random.seed(938)
 slabs=[goldstone('水磨板'+str(i),c,.54,scale=.85) for i,c in enumerate(('686A67','7E807C','717577','747778','656866'))]
 wet=goldstone('水渍','3C4642',.31)
 # Deck starts at -13.6815 and first eight paving slabs finish at -20.2865.
 for j in range(28):
  gap=delta/28
  B('桥身续石',2.87,-20.288-(j+.5)*gap,-.152,2.754,gap-.003,.345,random.choice(slabs),.006)
 for i in range(11):
  y=-14.464-i*2*pitch
  B('桥墩压顶',2.87,y,-.38,2.731,.923,.151,'base',.012)
  for h in range(6):
   for col in range(3):
    B('桥墩错缝块石',2.87+(col-1)*.838,y,-.59-h*.27,.835,.731,.266,wet if h<2 else 'base',.012)
 # Real water surface with shallow volume and travelling capillary normals.
 water=next(o for o in objects if o.name=='莲潭')
 mat0=water.data.materials[0];nt=mat0.node_tree;bs=nt.nodes.get('Principled BSDF')
 bs.inputs['Metallic'].default_value=.0;bs.inputs['IOR'].default_value=1.333
 bs.inputs['Transmission Weight'].default_value=.41
 bs.inputs['Roughness'].default_value=.123
 for key in ['Roughness','Normal']:
  for link in list(bs.inputs[key].links):nt.links.remove(link)
 tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=6.17;tex.inputs['Detail'].default_value=4.5
 geom=nt.nodes.new('ShaderNodeNewGeometry');nt.links.new(geom.outputs['Position'],tex.inputs['Vector'])
 bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.38;bump.inputs['Distance'].default_value=.015
 nt.links.new(tex.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
 B('池床',0,-30,-2.21,116,47,.18,wet)
 R.group('landing','洞天北岸 · 联接地图17',True)
 B('洞天岸基',2.87,end-1.05,-.268,6.85,4.758,.557,'base',.013)
 for i in range(8):
  for j in range(4):
   B('石埠面',2.87+(i-3.5)*.836,end+.428-(j+.5)*.965,-.035,.833,.962,.097,random.choice(slabs),.008)
 for i in range(2):
  carving(R,(2.87+(i*2-1)*2.978,end+.911,.012),2.121,1 if i else -1,True,pi/2)
 R.group('nymphaea','白睡莲 · 叶脉、卷缘与花托')
 leafmat=[goldstone('浮萍'+str(i),c,.425) for i,c in enumerate(['425730','576A37','324B29','425638','657447'])]
 def pad(x,y,r,z):
  a=U(0,T);e=U(.032,.098);t=U(.03,.13)
  def skin(u,v):
   q=a+e+(T-2*e)*v
   d=r*(.01+.99*u)*(.957+.043*math.sin(7*q))
   return (x+d*math.cos(q),y+d*math.sin(q),z+r*(u*u*.09+u**4*(.04*math.sin(5*q)+.03*math.cos(3*q))+.02*u*math.cos(q)))
  R.sheet('浮叶',skin,random.choice(leafmat),4,23)
 flowers=[]
 for j in range(118):
  sx=random.choice([-1,1]);cx=2.87+sx*U(2.51,21);cy=U(end+1,-15.23)
  if abs(cx-2.87)>10 and j%2:continue
  for h in range(random.randint(5,15)):
   x=cx+U(-1.43,1.43);y=cy+U(-1,1)
   if abs(x-2.87)<1.82:continue
   pad(x,y,U(.103,.287),U(-.412,-.398))
   if h==2 and j%3==0:flowers.append((x,y))
 for x,y in flowers+[(.59,-21.27),(.38,-20.85),(5.86,-28.2)]:
  R.rod('莲茎',(x+.015,y,-.49),(x,y,-.322),.009,leafmat[2],N=6)
  flower(R,(x,y,-.322),U(.101,.168),False)
 print('岸桥',end,len(flowers),flush=True)

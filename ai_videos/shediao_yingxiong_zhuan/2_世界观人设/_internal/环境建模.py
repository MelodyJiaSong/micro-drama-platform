import bpy,math,json,random,sys
from pathlib import Path
from math import sin,cos,pi
from mathutils import Vector
root=Path(__file__).resolve().parents[2]
data=json.loads(Path(__file__).with_name('asset_index.json').read_text(encoding='utf8'))
def mat(hex):
 m=bpy.data.materials.get(hex)
 if not m:
  m=bpy.data.materials.new(hex)
  m.diffuse_color=(*[(int(hex[i:i+2],16)/255)**2.2 for i in [0,2,4]],1)
  m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=m.diffuse_color
  tree=m.node_tree;ns=tree.nodes;bs=ns.get('Principled BSDF')
  coord=ns.new('ShaderNodeTexCoord');noise=ns.new('ShaderNodeTexNoise')
  noise.inputs['Scale'].default_value=4.7;noise.inputs['Detail'].default_value=6
  ramp=ns.new('ShaderNodeValToRGB')
  for e,v in zip(ramp.color_ramp.elements,[.28,1.58]):e.color=(*[v*x for x in m.diffuse_color[:3]],1)
  bump=ns.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.42;bump.inputs['Distance'].default_value=.054
  for a,b in [(coord.outputs['Object'],noise.inputs[0]),(noise.outputs[0],ramp.inputs[0]),(ramp.outputs[0],bs.inputs[0]),(noise.outputs[0],bump.inputs['Height']),(bump.outputs[0],bs.inputs['Normal'])]:tree.links.new(a,b)
  if hex in ['ffb44e','ff7535']:
   n=m.node_tree.nodes.get('Principled BSDF')
   n.inputs['Emission Color'].default_value=m.diffuse_color
   n.inputs['Emission Strength'].default_value=2.2
 return m
def group(name):
 global obj
 obj=[[],[],[],[]]
 parts.append((name,obj))
def shape(v,f,c):
 a,b,j,p=obj
 i=len(a)
 a.extend(v)
 b.extend([tuple(k+i for k in face)for face in f])
 if c not in p:p.append(c)
 j.extend([p.index(c)]*len(f))
cube=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(x,y,z,w,d,h,c):
 shape([(x+a*w/2,y+b*d/2,z+l*h) for l in (0,1) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]],cube,c)
def cone(x,y,z,r,t,h,c,n=12):
 shape([(x+u*cos(2*pi*i/n),y+u*sin(2*pi*i/n),z+l*h) for l,u in enumerate([r,t])for i in range(n)], [tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],c)
def rod(a,b,r,c,end=None,n=6):
 a,b=Vector(a),Vector(b)
 v=(a-b).normalized()
 u=v.orthogonal().normalized()
 w=u.cross(v)
 shape([p+(u*cos(2*pi*i/n)+w*sin(2*pi*i/n))*s for p,s in [(a,r),(b,end or r)] for i in range(n)], [tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)],c)
def rock(x,y,z,r,d,h,c):
 n=9
 shape([(x+r*s*R(.82,1.13)*cos(i*2*pi/n+l*.24),y+d*s*R(.82,1.13)*sin(i*2*pi/n+l*.24),z+h*(l+R(-.04,.04)))for l,s in [(0,.8),(.32,1),(.82,.68),(1,.24)]for i in range(n)],[(i+j,(i+1)%n+j,i+n+j) for j in [0,n,2*n] for i in range(n)]+[((i+1)%n+j,(i+1)%n+n+j,i+n+j)for j in [0,n,2*n] for i in range(n)]+[tuple(range(n*3,n*4))],c)
R=random.uniform
C=random.choice
wood='693e29';beam='8a5435';red='a33d26';gold='ddab5a';dark='352720';stone='918c7c';leaf='526945';tile='35454a';white='eedcbc';snow='e6eff4';lamp='ffb44e'
def tree(x,y,s,k='松',z=0):
 cone(x,y,z,.16*s,.045*s,3.9*s,wood,8)
 if k=='竹':
  for i in range(8):
   a=R(-1,1);b=R(-1,1)
   rod((x+a*.4,y+b*.4,z),(x+a,y+b,z+4.8*s),.043,leaf)
   for j in range(7):
    rod((x+a,y+b,z+R(2,4.8)*s),(x+a+R(-.6,.6),y+b+.2,z+R(3,4.8)*s),.085,leaf,.01)
  return
 for i in range(9):
  t=i*2.4;s2=s*(1-i*.07);a=x+cos(t)*s2;b=y+sin(t)*s2;h=z+s*(1.7+i*.29)
  rod((x,y,h-.61*s),(a,b,h),.08*s,wood,.03*s)
  if k=='枯':continue
  col=C({'红':['a53f29','e27638','b75022'],'花':['f8a8ac','ebcfcd','ce6779','d48196'],'梅':['af2f3a','de6873',snow]}.get(k,['31554a','445d41','607846','789054']))
  for q in range(27):
   ang=R(0,6.28);rad=R(.18,1.02)*s2
   u=a+cos(ang)*rad;v=b+sin(ang)*rad;hh=h+R(0,.61)*s2
   rod((a,b,h),(u,v,hh),s2*.021,wood,s2*.007,4)
   for m1 in range(4):
    A=R(0,6.28);B=R(.16,.49)*s2
    shape([(u,v,hh),(u+B*cos(A),v+B*sin(A),hh+R(.04,.23)),(u+.14*sin(A),v-.14*cos(A),hh+.16)],[(0,1,2)],col)
  rock(a,b,h-.14*s,s2*.69,s2*.65,s2*(.46 if k=='松'else 1.3),col)
  if winter:rock(a,b,h+.21*s2,s2*.86,s2*.83,s2*.32,snow)
def roof(x,y,z,w,d,c=tile):
 # tiled double pitch with raised corners
 for side in [-1,1]:
  def pt(a,b):return (x+a*w/2,y+side*b*d/2,z+(1-b)**1.7*d*.24+.49*b*abs(a)**5)
  for i in range(32):
   a=i/16-1
   for j in range(5):
    b=j/5
    q=[pt(a,b),pt(a+1/16,b),pt(a+1/16,b+.2),pt(a,b+.2)]
    shape(q,[(0,1,2,3)if side>0 else (3,2,1,0)],c)
    rod(q[0],q[3],.046,'52626a' if c==tile else c)
   rod(pt(a,1),pt(a+1/16,1),.109,c)
 rod(pt(-1.06,0),pt(1.06,0),.135,c)
def lantern(x,y,z):
 rod((x,y,z+.53),(x,y,z+.73),.016,dark)
 cone(x,y,z,.14,.22,.24,lamp)
 cone(x,y,z+.24,.22,.14,.29,lamp)
 for a in [-.04,.53]:cone(x,y,z+a,.15,.15,.06,red)
 rod((x,y,z),(x,y,z-.21),.03,red)
def building(x,y,w=7,d=4,n=1,typ='宅',z=0):
 group(typ+' · 台基与檐柱')
 box(x,y,z,w+.58,d+.58,.38,stone)
 front=y-d/2
 for i in range(3):box(x,front-1.15+.3*i,z,2.6,1,.125*(i+1),'aea898')
 for level in range(n):
  zz=z+.38+level*3.45
  col=red if typ in ['宫','楼','殿','门'] else wood
  openair=typ in ['亭','门']
  box(x,y,zz,w+.25,d+.25,.12,beam)
  for side in [-1,1]:
   if not openair:box(x+side*w/2,y,zz,.15,d,2.9,white if typ!='石屋' else stone)
   for i in [-1,-.35,.35,1]:
    xx=x+i*w*.5;yy=y+side*d/2
    cone(xx,yy,zz,.21,.18,.31,stone)
    cone(xx,yy,zz+.26,.14,.14,2.8,col)
    for j in range(3):box(xx,yy,zz+2.62+.128*j,.39+.21*j,.38+.19*j,.13,col if j!=1 else gold)
   box(x,y+side*d/2,zz+2.7,w+.8,.3,.29,col)
   if level:
    box(x,y+side*(d/2+.36),zz+.83,w+.84,.105,.09,col)
    for i in range(23):box(x+(i-11)*w/21,y+side*(d/2+.36),zz,.066,.065,.84,col)
  if not openair:
   box(x,y+d/2-.08,zz,w,.14,2.7,white)
   for a in [-1,1]:
    xx=x+w*.335*a
    box(xx,front+.06,zz,w*.31,.14,2.7,white if typ!='茅舍'else 'b4966b')
    box(xx,front-.04,zz+.83,w*.26,.06,1.46,lamp if night else 'ceb68a')
    for i in range(-4,5):box(xx+i*w*.032,front-.1,zz+.8,.046,.065,1.5,wood)
    for i in range(4):box(xx,front-.1,zz+.78+i*.51,w*.29,.068,.056,wood)
    box(x+a*w*.131,front,zz,w*.075,.16,2.58,col)
    if typ!='茅舍':lantern(x+a*w*.365,front-.57,zz+2.02)
  group(typ+' · 瓦面正脊')
  roof(x,y,zz+3,w+1.64,d+1.47,'af8951' if typ=='茅舍' else snow if winter else tile)
def water(y,z=-.16):
 group('水域 · 流向与波纹')
 box(0,y+35,z-.21,160,70,.2,'284d61' if night else '397d87')
 for i in range(560):
  x=R(-27,27);yy=R(y,y+29);l=R(.12,2)
  shape([(x,yy,z),(x+l,yy+.09,z),(x+l*.6,yy+.16,z+.03)],[(0,1,2)],C(['599897','86b2b2','d1ded5','3d686f']))
def tent(x,y,s):
 group('毡帐 · 柳条骨与毡门')
 cone(x,y,0,2.3*s,2.24*s,1.86*s,white,32)
 cone(x,y,1.86*s,2.49*s,.65*s,1.07*s,'dec89b',32)
 for h in [.14,1.65,1.85]:cone(x,y,h*s,2.32*s,2.32*s,.09*s,red,32)
 cone(x,y,2.92*s,.65*s,.59*s,.18*s,gold)
 box(x,y-2.25*s,0,1.39*s,.28*s,1.92*s,wood)
 box(x,y-2.41*s,0,1.08*s,.06*s,1.77*s,'392c29')
 for i in range(20):
  a=pi*i/10
  rod((x+cos(a)*2.48*s,y+sin(a)*2.48*s,1.88*s),(x+cos(a)*.63*s,y+sin(a)*.63*s,2.97*s),.03,beam)
def table(x,y,z=0):
 for a in [-.68,.68]:
  for b in [-.36,.36]:box(x+a,y+b,z,.1,.1,.74,wood)
 box(x,y,z+.73,1.68,.96,.09,beam)
 for i in [-.35,.35]:cone(x+i,y,z+.82,.054,.113,.113,'99bcb0')
def boat(x,y,s):
 group('水上 · 船舷桅帆')
 for i in range(-6,7):
  h=abs(i/6)**3
  box(x+i*.57*s,y,-.18+h*.47*s,.575*s,(2-h)*s,.66*s,beam)
  for j in [-1,1]:box(x+i*.57*s,y+j*(1-h*.5)*s,.35*s+h*.47*s,.58*s,.1,.33*s,wood)
 cone(x,y,0,.1,.08,5.7*s,wood)
 for j in range(7):
  box(x+.6*s,y+.1*cos(j/2),s*(1.46+j*.56),s*(3-j*.112),.055,.56*s,white)
  box(x+.6*s,y+.1*cos(j/2)-.035,s*(1.46+j*.56),s*(3.2-j*.112),.066,.048,beam)
 for a in [-1,1]:rod((x,y,5.6*s),(x+a*3*s,y,.74*s),.028,wood)
def room(k):
 group('室内 · 地板与木梁')
 for j in range(26):box(0,-4+j*.36,-.13,11,.356,.13,C(['966d48','a47b54','9e724d']))
 for a in [-1,1]:
  box(a*5,1,0,.13,8,4,white)
  for j in range(5):
   y=-2.5+j*1.82
   cone(a*4.77,y,0,.15,.14,3.8,red if k in [26,70,95]else wood)
   box(0,y,3.72,10,.29,.29,wood)
   box(a*4.9,y,1.32,.14,1.39,1.63,'dac49b')
   for h in range(9):box(a*4.8,y+(h-4)*.17,1.32,.09,.04,1.63,wood)
  for j in [-1,1]:lantern(a*3.47,2+j*1.8,2.87)
  for j in range(3):
   x=a*(1.41+j*1.39)
   box(x,4.86,0,1.37,.14,3.84,wood)
   box(x,4.71,1,1.21,.08,2.15,'ddbf87')
   for i in range(7):box(x+.18*(i-3),4.6,1,.04,.08,2.2,wood)
   for i in range(6):box(x,4.6,1+i*.44,1.3,.08,.06,wood)
 group('陈设 · '+kinds[k])
 if k in (27,37,76,34,52,112,55,4):
  for x in [-3,2.9]:
   for j in range(5):
    box(x,4,.15+j*.57,3,.66,.085,wood)
    for a in [-1,1]:box(x+1.47*a,4,0,.09,.64,2.94,wood)
    for i in range(8):
     u=x+(i-3.5)*.345
     if k in [37,76]:box(u,3.96,.24+j*.57,.32,.51,R(.19,.44),C(['616872',white,'986447']))
     elif k==4:rod((u,3.69,.35+j*.57),(u,4.3,.36+j*.57),.14,beam)
     else:
      cone(u,3.91,.24+j*.57,.12,.157,.27,'835337')
      cone(u,3.91,.51+j*.57,.157,.085,.08,dark)
 if k in [52,34,112,55]:
  for x in ([-3,0,3]if k==52 else [-2]):
   box(x,1,0,2,1.51,1,stone)
   cone(x,1,1,.54,.78,.29,dark)
   cone(x,1,1.29,.75,.37,.11,beam)
   box(x,.224,.26,.69,.05,.49,'ff7535')
 elif k in [40,78,105]:
  box(0,3.9,0,1.35,1,.84,red)
  cone(0,3.9,.84,.63,.38,1.35,gold)
  rock(0,3.9,2.16,.35,.33,.65,gold)
  table(0,2.62)
 elif k in [26,38,95,111,6]:
  for i in [-1,1]:
   for j in range(4):
    x=i*3.31;y=j*1.6-.93
    box(x,y,0,.77,.83,.49,wood);box(x+i*.36,y,.49,.084,.83,.85,wood)
  box(0,2,.006,2.74,5,.018,red)
 elif k in [69,70]:
  box(-2.55,2,0,2.7,1.86,.48,beam);box(-2.57,2,.48,2.6,1.78,.12,white)
  for i in range(3):cone(i,1,0,.45,.42,.09,'ae925d')
  if k==70:
   for i in range(12):box(-3.72+i*.097,1,0,.11,.078,3.7,'ae493b')
 elif k!=4:
  for x,y in [(-2,1.48),(2.4,2.7),(2.8,-.64)]:
   table(x,y)
   for a in [-1,1]:box(x,y+a*.8,0,1.37,.26,.43,wood)
kinds={int(r['key'][2:]):r['name'] for r in data if r['key'].startswith('bg')}
def lane():
 group('石板长巷')
 for j in range(41):
  for i in range(-5,5):
   box(i*.75+.375*(j%2),j*.57-14,-.15,.739,.556,.154+R(0,.015),C(['686876','716e78','777580','585866']))
 for a in [-1,1]:
  group('纵墙 · 朱灰泥')
  x=a*3.31;box(x,-3,0,.63,22,3.72,'924436')
  group('纵墙 · 砌石墙脚')
  for j in range(5):
   for i in range(36):box(x,-14+.63*i+j%2*.315,j*.183,.76,.618,.177,C(['585362','514c52','756c65']))
  group('纵墙 · 筒瓦与檐线')
  for j in range(4):box(x,-3,3.45+j*.112,.74+.135*j,22,.103,'50464a')
  for i in range(158):
   y=-14+i*.14
   for sign in [-1,1]:rod((x,y,4.22),(x+sign*.74,y,3.84),.087,C([tile,'485361','353943']),n=10)
  rod((x,-14,4.26),(x,8,4.26),.124,tile)
 group('门墙 · 半圆券')
 for a in [-1,1]:
  box(a*2.34,7.21,0,2.19,.83,4.23,'954235')
  box(a*2.34,7.21,0,2.23,.91,.89,'514957')
  for j in range(9):box(a*1.33,7.21,j*.224,.33,1,.218,'544e4e')
 for i in range(36):
  t=i*pi/36;u=t+pi/36
  def pt(t,r,y):return (r*cos(t),y,2+r*sin(t))
  shape([v for y in (6.78,7.64) for v in (pt(t,1.26,y),pt(u,1.26,y),(1.26*cos(u),y,4.23),(1.26*cos(t),y,4.23))],cube,'934035')
  shape([pt(t1,r,y)for y in (6.68,7.73)for t1,r in [(t,1.16),(u-.004,1.16),(u-.004,1.5),(t,1.5)]],cube,C(['555461','6b6260']))
 roof(0,7.21,4.22,7.21,2.3)
 for side in [-1,1]:
  box(side*6,16,0,7,.72,4.2,'914131');roof(side*6,16,4.2,7,2)
  building(6*side,20,6,4,1,'宅')
 box(0,20,-.25,55,24,.235,'77716b')
 for i in range(21):
  for j in range(11):box((j-5)*.73,9+i*.53,-.03,.724,.52,.038,stone)
 for a in [-1,1]:tree(a*3.9,13.4,1.3)
 group('墙内 · 木巡行道')
 for i in range(38):
  box(-4.56,-12+i*.48,3.48,1.65,.473,.14,wood)
  if i%5==0:box(-5.13,-12+i*.48,0,.19,.17,3.48,wood)
 building(-7,3,6,4,2,'楼');building(7,6,6,4,2,'楼')

def detail(k):
 group('实景校订 · '+kinds[k])
 if k in [2,7,23,46,87,118]:
  if k==2:
   box(3.61,1,0,2,1,1,stone);cone(3.61,1,1,.52,.7,.24,dark)
   box(3.61,.45,.2,.64,.09,.46,'ff7535')
   for i in range(6):cone(-3.91,i*.62,.02,.246,.31,.62,'85523a')
  if k in [7,23]:
   for j in range(11):box(-3.7,4-j*.32,0,1.76,.34,(j+1)*.26,beam)
   rod((-2.8,4,1),(-2.8,.8,3.61),.08,wood)
   if k==23:
    for j in range(4):cone(2.25+j*.13,-.39,.83,.11,.13,.051,'a3ccb7')
  if k==46:
   for i in range(8):box(0,i-.8,2.8,10,.31,.25,dark)
   for i in range(9):box(-3.61,i*.35,0,1.6,.36,.29*(i+1),wood)
  if k==87:
   for i in range(4):cone(-2.9+i*.63,2.61,0,.26,.33,.63,dark)
   box(0,4.4,0,1.69,.21,2.75,wood)
 if k==4:
  for j in range(14):
   for i in range(10):rod((-4+j*.26,.34,i*.2+.12),(-4+j*.26,1.6,i*.2+.141),.12,wood)
  for j in range(19):box(2.2+j*.143,2,0,.136,.1,3.7,beam)
 if k==6:
  for a in [-1,1]:
   for i in range(4):
    y=i*1.85-.71
    box(a*1.94,y,0,.16,1.816,3.72,wood)
    box(a*1.82,y,0,.1,1.22,2.61,beam)
    box(a*1.72,y,1.22,.11,.96,1.1,white)
    for j in range(6):box(a*1.64,y+(j-2.5)*.16,1.21,.08,.05,1.15,wood)
 if k in [26,38,95,111]:
  box(0,3.4,0,3.6,.72,.72,beam)
  for i in range(5):
   box(i*.69-1.38,4.1,0,.667,.12,2.8,[red,'927648',wood,white][[26,38,95,111].index(k)])
   for j in [-1,1]:box(i*.69-1.38+.3*j,4,0,.051,.06,2.8,gold)
  if k==26:
   for x in [-2.5,2.5]:
    for y in [0,2.2]:table(x,y)
  if k==38:
   for a in [-1,1]:cone(1.91*a,2.8,0,.243,.39,.83,'8ba694')
  if k==111:box(0,.9,0,3,.2,2.2,'9f8260')
 if k in [37,76]:table(-1.1 if k==37 else .8,1.2);box(3.55,.3,0,1.9,3,.52,wood)
 if k==27:
  for j in range(8):cone(-1.6,.63,j*.126,.41+j*.024,.43+j*.023,.118,'b3985f')
  table(2,1)
 if k in [34,52,112]:
  for j in range(7):cone(-2,1,1.32+j*.145,.41,.41,.137,'b6986d')
  table(1.51,-.4 if k==52 else 1.3)
  if k==112:box(2.6,2.4,0,1.7,3.1,.51,wood)
 if k in [40,78,105]:
  for a in [-1,1]:
   for i in range(3):cone(a*(.55+i*.34),2.3,0,.12,.094,1.22,red);cone(a*(.55+i*.34),2.3,1.22,.06,.001,.15,lamp)
  if k==78:
   for j in range(3):rod((j*.37-2.7,3,0),(j*.37-3.47,3,3.42),.046,dark)
  if k==105:
   for j in range(5):cone(j*.68-1.38,1.14,0,.27,.24,.08,'bb955f')
 if k==55:
  box(0,2.6,0,4.2,.26,1.65,stone);box(-1.44,2.6,1.65,1.4,.26,2.26,stone);box(1,2.6,1.65,2.71,.26,2.26,stone)
  box(0,2.6,1.92,4.2,.26,1.95,stone);cone(-.57,2,1.12,.089,.26,.17,dark)
 if k in [8,12,18,35,59,64,82,86]:
  for j in range(105):
   x=C([-1,1])*R(3.33,11);y=R(2.5,3.5)
   rod((x,y,-.21),(x+.14,y,R(.37,1.17)),.023,'ba9c5c')
  if k==8:
   for i in range(11):box(-2.55,i*.41+1,.087,1.48,.38,.096,beam)
  if k in [18,86]:
   for i in range(34):box(1.94*sin(i*.13)+(-1)**i*.23,-6+.27*i,-.013,.2,.18,.02,'765237')
  if k in [35,59]:
   for j in range(3):rock(j*6-6,14,-.39,6,5,4 if k==59 else 1.6,leaf)
 if k in [11,14,16,20,81,93]:
  for j in range(7):
   x=R(-17,17);y=R(4,19)
   rock(x,y,-1.24,11,4,R(1.75,3.85),'ba9766')
  if k==14:
   for x in [-3,3]:cone(x,1,0,.083,.058,3.4,wood);box(x+.7,1,2.35,1.38,.08,1,red)
  if k==81:
   for a in [-1,1]:
    for j in range(32):box(a*.9+.34*sin(j*.17),-9+j*.51,-.013,.15,.56,.03,'9b7751')
 if k in [15,80,91,106]:
  for a in [-1,1]:
   for j in range(12):cone(a*(2.82+j*.266),-3.7,0,.061,.05,1.14,wood)
   for h in [.35,.9]:rod((a*2.82,-3.7,h),(a*5.89,-3.7,h),.045,beam)
  if k==91:cone(0,-3,0,.095,.07,5,wood);box(.33,-3,1.54,.67,.064,3.36,white)
 if k in [19,84,89,68]:
  rock(-3,1,-1.4,3.1,3,2,stone);rock(4,1,-1.6,2.67,3,2.35,stone)
  if k==89:cone(0,.35,0,3.4,3.11,.71,'767777')
  if k==68:
   for y in [-6.5,10]:rock(0,y,-1.1,5,4.2,2.05,stone)
 if k in [22,24,74,96,98,108,115,124]:
  for i in range(28):
   for j in range(8):box((j-3.5)*.92,-9+i*.57,-.015,.91,.56,.034,C(['8c8b81','a29f91','848679']))
  if k==24:
   for x in [-3,3]:cone(x,0,0,.06,.061,4.15,dark)
   box(0,0,3.25,6,.062,.84,red)
  if k in [74,96,108]:
   for a in [-1,1]:
    for j in range(4):
     x=4.34*a;y=j*4
     table(x,y);box(x,y,2.13,2,1.5,.18,red if k==108 else '716853')
     for b in [-1,1]:cone(x+.77*b,y,0,.044,.045,2.2,wood)
 if k in [29,39,53,109]:
  for j in range(17):box(sin(j*.36),-6+j*.61,0,1.65,.595,.07,stone)
  if k==39:building(3.2,.33,3.2,3,1,'亭')
 if k in [32,54,66]:
  for j in range(23):rock(R(-4.1,4.1),R(1.7,2.91),-.1,R(.2,.7),.41,R(.3,1),stone)
  if k==54:box(.06,5.26,0,1.42,1.1,2.5,dark)
  if k==66:rock(-1,2,0,1.47,1.62,1.37,stone)
 if k==67:
  for j in range(6):box(3.12,.74*j,0,3,.7,.17+j*.2,leaf)
 if k==73:rod((-3,1,1),(-10,-4,2.6),.038,beam)
 if k in [90,92,99,102]:
  for a in [-1,1]:
   box(a*1.63,3.7,0,.76,.63,3.53,red)
   for j in range(9):box(a*4.22,j*.97-6,0,1,.96,.065,stone)
  if k==102:
   for a in [-1,1]:rock(a*7.22,-.04,0,4,3,6,stone)
 if k==97:
  for x in [-3.5,-2,3.5]:
   cone(x,1.71,0,.85,.64,1.26,stone);cone(x,1.71,1.26,.64,.27,.76,stone)
 if k in [103,113,114,117]:
  for j in range(7):box(0,2.62+j*.25,0,3.59,.4,.067*(j+1),stone)
  for a in [-1,1]:lantern(2.7*a,1,1.94);cone(2.7*a,1,0,.084,.1,2.67,wood)

def cabin():
 group('船底 · 通舱走道')
 for i in range(24):
  for j in range(3):box(-3.45+.3*i,-2.55+j*3.69,-.101,.295,3.683,.1,C(['644633','74523a','593f2c']))
 for a in [-1,1]:
  group('舷板 · 肋骨')
  for i in range(15):
   z=.19*i;x=a*(3.61-.078*(z-1.25)**2)
   for j in range(6):
    y=-3.56+1.88*j
    if a==-1 and j==3 and i<11:continue
    if i in (7,8) and j in [0,1,2,4]:
     for side in [-1,1]:box(x,y+side*.76,z,.18,.36,.186,wood)
     box(x+a*.09,y,z,.05,1.21,.19,'bad1da')
    else:box(x,y,z,.16,1.882,.185,C(['4e3125','513a30','39261c']))
  for i in range(7):
   y=-4.5+i*1.88
   for j in range(9):
    def section(l):return (a*(3.23-.48*abs((l-4)/5)**2),y,l*.31)
    rod(section(j),section(j+1),.151,wood,n=8)
   if a==-1:
    if .5<y<2.7:box(-.82,y,2.57,4.47,.25,.24,'3e281e')
    else:box(0,y,2.57,6.11,.25,.24,'3e281e')
 group('甲板 · 天井')
 for i in range(24):
  for j in range(3):
   if i>16 and j==1:continue
   box(-3.45+.3*i,-2.55+j*3.69,2.841,.297,3.706,.094,'4e3523')
 group('舱门 · 入舱轴线')
 for j in [-4.31,6.36]:
  if j>0:group('舱尾 · 固定隔板')
  for a in [-1,1]:box(a*2.13,j,0,2.97,.21,2.81,'463023')
  box(0,j,2.14,1.44,.22,.67,wood)
  if j<0:
   group('独立主门 · 郭靖身后')
   for i in range(7):box(-.54+i*.18,j,.01,.178,.15,2.12,beam)
   for h in [.32,1.78]:
    box(0,j+.105,h,1.25,.067,.104,dark)
    for i in range(7):rod((-.54+i*.18,j+.12,h+.05),(-.54+i*.18,j+.15,h+.05),.017,gold)
   box(.45,j+.132,1,.07,.074,.16,gold)
  else:box(0,j,0,1.46,.14,2.14,wood)
 group('左舷 · 门后过道')
 for j in range(14):
  box(-4.38,.052+j*.298,-.101,1.78,.295,.1,beam)
  box(-4.38,.052+j*.298,2.8,1.78,.295,.1,wood)
 for j in range(15):
  box(-5.27,2,j*.19,.16,4.22,.187,wood)
  for y in [-.08,4.08]:box(-4.38,y,j*.19,1.81,.12,.187,wood)
 for y in [1.35,2.79]:
  for j in range(3):box(-3.53,y+(j-1)*.145,0,.16,.143,2.08,wood)
  box(-3.388,y+(.18 if y<2 else -.18),0,.13,.122,2.12,beam)
 box(-3.39,2.07,2.06,.19,1.52,.142,beam)
 group('独立左侧小门 · 叔侄入场')
 for i in range(6):box(-3.84,1.635+.174*i,.01,.084,.172,2.04,beam)
 for h in [.35,1.61]:
  box(-3.779,2.07,h,.038,1.01,.09,dark)
  for y in [1.68,2.46]:rod((-3.761,y,h+.045),(-3.74,y,h+.045),.018,gold)
 box(-3.752,1.72,1,.054,.07,.145,gold)
 group('右舷 · 梯口')
 for x in [1.89,2.86]:rod((x,-.03,0),(x,1.75,2.91),.087,beam)
 for i in range(10):box(2.37,.05+i*.173,.1+i*.279,.986,.19,.095,beam)
 group('左舷 · 餐桌与长凳')
 table(-1.8,-.26)
 for y in [-.96,.53]:box(-1.78,y,0,1.85,.29,.42,wood)
 cone(-2.1,-.06,.83,.113,.178,.238,dark);cone(-2.1,-.06,1.068,.178,.063,.076,dark)
 group('舱尾 · 箱笼与系索')
 for i in range(5):
  x=-2.56+i*.94
  box(x,4.88,0,.91,.88,.84,wood)
  for a in [-.28,.28]:box(x+a,4.88,0,.064,.909,.868,dark)
 for j in range(26):rod((2+.3*cos(j*.3),4,2.57),(2+.3*sin(j*.51),4.12,.6),.027,'826044')
 lantern(-1.82,2.79,1.78)

def make(k):
 global parts,winter,night
 random.seed(k*2317)
 parts=[]
 winter=k in [126,3,4,5,21,22,23,24,25,82,84,94,108]
 night=k in [118,119,4,16,26,29,30,39,40,44,46,53,55,60,62,63,70,75,82,85,99,109]
 indoors=k in [118,119,2,4,6,7,23,26,27,34,37,38,40,46,52,55,69,70,76,78,87,95,105,111,112]
 sand=k in [11,14,16,19,20,21,48,49,50,81,83,86,91,93,107]
 sea=k in [120,121,123,128,1,8,12,18,25,35,36,41,45,47,48,49,50,51,53,58,59,60,64,65,66,68,71,72,73,77,79,82,86,90,92,97,101,102]
 coast=3 if sea else 22
 if k in [45,47,50,64,68,71,72,73]:coast=-7
 if k in [36,51,71]:coast=-3
 ground=snow if winter else 'c9a674' if sand else '879456' if k in [12,13,15,18,80,106] else '838765' if not indoors else '9d885e'
 if k==46:
  cabin()
  return True
 if k==31:
  lane()
  return False
 group('地形 · 前岸')
 box(0,(coast-24)/2,-.6,110,coast+24,.59,ground)
 if sea:water(coast)
 group('山系 · 远峰')
 for i in range(43):
  x=R(-86,86);y=R(35,73);h=R(3,13)*(.42 if k in [11,12,13,15,18,35,45,47,50] else 1)
  rock(x,y,-2,R(8,17),10,h,C(['7a9291','657d7b','91a19c','adb4ad']))
  if winter or k in [81,83,93]:rock(x,y,h*.73-2,6,6,h*.31,snow)
 if not indoors:
  group('近地 · 草石')
  for i in range(930):
   x=R(-17,17);y=R(-7,min(14,coast));s=R(.07,.31)
   if abs(x-1.3*sin(y*.53))<1.47:continue
   if i%17==0:rock(x,y,-.04,s*1.83,s,s,stone)
   elif not winter:
    for j in [-1,0,1]:
     shape([(x-.04,y,0),(x+.04,y,0),(x+.1*j,y+.02,s*R(.7,1.4))],[(0,1,2)],C(['ac9147','dbc17b'] if sand else ['737e39','acb04e','c7b962']))
  if k not in [11,12,13,14,15,16,17,18,19,20,21,45,47,48,50,60,61,64,65,68,72,73,80,81,82,83,84,86,89,91,106,107]:
   group('近景 · 林木')
   for i in range(45):
    x=C([-1,1])*R(4.5 if k in [5,25,33,41,43]else 8,22)
    tree(x,R(-2,min(coast,19)),R(.55,1.7),'花' if k in [39,41]else '梅'if k==25 else '竹' if k in [10,43,53,69]else '红' if k in [1,104]else '松')
 if indoors:room(k)
 if k==1:
  building(-7.1,-.6,4.2,3,1,"茅舍");building(-10,2,3.9,2.5,1,"茅舍");building(9,1.3,4.8,3,1,"宅");boat(1,9,1.1)
  group("村头低篱")
  for j in range(19):cone(-4.3,-4+j*.25,0,.048,.044,R(.65,1),beam)
  rod((-4.3,-4,.41),(-4.3,.5,.41),.06,wood)
 if k==5:
  group('雪松近景');tree(-5.8,-4.1,2.16)
  group('风雪 · 车轮与断栅')
  for i in range(11):
   x=-6.5+i*.31
   box(x,-2,0,.11,.1,R(.56,1.09),wood)
  for h in [.19,.52]:box(-5,-2,h,3.53,.11,.108,beam)
  for j in range(26):
   def rim(t):return (-5.5+.68*cos(t),-2.35,.61+.68*sin(t))
   rod(rim(j*pi/13),rim((j+1)*pi/13),.049,wood)
   if j%2:rod((-5.5,-2.35,.61),rim(j*pi/13),.024,beam)
  group('木架与系索')
  for x in (3.8,5.2):cone(x,-1,0,.072,.061,2.4,wood)
  rod((3.38,-1,2.4),(5.52,-1,2.4),.11,beam)
  rod((4.44,-1,2.4),(4.44,-1,1.5),.022,wood)
  cone(4.44,-1,1.1,.31,.14,.43,beam)
  group('雪地足迹')
  for i in range(35):box(sin(i*.25)+(-1)**i*.12,-7+.46*i,-.02,.137,.24,.03,'94a8bd')
 if k in [1,5,33,41,57,88,94,100,104]:
  group('标志树')
  tree(-3.7,1,1.27);tree(3.85,2,1.22,'花' if k==41 else '松')
  if k==1:box(0,1,0,1.27,.52,.45,beam)
 if k in [12,13,15,80,82,91,106]:
  tent(-1.5,.3,1.62 if k in [15,80]else 1.08)
  for i in range(7):tent((4+i*3.7)*(-1 if i%2 else 1),R(0,2)if sea else R(4,11),R(.66,1.2))
  group('营外 · 旗与拴马桩')
  for x in [-4,2,3.2,4.4]:
   cone(x,-2,0,.072,.06,4.84 if k!=13 else 1.49,wood)
   if k!=13:box(x+.51,-2,3.6,1,.06,1.2,red if k!=80 else gold)
  if k in [13,106]:rock(3,0,0,2,1.2,1.68,'c6a34e')
 if k in [3,9,10,22,24,28,36,39,43,53,56,58,62,65,71,74,77,79,85,93,96,97,98,101,103,108,109,110,113,114,115,116,117]:
  if k in [3,74,79,96,101,108,113]:
   for a in [-1,1]:
    for j in range(1 if k==3 else 4):
     building(a*(4.45 if k==3 else 7.8),j*6+2,5.8,4,1 if k in [3,79,101]else 2,'茅舍'if k==3 else '楼')
  if k!=3:
   building(0,8 if k in [36,71]else 1 if k in [53,58,65,77,101] else 5,9 if k in [62,117,113,103]else 6.7,4,3 if k==58 else 2 if k in [77,103,108,113,115,117]else 1,'亭' if k==43 else '楼' if k in [58,77,115]else '茅舍'if k in [28,56,65,116] else '殿' if k in [9,10,53,103,113,114,117]else '石屋'if k in [62,85,93]else '宅')
  if k in [9,10,24,28,39,62,103,109,110,113,117]:
   for a in [-1,1]:building(a*8,2,5,3,1,'亭'if k in [39,110]else '宅')
  if k in [22,56,97,98]:table(-1,.45)
 if k==118:box(-3.67,2,0,1.67,3,.58,wood);box(-3.67,2,.58,1.67,3,.13,white)
 if k==119:
  group('灵堂 · 灵位与帷幔')
  box(0,3,.01,1.7,.72,1,wood);box(0,3,1,.42,.12,1,dark)
  for side in [-1,1]:
   for j in range(8):box(side*(1.5+j*.174),2.8+.09*sin(j*3),0,.2,.08,3.76,white)
  box(1.4,1.68,0,.53,.51,.28,beam);box(1.4,1.92,.28,.53,.06,.44,wood)
 if k in [120,125,126,127,129]:
  group('峰石')
  for j in range(13):rock(C([-1,1])*R(4,10),R(4,14),-.2,2.4,2.7,R(4,9),snow if k==126 else '657568')
  if k==120:rock(0,6,0,3.5,3.6,10,'596962')
 if k==121:
  group('洞口')
  for a in [-1,1]:rock(3.1*a,1,0,2.26,3.33,4.8,stone)
  rock(0,1,3,5,3,2,stone)
 if k==122:
  group('修竹')
  for i in range(28):tree(C([-1,1])*R(2.2,6),R(-3,10),R(.77,1.5),'竹')
 if k in [123,125,127]:
  building(0,.5,5,3,1,'亭')
  if k==123:
   for a in [-1,1]:tree(4*a,0,1.45,'花');box(2.5*a,-1.18,.95,.27,.08,1.97,wood)
  if k==125:box(0,-1.27,2.56,2.1,.12,.62,'432a17')
  if k==127:
   group('十二株大龙藤')
   for i in range(12):
    def vine(j):return ((-1)**i*(3.13+.39*(i//2)+.49*cos(i+j*.49)),i%3-1+.5*sin(j*.73+i),j*.248)
    for j in range(22):rod(vine(j),vine(j+1),.15-j*.004,wood)
 if k==124:
  building(0,4,10,5,2,'楼');table(-3,0);table(3,0)
 if k==128:boat(-2,7,1.19);tree(4,1,1.57)
 if k==129:
  building(0,2,7,3,1,'门');building(0,10,10,5,2,'殿')
 if k in [29,31,36,39,83,90,92,99,102,109,110]:
  for j in range(3 if k==110 else 1):
   group('城垣与门洞' if k!=110 else '进院隔墙')
   h=4.2 if k in [83,90,92,99,102] else 2.27
   y=4+j*5 if k!=110 else j*3-1
   for a in [-1,1]:
    box(a*8,y,0,12,1.6,h,red if k in [31,99] else stone if h>3 else white)
    for x in range(2,14):box((x+.43)*a,y-.56,h,.65,.38,.59 if h>3 else .12,tile)
   box(0,y,h-.63,4,1.6,.63,stone)
   if h>3 and k!=83:building(0,y,6,3,1,'门',h)
   if k==83:
    for x in [-2.6,2.6]:
     cone(x,y,0,1,1,6.5,'be9861',22);cone(x,y,6.5,1.14,.11,1.66,'407e79',22)
    for i in range(30):box(R(-16,16),R(6,17),0,2.38,2.1,R(2,6),'bc985d')
 if k in [8,25,35,45,47,72,73,77]:boat(-1,6 if coast>0 else 1,1.7 if k in [45,47]else .83)
 if k==47:
  group('火舌')
  for i in range(27):cone(R(-5,1),R(.2,1.66),1,.31,0,R(.6,3),'ff7535')
 if k in [36,51,68,71]:
  group('石梁' if k==68 else '拱桥 · 栏板')
  for j in range(25):
   y=-4+.48*j;h=1.53*sin(pi*j/24) if k!=68 else 1
   box(0,y,h-.41,2.6 if k!=68 else .64,.51,.42,stone)
   if k!=68:
    for a in [-1,1]:box(1.22*a,y,h,.14,.49,.55+(j%3==0)*.29,'bdb8a6')
  if k==51:
   for j in range(92):
    x=C([-1,1])*R(1.64,10);y=R(-2,8)
    cone(x,y,-.15,.3,.3,.04,leaf)
    if j%4==0:rock(x,y,-.11,.14,.14,.28,'f4acb1')
 if k in [11,14,16,17,19,20,21,29,30,32,42,44,48,49,54,59,61,63,66,67,68,72,73,75,81,84,88,89,100]:
  group('崖体与山径')
  for j in range(14):
   h=R(4,10) if k not in [11,14,16,81] else R(1,3)
   x=C([-1,1])*R(5,10)
   rock(x,R(1,13),-.6,R(2,3.8),3,h,snow if k==84 else 'c7a568' if sand else C(['635f56','656e66','85928a']))
  if k in [30,42,44,49,63,75]:
   for a in [-1,1]:rock(a*3.13,2,0,2.13,3.6,4.5,stone)
   rock(0,2,2.7,5,3.6,2,stone);box(0,5,0,5,.26,4,dark)
   if k==44:box(0,1,0,1.4,2.4,.92,'4a4037')
  if k in [32,54,66]:
   rock(0,7,0,5.24,2.15,7.4,'616861')
   for j in range(37):
    x=R(-1.57,1.57);y=R(3,4.3)
    rod((x,6.35,7.32),(x,y,0),R(.04,.17),C(['bddcdd','aad5e3','fafafa']))
    rock(x,y,-.15,.47,.57,.51,'c5e5e9')
  if k==61:
   for i,h in enumerate([7,11,15,12,9]):rock((i-2)*3.4,10,-1,2.52,2.64,h,'596057')
  if k in [17,19,48,84,89]:
   rock(0,1,-.82,4,3,2.74 if k!=48 else 5.4,stone)
   if k==17:
    for j in range(60):
     a=j*2.4
     rod((cos(a),1+sin(a),2.1),(cos(a+1.33),1+sin(a+1.33),R(2.15,2.61)),.048,wood)
 group('取景焦点 · '+kinds[k])
 if k in [57,107]:
  rock(0,1,0,1.62,2.05,1.08,'957350');box(0,-.6,0,.48,.21,1.45,stone)
 if k in [16,107]:cone(-1.5,-.82,.015,1.33,1.1,.03,'423938')
 if k in [60,24]:cone(0,0,0,3.34,3.34,.68 if k==60 else .08,stone,28)
 if k==50:
  for j in range(11):rod((j*.31-1.55,-1,-.05),(j*.31-1.55,3,-.05),.151,beam)
 if k in [64,65]:
  for i in range(21):cone(sin(i*.52)*2,i*.57-3,-.16,.49,.43,.26,leaf)
  if k==64:building(0,9,6,5,1,'茅舍')
 if k in [67,88,10,103,114]:
  for j in range(16):box(.4*sin(j*.51),j*.37-4,-.07,2.43,.38,.13,stone)
 if k in [15,80]:cone(1,-3.49,.02,.52,.76,.74,dark);cone(1,-3.49,.76,.56,.18,.61,'ff7535')
 if k in [29,39,109,110,97,36]:rock(-3,0,0,1.26,1,2.4,stone)
 if k==116:
  for i in range(10):rod((2,-.13,i*.17),(3.7,.1,i*.17),.116,wood)
 detail(k)
 return indoors
def build(r,render=True):
 k=int(r['key'][2:])
 f=root/r['path'];p=f/'planning';p.mkdir(exist_ok=True)
 model=p/(r['key']+'.blend');pic=f/(r['key']+'_广角3D.jpg')
 if (model.exists() or pic.exists()) and not (k==46 and '--复建双门' in sys.argv):return
 if model.exists():
  import shutil
  last=p/'_internal/初版'
  last.mkdir(exist_ok=True,parents=True)
  for src in [model,pic,p/'_internal/model.json']:
   if src.exists() and not (last/src.name).exists():shutil.copyfile(src,last/src.name)
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.preferences.filepaths.save_version=0
 s=bpy.context.scene; s.name=r['name']
 indoor=make(k)
 blocks=[]
 for name,(verts,faces,ids,colors) in parts:
  if not faces:continue
  mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces)
  ob=bpy.data.objects.new(name,mesh);s.collection.objects.link(ob)
  for c in colors:mesh.materials.append(mat(c))
  mesh.polygons.foreach_set('material_index',ids)
  mesh.update()
  if k==46:
   bevel=ob.modifiers.new('木作边缘','BEVEL');bevel.width=.007;bevel.segments=3
   if '独立'in name:
    ob['开启']= '沿全局 Y 移动 1.18 m' if '小门' in name else '绕局部 Z 轴转 90 度'
    if '主门'in name:
     from mathutils import Matrix
     offset=Vector((-.633,-4.31,0))
     mesh.transform(Matrix.Translation(-offset));ob.location=offset
  xx,yy,zz=zip(*verts)
  blocks.append([ob.name,min(xx),min(yy),min(zz),max(xx),max(yy),max(zz)])
 s.world=bpy.data.worlds.new('天色');s.world.color=(.076,.134,.235) if night else (.56,.74,.89) if k not in [1,73,86,91]else (.91,.63,.435)
 if k==31:s.world.color=(.36,.48,.76)
 s.world.node_tree.nodes.get('Background').inputs[0].default_value=(*s.world.color,1)
 def attach(o,xyz):
  ob=bpy.data.objects.new(o.name,o);s.collection.objects.link(ob);ob.location=xyz;return ob
 cd=bpy.data.cameras.new('取景 · 主广角');cam=attach(cd,(.31,-3.52,1.79) if indoor else (2.42 if k%2 else -2.64,-11.8,4.4 if k!=61 else 6))
 if k==46:cam.location=(.12,-3.65,1.49)
 if k==31:cam.location=(1.91,-8.34,1.71)
 if indoor:cam.location=(.37+1.18*sin(k*2.13),-3.9+.18*cos(k),1.68+.44*sin(k))
 if k==1:cam.location=(1,-11,5.35)
 cd.lens=16 if indoor else 19;cd.clip_end=400;s.camera=cam
 focus=(0,2,1.42 if indoor else 4.92 if k in [61,58,113,103,77,83,84,99,90,102] else 1.75)
 if k in [12,18,86]:focus=(0,2,.26);cam.location=(2,-10,6.35)
 if k==46:focus=(0,2,1.31);cd.lens=18
 if k==31:focus=(-.83,6.82,2.46);cd.lens=23
 cam.rotation_euler=(Vector(focus)-cam.location).to_track_quat('-Z','Y').to_euler()
 sun=bpy.data.lights.new('天光','SUN');sun.energy=1.24 if night else 3.38;sun.angle=.13
 if k==31:sun.energy=1.2
 sun.color=(.58,.69,1)if night else (1,.82,.61)
 attach(sun,(0,0,10)).rotation_euler=(.69,-.48,.25)
 if indoor or night:
  a=bpy.data.lights.new('补光','AREA');a.energy=490 if indoor else 780;a.shape='DISK';a.size=5;a.color=(1,.69,.37)
  attach(a,(0,-1,3.63 if indoor else 5))
 if k==31:
  watch=attach(bpy.data.cameras.new('墙头六人 · 低机位'),(2.73,-4.11,1.48));watch.data.lens=20
  watch.rotation_euler=(Vector((-3.3,-2.68,4.75))-watch.location).to_track_quat('-Z','Y').to_euler()
  for i in range(6):
   loc=(-4.01,-7.07+i*1.45,3.62)
   m=bpy.data.objects.new('巡道站位 '+str(i+1),None);s.collection.objects.link(m);m.location=loc;m.empty_display_size=.36
  for pos in [(0,10,4.5),(2,-2,5)]:
   fill=bpy.data.lights.new('晨间漫射','AREA');fill.energy=410;fill.size=4;attach(fill,pos)
 if k==46:
  for who,x,y in [('郭靖 · 停步',.12,1.63),('欧阳锋 · 逼近',-.67,1.91),('欧阳克 · 绕后',.24,.83),('小门外 · 待入',-4.47,2.05)]:
   m=bpy.data.objects.new(who,None);s.collection.objects.link(m);m.location=(x,y,.01);m.empty_display_size=.19
  l=bpy.data.lights.new('门后暖光','POINT');l.energy=40;l.color=(1,.5,.21);attach(l,(-4.4,1.3,1.92))
  sidecam=attach(bpy.data.cameras.new('侧拍 · 左门开'),(1.36,-.14,1.48));sidecam.data.lens=25
  sidecam.rotation_euler=(Vector((-2.86,1.95,1.18))-sidecam.location).to_track_quat('-Z','Y').to_euler()
  rev=attach(bpy.data.cameras.new('反打 · 舱门'),(.38,3.96,1.53));rev.data.lens=17
  rev.rotation_euler=(Vector((-.93,-1,1.21))-rev.location).to_track_quat('-Z','Y').to_euler()
  a.energy=149;a.size=2;aobj=bpy.data.objects[a.name];aobj.location=(0,-1,2.46)
  light=bpy.data.lights.new('舱口天光','AREA');light.energy=227;light.size=2.5;attach(light,(1.54,1.43,2.44))
 if k==5:
  flake=bpy.data.lights.new('雪地补光','AREA');flake.energy=340;flake.size=7;attach(flake,(0,0,6))
 s['source_line']=r['anchor'];s['design']=r['design'];s['stage']='空间预演模型'
 s.render.engine='CYCLES';s.cycles.samples=24 if k==46 else 4;s.cycles.max_bounces=2;s.cycles.use_denoising=True;s.cycles.denoiser="OPTIX"
 prefs=bpy.context.preferences.addons['cycles'].preferences
 prefs.compute_device_type='OPTIX';prefs.refresh_devices()
 if any(t.type=='OPTIX' for t in prefs.devices):
  for t in prefs.devices:t.use=t.type=='OPTIX'
  s.cycles.device='GPU'
 s.render.resolution_x=3200;s.render.resolution_y=1800;s.render.resolution_percentage=100
 s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94;s.render.filepath='//../'+pic.name
 for screen in bpy.data.screens:
  for area in screen.areas:
   if area.type=='VIEW_3D':
    area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.shading.color_type='MATERIAL'
 bpy.ops.wm.save_as_mainfile(filepath=str(model))
 (p/'_internal').mkdir(exist_ok=True)
 (p/'_internal/model.json').write_text(json.dumps(dict(camera=list(cam.location),target=focus,lens=cd.lens,bounds=blocks),ensure_ascii=False),encoding='utf8')
 if render:
  bpy.ops.render.render(write_still=True)
  if k==46:
   s.camera=rev;s.render.filepath='//../bg46_舱门反打.jpg';bpy.ops.render.render(write_still=True)
   gate=bpy.data.objects['独立左侧小门 · 叔侄入场'];gate.location.y=1.18
   s.camera=sidecam;s.render.filepath='//../bg46_左门开启.jpg';bpy.ops.render.render(write_still=True)
   gate.location.y=0;s.camera=cam;s.render.filepath='//../'+pic.name
  if k==31:
   s.camera=watch;s.render.filepath='//../bg31_墙头机位.jpg';bpy.ops.render.render(write_still=True)
 (p/"_internal/final_layout.json").write_text('{"pass":"layout"}')
 print('BUILT',k,flush=True)
args=sys.argv[sys.argv.index('--')+1:]
for r in data:
 if r['key'].startswith('bg')and (not args or r['key'][2:] in args):build(r)

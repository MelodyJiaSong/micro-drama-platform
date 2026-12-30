"""余杭门前实景 · 石板毛边、斑驳粉灰、巷后接景和树下的低矮植被。"""
from roomlib import *
def age(m,kind):
 tree=m.node_tree;N=tree.nodes;L=tree.links
 bs=N.get('Principled BSDF')
 def node(key,x,y):
  n=N.new('ShaderNode'+key);n.location=(x,y);return n
 coord=node('NewGeometry',-1360,600)
 def noise(scale,detail,rough,x,y):
  n=node('TexNoise',x,y);n.inputs['Scale'].default_value=scale
  n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=rough
  L.new(coord.outputs['Position'],n.inputs['Vector'])
  return n.outputs['Fac']
 def ramp(inp,spec,x,y):
  r=node('ValToRGB',x,y);v=r.color_ramp
  v.interpolation='EASE'
  for i,(a,b)in enumerate(spec):
   f=v.elements[0]if not i else v.elements[-1]if i==len(spec)-1 else v.elements.new(a)
   f.position=a;f.color=(*col(b),1)
  L.new(inp,r.inputs[0]);return r.outputs['Color']
 def mult(a,b,t,x,y,mode='MULTIPLY'):
  n=node('MixRGB',x,y);n.blend_type=mode;n.inputs[0].default_value=t
  L.new(a,n.inputs[1]);L.new(b,n.inputs[2]);return n.outputs[0]
 prev=bs.inputs['Base Color'].links[0].from_socket
 old=bs.inputs['Normal'].links[0].from_socket
 meso=noise(1.86 if kind=='lime'else 2.33,7.4,.72,-1080,615)
 fine=noise(69,4.1,.664,-800,843)
 broad=noise(.503,5.3,.587,-1106,892)
 if kind=='lime':
  dirt=ramp(meso,[(.243,'5C4936'),(.366,'997153'),(.378,'A38460'),(.419,'E7C4A0'),(.53,'FCF6E5'),(.793,'B69C75')],-712,555)
  sea=ramp(broad,[(.29,'6C614C'),(.41,'E5DDCC'),(.754,'F5E2CA')],-702,956)
 else:
  dirt=ramp(meso,[(.212,'545338'),(.38,'A5987F'),(.465,'D3D4BD'),(.63,'F5EBD4'),(.83,'878067')],-733,601)
  sea=ramp(broad,[(.288,'675D4E'),(.436,'BEB090'),(.766,'FAEFE3')],-748,935)
  rough=ramp(broad,[(.26,'888888'),(.38,'A0A0A0'),(.528,'DADADA'),(.72,'F3F3F3')],-332,1035)
  L.new(rough,bs.inputs['Roughness'])
 pix=ramp(fine,[(.312,'726550'),(.489,'EDE8D9'),(.717,'FFFFFF')],-373,846)
 patina=mult(mult(prev,dirt,.768,-356,491),sea,.475,-81,551)
 tint=mult(patina,pix,.542,103,603)
 L.new(tint,bs.inputs['Base Color'])
 for i,(src,h,s)in enumerate(((meso,.026,.576),(fine,.006,.396))):
  b=node('Bump',387+231*i,-401)
  b.inputs['Distance'].default_value=h;b.inputs['Strength'].default_value=s
  L.new(src,b.inputs['Height']);L.new(old,b.inputs['Normal'])
  old=b.outputs['Normal']
 L.new(old,bs.inputs['Normal'])
 bs.location=(993,260);N.get('Material Output').location=(1348,260)

def dress(R):
 rng=random.Random(1230481);U=rng.uniform
 for m in bpy.data.materials:
  label=m.name.split(' · ')[-1]
  if label.startswith(('旧姜黄泥灰','石巷泥墙')):age(m,'lime')
  if label.startswith(('老青石','井石','巷内瓦')):age(m,'stone')
 B=R.box;T=R.thread
 R.group('green','墙角青苔、雨后瓦迹、沿阶草')
 # A real ground behind the bamboo, including the gap between the lane and the left edge of the court.
 clay=mat('河滩老土','61594A',.934,style='stone')
 B('巷后矮地',0,-32.48,-.189,54.08,20.768,.196,clay)
 B('院后土埂',14.247,-30.97,-.089,14.415,8.996,.149,clay)
 B('院西余地',-14.224,-28.992,-.092,18.83,8.132,.162,clay)
 # Stone lane continues with a joint laid perpendicular at the exit, then turns west.
 for j in range(5):
  for i in range(15):
   x=-1.142-i*.624;y=-38.375-j*.648
   B('巷尾路面',x,y,-.06+U(-.002,.002),.61,.638,.112,clay,.012)
 # Willow, sweet olive and bamboo at different depths close the horizon. Keep a clear lane at centre.
 dyes=[mat('绿荫'+str(i),c,.746,style='leaf',glow=.067)for i,c in enumerate(['6B7638','879150','495722','758046','4C5C2D','7E763A','939559','3D4620'])]
 def clump(name,rows):
  verts=[];faces=[];colour=[]
  for x,y,z,rx,ry,rz,count,scale in rows:
   for _ in range(count):
    a=U(0,2*pi);h=U(-.98,.99);r=U(.4,1)**.32
    dx=cos(a)*r*sqrt(1-h*h);dy=sin(a)*r*sqrt(1-h*h)
    o=V((x+rx*dx,y+ry*dy,z+rz*h*r))
    if o.z<.018:continue
    if name in ("树后密篁","屋脊后树冠") and -5.62<o.x<.44 and o.y< -24.32:continue
    a=U(0,2*pi);t=U(.64,1.38)*scale
    d=V((cos(a),sin(a),U(-.91,.67)))*t
    b=V((-sin(a),cos(a),U(-.45,.45)))*t*.29
    c=o+d*.5;n=len(verts)
    verts.extend((o,c+b,c+V((0,0,.09*t)),c-b,o+d))
    faces.extend(((n,n+2,n+1),(n,n+3,n+2),(n+2,n+4,n+1),(n+2,n+3,n+4)))
    colour.extend([rng.choice([0,2,3,4,4,5,7]if h<0 else [0,0,1,1,2,3,4,5,6])]*4)
  ob=R.mesh(name,verts,faces,dyes[0])
  for m in dyes[1:]:ob.data.materials.append(m)
  for p,v in zip(ob.data.polygons,colour):p.material_index=v
  return ob
 shrub=[]
 for j in range(28):
  for i in [1,-1]:
   x=7.25+j*.323 if i==1 else -5.063-j*.224
   y=U(-28.377,-27.229)if i==1 else U(-27.16,-25.56)
   shrub.append((x,y,U(.33,1.026),U(.76,1.15),.77,U(.72,1.462),668,.181))
 for j in range(43):
  x=-11.58+.656*j;h=U(2.512,5.276)
  shrub.append((x,U(-38.18,-33.412),h,U(1.341,2.507),1.645,U(1.167,2.516),935,.381)) if x>-.32 or x<-4.91 else None
 for x,y,h,r in [(-7.296,-30.72,5.477,2.437),(8.46,-29.968,4.862,2.367),
                (12.059,-30.571,5.187,2.301),(-7.616,-26.101,4.819,1.703),(3.173,-33.261,5.121,2.496)]:
  for u in range(6):
   a=u*1.047
   shrub.append((x+1.68*cos(a),y+1.48*sin(a),h+U(-1.003,.611),r,r*.893,r*.846,1548,.36))
 clump('树后密篁',shrub)
 low=[]
 for i in range(72):
  x=U(6.955,12.674);y=U(-26.501,-25.513);h=U(.122,.484)
  low.append((x,y,h*.625,.249,.238,h*.67,64,.112))
 for i in range(96):
  x=rng.choice([U(-4.122,-3.843),U(-1.403,-.876)]);y=U(-36.11,-26.942);h=U(.057,.427)
  low.append((x,y,h*.41,U(.126,.277),.208,h*.69,53,.108))
 for i in range(57):
  x=U(-.774,6.925)
  if 2.128<x<4.669:continue
  h=U(.083,.214);low.append((x,U(-26.512,-26.248),h*.443,.293,.143,h*.672,47,.098))
 for i in range(34):
  a=U(.1,6.241)
  if -.11<sin(a)<.7 and cos(a)>.78:continue
  low.append((-.72+.913*cos(a),-20.731+.921*sin(a),.069,.132,.136,.104,15,.077))
 clump('巷边草和井缝草',low)
 ivy=[];wire=mat('藤枝','4A4124',.856,style='wood',axis=2)
 for j in range(12):
  x=U(-.326,1.264) if j<4 else U(5.12,6.872);l=U(.316,1.39)
  path=[(x+.068*sin(i*.686+.452*j)+.013*i,-26.44-.028*cos(i*.395),3.305-i*l/22)for i in range(23)]
  T('垂藤',path,.009,wire,True)
  for h in range(0,22,2):
   a,b,c=path[h];ivy.append((a,b,c,.058,.083,.068,9,.103))
 clump('墙藤',ivy)
 # Patchy old mortar, damp staining and irregularly clustered moss on the well.
 moss=[mat('苔衣'+str(j),c,.871,style='stone')for j,c in enumerate(['444423','6C6B3F','404120','535A2D'])]
 v=[];f=[];idx=[]
 for _ in range(2896):
  alpha=U(-pi,pi);z=U(.026,.809)
  if sin(7*alpha+z*4)+cos(34*z+alpha*1.98)<.38:continue
  r=.887 if z<.688 else .934
  size=U(.003,.037);k=len(v)
  for q in range(6):
   a=alpha+size*cos(q*pi/3);h=z+U(.88,1.25)*size*sin(q*pi/3)
   v.append((-.72+r*cos(a),-20.731+r*sin(a),h))
  v.append((-.72+(r+.011)*cos(alpha),-20.731+(r+.011)*sin(alpha),z))
  f.extend([(k+q,k+(q+1)%6,k+6)for q in range(6)]);idx+=[rng.randint(0,3)]*6
 ob=R.mesh('井石苔痕',v,f,moss[0])
 for m in moss[1:]:ob.data.materials.append(m)
 for p,v in zip(ob.data.polygons,idx):p.material_index=v
 # One curved carrying handle physically attached to the pail, not a second bucket.
 X,Y=-.72+.284,-20.731+.69
 for s in (-1,1):
  R.lathe('提梁铆钉',X+s*.176,Y,1.161,[(0,.017),(.036,.016)],R.bronze,16,(0,s*pi/2,0))
 R.thread('提梁',[(X+.195*cos(a),Y,1.17+.342*sin(a))for a in [i*pi/36 for i in range(37)]],.012,R.bronze,True)
 R.rod('提梁手握',(X-.067,Y,1.508),(X+.067,Y,1.508),.018,'沿',N=15)
 # Sun reaches the bend, the crown of the west wall and a patch between the ash trees.
 R.light('巷后阳光',(-2.451,-34.672,6.836),(-2.33,-34.95,.182),2561,(1,.868,.659),.273,kind='SPOT',angle=.627)
 R.light('檐口树影',(-7.627,-13.27,10.096),(1.244,-25.441,1.81),15641,(1,.833,.619),.226,kind='SPOT',angle=.819)
 R.light('西墙返照',(-1.436,-25.927,6.814),(-4.051,-28.598,1.417),1142,(1,.911,.756),.938,kind='SPOT',angle=1.04)
 R.light('巷中天光',(-2.541,-28.13,7.881),(-2.584,-31.028,.564),1871,(.973,.969,1),1.012,kind='SPOT',angle=.729)
 R.light('巷底天光',(-2.397,-39.813,5.129),(-2.37,-41.917,1.743),1829,(1,.934,.763),.634,kind='SPOT',angle=1.662)
 R.light('巷口石面',(-2.479,-26.899,4.669),(-2.744,-26.41,.015),638,(.991,.954,.792),.637,kind='SPOT',angle=1.291)
 R.light('井边反光',(-.215,-22.386,5.52),(-1.847,-23.979,.671),679,(1,.949,.808),1.338,kind='SPOT',angle=1.223)
 R.light('晒衣架柔光',(1.26,-21.917,4.926),(2.167,-26.08,1.384),641,(1,.868,.747),1.163,kind='SPOT',angle=1.557)
 R.light('门前浮光',(-6.041,-19.835,11.049),(2.166,-21.124,.025),11421,(1,.836,.664),.154,kind='SPOT',angle=.965)

 # The screen-left yard return and its service gate, set outside PAL's walkable apron.
 R.group('returnwall','门前西墙 · 窄门、树影和水缸')
 lime=mat('西墙旧灰','AD9C7F',.946,style='stone')
 age(lime,'lime')
 x=-8.441;tile=R.C['tile']
 for a,b in [(-24.731,-19.041),(-17.436,-13.001)]:
  B('西厢院墙',x,(a+b)*.5,1.57,.265,b-a,3.231,lime,.019)
  for j in range(3):
   B('墙脚青砖',x+.084,(a+b)*.5,.061+.129*j,.25,b-a,.131,tile,.007)
 for sign in (-1,1):
  B('西墙瓦檐',x+sign*.223,-18.798,3.239,.517,12.078,.126,tile,.005,(0,sign*.39,0))
  for i in range(67):
   y=-24.795+i*.18
   R.rod('西墙檐头灰瓦',(x,y,3.373),(x+sign*.501,y,3.186),.061,tile,N=10)
 B('墙上瓦脊',x,-18.796,3.399,.133,12.196,.139,tile,.005)
 B('门楣上泥墙',x,-18.238,2.868,.279,1.608,.611,lime,.016)
 B('院墙门楣',x+.052,-18.238,2.519,.308,1.866,.142,'柜',.014)
 for j in (-1,1):B('西门抱框',x+.043,-18.238+j*.796,1.242,.237,.143,2.489,'柜',.012)
 for j in range(10):B('西门厚板',x,-18.895+j*.146,1.231,.193,.142,2.419,'旧',.006)
 R.lathe('扣座',x+.108,-18.574,1.126,[(0,.116),(.024,.107)],R.bronze,19,(0,pi/2,0))
 R.thread('西门扣',[(x+.15,-18.568+.089*cos(a),1.041+.088*sin(a))for a in [i*pi/14 for i in range(28)]],.012,R.bronze,True,True)
 R.pin('门左大缸',R.vessel('门边储水缸',-7.739,-13.936,-.004,1.092,'jar',R.iron))
 R.flower(-6.929,-13.494,.0,1.342,True)
 R.flower(13.093,-13.518,0,1.538,True)
 # Old trees on the far bank break the roof line. Low leaves cast real moving-view parallax.
 R.group('banks','远岸树冠与落叶')
 clump('屋脊后树冠',[(U(-6.373,11.83),U(-41.06,-37.727),U(7.496,9.107),U(2.484,3.714),2.083,2.532,1854,.402) for j in range(16)])


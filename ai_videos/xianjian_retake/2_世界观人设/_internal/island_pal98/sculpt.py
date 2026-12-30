"""水月宫造像。连续曲面表情、刻线、衣褶和手掌均为真实网格，坐标以莲座中心为原点。"""
import bpy,os,sys,numpy as np
from math import pi,tau
from mathutils import Vector,Matrix
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(__file__))
sin,cos=np.sin,np.cos
def cap(v):return np.clip(v,0,1)
def ease(v):
 v=cap(v);return v*v*(3-2*v)
def bell(x):return np.exp(-np.square(x))
def rgb(t):
 return tuple((i/255)**2.16 for i in bytes.fromhex(t))+(1,)
def skin(style):
 params={
 'locks':('螺发 · 朱黑退色','100F0D','21201C','584B39',.236,.68),
 'cast':('古铜 · 香火与积年鎏金','29241D','705943','B69E70',.535,.579),
 'jade':('青白石 · 细晶云纹','736856','CDBEA5','F3E5CD',.034,.655),
 'moss':('岸畔石身 · 青苔与烟痕','29352A','697667','A9A895',.048,.791),
 'lake':('水际观音 · 石灰岩','6C7463','BDBDAC','F4EDDB',.019,.711),
 'finial':('金铜 · 凸棱','50331F','A4763B','DFC280',.72,.433),
 'inlay':('阴刻 · 结垢','2C261F','5C4733','AE9370',.39,.63)}
 name,low,middle,high,metal,rough=params[style]
 name='仙灵 · '+name
 if name in bpy.data.materials:return bpy.data.materials[name]
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=rgb(middle);m.roughness=rough;m.metallic=metal
 net=m.node_tree;n=net.nodes;link=net.links.new;bs=n.get('Principled BSDF')
 def block(key,x,y):
  q=n.new('ShaderNode'+key);q.location=x,y
  return q
 bs.location=210,105;n.get('Material Output').location=568,103
 bs.inputs['Metallic'].default_value=metal
 p=block('NewGeometry',-1280,57)
 def noise(x,y,f,octave):
  t=block('TexNoise',x,y);t.inputs['Scale'].default_value=f;t.inputs['Detail'].default_value=octave;t.inputs['Roughness'].default_value=.695
  link(p.outputs['Position'],t.inputs['Vector']);return t.outputs['Fac']
 coarse=noise(-1030,446,5.4,7);fine=noise(-1030,7,199,3.7);grain=noise(-1030,-394,781,2)
 ramp=block('ValToRGB',-705,454)
 ramp.color_ramp.elements[0].position=.243;ramp.color_ramp.elements[0].color=rgb(low)
 ramp.color_ramp.elements[1].position=.76;ramp.color_ramp.elements[1].color=rgb(high)
 ramp.color_ramp.elements.new(.521).color=rgb(middle);link(coarse,ramp.inputs['Fac'])
 tint=block('Attribute',-525,235);tint.attribute_name='刻深'
 shading=block('MixRGB',-30,425);shading.blend_type='MULTIPLY';shading.inputs[0].default_value=1
 link(tint.outputs['Fac'],shading.inputs[2]);link(ramp.outputs[0],shading.inputs[1]);link(shading.outputs[0],bs.inputs['Base Color'])
 rng=block('MapRange',-491,25);rng.inputs['To Min'].default_value=rough-.201;rng.inputs['To Max'].default_value=rough+.193
 link(fine,rng.inputs[0]);link(rng.outputs[0],bs.inputs['Roughness'])
 normal=None
 for i,(freq,strength,dist)in enumerate([(coarse,.255,.0027),(fine,.293,.00078),(grain,.233,.00019)]):
  t=block('Bump',-680+234*i,-370);t.inputs['Strength'].default_value=strength;t.inputs['Distance'].default_value=dist;link(freq,t.inputs['Height'])
  if normal is not None:link(normal,t.inputs['Normal'])
  normal=t.outputs['Normal']
 link(normal,bs.inputs['Normal']);m['雕像']='米制石肌。5.4/m 为晶脉，199/m 与 781/m 为表面砂粒和微凿痕。'
 return m
def vec(x,y,z):return np.stack(np.broadcast_arrays(x,y,z),axis=-1)
def curve(keys,t):
 # Centripetal tangents with bounded interpolation at the two ends.
 a=np.array(keys,dtype=float)
 u=cap(t)*(len(keys)-1)
 i=np.minimum(u.astype(int),len(keys)-2);d=np.expand_dims(u-i,-1)
 l=a[np.maximum(0,i-1)];p=a[i];q=a[i+1];r=a[np.minimum(i+2,len(keys)-1)]
 return p+.5*d*(q-l+d*(2*l-5*p+4*q-r+d*(3*p-3*q+r-l)))
def profile(z,keys):
 v=np.array(keys,dtype=float);return np.interp(z,v[:,0],v[:,1])
def polar(m,n,wrap=True):
 return np.linspace(0,1,n)[:,None],np.linspace(0,tau,m,endpoint=not wrap)[None,:]
def unit(x):return x/np.maximum(1e-13,np.linalg.norm(x,axis=-1,keepdims=True))
class Stone:
 def __init__(self,part,c,origin,h,angle,color,seat=False):
  self.part=part;self.c=c;self.origin=Vector(origin);self.size=h;self.angle=angle;self.color=color;self.seat=seat
  self.reset()
 def reset(self):
  self.verts=[];self.faces=[];self.shadow=[];self.count=0
 def patch(self,points,shade=1.,cyclic=True,reverse=False,caps=False):
  height,n,_=points.shape
  indices=np.arange(self.count,self.count+height*n).reshape(-1,n)
  k=indices[:-1];j=np.roll(k,-1,axis=1)
  if not cyclic:k=k[:,:-1];j=j[:,:-1]
  faces=np.stack([k,j,j+n,k+n],-1).reshape(-1,4)
  if reverse:faces=faces[:,::-1]
  self.faces.append(faces.astype('int32'))
  self.verts.append(points.reshape(-1,3).astype('float32'))
  self.shadow.append(np.broadcast_to(shade,(height,n)).reshape(-1).astype('float32'))
  self.count+=height*n
  if caps:
   for end in (0,height-1):
    r=indices[end];q=np.roll(r,-1)
    if (end==0)!=reverse:r,q=q,r
    c=np.full_like(r,self.count)
    self.faces.append(np.stack([r,q,c],-1).astype('int32'))
    self.verts.append(points[end].mean(axis=0)[None,:]);self.count+=1;self.shadow.append(np.array([.9],np.float32))
 def emit(self,name,style=None):
  if not self.count:return None
  name0=name
  if not name.startswith('莲座底'):name='雕 · '+name
  g=bpy.data.meshes.new(name)
  vs=np.ascontiguousarray(np.concatenate(self.verts),np.float32)
  fs=np.concatenate([t.ravel()for t in self.faces])
  sizes=np.concatenate([np.full(len(t),t.shape[1],np.int32)for t in self.faces])
  starts=np.cumsum(sizes,dtype=np.int32)-sizes
  g.vertices.add(len(vs));g.vertices.foreach_set('co',vs.ravel())
  g.loops.add(len(fs));g.loops.foreach_set('vertex_index',fs)
  g.polygons.add(len(starts));g.polygons.foreach_set('loop_start',starts)
  g.polygons.foreach_set('use_smooth',np.ones(len(starts),np.bool_))
  shade=g.attributes.new('刻深','FLOAT','POINT');shade.data.foreach_set('value',np.clip(np.concatenate(self.shadow).astype('float32'),.078,1.26))
  g.update(calc_edges=True)
  g.materials.append(skin(style or self.color))
  ob=bpy.data.objects.new(name,g);self.c.objects.link(ob)
  ob.location=self.origin;ob.rotation_euler[2]=self.angle;ob.scale=(self.size,)*3
  ob['part']=self.part;ob['circulation']=False;ob['造像部位']=name0
  self.reset()
  return ob
 def strand(self,p,r,width=None,normal=(1,0,0),sides=11,tint=.94,pattern=0):
  # Tubes sweep along a parallel frame and close at the two ends.
  p=np.array(p).reshape(-1,3)
  tangent=unit(np.gradient(p,axis=0));nrm=np.array(normal,dtype=float)
  across=unit(np.cross(tangent,nrm))
  unstable=(np.linalg.norm(across,axis=1)<.4)
  if np.any(unstable):across[unstable]=unit(np.cross(tangent[unstable],(0,1,0)))
  outward=unit(np.cross(across,tangent))
  t,a=polar(sides,len(p));u=np.asarray(r).reshape(-1,1);v=np.asarray(r if width is None else width).reshape(-1,1)
  factor=1+pattern*(sin(5*a+2*t)+.61*sin(11*a-3*t))
  points=p[:,None,:]+(outward[:,None,:]*(u*cos(a))[...,None]+across[:,None,:]*(v*sin(a))[...,None])*factor[...,None]
  self.patch(points,tint,caps=True)
 def ell(self,center,dims,tilt=0,rot=0,m=20,n=14,tint=1):
  z,a=polar(m,n);h=(z-.5)*(pi-.002)
  x,y,q=dims[0]*cos(a)*cos(h),dims[1]*sin(a)*cos(h),dims[2]*sin(h)
  x,q=x*cos(tilt)-q*sin(tilt),q*cos(tilt)+x*sin(tilt)
  self.patch(vec(x*cos(rot)-y*sin(rot),x*sin(rot)+y*cos(rot),q)+np.array(center),tint,caps=True)
 def ring(self,z,rx,ry,radius,tint=1,offset=0):
  q=np.linspace(0,tau,105)
  self.strand(vec(rx*cos(q)+offset,ry*sin(q),z),radius,normal=(0,0,1),sides=9,tint=tint)
 def spin(self,keys,lobes=0,flute=0,shade=1.,m=108):
  t,a=polar(m,4*len(keys));z,x,r,w=np.moveaxis(curve(keys,t),-1,0)
  amp=1+flute*cos(lobes*a)
  self.patch(vec(x+r*cos(a)*amp,w*sin(a)*amp,z),shade,caps=True)
 def face(self):
  # The orbital rim, lids, mouth and nostrils come out of a single surface.
  W=.117 if self.seat else .066
  H=.792 if self.seat else .814
  t,a=polar(288,202)
  z=-1.048+2.116*t
  nodes=[(-1.048,.011,.014,.566),(-1.023,.149,.202,.559),(-.979,.304,.345,.491),(-.908,.426,.447,.394),(-.793,.579,.586,.246),(-.586,.737,.714,.109),(-.402,.864,.779,.036),(-.243,.908,.827,.001),(-.04,.931,.854,.001),(.174,.922,.856,.011),(.36,.932,.847,.014),(.58,.881,.798,.004),(.821,.69,.626,-.031),(.966,.499,.415,-.056),(1.068,.013,.015,-.091)]
  u=np.interp(z,[q[0]for q in nodes],np.linspace(0,1,len(nodes)))
  z,rad,b,ofs=np.moveaxis(curve(nodes,u),-1,0)
  y=b*sin(a)
  ax=abs(y);f=ease((cos(a)-.12)/.51)
  out=ofs+rad*cos(a)
  def B(w,h,r,s):return bell((ax-w)/r)*bell((z-h)/s)
  relief=.073*B(.435,-.339,.325,.265)+.034*B(.327,-.563,.316,.251)
  k=cap((ax-.107)/.506);ends=np.maximum(sin(pi*k),0)
  eye=-.109+.051*k-.039*sin(pi*k)
  brow=.111+.099*sin(pi*k*.937)+.041*k
  relief-=.065*B(.37,-.02,.263,.151)
  relief+=.059*B(.337,.174,.329,.103)
  relief+=.033*bell((z-brow)/.044)*ends**.54
  relief+=.077*bell((z-eye-.063)/.095)*ends**.709
  relief+=.029*bell((z-eye+.039)/.05)*ends**.526
  relief-=.047*bell((z-eye)/.0145)*ends**.43
  relief-=.016*bell((z-eye-.132*ends**.61)/.017)*ends
  # Recessed canthi and the thin shadow of the eyelid. No floating linework.
  shadows=(.28*bell((z-brow)/.027)+.755*bell((z-eye)/.019)+.147*bell((z-eye-.128*ends**.59)/.021))*ends**.467
  relief+=.148*B(0,-.118,.096,.342)+.067*B(0,.075,.166,.166)
  relief+=.186*B(0,-.317,.12,.112)+.117*B(.121,-.351,.066,.068)
  relief-=.055*B(.093,-.394,.048,.021)
  relief-=.039*B(.192,-.366,.029,.058)
  relief+=.033*B(0,-.393,.051,.061)
  relief+=.029*B(.054,-.478,.034,.091)+.029*B(0,-.584,.228,.184)
  shadows+=.663*B(.1,-.392,.048,.021)+.173*B(.196,-.345,.026,.063)
  line=-.589+.028*(ax/.277)**2+.008*sin(23*ax)
  rise=.059-.019*bell(ax/.046)
  spread=bell((ax/.243)**2)
  relief+=(.051*bell((z-line-rise)/.043)+.062*bell((z-line+.057)/.055)-.025*bell((z-line)/.014))*spread
  relief-=.03*B(.254,-.555,.028,.031)+.036*B(0,-.736,.161,.046)
  relief+=.057*B(0,-.86,.218,.113)
  shadows+=.71*bell((z-line)/.015)*spread+.27*B(.252,-.56,.032,.024)
  relief+=.028*B(0,.327,.026,.026)-.011*B(0,.327,.041,.04)
  face=vec(.011+W*(out+f*relief),y*W,H+z*W)
  self.patch(face,1-f*shadows,caps=True)
  self.emit('面轮廓')
  for s in (-1,1):
   u,a=polar(48,48);r=(.074+.145*bell((u-.664)/.289)+.037*bell((u-.133)/.127))*np.maximum(sin(pi*u),.013)**.44
   cc=.127+u*.906
   ear=vec(.011+W*(.028+r*.79*cos(a)),W*s*(.774+.167*bell((u-.712)/.347)+.041*bell((u-.102)/.423)+r*.61*sin(a)),H+W*(-.752+u*.948))
   self.patch(ear,.87+.1*cos(a),reverse=s<0,caps=True)
   u=np.linspace(0,1,48)
   self.strand(vec(.011+W*(.074+.075*sin(pi*u)),s*W*(.843+.135*sin(pi*u*.85)),H+W*(-.681+.799*u)),W*(.013+.029*sin(pi*u)),normal=(0,1,0))
  self.emit('耳廓与垂珠')
  # Hair follows the temples and runs down the nape.
  t,a=polar(160,42)
  cut=.31+.319*cos(a)+.048*cos(5*a)
  h=cut+(1.23-cut)*t
  r=(.951-.063*t)*np.sqrt(np.maximum(.009,1-((h-.356)/.89)**2))+.023*sin(44*a+5*t)
  self.patch(vec(.011+W*(r*cos(a)-.117),W*r*.984*sin(a),H+W*h),.65+.052*sin(44*a+5*t),caps=True)
  for s in (-1,1):
   t=np.linspace(0,1,65)
   self.strand(vec(.011+W*(.084-.50*sin(t*2.51)),W*s*(.77+.063*sin(1.8*pi*t)),H+W*(.696-1.396*t)),W*(.113-.071*t),pattern=.111)
  self.emit('梳发与鬓角')
  return H,W

 def headdress(self,H,W):
  # Circlet, beaded rims, chased lotus leaves and a tapering central crest.
  big=self.seat
  def at(x,y,z):return (.011+W*x,W*y,H+W*z)
  def gem(x,y,z,depth,width,rise,rot=0,tint=1):
   self.ell(at(x,y,z),(depth*W,width*W,rise*W),rot=rot,tint=tint,m=16,n=10)
  if self.seat:
   self.spin([[H+W*z,.011+W*x,W*r,W*r]for z,x,r in [(.512,-.075,.771),(.683,-.074,.874),(.921,-.093,.812),(1.101,-.104,.652),(1.175,-.106,.386),(1.241,-.115,.306),(1.331,-.117,.31),(1.431,-.101,.218),(1.451,-.115,.04)]],26,.031,.831)
   for j,(h,r,n) in enumerate([(.593,.849,26),(.744,.855,25),(.889,.795,23),(1.023,.692,20),(1.137,.502,15),(1.231,.312,11),(1.364,.241,9)]):
    for a in (np.arange(n)+.5*(j%2))*tau/n:
     gem(-.089+r*cos(a),r*sin(a),h+.076*cos(a)*(1-j/6),.094,.104,.096,a,.883+.083*sin(7*a))
   self.emit('螺发与素髻','locks')
   for j in range(2):
    v=np.linspace(0,tau,111)
    self.strand(vec(.011+W*(.866*cos(v)-.071),W*.867*sin(v),H+W*(.522+.052*j+.072*cos(v)-.089*bell(sin(v)/.161))),W*.022,normal=(0,0,1))
   self.emit('细绦','finial')
   return
  capZ=1.87
  self.spin([[H+z*W,.011+W*x,W*r,W*r]for z,x,r in [(.57,-.089,.67),(.81,-.073,.856),(1.06,-.071,.719),(capZ*.878,-.075,.626),(capZ,-.037,.39),(capZ+.07,-.06,.126)]],34,.043,.875)
  for j in range(3):
   t=np.linspace(0,1,141);a=t*tau
   h=.618+.069*j+.081*cos(a)+.014*cos(8*a+.3)
   r=.879-.016*j
   self.strand(vec(.011+W*(r*cos(a)-.048),W*r*sin(a),H+W*h),W*(.033 if j!=1 else .039),normal=(0,0,1),tint=1.043)
  for j in range(21):
   a=tau*j/21
   gem(.891*cos(a)-.053,.891*sin(a),.688+.082*cos(a),.033,.039,.039,a)
  for j in range(15):
   a=tau*j/15
   t,u=polar(14,20)
   w=(.045+.161*sin(pi*t)**.673)*(1-t**4)
   h=.77+.07*cos(a)+t*(.405+.093*cos(7*a)+.158*(not big))
   radius=.801-.171*t+.067*t**7+.048*cos(u)
   q=w*sin(u)
   self.patch(vec(.011+W*(radius*cos(a)-q*sin(a)-.046),W*(radius*sin(a)+q*cos(a)),H+W*h),.836+.146*cos(2*u),caps=True)
   v=np.linspace(0,1,21);r=.853-.172*v+.071*v**7
   h=.77+.07*cos(a)+v*(.405+.093*cos(7*a)+.158*(not big))
   self.strand(vec(.011+W*(r*cos(a)-.045),W*r*sin(a),H+W*h),W*(.008+.014*sin(pi*v)))
  for j in range(2 if big else 3):
   self.ring(H+W*(capZ-.188+j*.117),W*(.588-j*.078),W*(.582-j*.078),.041*W,.95,.011-.062*W)
  gem(-.05,0,capZ+.122,.147,.147,.213)
  gem(.788,0,1.056,.129,.117,.158,tint=1.13)
  self.emit('花冠与顶珠','finial'if big else self.color)
 def base(self,name):
  # Interleaved upright and inverted petals. The measured origin stays at ground contact.
  r=.422 if self.seat else .167 if self.color=='moss'else .149
  rx=r*(.619 if self.seat else 1)
  top=.098 if self.seat else .112 if self.color=='moss' else .094
  def field(z,x,t):return (top*z,0,rx*x,r*t)
  shape=[(0,.923),(.054,.968),(.11,.969),(.146,.936),(.213,.888),(.24,.911),(.28,.912),(.345,.829),(.497,.794),(.613,.836),(.773,.874),(.851,.898),(.873,.93),(.931,.936),(.959,.885),(1,.875)]
  self.spin([field(z,x,x)for z,x in shape],shade=.85,m=129)
  o=self.emit(name)
  k=28 if self.seat else 19
  for j in range(k):
   for row in [-1,1]:
    a=tau*(j+row*.242)/k
    t,q=polar(22,21)
    w=(.48+.544*sin(t*3.593))*(1-t**6)
    bend=.856+.108*sin(2.527*t)+.019*sin(q)**2
    shift=pi/k*w*sin(q)*.986
    rr=bend+.035*w*cos(q)-.027*np.abs(np.sin(q*1.98))**.75*w
    z=top*(.498+row*(.362*t-.059)+.08*sin(q)**2*t)
    self.patch(vec(rx*rr*cos(a+shift),r*rr*sin(a+shift),z),.99-.189*sin(q)**2,reverse=row<0,caps=True)
  self.emit('仰覆莲瓣')
  self.ring(top*.174,rx*.924,r*.924,.0021,.803)
  self.ring(top*.847,rx*.899,r*.899,.0023,.852)
  self.emit('座沿')
  return o
 def trunk(self):
  # One folded cloth surface, including compressive narrowing at waist and hip.
  if self.seat:
   main=[(.118,.006,.17,.22),(.286,.001,.147,.202),(.336,-.013,.133,.174),(.424,-.002,.155,.186),(.514,.002,.146,.199),(.578,-.004,.119,.193),(.621,-.012,.091,.129),(.65,-.014,.066,.083)]
  else:
   main=[(.082,.009,.092,.132),(.106,.004,.12,.134),(.143,-.009,.11,.113),(.225,-.007,.085,.087),(.327,-.001,.073,.086),(.421,.002,.074,.089),(.468,.001,.068,.075),(.521,.001,.057,.066),(.573,.006,.064,.076),(.618,.006,.071,.088),(.662,.005,.066,.102),(.683,-.001,.062,.09),(.705,-.002,.051,.056),(.721,0,.035,.036)]
  def base(t,a,depth=0):
   z,dx,r,w=np.moveaxis(curve(main,t),-1,0)
   band=sin(a*17.022+.471*sin(12*z)+.587*sin(6*a+3.128*z))
   broad=.55*sin(7*a+z*6.43)+.347*cos(11*a-10*z)
   if self.seat:
    sweep=(z-.036*(1-cos(a)))*128
    variation=.012*cos(a*15+z*5)+(.021*sin(sweep)-.009*cos(sweep*2))*ease(cos(a))*ease((.491-z)*22)
   else:
    variation=(band*.058+.038*sin(32*a+1.64*sin(z*9))+broad*.076)*(.68+.646*ease((.536-z)/.221))
    sweep=148*(z+.049*cos(2*a)+.126*sin(a+z*3))
    variation+=.048*sin(sweep)*ease((.55-z)/.077)*ease((z-.129)/.129)*ease(cos(a))
   return vec(dx+(r*(1+variation)+depth)*cos(a),(w*(1+variation)+depth)*sin(a),z)
  t,a=polar(177,136)
  self.patch(base(t,a),.985-.055*sin(a*16),caps=True)
  self.emit('盘坐式宽袍'if self.seat else'立像裙裾')
  top=main[-1][0];r=.078 if self.seat else .043
  self.spin([(top-.041,-.011,r*1.12,r*1.18),(top,-.009,r,r*1.05),(top+.028,-.012,r*.952,r),(top+.062,-.004,r*1.057,r*1.091),(top+.103,.0,r*1.16,r*1.207)],shade=.908,m=52)
  self.emit('颈')
  for i in range(3):
   self.ring(top-.016+i*.007,r*(1.11-.015*i),r*(1.13-.019*i),.00215,.828,-.008)
  self.emit('颈纹')
  if not self.seat:
   for side in [-1,1]:
    self.ell((.071,side*.053,.105),(.041,.028,.019),tilt=-.11,rot=.16*side)
    for h in range(5):self.ell((.099+.004*cos(h),side*(.042+.0069*h),.101),(.012-.00094*h,.0047,.0084),tint=.9,m=13,n=8)
   self.emit('覆足')
   # Curved panels hanging from the girdle, expanding at ground level.
   for side in (-1,1):
    t,a=polar(45,90,False);v=a/tau
    a=side*(.09+.691*v+.051*sin(5*t)+.114*(1-t))
    w=.0124+.014*ease((.7-t)/.62)
    d=w+.006*sin(v*5*pi+.602*sin(t*6.312))+.0019*cos(v*11*pi-2.23*t)
    q=base(.034+t*.502,a,d);q[:,:,2]+=.018*sin(pi*v)*(1-t)**3
    self.patch(q,.947+.052*sin(5*v*pi),False,reverse=side<0)
    for edge in [0,-1]:self.strand(q[:,edge],.00155)
   self.emit('裙褶重襞')
   # Fine beaded crescent follows the contour, resting on the robe.
   for j in range(2):
    a=np.linspace(-1.45,1.45,105);u=.347+j*.055+.203*(1-cos(a))
    b=base(u,a,.017+.011*cos(a))
    self.strand(b,.00175,normal=(0,0,1),sides=7)
    for v in b[::4]:self.ell(v,(.0032,.0033,.0045),m=9,n=6)
   self.emit('璎珞')
  if self.seat:
   # Two robe edges run along the torso, separated at the breast and gathering near the lower belly.
   for side in (-1,1):
    t,q=polar(45,112,False);v=q/tau
    u=.978-.738*t
    alpha=side*(.933-.738*t+.051*sin(4*t)+(.392+.098*t)*v)
    depth=(.011+.006*t)*(.78+.26*sin(2.13*t))+.0036*sin(16*v+2.31*t)+.0014*sin(39*v-1.316*t)
    panel=base(u,alpha,depth)
    self.patch(panel,.981+.04*sin(16*v),False,reverse=side>0)
    for h in (0,4,-1):self.strand(panel[:,h],.0023 if h==0 else .0015)
   self.emit('沿领覆肩与禅衣绦边')
   t,a=polar(102,121,False);q=a/tau
   phi=(q-.5)*2.59
   u=.237+.492*(1-cos(phi*1.06))+.179*t+.019*sin(phi*3.4+t*2)
   depth=.0168+.0079*cos(t*3*pi+.366*sin(phi))+.0044*cos(t*7*pi)+.0022*cos(11*pi*t+.611*phi)
   b=base(u,phi,depth)
   self.patch(b,.96+.056*sin(6*pi*t),False,reverse=False)
   for edge in (0,-1):self.strand(b[edge],.003,normal=(0,0,1),sides=11)
   self.emit('层叠弧襟')
   return
  # Layered broad lapels of the standing pair.
  for side in (-1,1):
   t,a=polar(52,81,False);v=a/tau
   AA=1.411 if self.seat else 1.351
   z0=.251 if self.seat else .46
   u=.934-(.593 if self.seat else .44)*t
   alpha=side*(AA*.565+.21-.59*t-.213*sin(pi*t)+(.205+.445*t)*cos(v*pi))
   d=(.026 if self.seat else .017)*(.58+sin(pi*t))+.0061*sin(v*21+3*t)+.0025*sin(43*v-4*t)
   if side<0:d+=.0085
   q=base(u,alpha,d)
   self.patch(q,.976+.057*sin(v*20),False,reverse=side<0)
   for edge in [0,-1]:self.strand(q[:,edge],.0037 if self.seat else .0022)
  self.emit('交领与细刻衣纹')
 def knees(self):
  # Cloth traces the crossed shins and forms a long arc over both knees.
  t,a=polar(184,71)
  z,x,r,w=np.moveaxis(curve([(.087,-.005,.181,.319),(.121,.001,.234,.391),(.172,.014,.257,.418),(.236,.016,.218,.403),(.266,.018,.168,.297),(.284,.002,.121,.201)],t),-1,0)
  b=22.7*t+2.91*cos(a*2)+1.519*sin(a*4)+.551*sin(a*11+2*t)
  fold=(.0052*sin(b)+.0024*cos(b*2)+.0029*cos(a*18-3*t))*(.71+.29*sin(pi*t))
  self.patch(vec(x+(r+fold)*cos(a), (w+fold)*sin(a),z+.01*cos(a*4)*sin(pi*t)),.976+.075*sin(b),caps=True)
  for s in (-1,1):
   t,a=polar(77,57);v=t*.893
   width=.076+.031*sin(t*3.75)
   r=width*cos(a);q=width*sin(a)
   fold=.0036*sin(31*t+.572*sin(a*5))+ .0021*sin(a*7+t*6)
   p=vec(.153+r-.056*t*t+fold*cos(a),s*(.299-.445*t),.229+.632*q+.053*t+.017*s+fold*sin(a))
   self.patch(p,.939+.05*sin(36*t),reverse=s<0,caps=True)
  self.emit('跏趺垂褶')


 def sleeve(self,sign):
  s=sign
  # The right palm faces out. The left hand rests against the crossed legs.
  if self.seat:
   if s==-1:
    controls=[(-.015,-.139,.567),(-.011,-.186,.555),(.009,-.211,.512),(.038,-.249,.422),(.083,-.252,.39),(.146,-.234,.422),(.183,-.206,.471),(.189,-.198,.495)]
    end=(.199,-.196,.55);aim=(-.023,.009,.128);normal=(.971,-.191,.166)
   else:
    controls=[(-.019,.128,.575),(-.016,.176,.559),(.005,.211,.511),(.027,.241,.423),(.05,.252,.367),(.107,.235,.341),(.151,.186,.338),(.177,.139,.338)]
    end=(.181,.09,.338);aim=(.018,-.121,.007);normal=(.287,.048,.97)
   w=.068
  else:
   if self.color=='moss':
    controls=[(-.009,s*.059,.669),(-.007,s*.091,.657),(.018,s*.112,.612),(.048,s*.118,.544),(.077,s*.104,.524),(.106,s*.066,.544),(.125,s*.049,.556)]
    end=(.148,s*.034,.568);aim=(.055,-s*.028,.029);normal=(-.384,-s*.34,.859)
   elif s<0 and self.color=='lake':
    controls=[(-.009,-.059,.669),(-.009,-.091,.66),(.009,-.112,.607),(.029,-.126,.548),(.063,-.127,.494),(.079,-.131,.449)]
    end=(.094,-.132,.424);aim=(.014,.018,-.061);normal=(.88,.41,.204)
   elif s<0:
    controls=[(-.009,-.059,.669),(-.009,-.091,.66),(.008,-.111,.612),(.046,-.12,.54),(.086,-.099,.51),(.117,-.056,.503)]
    end=(.127,-.025,.512);aim=(.004,.062,.018);normal=(.963,.04,-.172)
   else:
    controls=[(-.009,.059,.669),(-.009,.091,.66),(-.001,.114,.614),(.047,.122,.542),(.088,.111,.531),(.117,.092,.548),(.131,.058,.567)]
    end=(.138,.04,.599);aim=(-.01,-.018,.071);normal=(.962,.34,.06)
    if self.color=='lake':
     controls=[(-.009,.059,.669),(-.009,.091,.66),(.015,.119,.614),(.044,.139,.572),(.093,.149,.586),(.132,.139,.633),(.135,.128,.676)]
     end=(.138,.123,.709);aim=(.023,.009,.076);normal=(.986,.064,-.119)
   w=.046
  t,a=polar(65,81);pts=curve(controls,t[:,0]);direction=unit(np.gradient(pts,axis=0))
  # Project a vertical drape onto each cross section and parallel-transport folds through the elbow.
  side=unit(np.cross(direction,np.array((.748,.083,-.66))))
  out=unit(np.cross(side,direction))
  size=w*(.886+.188*sin(t*4.571)+.231*bell((t-.731)/.166)-.311*t**6)
  fold=54*t+3.71*sin(a+.809*t)+.41*cos(4*a)+1.64*t
  rad=size*(1+.042*sin(6*a+5*t)+.027*sin(fold)+.01*cos(2*fold))
  garment=pts[:,None,:]+(out[:,None,:]*cos(a)[...,None]+side[:,None,:]*sin(a)[...,None])*rad[...,None]
  garment[:,:,2]-=(.013 if self.seat else .007)*t
  self.patch(garment,.959+.065*sin(fold),caps=True)
  for i in (73,78):
   p=garment[i]
   self.strand(np.vstack([p,p[0]]),.0033 if self.seat else .002,normal=direction[i],sides=9)
  if self.seat:
   # The heavy shawl follows the bending forearm on one side and the seated lap on the other.
   t,a=polar(87,97);u=a/tau
   radius=.068+.03*sin(pi*t)
   x=.012+.024*sin(pi*t)+.079*t+.03*t**3
   y=s*(.189+.044*t+.013*sin(5*t))
   z=.547-.325*t
   folds=.078*sin(9*a+2.487*t+1.02*sin(4*t))+.024*cos(23*a-4.132*t)
   q=vec(x+radius*(1+folds)*cos(a),y+s*radius*(1+folds)*sin(a),z+.021*cos(2*a)*t**2-.027*cos(a)*t)
   self.patch(q,.956+.62*folds,reverse=s>0,caps=True)
   # Folded stole passes from side of neck over the upper arm. Its corners tuck away in the lap.
   t,a=polar(71,90,False);u=a/tau
   phase=22.5*u+2*t+1.86*sin(4*t)+2.07*sin(3*u)
   profile=.008*sin(phase)+.0031*cos(2.23*phase)
   y=s*(.074+.135*u+.032*t+.071*sin(t*pi*.78)+.003*sin(phase))
   x=-.069+.217*ease(t*1.86)+.026*t-.056*u**2+profile
   z=.615+.016*sin(6.5*t)-.051*u-.344*t**1.6+(.012+profile)*sin(5*u+t)
   panel=vec(x,y,z)
   self.patch(panel,.942+.062*sin(phase),False,reverse=s<0)
   self.strand(panel[:,0],.00325);self.strand(panel[:,4],.00164)
  else:
   # Flower-carved shoulder cloth runs over an uninterrupted bell sleeve and on to the hip.
   t,a=polar(112,98);phi=a
   y=s*(.107+.018*sin(3*t)-.013*t)
   x=.006+.021*sin(4.17*t)
   z=.253+.296*t
   phase=11*phi+.111*sin(phi*3)+1.49*t+1.39*sin(2.18*t)
   r=.014*(1-t)+.048*ease(t*2.2)-.021*t**4
   b=sin(phase)+.557*cos(22*phi-4*t)
   mantle=vec(x+.894*r*(1+.098*b)*cos(phi),y+.718*s*r*(1+.091*b)*sin(phi),z+.068*cos(phi)*((1-t)**4)+.023*sin(5*phi)*(1-t)**2)
   self.patch(mantle,.932+.064*b,reverse=s<0,caps=True)
   t,a=polar(52,83,False);v=a/tau
   fold=sin(v*29+1.19*t)+.41*cos(57*v-2*t)
   x=-.009+.097*sin(t*2.11)+.004*fold
   y=s*(.076+.064*v+.025*sin(3*t)-.029*t*t+.003*fold)
   z=.708-.386*t-.048*v+.039*sin(pi*v)*sin(pi*t)+.023*cos(2*v)*(t**3)
   self.patch(vec(x,y,z),.971+.036*fold,False,reverse=s>0)
   self.strand(vec(x[:,-1],y[:,-1],z[:,-1]),.0027)
   # Folds of the rear veil, tucked into the shoulder instead of hanging as a loose ribbon.
   t,a=polar(54,105,False);v=a/tau
   y=s*(.043+.047*ease(t*4)+.03*v-.012*sin(4*pi*t)+.006*cos(19*v+3*t))
   z=.915-.448*t-.025*v
   x=.003-.111*v+.007*sin(13*pi*v+3*t)+.026*sin(pi*3*t)-.012*t
   self.patch(vec(x,y,z),.948+.041*cos(v*31),False,reverse=s<0)
  self.emit('右袂'if s<0 else '左袂')
  wrist=pts[-1]
  self.hand(wrist,np.array(end),np.array(aim),np.array(normal),s)
 def hand(self,wrist,palm,aim,normal,s):
  axis=unit(aim);lateral=unit(np.cross(axis,normal));top=unit(np.cross(lateral,axis))
  f=.921 if self.seat else .538
  # A single tapered bridge between sleeve, wrist and knuckles. Individual fingers share the palm.
  ts,a=polar(37,33)
  pr=[(*list(wrist-(palm-wrist)*.464),.023,.03),(*list(wrist),.023,.027),(*list(palm-.012*axis*f),.022,.031),(*palm,.022,.039),(*list(palm+.022*axis*f),.014,.034),(*list(palm+.03*axis*f),.006,.024)]
  q=curve(pr,ts[:,0]);r=q[:,3:4]*f;w=q[:,4:5]*f
  self.patch(q[:,None,:3]+(r*cos(a))[...,None]*top+(w*sin(a))[...,None]*lateral,.951,caps=True)
  for j in range(4):
   d=(j-1.5)*.0176;lenf=[.078,.091,.087,.069][j]*f
   t=np.linspace(0,1,19);bend=.0058 if s<0 else .0103
   b=palm+axis*(.013*f+t[:,None]*lenf)+lateral*(f*(d*(.95+.23*t[:,None])-.004*sin(3*t[:,None])))+top*((.003-.006*t[:,None]-bend*(t[:,None]**1.8))*f)
   r=.00955*f*(1-.261*t+.102*bell((t-.424)/.118)+.058*bell((t-.733)/.067)-.617*t**13)
   self.strand(b,r,r*.964,normal=top,sides=13,tint=.936)
   self.ell(b[-1]-.0019*axis*f,(.0046*f,)*3,m=12,n=8)
  base=palm-axis*.012*f+s*lateral*.023*f
  path=curve([base,base+.011*f*axis+.018*s*f*lateral+.006*f*top,base+.036*f*axis+.033*f*s*lateral+.011*f*top,base+.056*f*axis+.029*f*s*lateral+.018*f*top,base+.065*f*axis+.018*f*s*lateral+.026*f*top],np.linspace(0,1,33))
  self.strand(path,f*np.linspace(.018,.007,33),normal=top,sides=14)
  self.ell(path[-1],(.0067*f,)*3,m=12,n=8)
  self.ell((wrist+palm)*.5,(.026*f,.025*f,.024*f),m=22,n=11)
  self.emit('右手印'if s<0 else '左手印')
 def create(self,foot):
  ob=self.base(foot)
  self.trunk()
  if self.seat:self.knees()
  for s in [-1,1]:self.sleeve(s)
  if self.color=='moss':
   self.ell((.157,0,.594),(.033,.034,.021),m=42,n=21,tint=.9)
   for count,radius,height,offset in [(11,.048,.035,0),(9,.038,.047,.315),(6,.024,.051,.494)]:
    for k in range(count):
     t,u=polar(22,24);phi=k*tau/count+offset
     a=radius*(.23+.77*t**.72)+.0038*cos(u)*sin(pi*t)**.82
     b=.015*sin(u)*sin(t*pi)**.85
     z=.577+height*t+.008*t*t+.0018*sin(3*u)*sin(pi*t)
     self.patch(vec(.157+a*cos(phi)-b*sin(phi),a*sin(phi)+b*cos(phi),z),.793+.196*t,caps=True)
   self.emit('掌中石莲')
  H,W=self.face();self.headdress(H,W)
  return ob


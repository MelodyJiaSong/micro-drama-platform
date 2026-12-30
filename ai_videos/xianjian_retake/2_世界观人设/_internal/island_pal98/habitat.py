"""依据两次实走划分土岸、路面、遮挡。树皮、桃枝、海崖与边缘过渡。"""
from ecology import *
from mathutils import noise
def records(name):
 g=json.loads((D/'game'/name/'grid.json').read_bytes())
 assert g.get('complete',True)
 return set((int(u),int(v))for u,v in g['reachable'])
def islandwalk():
 return records('grove17')|records('grove17_day')
def wet(m):
 nt=m.node_tree;N=nt.nodes;bs=N.get('Principled BSDF');L=nt.links
 if N.get('潮气'):return
 geom=N.new('ShaderNodeNewGeometry');geom.location=(-1680,480)
 pat=N.new('ShaderNodeTexNoise');pat.location=(-1380,920);pat.inputs['Scale'].default_value=3.714;pat.inputs['Detail'].default_value=7.5
 L.new(geom.outputs['Position'],pat.inputs['Vector'])
 z=N.new('ShaderNodeSeparateXYZ');z.location=(-1360,660);L.new(geom.outputs['Position'],z.inputs[0])
 a=N.new('ShaderNodeMath');a.operation='MULTIPLY_ADD';a.location=(-915,817);a.inputs[1].default_value=.336
 L.new(pat.outputs[0],a.inputs[0]);L.new(z.outputs[2],a.inputs[2])
 w=N.new('ShaderNodeMapRange');w.name='潮气';w.location=(-731,567);w.inputs[1].default_value=-.232;w.inputs[2].default_value=.133;w.inputs[3].default_value=.973;w.inputs[4].default_value=.0
 L.new(a.outputs[0],w.inputs[0])
 col0=bs.inputs['Base Color'];raw=col0.links[0].from_socket
 mix=N.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.location=(190,563);mix.inputs[2].default_value=(.34,.463,.4,1)
 L.new(w.outputs[0],mix.inputs[0]);L.new(raw,mix.inputs[1]);L.new(mix.outputs[0],col0)
 rou=bs.inputs['Roughness'];prior=rou.links[0].from_socket
 mul=N.new('ShaderNodeMath');mul.location=(88,784);mul.operation='MULTIPLY_ADD';mul.inputs[1].default_value=-.281
 L.new(w.outputs[0],mul.inputs[0]);L.new(prior,mul.inputs[2]);L.new(mul.outputs[0],rou)
def folio(name,hex0,amount=.256):
 m=mat(name,hex0,.64,style='leaf');nt=m.node_tree;ns=nt.nodes;l=nt.links
 if ns.get('叶脉透光'):return m
 b=ns.get('Principled BSDF');out=next(n for n in ns if n.type=='OUTPUT_MATERIAL')
 p=ns.new('ShaderNodeBsdfTranslucent');p.location=(546,-551);p.inputs['Color'].default_value=(*col(hex0),1)
 mix=ns.new('ShaderNodeMixShader');mix.name='叶脉透光';mix.location=(772,-239);mix.inputs[0].default_value=amount
 l.new(b.outputs[0],mix.inputs[1]);l.new(p.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],out.inputs[0]);out.location=(953,-139)
 return m
class Earth(Mesh):
 def rock(self,m,c,r,n=10,k=6,noise=.18):
  v,f=self.bins[m];s=len(v);offset=U(0,T);a,b,h=r
  if a>.24:n=max(n,13);k=max(k,9)
  if h>1:n=max(n,18);k=max(k,12)
  # Correlated folds instead of independent jitter on adjacent vertices.
  slip=U(-.16,.16);slope=U(-.19,.19);tilt=U(-.21,.21);phase=U(-pi,pi)
  for j in range(k+1):
   t=pi*(j/k-.5);q=sin(t);u=cos(t)**.753;z=math.copysign(abs(q)**.792,q)
   for i in range(n):
    p=i*T/n+offset
    amp=1+noise*(.55*sin(2*p+.8*t)+.324*cos(4*p-1.83*t+phase)+.3*sin(7*p+5.7*t)+U(-.105,.105))
    x=cos(p)*u*amp;y=sin(p)*u*amp
    v.append((c[0]+a*(x+slip*z),c[1]+b*(y+slope*z),c[2]+h*(z+tilt*x+noise*.29*u*sin(p*7+phase+4*t))))
  for j in range(k):
   for i in range(n):
    t=s+j*n+i;l=s+j*n+(i+1)%n;f.append((t,l,l+n,t+n))
 def leaf(self,m,o,d,w,curl=.017):
  v,f=self.bins[m];i=len(v);u=Vec((-d.y,d.x,0)).normalized()*w
  t=Vec((0,0,curl));mid=o+d*.41+t
  v.extend((o,mid-u,mid+t*.37,mid+u,o+d))
  f.extend(((i,i+1,i+2,i+3),(i+1,i+4,i+2),(i+2,i+4,i+3)))
class Grove(Nature):
 def __init__(self,R):
  super().__init__(R);self.geo=Earth(R);self.leaves=Earth(R)
  self.tree=[folio('山野'+str(i),c,.32)for i,c in enumerate(['243D29','374F2A','536833','697C38','818E43','88944F'])]
  self.peach=[folio('云霞'+str(i),c,.39)for i,c in enumerate(['D57475','DE8D88','C55C54','FAC5BC','FFD6BF'])]
  self.wood=[mat('老皮'+str(i),c,.835,style='wood',axis=2)for i,c in enumerate(['443022','362722','513C2E','665045'])]
  self.bark=mat('水浸朽木','32251C',.783,style='wood',axis=2)
  self.timber=[mat('桟板'+str(i),c,.622,style='wood',axis=0)for i,c in enumerate(['6F5036','886141','6B5039','745538'])]
  for m in self.grey:wet(m)
 def grass(self,x,y,z,n=12,w=.27,h=.14):
  # Separate deformable blades from load-bearing ground and woody branches.
  g=self.leaves
  for j in range(max(1,int(1.54*n))):
   base=Vec((x+U(-w,w),y+U(-w,w),z-.027));a=U(0,T);t=U(.47,1.21)*h
   direction=Vec((cos(a),sin(a),0));side=Vec((-sin(a),cos(a),0))*U(.0022,.0074)
   m=random.choice(self.tree[1:]);mid=base+direction*t*.178+Vec((0,0,t*.651))
   tip=base+direction*t*U(.251,.683)+Vec((0,0,t))
   g.face(m,base-side,base+side,mid+side*.692,mid-side*.692)
   g.face(m,mid-side*.692,mid+side*.692,tip)
 def bush(self,x,y,z,h,w):
  m=random.choice(self.wood)
  for j in range(13):
   a=U(0,T);d=U(.27,1)*w
   o=Vec((x,y,z-.051));p=o+Vec((d*cos(a),d*sin(a),h*(1.32-.64*d/w)*U(.6,1.12)))
   self.geo.rod(m,o,p,.017,.005,5)
   for k in range(27):
    az=a+U(-1.66,1.66);d=U(.081,.247)
    r=o.lerp(p,U(.396,1.15))+Vec((U(-.06,.06),U(-.06,.06),U(.002,.053)))
    self.leaves.leaf(random.choice(self.tree),r,Vec((cos(az),sin(az),U(-.34,.58)))*d,d*.22)
 def woodlot(self,x,y,z,h,blossom=False,distant=False):
  g=self.geo;e=self.leaves
  tone=random.choice(self.wood)
  root=Vec((x,y,z-.124));r=min(.133,.036*h)if blossom else min(.304,.038*h)
  spin=U(0,T)
  for i in range(6):
   angle=spin+i*T/6
   g.rod(tone,root+Vec((0,0,r*2.32)),root+Vec((r*2.1*cos(angle),r*2.1*sin(angle),.1)),r*.54,.012,6)
  prev=root;offset=Vec((U(-.084,.084),U(-.07,.07),0))
  for i in range(6):
   f=(i+1)/6
   p=root+Vec((sin(i*1.045+spin),cos(i*1.219+spin),0))*r*.6+offset*h*max(0,f-.4)+Vec((0,0,h*.823*f))
   g.rod(tone,prev,p,r*(1.125-i*.135),r*(.986-i*.137),10);prev=p
   if i<2 or (blossom and p.z<1.983):continue
   for j in range(2 if distant else 3):
    ang=spin+2.4*(j+i*3);size=U(.166,.333)*h
    q=p+Vec((size*cos(ang),size*sin(ang),h*U(.083,.204)))
    hlf=p.lerp(q,.45)+Vec((U(-.095,.095),U(-.095,.095),.032))
    g.rod(tone,p,hlf,r*.414,r*.243);g.rod(tone,hlf,q,r*.246,r*.174)
    for b in range(3 if not blossom else 4):
     a=U(ang-1.96,ang+1.96);t=q+Vec((cos(a),sin(a),U(.26,.83)))*U(.092,.188)*h
     g.rod(tone,q,t,r*.183,.008,5)
     for side in (-1,1):
      aa=a+side*U(.21,1.356);fin=t+Vec((cos(aa),sin(aa),U(-.24,1.48)))*U(.055,.137)*h
      g.rod(tone,t,fin,.009,.003,4)
      for l in range(9 if blossom else 16 if distant else 29):
       ang2=aa+U(-1.621,1.621)
       c=t.lerp(fin,U(.0,1.23))
       if blossom and l%4!=1:
        c+=Vec((cos(ang2),sin(ang2),U(-.5,.9)))*U(.018,.106)
        m=random.choice(self.peach);sz=U(.023,.049)
        for u in range(5):
         q0=u*T/5+ang2;d=Vec((sz*cos(q0),sz*sin(q0),sz*U(.16,.845)));w=Vec((-d.y,d.x,0))*.497
         e.face(m,c,c+d*.661-w,c+d,c+d*.661+w)
       else:
        s=U(.071,.153)if blossom else U(.123,.317)
        c+=Vec((U(-s,s),U(-s,s),U(-.52*s,.87*s)))
        a0=Vec((cos(ang2),sin(ang2),U(-.71,.654)))*s
        if distant:
         w=Vec((-a0.y,a0.x,.072))*.291;e.face(random.choice(self.tree),c,c+a0*.47-w,c+a0,c+a0*.47+w)
        else:e.leaf(random.choice(self.tree),c,a0,s*U(.143,.272),.022)
 def flush(self,name):
  self.geo.flush(name,True);self.leaves.flush('叶片 · '+name)
def canopy(R,N):
 # Eroded mountain mass, a discontinuous coast, three diminishing limestone spurs. 
 random.seed(424)
 R.group('mount','海上远山 · 碎岭，背岭与山坳')
 for i,coords in enumerate([(-108,-81,36,142,31),(-89,45,63,41,34),(-44,81,76,35,26),(39,64,56,24,36),(69,-2,42,68,41),(95,-103,51,115,23),(-60,-155,19,35,18),(1,-149,20,40,12),(43,-191,24,62,14),(-139,-196,31,56,34),(-102,-239,21,38,11),(118,58,62,65,32)]):
  cx,cy,rx,ry,h=coords
  rock=goldstone('岫'+str(i),random.choice(['476560','597267','455F57','5A736F','4C645D','405853']),.913)
  def mass(u,v):
   a,b=2*u-1,2*v-1;x=cx+rx*a;y=cy+ry*b
   w=noise.fractal(Vec((x*.038,y*.038,i+.61)),.69,2.02,5)
   p=noise.ridged_multi_fractal(Vec((x*.052,y*.052,i+.725)),.87,2.05,5,1.05,1.66)
   taper=max(0,1-a*a-b*b+.254*w+.092*sin(x*.35+y*.132)+.085*cos(y*.46+x*.17))*min(1,(1-abs(a))*8,(1-abs(b))*8)
   return x,y,-2.143+h*(.62+.363*w+.232*p)*taper**1.37
  R.sheet('远岫 · '+str(i),mass,rock,max(53,int(rx*2.9)),max(65,int(ry*2.3)))
def fracture(R,N,src):
 # Remove outlying tree cyclorama and distant shore from the stage copy.
 discard=[]
 for o in src:
  tag=o.get('part','')
  if tag in ('stonegate.background','stonegate.foothills') or tag=='stonegate.forest' and o.name!='殿周散水':discard.append(o)
  if tag=='palace.damage' and o.name.startswith(('卧灯','断烛')):o.location+=Vec((-.286,.221,0))
  if o.name=='殿周散水':o.scale.x=34/107;o.scale.y=44/71.92;o.location.y=21.7
  if o.name in ('莲潭','彼岸','池床'):discard.append(o)
 water=next(o for o in src if o.name=='莲潭').data.materials[0]
 water.use_fake_user=True;bpy.data.batch_remove(ids=list(set(discard)))
 R.zone('outside','14 · 海天、宫后林岸与远山');R.group('ocean','湖色与潮汐')
 def waterline(u,v):
  x=u*530-287;y=v*540-348
  return x,y,-.4+.007*sin(5*x+4.692*y)+.004*sin(11.58*x-6.31*y)+.014*sin(1.81*x+1.205*y)
 R.sheet('外海及莲湖',waterline,water,560,640)
 R.block('湖底',-22,-78,-2.895,529,539,.21,N.grey[0],.02)
 canopy(R,N)
 R.group('bank','宫墙两翼 · 岩岸、树篱、行道')
 g=N.geo
 for i in range(281):
  x,y=(U(-16.8,16.8),U(43.41,45.263))if i>214 else (random.choice([-1,1])*U(16.58,17.94),U(-13.885,43.986))
  r=U(.529,1.62)
  if y<0:x+=math.copysign(2.194,x)
  g.rock(random.choice(N.grey),(x,y,-.549),(r,r*U(.799,1.342),U(.463,1.748)),12,6,.29)
 for i in range(182):
  x=U(-19.2,19.2);y=-14.15+U(-.196,.116)
  if abs(x-2.87)>1.666:g.rock(random.choice(N.grey),(x,y,-.379),(U(.24,.513),U(.18,.644),U(.184,.483)))
 for i in range(5400):
  x=U(-16.76,16.74);y=U(-13.72,43.42)
  if 0<y<32.83 and abs(x)<12.39 or 12.5<abs(x)<14.92 or 33<y<36.7 and x>-3.1:continue
  if y<0 and (abs(x-1.1)<2.57 or -7.72<y<-1.52):continue
  N.grass(x,y,-.023,9,.2,U(.092,.317))
 for side in [-1,1]:
  for i in range(24):
   x=side*U(15.486,16.329);y=-10.624+2.209*i
   N.woodlot(x,y,-.062,U(4.571,8.679),distant=i%4!=1)
   N.bush(x-side*.148,y,-.043,U(.79,1.442),U(.54,.813))
  N.flush('岸林')
  for i in range(17):N.bush(side*U(7.6,14.18),U(-13.531,-8.24),-.043,U(.76,1.4),U(.693,1.063))
 for i in range(19):N.woodlot(-15+1.67*i,U(40.4,43.21),-.081,U(3.6,7.841),distant=True)
 N.flush('林岸远景')

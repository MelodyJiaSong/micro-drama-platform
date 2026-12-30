import bpy as bp,os,sys,json,numpy as np,math,random,time
from math import sin,cos,pi,radians,sqrt,atan2
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q,Matrix
I=Path(__file__).absolute().parent;U=I/'oval6';A=U/'open42';A.mkdir(exist_ok=True)
Y=Path(os.environ['APPDATA'])/'Blender Foundation/Blender/5.2/extensions/blender_org/mpfb/data'
B=np.load(U/'body.npz');Z=V((0,0,1));X=V((1,0,0));F=V((0,-1,0))
fps=24;N=1008;random.seed(2341);rand=random.uniform;pick=random.choice
bp.ops.wm.read_factory_settings(use_empty=True)
sc=bp.context.scene;sc.frame_start=1;sc.frame_end=N
sc.render.fps=fps;sc.render.resolution_x=1280;sc.render.resolution_y=720;sc.render.resolution_percentage=100
sc.render.engine='BLENDER_WORKBENCH'
sc.view_settings.view_transform='Standard'
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=97;sc.render.film_transparent=False;sc.render.use_file_extension=True
sc.display.render_aa='FXAA'
ds=sc.display.shading;ds.light='STUDIO';ds.studio_light='paint.sl';ds.color_type='MATERIAL'
ds.show_shadows=True;ds.show_cavity=True;ds.cavity_type='WORLD';ds.curvature_ridge_factor=.65;ds.cavity_ridge_factor=.55;ds.cavity_valley_factor=1.18;ds.show_specular_highlight=True
sc.display.matcap_ssao_samples=6;sc.display.shadow_shift=.09;sc.display.light_direction=(.45,.28,.85)
sc.world=bp.data.worlds.new('Mist');sc.world.color=(.51,.73,.77)
def collection(name):
 global col
 col=bp.data.collections.new(name);sc.collection.children.link(col)
def obj(name,data=None,parent=None):
 ob=bp.data.objects.new(name,data);col.objects.link(ob);ob.parent=parent
 if data==None:ob.empty_display_size=.12
 return ob
def mat(c):
 m=bp.data.materials.get(c)
 if not m:
  m=bp.data.materials.new(c);m.diffuse_color=[(int(c[j:j+2],16)/255)**2.15 for j in [0,2,4]]+[1];m.roughness=.77
 return m
def mesh(name,vs,faces,c,parent=None,smooth=False):
 data=bp.data.meshes.new(name);data.from_pydata(vs,[],faces);data.update()
 o=obj(name,data,parent);data.materials.append(mat(c))
 if smooth:data.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
 return o
def ball(name,p,r,c,par=None,q=None,n=2):
 import bmesh
 me=bp.data.meshes.new(name);bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=n,radius=1);bm.to_mesh(me);bm.free();me.materials.append(mat(c));o=obj(name,me,par);o.location=p;o.scale=r
 if q!=None:o.rotation_mode='QUATERNION';o.rotation_quaternion=q
 return o
def tube(name,path,rads,c,par=None,steps=8,smooth=True):
 vs=[];fs=[];axis=None
 for i,x in enumerate(path):
  tangent=(V(path[min(i+1,len(path)-1)])-V(path[max(i-1,0)])).normalized()
  if axis==None:axis=tangent.orthogonal().normalized()
  bit=tangent.cross(axis).normalized();axis=bit.cross(tangent).normalized()
  for j in range(steps):
   a=2*pi*j/steps
   vs.append(V(x)+(axis*cos(a)+bit*sin(a))*rads[i])
   if i:
    k=i*steps+j;l=i*steps+(j+1)%steps;fs.append((k-steps,l-steps,l,k))
 fs.extend([list(range(steps-1,-1,-1)),list(range(len(vs)-steps,len(vs)))])
 return mesh(name,vs,fs,c,par,smooth)
def ring(name,L,c,par=None,n=16):
 vs=[];fs=[]
 for i,(z,x,y)in enumerate(L):
  for j in range(n):
   a=2*pi*j/n;vs.append((cos(a)*x,sin(a)*y,z))
   if i:
    k=i*n+j;l=i*n+(j+1)%n;fs.append((k-n,l-n,l,k))
 return mesh(name,vs,fs,c,par)
def rot(t):return Q(Z,radians(t))
def point(o,k,p=None,q=None,s=None):
 if p!=None:o.location=p;o.keyframe_insert('location',frame=k)
 if q!=None:
  o.rotation_mode='QUATERNION'
  if q.dot(o.rotation_quaternion)<0:q=-q
  o.rotation_quaternion=q;o.keyframe_insert('rotation_quaternion',frame=k)
 if s!=None:o.scale=(s,s,s)if type(s)in(float,int)else s;o.keyframe_insert('scale',frame=k)
def ease(t):return max(0,min(1,t))**2*(3-2*max(0,min(1,t)))
def at(t,keys):
 if t<=keys[0][0]:return np.array(keys[0][1:],float)
 for a,b in zip(keys,keys[1:]):
  if t<=b[0]:
   u=ease((t-a[0])/(b[0]-a[0]));return np.array(a[1:])*(1-u)+np.array(b[1:])*u
 return np.array(keys[-1][1:],float)
def vec(t,keys):return V(at(t,keys).tolist())
def weight(t,a,b,c,d):return ease((t-a)/(b-a))*ease((d-t)/(d-c))
collection('01  •  STUNT   |   MPFB + MOTION LIBRARY')
text=(Y/'3dobjs/base.obj').read_text()
verts=[V((float(l.split()[1])*.1,-float(l.split()[3])*.1,float(l.split()[2])*.1+.845))for l in text.splitlines() if l.startswith('v ')]
groups={};g=''
for l in text.splitlines():
 if l.startswith('g '):g=l.split()[1];groups[g]=[]
 if l.startswith('f '):groups[g].append([int(q.split('/')[0])-1 for q in l.split()[1:]])
def joint(n):
 ids=set(j for f in groups['joint-'+n]for j in f);return sum([verts[j]for j in ids],V())/len(ids)
faces=groups['body'];limit=max(max(f)for f in faces)+1
rest={};add=lambda k,h,e:rest.update({k:(V(h),V(e))})
add('body',(0,-.02,.923),(0,0,1.42));add('head',joint('neck'),(0,-.006,1.64))
for d,n in [('l','Left'),('r','Right')]:
 j=lambda k:joint(d+'-'+k)
 add(d+'1',j('shoulder'),j('elbow'));add(d+'2',j('elbow'),j('hand'))
 add(d+'3',j('upper-leg'),j('knee'));add(d+'4',j('knee'),j('ankle'));add(d+'5',j('ankle'),j('toe-2-1'))
print('RIG CLAY',limit,len(faces),str(rest['l2']),flush=True)
# Plain training suit. Each column has its own rest pivot for the pelvis, spine and clavicle.
add('body',joint('pelvis'),joint('spine-3'))
add('back',joint('spine-3'),joint('spine-2'))
add('chest',joint('spine-2'),joint('neck'))
add('head',joint('neck'),joint('head'))
for d in 'lr':add(d+'0',joint(d+'-clavicle'),joint(d+'-shoulder'))
rig=bp.data.armatures.new('Retarget • MPFB');bodyrig=obj('Stunt • animation',rig)
bp.context.view_layer.objects.active=bodyrig;bodyrig.select_set(True);bp.ops.object.mode_set(mode='EDIT')
for k,(h,e)in rest.items():
 bone=rig.edit_bones.new(k);bone.head=h;bone.tail=e
bp.ops.object.mode_set(mode='OBJECT');bodyrig.show_in_front=False
G={}
for k,values in json.loads((Y/'rigs/standard/weights.mixamo.json').read_text())['weights'].items():
 side='l'if 'Left'in k else 'r'
 key=next((side+n for s,n in [('Shoulder','0'),('ForeArm','2'),('Hand','2'),('Arm','1'),('UpLeg','3'),('Leg','4'),('Foot','5'),('Toe','5')] if s in k),{'Spine':'back','Spine1':'chest','Spine2':'chest','Head':'head','Neck':'head'}.get(k.split(':')[-1],'body'))
 for i,u in values:
  if i<limit:G.setdefault(i,{}).setdefault(key,0);G[i][key]+=u
for gi,weights in G.items():
 total=max(sum(weights.values()),1e-7)
 for tag in weights:weights[tag]/=total
def skin(obj,k=None):
 mod=obj.modifiers.new('Motion • skinned','ARMATURE');mod.object=bodyrig
 if k:
  obj.vertex_groups.new(name=k).add(list(range(len(obj.data.vertices))),1,'REPLACE')
 else:
  weights={x:obj.vertex_groups.new(name=x)for x in rest}
  for i,vals in G.items():
   for x,u in vals.items():weights[x].add([i],u,'REPLACE')
chalk='E9E9E9'
suit='E1E1E1'
skinverts=[];zones=[]
for i,v in enumerate(verts[:limit]):
 key=max(G.get(i,{'body':1}),key=G.get(i,{'body':1}).get)
 p=v.copy();tone=chalk
 if key in ('back','chest','body'):
  p.x*=.981;p.y*=.924
 if key=='head'and v.z>1.455:
  mix=ease((v.z-1.455)/.048)
  p=V((v.x*(1-.43*mix),v.y*(1-.5*mix),v.z-.045*mix))
 if key[1:] in ('1','2','3','4','5'):
  h,e=rest[key];axis=e-h;u=(v-h).dot(axis)/axis.length_squared
  radius=v-h-axis*u
  sz={'1':1.14,'2':1.1,'3':1.19,'4':1.15,'5':1.045}[key[-1]]
  p+=radius*(sz-1)
  if key[-1]=='2'and u>.96:
   if u>1.01:
    h0=e+axis.normalized()*.032
    p=h0+(p-h0)*.195
  if key[-1]=='5':
   tone='CECECE';p.x=h.x+.82*(p.x-h.x);p.y=h.y+.935*(p.y-h.y)
 zones.append(tone);skinverts.append(p)
person=mesh('Chalk • coverall and boots',skinverts,faces,chalk,smooth=True)
person.data.materials.append(mat('CECECE'))
for face in person.data.polygons:face.material_index=int(zones[face.vertices[0]]!=chalk)
skin(person)
def uniform(o,k):
 for v in o.data.vertices:v.co=V([v.co[i]*o.scale[i]+o.location[i]for i in range(3)])
 o.location=(0,0,0);o.scale=(1,1,1)
 for p in o.data.polygons:p.use_smooth=True
 skin(o,k);return o
# A continuous opaque jacket with a loose waist and small raised collar. No likeness.
coat=ring('Plain zipped training jacket',[(.796,.185,.153),(.878,.183,.145),(.978,.155,.137),(1.08,.146,.13),(1.18,.166,.142),(1.27,.193,.151),(1.329,.201,.14),(1.369,.168,.122),(1.404,.097,.097),(1.445,.074,.081)],suit,n=32)
for p in coat.data.polygons:p.use_smooth=True
mod=coat.modifiers.new('Motion • jacket','ARMATURE');mod.object=bodyrig
gv=[coat.vertex_groups.new(name=k)for k in ['body','back','chest']]
for v in coat.data.vertices:
 b=ease((v.co.z-.96)/.137);c=ease((v.co.z-1.095)/.135)
 for gr,w in zip(gv,[1-b,b-c,c]):
  if w>0:gr.add([v.index],w,'REPLACE')
uniform(ring('Waist seam',[(.941,.17,.149),(.948,.169,.149),(.981,.165,.144),(.991,.159,.14)],'CCCCCC',n=32),'body')
mask=ball('Blank face shield',(0,-.028,1.574),(.097,.121,.129),chalk,n=4)
for vv in mask.data.vertices:
 k=ease((-vv.co.z-.13)/.89);vv.co.x*=1-.31*k;vv.co.y=vv.co.y*(1-.15*k)-.135*k
uniform(mask,'head')
for n in 'lr':
 h=rest[n+'5'][0]
 shoe=ring('Flat boot',[(.025,.045,.118),(.032,.052,.129),(.054,.055,.125),(.076,.053,.112),(.098,.047,.075),(.122,.044,.051),(.158,.045,.043)],'CECECE',n=24)
 for v in shoe.data.vertices:
  v.co.x+=h.x;v.co.y+=h.y-.065*(1-ease((v.co.z-.066)/.056))
 uniform(shoe,n+'5')
 uniform(ball('Ankle sock',h,(.045,.047,.049),'D2D2D2',n=3),n+'5')
 h0=rest[n+'4'][0]
 uniform(tube('Leg wrap',[h0.lerp(h,.68),h0.lerp(h,.85),h],[.049,.047,.043],'D5D5D5',steps=12),n+'4')
 h1=rest[n+'1'][0];uniform(ball('Shoulder joint',h1,(.074,.075,.077),suit,n=3),n+'1')
for k in ['l2','r2']:
 h,e=rest[k];u=(e-h).normalized()
 uniform(tube('Glove cuff',[h.lerp(e,.72),h.lerp(e,.762),h.lerp(e,.965)],[.047,.047,.038],'D3D3D3',steps=12),k)
 uniform(ball('Training glove',e+u*.044,(.049,.059,.052),'ECECEC',n=3),k)
# Identify the weighted sole in rest space so the leg solver can use the actual contact height.
sole={}
for n in 'lr':
 k=n+'5';heel=rest[k][0]
 sole[n]=[p-heel for i,p in enumerate(skinverts) if G.get(i,{}).get(k,0)>.66 and p.z<.084]
 print('Foot calibration',k,len(sole[n]),min(q.z for q in sole[n]))
 sole[n] += [V((.045*cos(j*pi/12),-.065+.118*sin(j*pi/12),.025-heel.z))for j in range(24)]
# Blade axis is local Z.
blade=obj('Dao • grip')
tube('Leather grip',[(0,0,-.21),(0,0,.108)],[.023,.022],'676767',blade,9)
tube('Pommel',[(0,0,-.238),(0,0,-.196)],[.031,.026],'BBBBBB',blade)
ball('Guard',(0,0,.116),(.112,.048,.022),'C8C8C8',blade)
sv=[];sf=[]
for i,(z,c,w)in enumerate([(.115,0,.043),(.58,0,.047),(.826,.032,.036),(.966,.069,.032),(1.094,.13,.002)]):
 sv.extend([(c-w,0,z),(c,-.017,z),(c+w,0,z),(c,.017,z)])
 if i:
  for j in range(4):sf.append((4*i-4+j,4*i-4+(j+1)%4,4*i+(j+1)%4,4*i+j))
metal=mesh('Forged blade',sv,sf,'FFFFFF',blade);metal.data.materials.append(mat('9C9C9C'))
for p in metal.data.polygons:p.material_index=int(p.index%4==1)
collection('02  •  LEAF AMBUSH')
def leaf(par,p,ang,span,rise,drop,width,c,tilt=0):
 v=[];fs=[]
 for j in range(7):
  u=j/6;w=sin(pi*(.012+.97*u))**.78*width
  for d in [-1,0,1]:
   v.append(V(p)+Q(Z,ang)@V((span*u,d*w,rise*u+drop*4*u*(1-u)+tilt*d*w-abs(d)*w*.34)))
  if j:
   k=j*3;fs.extend([(k-3,k,k+1,k-2),(k-2,k+1,k+2,k-1)])
 return mesh('Leaf',v,fs,c,par)
def dryad(name,big):
 root=obj(name);pal=['204442','357060','46815D','365D50','629457']if big else ['727C20','BCC632','8CA829','94B83C','CBD447']
 ball('Heart',(0,0,.301),(.355,.351,.258),'302321',root)
 for sign in [-1,1]:
  ball('Ember',(-.343,.109*sign,.32),(.058,.056,.048),'FF4024',root)
  ball('Eye',(-.385,.109*sign,.33),(.025,.027,.024),'FFE490',root)
 for count,z,rx,dz in [(10,.31,.55,-.253),(9,.442,.542,-.186),(9,.524,.507,-.153),(6,.588,.424,-.118)]:
  for m in range(count):
   a=m*2*pi/count+z
   if z==.442 and cos(a)<-.49:continue
   leaf(root,(0,0,z),a,rx*rand(.86,1.09),rand(-.033,.012)+dz,rand(.05,.108),.196,pick(pal),rand(-.25,.25))
 for sign in [-1,1]:
  if big:
   tube('Curled horn',[(.11,sign*.16,.49),(.14,sign*.36,.66),(.07,sign*.31,.815),(-.051,sign*.234,.816),(-.085,sign*.207,.753)],[.09,.088,.061,.037,.005],pal[2],root)
   tube('Root',[(0,sign*.19,.271),(-.285,sign*.328,.163),(-.41,sign*.368,.014)],[.084,.065,.036],'60402C',root)
  else:leaf(root,(0,.044*sign,.528),sign*1.62,.29,.195,.085,.078,pal[2])
 return root
a1=dryad('Left bud',False);a2=dryad('Right bud',False);boss=dryad('Thorn crown',True)
links=[]
M=16
for j in range(M):
 r=.089-.064*j/M
 o=tube('Briar %02d'%j,[(0,0,-.026),(0,0,1.026)],[r,r-.004],'647E36' if j%3 else '7D883E')
 if j in (2,4,6,9,11,14):
  side=1 if j in (2,6,11) else -1
  tube('Thorn',[(0,0,.41),(0,side*.089,.21),(0,side*.151,-.09)],[r*.69,r*.42,.001],'CADE6B',o,steps=5)
 links.append(o)
for objj in [a1,a2,boss]:
 for x in sc.objects:
  if x.parent==objj:x.visible_shadow=False
# World movement, driven by a succession of planted steps
def loc(t):
 left=footprint(t,'l')[0];right=footprint(t,'r')[0]
 return V(((left.x+right.x)*.5,(left.y+right.y)*.5,0))
def take(k,f):
 z=B[k];i=min(len(z)-1,max(0,int(f)));j=min(len(z)-1,i+1)
 raw=z[i]+(z[j]-z[i])*(f-int(f))
 # Map performer forward from measured shoulder and hip lines; retain the twist of the chest.
 side=(raw[5]-raw[13])+(raw[9]-raw[17])*1.3;ang=pi*.5-atan2(side[1],side[0])
 return np.array([tuple(Q(Z,ang)@V(v-raw[0]))for v in raw])
def pose(t):
 a=take('0035',28+min(160,t*52)); w=ease((t-2.36)/.65);a=a*(1-w)+take('0035',42+87*(.5+.5*sin(t*1.9)))*w
 for h in [5.21,11.43,24.54,33.19,35.5]:
  v=weight(t,h-.53,h-.19,h+.1,h+.58);a=a*(1-v)+take('0012',65+(t-h+.54)*74)*v
 for h in [12.856,16.959,37.905]:
  v=weight(t,h-.64,h-.32,h+.23,h+.66);a=a*(1-v)+take('0035',486+(t-h+.32)*148)*v
 return [V(p)for p in a]
# Exits from attack lines and points of steel contact, expressed relative to the right shoulder.
blocks=[5.21,11.43,24.54,33.19,35.5]
slashes=[12.856,16.959,37.905]
def reach(t):
 hand=V((.39,-.03,-.31));axis=V((.92,.04,.36))
 if t<3.85:
  a=ease((t-2.78)/.913);hand=V((.16,.12,-.39)).lerp(hand,a);axis=V((.59,-.15,-.69)).lerp(axis,a)
 for h in blocks:
  v=weight(t,h-.36,h-.066,h+.125,h+.48)
  recoil=weight(t,h-.01,h+.11,h+.16,h+.32)
  hand=hand.lerp(V((.345-.083*recoil,-.207,-.098-.05*recoil)),v)
  axis=axis.lerp(V((.341,1,.16)),v)
 for h in slashes:
  v=weight(t,h-.41,h-.21,h+.152,h+.51)
  a=ease((t-h+.254)/.305)
  low=1 if h==37.905 else .95
  theta=radians(103-171*a*low)
  hand=hand.lerp(V((.25+.195*sin(pi*a),-.113+.24*a,.29-.68*a)),v)
  axis=axis.lerp(V((cos(theta),.27*sin(theta),sin(theta))),v)
 for start,stop in [(6.05,7.46),(13.32,14.58),(17.6,21.6),(25.08,26.5),(38.24,43.17)]:
  low=weight(t,start,start+.41,stop-.48,stop)
  hand=hand.lerp(V((.242,-.14,-.378)),low)
  axis=axis.lerp(V((.914,.03,-.52)),low)
 if 28.2<t<31.71:
  v=weight(t,28.2,28.94,30.43,31.71);hand=hand.lerp(V((.31,-.16,-.08)),v);axis=axis.lerp(V((.043,.93,.32)),v)
 return hand,axis.normalized()
def hinge(a,b,la,lb,pole):
 v=b-a;u=v.normalized();l=max(.07,min(la+lb-.0001,v.length))
 r=(l*l+la*la-lb*lb)/(2*l);return a+u*r+(pole-u*u.dot(pole)).normalized()*sqrt(max(0,la*la-r*r))
def segment(k,b0,b1,f,rq=None):
 p=bodyrig.pose.bones[k];h,e=rest[k]
 p.rotation_mode='QUATERNION';old=p.rotation_quaternion.copy()
 d=(e-h).normalized();v=(b1-b0).normalized()
 q=d.rotation_difference(v)if rq is None else rq
 s=1
 R=p.bone.matrix_local.to_3x3().to_quaternion()
 rq=R.inverted()@q@R
 if old.dot(rq)<0:rq=-rq
 p.rotation_quaternion=rq;p.location=R.inverted()@(b0-h);p.scale=(1,s,1)
 for name in ('rotation_quaternion','location','scale'):p.keyframe_insert(name,frame=f)
# One support foot at all times. A footprint is fixed from touchdown to the next lift.
# Heel plants and arcs are authored in stage metres. The side intervals do not overlap.
footfalls=[
 (.12,.68,'r',-1.55,-.19),(.75,1.22,'l',-1.16,.14),(1.29,1.78,'r',-1.2,-.21),
 (2.27,2.75,'l',-.705,.187),(3.17,3.51,'r',-1.147,-.27),(3.81,4.08,'l',-.476,.127),
 (4.34,4.59,'r',-1.17,-.374),(5.23,5.56,'r',-1.477,-.35),(5.58,5.875,'l',-.962,.062),
 (6.16,6.52,'r',-1.669,-.402),(6.54,6.96,'l',-1.193,.022),(7.235,7.62,'r',-1.932,-.242),
 (7.64,7.904,'l',-1.744,.372),(7.91,8.211,'r',-2.513,-.067),(8.219,8.473,'l',-2.31,.383),
 (8.50,8.746,'r',-2.894,-.15),(8.759,9.08,'l',-1.957,.329),(9.091,9.405,'r',-2.038,-.236),
 (9.42,9.725,'l',-1.16,.053),(9.74,10.056,'r',-1.188,-.495),(10.07,10.423,'l',-.498,-.033),
 (10.64,10.93,'r',-.989,-.43),(11.04,11.27,'l',-.334,.009),
 (11.455,11.715,'r',-1.127,-.404),(11.86,12.19,'l',-.144,-.032),(12.2,12.48,'r',-.499,-.41),
 (12.5,12.79,'l',.193,-.05),(13.19,13.58,'r',-.442,-.397),(13.6,13.96,'l',.053,.04),
 (14.21,14.56,'r',-.732,-.322),(14.59,14.94,'l',-.169,.18),
 (15.02,15.31,'r',-.982,-.53),(15.32,15.605,'l',-.443,-.032),
 (15.628,15.94,'r',-.72,-.941),(15.961,16.24,'l',-.156,-.51),
 (16.265,16.568,'r',-.265,-.951),(16.577,16.87,'l',.459,-.46),
 (17.465,17.83,'r',-.138,-.917),(17.866,18.29,'l',.432,-.353),
 (18.97,19.41,'r',.564,-.46),(19.52,20.019,'l',1.057,-.06),
 (20.233,20.701,'r',1.238,-.326),(20.723,21.16,'l',1.644,.023),
 (21.73,22.03,'r',.923,-.38),(22.091,22.45,'l',1.453,.12),
 (22.801,23.254,'r',.654,-.327),(23.372,23.71,'l',1.306,.04),
 (24.48,24.739,'r',.431,-.427),(24.755,25.052,'l',1.023,-.02),
 (25.39,25.81,'r',.23,-.412),(25.862,26.218,'l',.824,.05),
 (27.33,27.594,'r',-.083,-.35),(27.616,27.955,'l',.557,.06),
 (28.653,28.931,'r',-.323,-.369),(28.945,29.18,'l',.039,.061),
 (29.19,29.406,'r',-.795,-.347),(29.42,29.641,'l',-.449,.147),(29.654,29.908,'r',-1.264,-.27),
 (29.92,30.189,'l',-.832,.2),(30.208,30.568,'r',-1.547,-.18),
 (31.07,31.484,'l',-.72,.218),(31.562,31.958,'r',-1.136,-.267),
 (32.132,32.54,'l',-.361,.139),(32.617,32.95,'r',-1.056,-.325),
 (33.26,33.537,'r',-1.34,-.332),(33.55,33.883,'l',-.762,.079),
 (34.08,34.562,'r',-1.222,-.373),(34.716,35.05,'l',-.457,.046),
 (35.53,35.749,'r',-1.357,-.387),(35.81,36.085,'l',-.466,.12),
 (36.1,36.4,'r',-.245,-.327),(36.411,36.687,'l',.339,.11),
 (36.699,36.965,'r',.649,-.319),(36.977,37.21,'l',1.131,.031),
 (37.22,37.49,'r',1.451,-.336),(37.504,37.813,'l',2.216,.083),
 (38.314,38.813,'r',1.756,-.49),(38.98,39.41,'l',2.234,-.183),
 (39.95,40.392,'r',2.398,-.622),(40.431,40.901,'l',2.86,-.473),
 (40.96,41.445,'r',3.192,-.937),(41.48,41.988,'l',3.659,-.652)]
def footprint(t,n):
 p=V((-1.763,.145,0)if n=='l'else(-2.114,-.158,0));pitch=lift=0
 for a,b,leg,x,y in footfalls:
  if n!=leg:continue
  if t<=a:break
  target=V((x,y,0))
  if t<b:
   frac=(t-a)/(b-a);delta=target-p
   arch=sin(pi*frac)**1.5
   lift=arch*min(.121,.047+.106*delta.length)
   pitch=sin(frac*2*pi)*min(19,24*delta.length)*(1 if delta.x>0 else -.78)
   p=p.lerp(target,ease(frac))+V((0,(1 if n=='l'else -1)*.036*arch,0))
   break
  p=target
 angle=98 if n=='l' else 61
 q=rot(angle)@Q(X,radians(pitch))
 # Evaluate forefoot and heel in world space. Avoid the high heel and floating toe errors.
 depth=min((q@v).z for v in sole[n])
 p.z=.004+lift-depth
 return p,q,lift
frame_log=[]
def bone_size(n):return (rest[n][1]-rest[n][0]).length
def calibrated(j):
 # Median bend in performer-local space, from clearly flexed samples only.
 contrib=[]
 for k in ['0035','0012']:
  for i in range(0,len(B[k]),4):
   m=take(k,i);a,b,c=m[j:j+3]
   u=b-a;v=c-b;line=(c-a)/np.linalg.norm(c-a)
   if np.dot(u,v)<.50*np.linalg.norm(u)*np.linalg.norm(v):
    off=u-line*np.dot(u,line);contrib.append(off/max(1e-6,np.linalg.norm(off)))
 return V(np.median(contrib,axis=0)).normalized()
bias={n:calibrated(j)for n,j in [('l',5),('r',13)]}
lastpole={}
def elbowplane(n,src,axis,chestdelta):
 u=src[1]-src[0];v=src[2]-src[0]
 off=u-v*(u.dot(v)/max(.00001,v.length_squared))
 sign=1 if n=='l'else -1
 guide=chestdelta@(V((-.38,sign*.81,-1))+.24*bias[n]+off*1.2)
 hint=guide-axis*axis.dot(guide)
 if hint.length<.14:hint=lastpole.get(n,V((0,sign,0)))
 if n in lastpole:
  prev=lastpole[n]-axis*axis.dot(lastpole[n])
  if prev.length>.15:hint=prev.normalized().lerp(hint.normalized(),.55)
 lastpole[n]=hint.normalized()
 return lastpole[n]
def actor(t,f):
 p=pose(t)
 LF=footprint(t,'l');RF=footprint(t,'r')
 plant=loc(t-.045)*.3+loc(t+.09)*.42+loc(t)*.28
 wind=weight(t,28.36,29.16,30.67,31.76)
 dodge=weight(t,7.83,8.446,8.859,9.539)+weight(t,15.173,15.816,16.129,16.63)
 def hits(a,b,c,d,span):return max(weight(t,h+a,h+b,h+c,h+d)for h in span)
 charge=hits(-.47,-.258,-.198,-.026,slashes)
 attack=hits(-.23,.024,.123,.536,slashes)
 pivot=hits(-.288,-.02,.13,.421,slashes)
 braced=hits(-.37,-.064,.146,.48,blocks)
 recoil=hits(-.03,.105,.158,.399,blocks)
 rise=weight(t,1.12,2.13,2.788,3.393)+weight(t,19.76,20.71,21.715,22.75)
 breath=sin(5.52*t)+.22*sin(11.04*t)
 # Lead with the pelvis, then the sternum, then the shoulder and wrist.
 sh=p[5]-p[13];th=p[9]-p[17]
 measured=degreesafe(sh)-degreesafe(th)
 waistyaw=rot(90-9.5+4.2*sin(3.3*t)+12*pivot-13*charge+6.5*braced-6*recoil-12*dodge)
 hiprot=waistyaw@Q(V((0,1,0)),radians((LF[2]-RF[2])*39))
 weightshift=weight(t,2.84,3.58,38.118,39.76)
 sag=.061*weightshift+.096*wind+.103*dodge+.074*attack+.067*recoil+.077*weight(t,38.003,38.706,39.124,40.025)+.021*charge
 plant+=V((-.032*recoil+.042*attack-.043*charge-.035*wind,.45*(RF[2]-LF[2]),0))
 plant=plant.lerp(V(((LF[0].x+RF[0].x)/2,(LF[0].y+RF[0].y)/2,0)),.28)
 hip=plant+Z*(.884-sag+.008*breath+.17*(LF[2]+RF[2]))
 # Solve the hip against the intersection of both calibrated leg reach spheres.
 rb=rest['body'][0]
 targets=[]
 for n,(ank,turn,clear)in zip('lr',[LF,RF]):
  reachmax=bone_size(n+'3')+bone_size(n+'4')-.007
  tpos=ank-hiprot@(rest[n+'3'][0]-rb);targets.append((tpos,reachmax))
 for _ in range(3):
  for tpos,r in targets:
   near=min(.475,r-.04);d=(hip-tpos).xy.length
   if d>near:
    hip.x=tpos.x+(hip.x-tpos.x)*near/d;hip.y=tpos.y+(hip.y-tpos.y)*near/d
 for tpos,r in targets:hip.z=min(hip.z,tpos.z+sqrt(max(.15,r*r-(hip-tpos).xy.length_squared)))
 syaw=90+measured*.24+2.35*breath+10*braced-11*recoil-28*charge+20*attack-12*dodge
 lean=7+1.25*breath-4*rise+21*dodge+16*attack-10*recoil+wind*14+4.3*braced
 sideTilt=-7*attack+10*charge+6*dodge-3*recoil+6*wind
 chest=Q(V((0,1,0)),radians(lean))@Q(X,radians(sideTilt))@rot(syaw)
 lumbar=hiprot.slerp(chest,.47)
 spine=hip+hiprot@(rest['back'][0]-rb)
 sternum=spine+lumbar@(rest['chest'][0]-rest['back'][0])
 anchor=lambda h:sternum+chest@(h-rest['chest'][0])
 segment('body',hip,hip+Z,f,hiprot);segment('back',spine,spine+Z,f,lumbar);segment('chest',sternum,sternum+Z,f,chest)
 neck=anchor(rest['head'][0])
 tracking=7+3.63*sin(2.4*t)+7*dodge-6*wind+10*attack-11*rise+15*weight(t,17.2,17.61,18.177,19.13)
 head=Q(V((0,1,0)),radians(tracking))@rot(88+4*sin(3.7*t)+9*charge-4*dodge+25*weight(t,5.66,6.149,6.815,7.88)+33*weight(t,13.142,13.56,14.07,14.87)-29*weight(t,17.77,18.47,18.77,19.618))
 segment('head',neck,neck+Z,f,head)
 log={'f':f,'hip':list(hip),'chestYaw':syaw,'limbDelta':[]}
 for n,s,r0,(ank,turn,clear)in [('l',1,5,LF),('r',-1,13,RF)]:
  start=hip+hiprot@(rest[n+'3'][0]-rb)
  pole=V((1,.29*s if n=='l'else -.68,0))+(.28*V((0,p[r0+5].y-p[r0+4].y,0)))
  knee=hinge(start,ank,bone_size(n+'3'),bone_size(n+'4'),pole)
  segment(n+'3',start,knee,f);segment(n+'4',knee,ank,f);segment(n+'5',ank,ank+X,f,turn)
  log[n+'sole']=[ank.x,ank.y,clear];log[n+'knee']=list(knee)
  # Transfer the observed shoulder slope. Keep the collar at its bind length.
  collar=anchor(rest[n+'0'][0]);basis=anchor(rest[n+'1'][0])-collar
  d=V((.021*braced+.036*attack-.017*recoil if n=='r'else -.023*attack-.011*braced,0,
     .28*s*sh.z+.024*braced+.012*wind+(.031*charge if n=='r'else -.015*charge)))
  upper=collar+(basis+d).normalized()*bone_size(n+'0')
  segment(n+'0',collar,upper,f)
  aim,bladeaxis=reach(t)
  active=hits(-.47,-.203,.13,.47,blocks+slashes)
  if n=='r':
   target=aim.lerp(p[15]-p[13],.26*(1-active)*(1-wind))
   target+=V((-.028*recoil,-.042*charge,.027*breath*(1-active)))
  else:
   target=(p[7]-p[5])*.61+V((.121,.075,-.039))
   target=target.lerp(V((.17,.19,.067)),wind)
   target=target.lerp(V((.277,.094,-.145)),min(1,braced*.91+charge))
   target=target.lerp(V((-.306,.13,-.176)),min(1,attack+.85*dodge))
  a=bone_size(n+'1');b=bone_size(n+'2');upperaxis=target.normalized()
  wrist=upper+upperaxis*min(a+b-.014,target.length)
  elbow=hinge(upper,wrist,a,b,elbowplane(n,p[r0:r0+3],upperaxis,chest@rot(-90)))
  segment(n+'1',upper,elbow,f);segment(n+'2',elbow,wrist,f)
  log[n+'wrist']=list(wrist);log[n+'elbow']=list(elbow)
  log['limbDelta']+=[abs((wrist-elbow).length-b),abs((ank-knee).length-bone_size(n+'4'))]
  if n=='r':
   grip=wrist+(wrist-elbow).normalized()*.044
   bladeaxis=rot(5*charge-4*recoil+2.4*breath*(1-active))@bladeaxis
   point(blade,f,grip,bladeaxis.to_track_quat('Z','Y'));edge=grip+bladeaxis*.532
   log['edge']=list(edge)
 frame_log.append(log)
 return edge
def degreesafe(p):return max(-41,min(41,math.degrees(math.atan2(-p.x,p.y))))
collection('03  •  RAVINE   |   VOLUMES')
soil=mesh('Path',[(-16,-12,-.032),(16,-12,-.032),(16,16,-.032),(-16,16,-.032)],[(0,1,2,3)],'77695C')
for i in range(135):
 x,y=rand(-9,10),rand(-3,5)
 if abs(y)<1.18 and random.random()<.61:continue
 ball('Moss paving',(x,y,-.08),(rand(.18,.98),rand(.13,.5),rand(.064,.109)),pick(['5E6865','627071','968875','98866D','60685C']),n=1)
for i in range(75):
 x,y=rand(-8,8),rand(-2,2)
 leaf(None,(x,y,.012),rand(0,6),rand(.065,.19),.009,.022,.038,pick(['D6A445','B88641','CCB24C','689257']))
# The fork and flat stone fix the fighting line. No fallen tree.
def tree(x,y,r,pal,detail=False):
 z=9*r**.31
 tube('Banyan',[(x,y,0),(x-.09,y+.02,.48),(x+.02,y,1.42),(x+.27,y+.05,z*.41),(x-.092,y+.3,z*.72),(x+.34,y,z)],[r*1.42,r*1.11,r,.92*r,r*.71,r*.47],pal,steps=10,smooth=False)
 if detail:
  for i in range(9):
   u=2*pi*i/9;v=V((cos(u),sin(u),0));org=V((x,y,0))
   tube('Buttress',[org+v*r*.64+Z*1.69,org+v*r*.93+Z*.51,org+v*r*1.5+Z*.17,org+v*r*2.71-Z*.02],[r*.26,r*.42,.133,.042],pick(['564032','534437','494837']),steps=5,smooth=False)
 for i in range(3):
  u=2*pi*i/3+.3;off=V((cos(u),sin(u),0));b=V((x,y,rand(2.26,4.12)))
  tube('Crook',[b,b+off*.68+Z*.54,b+off*1.88+Z*1.06],[r*.67,r*.47,r*.132],pal,steps=6,smooth=False)
  ball('Canopy',b+off*1.51+Z*1.35,(2.39,1.67,.97),pick(['295955','427348','6B9155','387D65']))
  if detail:
   for j in range(3):
    q=b+off*rand(.81,1.48)+Z*.69
    tube('Aerial root',[q,q-.96*Z+X*.047,q-Z*rand(1.34,2.26)],[.019,.014,.003],pal,steps=4)
tree(-2.817,-.849,.265,'473A2D',True)
for i in range(10):tree(-10.5+2.23*i,rand(3.8,6.5),rand(.22,.57),'385356',i in (4,7))
for i in range(21):
 x=rand(-16,16);y=rand(6,15)
 tube('Haze',[(x,y,-.04),(x+rand(-.72,.72),y,9)],[.31,.19],pick(['608886','82A29A','779996']),steps=6)
for i in range(52):
 x,y=rand(-11,11),rand(6,12);ball('Hill',(x,y,.65),(rand(1.2,3.8),1.5,rand(.55,2.9)),pick(['637F73','729588','658779','597C77']),n=1)
for i in range(51):
 x,y=rand(-9,10),rand(2.06,3.85)
 ball('Talus',(x,y,.07),(rand(.4,1.55),.68,rand(.26,.8)),pick(['3C5C53','2C5050','597B63','435C5C']),n=1)
for i in range(65):
 x=rand(-8.9,9);y=rand(1.43,3.88)if i<47 else rand(-3.5,-2.39)
 if -5<x<8 and y<0:y-=2.36
 for k in range(7):
  leaf(None,(x,y,0),k*.9,rand(.17,.65),rand(.34,.88),rand(.045,.231),rand(.066,.157),pick(['52843C','38755A','5D972F','437F58','94B551','2E664B','33674D']),.3)
for p in [(4.61,.61,.03),(4.93,1.1,.21),(3.76,1.5,.11)]:
 ball('Broken rock',V(p)+V((.1,.53,0)),(1.12,.79,.91),'465963',n=1)
 ball('Wet moss',V(p)+Z*.48+V((.1,.53,0)),(.82,.62,.39),'648635',n=1)
# Stylized pool of sunlight, contact shadows and individual flying leaves.
shadows=[ball('Contact',(0,0,0),(1,1,1),'373230',n=2)for j in range(4)]
for x in [-15,-12,-9,-6,0,6,10,14,17]:
 ball('Ridge',(x,14,.7),(7,3,5.3),'829F95',n=2)
for j in range(75):
 x=rand(-14,14);y=rand(5.6,14)
 ball('Spruce',(x,y,rand(2.72,5.86)),(rand(.87,2.12),1,rand(1.2,2.19)),pick(['76A68B','5F8A77','81BDA1','709985','568267']),n=1)
for j in range(58):
 x=rand(-11,10);y=rand(1.73,3.21)
 zz=rand(.4,.86);rs=rand(.17,.56)
 ball('Shrub',(x,y,zz),(rs,rs*.57,rs*.68),pick(['476A35','4C7F4E','497450','37613E','567239']),n=1)
for i in range(89):
 x,y=rand(-6.1,5.5),rand(-1.9,1.54)
 if abs(y)<.86:continue
 ball('Pebble',(x,y,.01),(rand(.028,.096),rand(.027,.09),rand(.027,.068)),pick(['959A84','757788','746357','85A557']),n=1)
collection('04  •  WIND   |   DRY LEAVES')
windroot=obj('Wind • volume for timing only')
for n in range(40):
 s=random.random();a=rand(0,2*pi);r=.39+.76*s+rand(0,.21)
 leaf(windroot,(r*cos(a),r*sin(a),s*3.74+.07),a+1.4,rand(.19,.42),rand(.02,.21),.04,.067,pick(['D5C07B','9DC27A','B9DED1','65A379','488073']))
for n in range(12):
 h=rand(.2,3.6);start=rand(0,pi*2)
 def swirl(a):
  u=a/10;ang=start+u*2.5;r=.41+.24*h+u*.2
  return(r*cos(ang),r*sin(ang),h+u*.52)
 tube('Gust',[swirl(j)for j in range(11)],[.016*sin(j*pi/10)+.001 for j in range(11)],'ACD6CE',windroot,steps=4)
bursts=[]
for i,(t,base,rad)in enumerate([(12.88,(1.034,-.35,.33),.86),(16.976,(1.113,-.599,.34),.97),(37.929,(2.856,-.24,.56),1.41)]):
 for j in range(21):
  k=leaf(None,(0,0,0),j*2.09,rand(.145,.35),.039,.084,.078,pick(['84A641','AFBE3A','E5B936']if i<2 else ['2D5C43','679336','315A44']))
  vel=V((rand(-.7,1.6),rand(-.91,.94),rand(1.2,3.75)))*rad
  bursts.append((t+rand(0,.075),k,V(base),vel))
collection('05  •  LENSES')
cam=obj('Principal',bp.data.cameras.new('35 mm'));sc.camera=cam;cam.data.lens=39.5;cam.data.clip_start=.06
# Camera remains south of the action. Cover the retreat and return without cutting behind the trunk.
cam.data.lens=40
def lens(t,f):
 if t<3.2:frm=at(t,[(0,2.3,-12.4,3.4,1.49,0,1.42),(3.2,1.5,-10.81,2,1.64,0,1.16)])
 elif t<6.06:frm=at(t,[(3.2,4.6,-8.8,2.81,1.37,0,.96),(5.17,2.871,-5.522,2.33,-.19,-.04,1.05),(6.06,2.516,-6.839,2.348,-.3,-.04,.95)])
 elif t<10.57:frm=at(t,[(6.06,2.234,-10.15,3.728,.89,0,1.17),(7.84,-1.03,-9.207,3.51,-.53,.15,.91),(8.651,-3.45,-8.12,3.273,-.96,.036,.85),(10.57,-2.171,-8.457,2.37,.155,-.135,1.12)])
 elif t<13.68:frm=at(t,[(10.57,3.48,-6.68,1.83,.578,-.099,.88),(11.427,3.1,-5.474,2.22,-.141,-.11,1.02),(12.847,.971,-5.575,1.23,.353,0,.851),(13.68,.225,-5.84,1.21,.61,.04,.856)])
 elif t<15.37:frm=at(t,[(13.68,-1.001,-7.432,2.121,1.47,.01,1.01),(15.37,-1.266,-6.92,2.48,.795,0,.897)])
 elif t<18.03:frm=at(t,[(15.37,1.74,-6.701,3.97,.65,-.27,.373),(16.12,1.364,-6.555,4.04,.17,-.337,.58),(17.17,-1.331,-5.752,2.65,.573,-.51,.746),(18.03,-1.551,-6.282,2.43,.421,-.31,.845)])
 elif t<21.49:frm=at(t,[(18.03,-1.329,-7.291,1.36,1.123,-.41,.817),(20.2,-.982,-7.917,1.423,1.908,-.324,.974),(21.49,.167,-8.373,1.481,2.352,-.28,.983)])
 elif t<23.69:frm=at(t,[(21.49,4.61,-9.88,2.75,3.494,.01,1.123),(23.69,4.24,-9.482,1.86,3.274,.01,1.052)])
 elif t<26.388:frm=at(t,[(23.69,6.285,-8.596,2.75,3.01,-.189,1.128),(24.522,5.613,-8.319,2.66,2.816,-.193,1.08),(26.388,4.21,-9.01,2.34,2.654,-.145,1.03)])
 elif t<31.77:frm=at(t,[(26.388,2.451,-10.43,1.497,2.801,0,1.526),(28.85,2.98,-11.5,2.938,2.359,-.1,1.67),(30.3,3.04,-12.39,2.59,1.9,0,1.424),(31.77,2.66,-11.768,2.433,1.973,0,1.219)])
 elif t<34.41:frm=at(t,[(31.77,5.7,-10.72,2.724,1.963,.02,1.34),(32.55,5.517,-9.921,2.513,1.817,.063,1.284),(33.17,3.077,-6.353,2.54,.154,-.126,1.135),(34.41,3.658,-7.442,2.32,1.055,0,1.15)])
 elif t<36.2:frm=at(t,[(34.41,4.54,-8.589,2.96,1.21,0,1.12),(35.51,4.256,-7.887,2.63,.87,-.06,1.04),(36.2,3.911,-8.252,2.143,1,-.041,.95)])
 elif t<39.47:frm=at(t,[(36.2,-.81,-8.53,1.68,1.21,0,1.23),(37.24,.744,-6.515,1.46,1.845,-.015,.946),(37.89,1.43,-5.618,1.735,2.523,-.05,.91),(39.47,1.341,-6.377,1.527,2.763,0,.945)])
 else:frm=at(t,[(39.47,2.962,-8.95,2.21,2.82,0,1.026),(42,3.86,-11.9,3.96,4.2,0,1.25)])
 p=V(frm[:3]);q=V(frm[3:])
 point(cam,f,p,(q-p).to_track_quat('-Z','Y'))
def arc(t,a,b,h):
 if t<a or t>b:return 0
 u=(t-a)/(b-a);return h*4*u*(1-u)
def animate(t,f):
 e=actor(t,f);lens(t,f)
 # The second attacker starts on a high rock. A short blind spot is restricted to the evasive step.
 p=vec(t,[(0,3.32,-.42,.03),(1.5,3.27,-.4,0),(2.48,2.8,-.45,0),(3.31,2.94,-.418,0),(3.821,1.965,-.491,0),(4.378,1.352,-.231,0),(4.68,1.267,-.22,0),(5.21,-.113,-.24,.783),(5.808,1.586,-.494,.12),(6.45,2.283,-.412,.0),(7.77,1.487,-.636,.0),(8.68,1.18,-.263,0),(9.5,1.929,-.147,0),(10.13,1.738,-.164,0),(10.82,1.35,-.047,0),(11.43,-.024,-.19,.782),(11.87,1.405,-.217,.075),(12.421,1.451,-.221,0),(12.86,.921,-.357,.09),(13.05,.962,-.354,0)])
 for a,b,h in [(1.55,2.48,.165),(3.31,3.821,.364),(3.821,4.378,.143),(4.68,5.21,.34),(5.21,5.808,.26),(7.41,7.77,.29),(8.88,9.5,.28),(10.82,11.43,.394),(11.43,11.87,.224),(12.421,12.86,.157)]:p.z+=arc(t,a,b,h)
 p=p.lerp(e+V((.263,.03,-.228)),max(weight(t,u-.166,u-.036,u+.017,u+.213)for u in (5.21,11.43)))
 q=vec(t,[(0,4.98,1.017,.732),(1.72,4.921,1.028,.776),(2.62,4.729,.774,1.008),(4.87,4.716,.724,1),(5.85,4.406,.597,.965),(6.576,2.917,.688,0),(7.15,1.815,.541,0),(7.86,-.351,-.586,0),(8.60,-2.265,-.669,.224),(9.225,.226,.916,0),(9.937,1.722,1.026,0),(10.51,2.89,.668,0),(11.81,3.232,.878,.01),(13.37,3.372,.874,0),(14.16,2.135,.342,0),(14.75,1.846,.306,0),(15.13,1.34,.266,.03),(15.952,-.39,.117,.056),(16.269,.667,-.102,0),(16.59,1.629,-.362,0),(16.967,1.139,-.634,.12),(17.151,1.34,-.67,0)])
 for a,b,h in [(1.72,2.62,.1),(5.85,6.576,.41),(6.576,7.15,.267),(7.15,7.86,.48),(7.86,8.60,.913),(8.6,9.225,.484),(9.225,9.937,.182),(9.937,10.51,.186),(13.37,14.16,.425),(14.75,15.13,.098),(15.13,15.952,.32),(15.952,16.269,.16),(16.269,16.59,.11),(16.59,16.967,.148)]:q.z+=arc(t,a,b,h)
 w=vec(t,[(20.635,5.868,.524,-.166),(21.498,5.853,.26,.076),(22.388,5.62,-.141,0),(23.39,5.108,-.18,0),(24.563,4.65,-.126,0),(25.575,5.215,-.09,0),(26.88,5.091,.013,0),(31.52,5.091,.013,0),(32.236,4.963,-.001,0),(33.19,.488,-.12,.697),(34.086,3.446,-.081,0),(34.947,3.169,-.076,0),(35.491,2.821,-.083,0),(36.229,3.498,-.01,0),(37.27,3.525,-.042,0),(37.905,3.499,-.095,0),(38.401,3.756,.386,.012),(39.12,3.783,.53,.01)])
 w.z+=arc(t,32.236,33.19,1.452)+arc(t,33.19,34.086,.196)
 w=w.lerp(e+V((.836,.077,-.568)),weight(t,33.018,33.164,33.226,33.482))
 for o,h,ss,phase in [(a1,p,.75*(1-ease((t-12.856)/.16)),0),(a2,q,.8*(1-ease((t-16.965)/.18)),1),(boss,w,2.02*ease((t-20.763)/.63),2)]:
  s=ss*(1+.027*sin(9*t+phase))
  if phase==2:h.z+=.18*weight(t,35.699,36.42,37.889,38.119)
  tilt=1.39*ease((t-37.933)/.46)if phase==2 else 0
  point(o,f,h,Q(Z,.454+.166*sin(7*t+phase))@Q(X,tilt)@Q(V((0,1,0)),.046*sin(9*t+phase)),(s,s,s*(1-.83*ease((t-37.933)/.44))if phase==2 else s))
  shadow=shadows[phase];r=.46*s/(1+max(0,h.z));point(shadow,f,(h.x,h.y,.015),(None), (r,.82*r,.012))
 h=loc(t);point(shadows[3],f,(h.x,h.y,.018),None,(.5,.217,.009))
 for u,o,h,v in bursts:
  if t<u-2/fps or t>u+1.5:continue
  dt=max(0,t-u);pos=h+v*dt-Z*5.41*dt**2
  if pos.z<.04:
   land=(v.z+sqrt(v.z**2+21.64*h.z))/10.82;pos=h+v*land;pos.z=.035
  point(o,f,pos,rot(dt*315),ease(dt/.043))
 h=w+V((-.4,-.21,.82));dst=e.copy()
 strength=max(weight(t,23.98,24.502,24.656,25.229),weight(t,34.996,35.45,35.636,36.139))
 dst.z+=.34*sin(15*t)*max(0,1-strength)
 def vine(u):
  phase=(t-24.54 if t<30 else t-35.5)
  bend=.17+.315*(1-strength)
  return h+(dst-h)*strength*u+V((0,.17*sin(6*u-10*phase),bend*sin(8.2*u-15*phase-.82)))*sin(pi*u)*strength
 for j,o in enumerate(links):
  b=vine(j/M);d=vine((j+1)/M)-b
  if strength>0:
   point(o,f,b,d.to_track_quat('Z','Y'),(strength,strength,d.length))
  elif min(abs(t-bb)for bb in [23.98,25.229,34.996,36.139])<.06 or f==1:point(o,f,b,None,.0)
 # A short-lived cue confirms the emitter and knockback for review only.
 s=weight(t,26.328,27.28,29.834,30.991)
 point(windroot,f,vec(t,[(26.33,4.66,.07,0),(27.322,3.674,.07,0),(28.986,.374,-.13,0),(30.077,-.683,-.12,0),(31.08,-1.34,-.08,0)]),rot(t*556),s)
for t,o,_,_ in bursts:point(o,1,(0,0,-4),None,.0001)
for j in range(N):
 animate(j/fps,j+1)
 if j%144==0:print('keys',j,flush=True)
(A/'positions.json').write_text(json.dumps(frame_log),encoding='utf8')
for t,name in [(0,'Path'),(2.65,'Second on rock'),(5.21,'Guard A'),(8.60,'Banyan'),(9.405,'Clear'),(11.43,'Guard B'),(12.856,'Cut A'),(15.94,'Dodge'),(16.959,'Cut B'),(21.35,'Thorn crown'),(24.54,'Vine'),(26.4,'Rising wind'),(29.15,'Recoil'),(33.19,'Leap'),(35.5,'Vine B'),(36.4,'Close in'),(37.905,'Final cut'),(40,'Exit')]:sc.timeline_markers.new(name,frame=round(t*fps)+1)
sc.render.filepath='//renders/Clay_';sc.frame_set(1);bp.context.preferences.filepaths.save_version=0
for area in bp.context.screen.areas:
 if area.type=='VIEW_3D':
  area.spaces.active.region_3d.view_perspective='CAMERA'
  area.spaces.active.shading.color_type='MATERIAL';area.spaces.active.overlay.show_overlays=False
bp.ops.object.select_all(action='DESELECT');bp.ops.wm.save_as_mainfile(filepath=str(A/'Clay.blend'),compress=True)
print('saved',flush=True)


import bpy as bp,os,sys,json,numpy as np,math,random,time
from math import sin,cos,pi,radians,sqrt,atan2
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q,Matrix
I=Path(__file__).absolute().parent;U=I/'oval6';A=U/'clay';A.mkdir(exist_ok=True)
Y=Path(os.environ['APPDATA'])/'Blender Foundation/Blender/5.2/extensions/blender_org/mpfb/data'
B=np.load(U/'body.npz');Z=V((0,0,1));X=V((1,0,0));F=V((0,-1,0))
fps=24;N=576;random.seed(2341);rand=random.uniform;pick=random.choice
bp.ops.wm.read_factory_settings(use_empty=True)
sc=bp.context.scene;sc.frame_start=1;sc.frame_end=N
sc.render.fps=fps;sc.render.resolution_x=1280;sc.render.resolution_y=720;sc.render.resolution_percentage=100
sc.render.engine='BLENDER_WORKBENCH'
sc.view_settings.view_transform='Standard'
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=97;sc.render.film_transparent=False;sc.render.use_file_extension=True
sc.display.render_aa='FXAA'
ds=sc.display.shading;ds.light='STUDIO';ds.studio_light='paint.sl';ds.color_type='MATERIAL'
ds.show_shadows=True;ds.show_cavity=True;ds.cavity_type='WORLD';ds.curvature_ridge_factor=.65;ds.cavity_ridge_factor=.55;ds.cavity_valley_factor=1.18;ds.show_specular_highlight=True
sc.display.matcap_ssao_samples=10;sc.display.shadow_shift=.09;sc.display.light_direction=(.45,.28,.85)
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
steps=[(0,-2.16,0),(1.5,-1.63,0),(2.18,-1.33,.05),(3.46,-1.47,.05),(3.84,-1.83,.07),(4.58,-2.37,.44),(5.14,-2.86,.55),(5.91,-2.86,.55),(6.35,-2.36,.017),(6.91,-1.83,-.21),(7.33,-1.38,-.22),(7.89,-1.51,-.23),(8.39,-1.81,-.35),(8.92,-1.89,-.42),(9.32,-1.4,-.26),(10,-1.36,-.19),(11.47,-.82,-.22),(12.28,-.69,-.24),(13.24,-.81,-.24),(13.48,-1.12,-.24),(14.54,-1.22,-.26),(15.23,-1.18,-.21),(15.971,-1.969,-.088),(16.32,-2.32,.01),(17.51,-2.29,.01),(18.34,-2.,-.10),(18.9,-1.76,-.14),(19.17,-2.02,-.22),(20.29,-1.96,-.3),(20.53,-2.09,-.32),(21.01,-1.62,-.33),(21.51,-1.09,-.28),(21.93,-1.04,-.21),(23.31,-1.07,-.15),(24,-.63,-.12)]
def loc(t):
 x,y=at(t,steps);return V((x,y,0))
def take(k,f):
 z=B[k];i=min(len(z)-1,max(0,int(f)));j=min(len(z)-1,i+1)
 raw=z[i]+(z[j]-z[i])*(f-int(f))
 # Map performer forward from measured shoulder and hip lines; retain the twist of the chest.
 side=(raw[5]-raw[13])+(raw[9]-raw[17])*1.3;ang=pi*.5-atan2(side[1],side[0])
 return np.array([tuple(Q(Z,ang)@V(v-raw[0]))for v in raw])
def pose(t):
 a=take('0035',28+min(160,t*52)); w=ease((t-2.36)/.65);a=a*(1-w)+take('0035',42+87*(.5+.5*sin(t*1.9)))*w
 for h in [3.43,6.91,13.15,18.93,20.31]:
  v=weight(t,h-.53,h-.19,h+.1,h+.58);a=a*(1-v)+take('0012',65+(t-h+.54)*74)*v
 for h in [7.32,9.3,21.48]:
  v=weight(t,h-.64,h-.32,h+.23,h+.66);a=a*(1-v)+take('0035',486+(t-h+.32)*148)*v
 return [V(p)for p in a]
# Exits from attack lines and points of steel contact, expressed relative to the right shoulder.
blocks=[3.43,6.91,13.15,18.93,20.31]
slashes=[7.32,9.30,21.48]
def reach(t):
 hand=V((.39,-.03,-.31));axis=V((.92,.04,.36))
 if t<2:
  a=ease((t-1.43)/.51);hand=V((.16,.12,-.39)).lerp(hand,a);axis=V((.59,-.15,-.69)).lerp(axis,a)
 for h in blocks:
  v=weight(t,h-.36,h-.066,h+.125,h+.48)
  recoil=weight(t,h-.01,h+.11,h+.16,h+.32)
  hand=hand.lerp(V((.345-.083*recoil,-.207,-.098-.05*recoil)),v)
  axis=axis.lerp(V((.341,1,.16)),v)
 for h in slashes:
  v=weight(t,h-.41,h-.21,h+.152,h+.51)
  a=ease((t-h+.254)/.305)
  low=1 if h==21.48 else .95
  theta=radians(103-171*a*low)
  hand=hand.lerp(V((.25+.195*sin(pi*a),-.113+.24*a,.29-.68*a)),v)
  axis=axis.lerp(V((cos(theta),.27*sin(theta),sin(theta))),v)
 if 15<t<17.8:
  v=weight(t,15,15.52,16.77,17.8);hand=hand.lerp(V((.31,-.16,-.08)),v);axis=axis.lerp(V((.043,.93,.32)),v)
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
footfalls=[
 (.08,.55,'r',-1.81,-.15),(.62,1.17,'l',-1.49,.14),(1.24,1.76,'r',-1.585,-.16),(1.81,2.125,'l',-1.072,.2),
 (3.475,3.748,'r',-2.114,-.054),(3.769,4.132,'l',-1.894,.40),(4.158,4.55,'r',-2.69,.245),(4.57,4.88,'l',-2.583,.71),(4.90,5.12,'r',-3.04,.35),
 (5.798,6.164,'l',-2.23,.518),(6.18,6.461,'r',-2.424,-.247),(6.472,6.792,'l',-1.58,-.01),
 (6.827,7.055,'r',-1.862,-.395),(7.065,7.297,'l',-1.102,-.058),(7.632,7.915,'l',-1.502,-.116),(7.956,8.247,'r',-2.14,-.558),
 (8.284,8.636,'l',-1.66,-.108),(8.723,9.03,'r',-1.832,-.471),(9.036,9.251,'l',-1.095,-.105),
 (9.766,10.133,'r',-1.435,-.35),(10.25,10.66,'l',-1.023,-.03),(10.722,11.145,'r',-.994,-.411),(11.29,11.765,'l',-.437,-.024),
 (13.202,13.47,'r',-1.468,-.436),(13.484,13.788,'l',-.908,-.057),
 (15.37,15.614,'r',-1.78,-.34),(15.62,15.904,'l',-1.703,.105),(15.91,16.191,'r',-2.485,-.16),(16.196,16.45,'l',-2.046,.168),
 (17.643,18.063,'l',-1.7,.12),(18.09,18.463,'r',-2.119,-.32),(18.57,18.824,'l',-1.516,.035),
 (18.982,19.273,'r',-2.358,-.432),(19.315,19.59,'l',-1.748,-.116),
 (20.456,20.836,'l',-1.378,-.121),(20.849,21.141,'r',-1.554,-.474),(21.151,21.431,'l',-.84,-.056),
 (21.84,22.177,'r',-1.332,-.335),(23.21,23.611,'r',-.692,-.294),(23.642,24.044,'l',-.345,.067)]
def footprint(t,n):
 p=V((-2.033,.145,0)if n=='l'else(-2.35,-.158,0));pitch=lift=0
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
 plant=loc(t)
 wind=weight(t,15.18,15.7,16.62,17.78)
 dodge=weight(t,4.52,5.18,5.54,6.39)+weight(t,8.26,8.66,8.85,9.173)
 def hits(a,b,c,d,span):return max(weight(t,h+a,h+b,h+c,h+d)for h in span)
 charge=hits(-.47,-.258,-.198,-.026,slashes)
 attack=hits(-.23,.024,.123,.536,slashes)
 pivot=hits(-.288,-.02,.13,.421,slashes)
 braced=hits(-.37,-.064,.146,.48,blocks)
 recoil=hits(-.03,.105,.158,.399,blocks)
 rise=weight(t,10.07,10.56,11.25,12.07)
 breath=sin(5.52*t)+.22*sin(11.04*t)
 # Lead with the pelvis, then the sternum, then the shoulder and wrist.
 sh=p[5]-p[13];th=p[9]-p[17]
 measured=degreesafe(sh)-degreesafe(th)
 waistyaw=rot(90-9.5+4.2*sin(3.3*t)+12*pivot-13*charge+6.5*braced-6*recoil-12*dodge)
 hiprot=waistyaw@Q(V((0,1,0)),radians((LF[2]-RF[2])*39))
 weightshift=weight(t,2.04,2.53,21.74,23.37)
 sag=.061*weightshift+.096*wind+.103*dodge+.074*attack+.067*recoil+.077*weight(t,21.74,22.08,22.51,23.3)+.021*charge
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
 tracking=8+6.0*sin(2.4*t)+7*dodge-6*wind+10*attack-7*rise
 head=Q(V((0,1,0)),radians(tracking))@rot(88+4*sin(3.7*t)+9*charge-4*dodge)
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
tree(-2.54,-.46,.32,'473A2D',True)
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
 if -4<x<2 and y<0:y-=1.36
 for k in range(7):
  leaf(None,(x,y,0),k*.9,rand(.17,.65),rand(.34,.88),rand(.045,.231),rand(.066,.157),pick(['52843C','38755A','5D972F','437F58','94B551','2E664B','33674D']),.3)
for p in [(4.61,.61,.03),(4.93,1.1,.21),(3.76,1.5,.11)]:
 ball('Broken rock',p,(1.12,.79,.91),'465963',n=1)
 ball('Wet moss',V(p)+Z*.48,(.82,.62,.39),'648635',n=1)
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
for i,(t,base,rad)in enumerate([(7.35,(-.42,-.29,.33),.86),(9.36,(-.66,-.29,.34),.97),(21.5,(.16,-.24,.55),1.41)]):
 for j in range(21):
  k=leaf(None,(0,0,0),j*2.09,rand(.145,.35),.039,.084,.078,pick(['84A641','AFBE3A','E5B936']if i<2 else ['2D5C43','679336','315A44']))
  vel=V((rand(-.7,1.6),rand(-.91,.94),rand(1.2,3.75)))*rad
  bursts.append((t+rand(0,.075),k,V(base),vel))
collection('05  •  LENSES')
cam=obj('Principal',bp.data.cameras.new('35 mm'));sc.camera=cam;cam.data.lens=39.5;cam.data.clip_start=.06
def lens(t,f):
 # Cinematic coverage on a single side of the axis
 if t<2.44:frm=at(t,[(0,1,-10,3.42,.29,0,.88),(2.44,.68,-8.7,2.41,.48,0,.84)])
 elif t<4.48:frm=at(t,[(2.44,1.2,-5.1,1.01,-.06,0,1.03),(3.42,.52,-5.34,.95,-.72,0,1.02),(4.48,-.24,-5.98,1.32,-.65,0,.95)])
 elif t<6.42:frm=at(t,[(4.48,1.92,-6.1,3.4,-1.02,0,.73),(6.42,-2.22,-7.03,2.61,-1.59,.22,.77)])
 elif t<8.1:frm=at(t,[(6.42,-1.44,-5.67,1.21,-.53,-.08,.93),(8.1,1.45,-5.3,1.17,-.51,0,.89)])
 elif t<10.08:frm=at(t,[(8.1,2.55,-5.78,1.75,.26,0,.91),(9.46,1.23,-5.14,.97,-.77,-.13,.8)])
 elif t<12.27:frm=at(t,[(10.08,-1.65,-8.64,1.56,1.,0,1.06),(12.27,-1.07,-8.58,1.32,1.18,0,1.06)])
 elif t<14.37:frm=at(t,[(12.27,1.54,-7.63,2.16,1.15,0,1.0),(13.21,.63,-7.54,1.75,.84,0,1.04),(14.37,.35,-8.53,1.24,.91,0,1.23)])
 elif t<18.18:frm=at(t,[(14.37,2.23,-10.86,2.15,.87,0,1.58),(16.16,1.72,-10.46,2.67,.13,0,1.46),(18.18,1.12,-10.05,1.89,.32,0,1.12)])
 elif t<19.85:frm=at(t,[(18.18,1.32,-7.98,1.34,.55,0,1.05),(18.99,.04,-6.3,1.23,-.66,0,1.23),(19.85,.11,-6.42,1.28,-.55,0,1)])
 elif t<22.21:frm=at(t,[(19.85,-.75,-5.98,1.51,-.53,0,.98),(21.46,1.045,-5.55,1.75,-.49,0,.86),(22.21,1.11,-5.043,1.585,-.41,0,.81)])
 else:frm=at(t,[(22.21,1.39,-6.77,1.96,-.13,0,1),(24,.42,-8.58,2.83,.51,0,.82)])
 p=V(frm[:3]);q=V(frm[3:])
 # Bias the lens along the attack line so the flat of the blade is readable.
 for h in blocks:
  v=1.0 if ((h==3.43 and 2.44<=t<4.48)or(h==6.91 and 6.42<=t<8.1)or(h==13.15 and 12.27<=t<14.37)or(h==18.93 and 18.18<=t<19.85)or(h==20.31 and 19.85<=t<22.21)) else 0
  relp=p-q;radius=relp.xy.length;ang=.49 if h in (3.43,6.91)else (.29 if h==18.93 else .38);ang+=.14*(h-t)
  if h==20.31:ang-=.67*ease((t-20.32)/1.16)
  p.x=p.x*(1-v)+(q.x+radius*sin(ang))*v
  p.y=p.y*(1-v)+(q.y-radius*cos(ang))*v
  p.z+=v*(.97 if h==18.93 else .69)
 point(cam,f,p,(q-p).to_track_quat('-Z','Y'))
def animate(t,f):
 e=actor(t,f);lens(t,f)
 # Preserve distance during the wind. The boss never teleports into or out of striking range.
 w=vec(t,[(10.58,3.66,.49,-2),(11.01,3.43,.45,-.37),(11.85,3.23,.36,0),(12.72,3.07,.13,0),(13.23,2.82,.03,0),(14.07,3.07,.05,0),(17.97,3.07,.05,0),(18.28,2.81,.05,0),(18.93,-.75,-.18,.58),(19.51,.59,-.047,0),(20.33,.50,-.11,0),(21.18,.58,-.12,0),(21.48,.595,-.11,0),(21.92,.94,-.15,0)])
 w.z+=1.12*max(0,sin(pi*min(1,max(0,(t-18.28)/.65))))
 w=w.lerp(e+V((.765,.075,-.56)),weight(t,18.78,18.9,18.948,19.26))
 p=vec(t,[(0,1.72,-.36,0),(1.47,1.48,-.47,0),(2.65,1.06,-.42,0),(2.94,.98,-.41,.08),(3.43,-1,-.21,.88),(3.96,.27,-.42,0),(4.78,.41,-.23,0),(6.45,.11,-.32,0),(6.91,-1.14,-.29,.54),(7.19,-.42,-.28,.17),(7.4,-.34,-.26,0)])
 p=p.lerp(e+V((.242,0,-.22)),max(weight(t,u-.145,u-.042,u+.006,u+.23)for u in (3.43,6.91)))
 q=vec(t,[(0,3.43,.56,.15),(2.24,2.75,.4,0),(3.64,2.13,.34,0),(4.51,1.53,.03,0),(4.96,.44,-.68,.02),(5.39,-1.8,-.66,.71),(5.85,-.25,-.63,.03),(6.73,1.36,.35,0),(8.05,1.32,.47,0),(8.56,.87,.16,0),(8.94,-.89,-.24,.24),(9.26,-.49,-.22,.18),(9.43,-.47,-.27,0)])
 for b0,g,spans in [(p,.32,[(2.94,3.43),(3.43,3.96),(6.45,6.91)]),(q,.39,[(4.96,5.39),(5.39,5.85),(8.56,8.94)])]:
  for t0,t1 in spans:
   if t0<t<t1:b0.z+=spans.index((t0,t1))*.015+g*sin(pi*(t-t0)/(t1-t0))
 for o,h,ss,phase in [(a1,p,.75*(1-ease((t-7.32)/.16)),0),(a2,q,.8*(1-ease((t-9.33)/.18)),1),(boss,w,1.93*ease((t-10.84)/.63),2)]:
  s=ss*(1+.027*sin(9*t+phase))
  if phase==2:h.z+=.18*weight(t,20.36,20.89,21.46,21.68)
  tilt=1.39*ease((t-21.51)/.46)if phase==2 else 0
  point(o,f,h,Q(Z,.454+.166*sin(7*t+phase))@Q(X,tilt)@Q(V((0,1,0)),.046*sin(9*t+phase)),(s,s,s*(1-.83*ease((t-21.51)/.44))if phase==2 else s))
  shadow=shadows[phase];r=.46*s/(1+max(0,h.z));point(shadow,f,(h.x,h.y,.015),(None), (r,.82*r,.012))
 h=loc(t);point(shadows[3],f,(h.x,h.y,.018),None,(.5,.217,.009))
 for u,o,h,v in bursts:
  if t<u-2/fps or t>u+1.5:continue
  dt=max(0,t-u);pos=h+v*dt-Z*5.41*dt**2
  if pos.z<.04:
   land=(v.z+sqrt(v.z**2+21.64*h.z))/10.82;pos=h+v*land;pos.z=.035
  point(o,f,pos,rot(dt*315),ease(dt/.043))
 h=w+V((-.4,-.21,.82));dst=e.copy()
 strength=max(weight(t,12.82,13.12,13.21,13.59),weight(t,19.96,20.27,20.38,20.72))
 dst.z+=.34*sin(15*t)*max(0,1-strength)
 def vine(u):
  phase=(t-13.13 if t<17 else t-20.28)
  bend=.17+.315*(1-strength)
  return h+(dst-h)*strength*u+V((0,.17*sin(6*u-10*phase),bend*sin(8.2*u-15*phase-.82)))*sin(pi*u)*strength
 for j,o in enumerate(links):
  b=vine(j/M);d=vine((j+1)/M)-b
  if strength>0:
   point(o,f,b,d.to_track_quat('Z','Y'),(strength,strength,d.length))
  elif abs(t-12.82)<.055 or abs(t-13.59)<.055 or abs(t-19.96)<.055 or abs(t-20.72)<.055 or f==1:point(o,f,b,None,.0)
 # A short-lived cue confirms the emitter and knockback for review only.
 s=weight(t,14.26,14.93,16.45,17.26)
 point(windroot,f,vec(t,[(14.27,2.45,.07,0),(14.98,.78,.07,0),(15.61,-.91,-.13,0),(16.61,-1.23,-.12,0),(17.27,-1.44,-.08,0)]),rot(t*556),s)
for t,o,_,_ in bursts:point(o,1,(0,0,-4),None,.0001)
for j in range(N):
 animate(j/fps,j+1)
 if j%144==0:print('keys',j,flush=True)
(A/'positions.json').write_text(json.dumps(frame_log),encoding='utf8')
for t,name in [(0,'Fork'),(2.94,'Pounce'),(3.43,'Block A'),(5.39,'Banyan'),(6.91,'Block B'),(7.32,'Cut A'),(9.30,'Cut B'),(11.41,'Thorn crown'),(13.15,'Vine'),(15.64,'Recoil'),(18.93,'Leap'),(20.31,'Vine B'),(21.48,'Final cut'),(23.6,'Exit')]:sc.timeline_markers.new(name,frame=round(t*fps)+1)
sc.render.filepath='//renders/Clay_';sc.frame_set(1);bp.context.preferences.filepaths.save_version=0
for area in bp.context.screen.areas:
 if area.type=='VIEW_3D':
  area.spaces.active.region_3d.view_perspective='CAMERA'
  area.spaces.active.shading.color_type='MATERIAL';area.spaces.active.overlay.show_overlays=False
bp.ops.object.select_all(action='DESELECT');bp.ops.wm.save_as_mainfile(filepath=str(A/'Clay.blend'),compress=True)
print('saved',flush=True)


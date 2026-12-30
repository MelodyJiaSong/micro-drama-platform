import bpy as bp,os,sys,json,numpy as np,math,random,time
from math import sin,cos,pi,radians,sqrt,atan2
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q,Matrix
I=Path(__file__).absolute().parent;U=I/'oval6';A=U/'blender';A.mkdir(exist_ok=True)
Y=Path(os.environ['APPDATA'])/'Blender Foundation/Blender/5.2/extensions/blender_org/mpfb/data'
B=np.load(U/'body.npz');Z=V((0,0,1));X=V((1,0,0));F=V((0,-1,0))
fps=24;N=576;random.seed(2341);rand=random.uniform;pick=random.choice
bp.ops.wm.read_factory_settings(use_empty=True)
sc=bp.context.scene;sc.frame_start=1;sc.frame_end=N
sc.render.fps=fps;sc.render.resolution_x=1280;sc.render.resolution_y=720;sc.render.resolution_percentage=100
sc.render.engine='BLENDER_WORKBENCH'
sc.view_settings.view_transform='Standard'
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=96;sc.render.film_transparent=False;sc.render.use_file_extension=True
sc.display.render_aa='FXAA'
ds=sc.display.shading;ds.light='STUDIO';ds.studio_light='paint.sl';ds.color_type='MATERIAL'
ds.show_shadows=True;ds.show_cavity=True;ds.cavity_type='WORLD';ds.curvature_ridge_factor=.65;ds.cavity_ridge_factor=.55;ds.cavity_valley_factor=1.18;ds.show_specular_highlight=True
sc.display.matcap_ssao_samples=5;sc.display.shadow_shift=.09;sc.display.light_direction=(.45,.28,.85)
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
print('RIG',limit,len(faces),str(rest['l2']),flush=True)
rig=bp.data.armatures.new('Retarget • MPFB');bodyrig=obj('Stunt • animation',rig)
bp.context.view_layer.objects.active=bodyrig;bodyrig.select_set(True);bp.ops.object.mode_set(mode='EDIT')
for k,(h,e)in rest.items():
 bone=rig.edit_bones.new(k);bone.head=h;bone.tail=e
bp.ops.object.mode_set(mode='OBJECT');bodyrig.show_in_front=False
G={}
for k,values in json.loads((Y/'rigs/standard/weights.mixamo.json').read_text())['weights'].items():
 side='l'if 'Left'in k else 'r'
 key=next((side+n for s,n in [('ForeArm','2'),('Hand','2'),('Arm','1'),('UpLeg','3'),('Leg','4'),('Foot','5'),('Toe','5')] if s in k),'head'if k.endswith('Head')else 'body')
 for i,u in values:
  if i<limit:G.setdefault(i,{}).setdefault(key,0);G[i][key]+=u
def skin(obj,k=None):
 mod=obj.modifiers.new('Motion • skinned','ARMATURE');mod.object=bodyrig
 if k:
  obj.vertex_groups.new(name=k).add(list(range(len(obj.data.vertices))),1,'REPLACE')
 else:
  weights={x:obj.vertex_groups.new(name=x)for x in rest}
  for i,vals in G.items():
   for x,u in vals.items():weights[x].add([i],u,'REPLACE')
skinverts=[];zones=[]
for i,v in enumerate(verts[:limit]):
 key=max(G.get(i,{'body':1}),key=G.get(i,{'body':1}).get)
 c='E2A576';p=v.copy()
 if key=='body':c='133540' if v.z<1 else 'E4A546'
 if key=='head':c='212131'if v.z>1.617 or v.y>.006 else 'E4AB78'
 if key[1:] in ('1','2','3','4','5'):
  h,e=rest[key];axis=e-h;u=(v-h).dot(axis)/axis.length_squared
  if key[-1]=='1':c='E8AD55';sz=1.43
  if key[-1]=='2':c='373040'if u>.18 else 'E8AD55';sz=1.32 if u<.3 else 1.10
  if key[-1]=='3':c='154456';sz=1.22
  if key[-1]=='4':c='18323C'if u>.3 else '154456';sz=1.17
  if key[-1]=='5':c='302434';sz=1.04
  p+= (p-h-axis*u)*(sz-1)
  if key[-1]=='2'and u>.95:
   c='422937'
   if u>1.025:
    if key=='r2':
     h0=e+axis.normalized()*.047
     p=h0+(p-h0)*.335
    else:p=e+(p-e)*.62
 zones.append(c);skinverts.append(p)
for side in [-1,1]:
 outfiteye=ball('Eye',(.032*side,-.130,1.574),(.015,.016,.011),'231A23')
 # Attach the eye in the same rest space as the skin.
 for vv in outfiteye.data.vertices:vv.co=V(tuple(vv.co[i]*outfiteye.scale[i]+outfiteye.location[i]for i in range(3)))
 outfit_eye=outfiteye;outfit_eye.location=(0,0,0);outfit_eye.scale=(1,1,1);skin(outfit_eye,'head')
person=mesh('Stunt | woven amber coat • indigo trousers',skinverts,faces,'E4A546',smooth=True)
palette=sorted(set(zones))
for colr in palette:person.data.materials.append(mat(colr))
for poly in person.data.polygons:poly.material_index=1+palette.index(zones[poly.vertices[0]])
skin(person)
def outfit(k,o):skin(o,k);return o
# Robe, hem and scarf anchored to the chest.
outfit('body',ring('Split coat',[(.733,.248,.208),(.84,.221,.178),(1.05,.165,.148),(1.288,.213,.161),(1.37,.211,.129),(1.425,.104,.109)],'DB9039'))
outfit('body',ring('Jade sash',[(.972,.204,.177),(1.06,.188,.157)],'173B44'))
outfit('body',ring('Hem piping',[(.729,.251,.211),(.754,.248,.207)],'FADE8B'))
outfit('body',ring('Scarf',[(1.367,.167,.141),(1.411,.148,.143),(1.465,.117,.121)],'A83222'))
for sign in (1,-1):outfit('body',tube('Collar',[(sign*.11,-.079,1.395),(sign*.068,-.163,1.29),(-sign*.066,-.158,1.097)], [.026,.032,.023],'F6DA8F',steps=6))
for k in ['l2','r2']:
 h,e=rest[k]
 for a0,r0 in [(.29,.067),(.74,.049)]:
  outfit(k,tube('Cuff',[h.lerp(e,a0),h.lerp(e,a0+.085)],[r0,r0*.957],'D89E46'))
outfit('head',tube('Hair • knot',[(0,.005,1.52),(0,-.004,1.607),(0,.009,1.659),(0,.026,1.697),(0,.039,1.706),(0,.058,1.75)],[.095,.112,.097,.047,.046,.034],'1A1A2D',steps=12))
outfit('head',tube('Tie',[(0,.033,1.69),(0,.034,1.707)],[.046,.044],'B82D20',steps=12))
outfit('head',tube('Hair • tail',[(0,.046,1.72),(0,.16,1.718),(0,.232,1.59),(.015,.267,1.46)], [.037,.04,.037,.011],'202336'))
for s in (1,-1):
 outfit('head',tube('Brow',[(.016*s,-.148,1.59),(.062*s,-.125,1.599)],[.01,.006],'201922',steps=5))
# Blade axis is local Z.
blade=obj('Dao • grip')
tube('Leather grip',[(0,0,-.21),(0,0,.108)],[.023,.022],'4B2E27',blade,9)
tube('Pommel',[(0,0,-.238),(0,0,-.196)],[.031,.026],'E6AD4C',blade)
ball('Guard',(0,0,.116),(.112,.048,.022),'F4BA58',blade)
sv=[];sf=[]
for i,(z,c,w)in enumerate([(.115,0,.043),(.58,0,.047),(.826,.032,.036),(.966,.069,.032),(1.094,.13,.002)]):
 sv.extend([(c-w,0,z),(c,-.017,z),(c+w,0,z),(c,.017,z)])
 if i:
  for j in range(4):sf.append((4*i-4+j,4*i-4+(j+1)%4,4*i+(j+1)%4,4*i+j))
metal=mesh('Forged blade',sv,sf,'E6FAFF',blade);metal.data.materials.append(mat('588296'))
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
steps=[(0,-2.16,0),(1.5,-1.63,0),(2.18,-1.33,.05),(3.46,-1.47,.05),(3.84,-1.83,.07),(4.58,-2.37,.44),(5.14,-2.86,.55),(5.91,-2.86,.55),(6.35,-2.36,.017),(6.91,-1.83,-.21),(7.33,-1.38,-.22),(7.89,-1.51,-.23),(8.39,-1.81,-.35),(8.92,-1.89,-.42),(9.32,-1.4,-.26),(10,-1.36,-.19),(11.47,-.82,-.22),(12.28,-.69,-.24),(13.24,-.81,-.24),(13.48,-1.12,-.24),(14.54,-1.22,-.26),(15.23,-1.18,-.21),(15.89,-2.05,-.12),(16.15,-2.32,.01),(17.51,-2.29,.01),(18.34,-2.,-.10),(18.9,-1.76,-.14),(19.17,-2.02,-.22),(20.29,-1.96,-.3),(20.53,-2.09,-.32),(21.01,-1.62,-.33),(21.51,-1.09,-.28),(21.93,-1.04,-.21),(23.31,-1.07,-.15),(24,-.63,-.12)]
def loc(t):
 x,y=at(t,steps);return V((x,y,0))
def take(k,f):
 z=B[k];i=min(len(z)-1,max(0,int(f)));j=min(len(z)-1,i+1)
 raw=z[i]+(z[j]-z[i])*(f-int(f))
 # Map performer forward from measured shoulder and hip lines; retain the twist of the chest.
 side=(raw[5]-raw[13])+(raw[9]-raw[17])*1.3;ang=pi*.5-atan2(side[1],side[0])
 return np.array([tuple(Q(Z,ang)@V(v-raw[0]))for v in raw])
def pose(t):
 a=take('0035',28+min(160,t*52) if t<3 else 42+87*(.5+.5*sin(t*1.9)))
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
  hand=hand.lerp(V((.36-.106*recoil,-.251,-.098-.05*recoil)),v)
  axis=axis.lerp(V((.397,1,.14)),v)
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
 s=(b1-b0).length/(e-h).length if rq is None else 1
 R=p.bone.matrix_local.to_3x3().to_quaternion()
 rq=R.inverted()@q@R
 if old.dot(rq)<0:rq=-rq
 p.rotation_quaternion=rq;p.location=R.inverted()@(b0-h);p.scale=(1,s,1)
 for name in ('rotation_quaternion','location','scale'):p.keyframe_insert(name,frame=f)
def step(t,l):
 left=l=='l';last=loc(0);delta=0
 for j in range(1,len(steps)):
  t0,t1=steps[j-1][0],steps[j][0];a,b=loc(t0),loc(t1)
  if ((j%2==1)==left) or (b-a).length>.435:
   if t<t0:break
   target=b if j==len(steps)-1 else b.lerp(loc(steps[j+1][0]),.18)
   u=ease((t-max(t0,t1-.47))/min(.47,t1-t0))
   if t<t1:
    delta=sin(pi*u)*min(.165,(target-last).length*.188)
    last=last.lerp(target,u);break
   last=target
 ext=weight(t,2,2.75,21.8,23.64)
 return last+V(((.141+.115*ext)*(1 if left else -1),(.16+.04*ext)*(1 if left else -1),.070+delta))
def actor(t,f):
 p=pose(t);plant=loc(t);lfoot=step(t,'l');rfoot=step(t,'r')
 wind=weight(t,15.16,15.62,16.84,17.75)
 attack=sum(weight(t,h-.2,h+.06,h+.23,h+.53)for h in slashes)
 dodge=weight(t,4.55,5.23,5.49,6.33)+weight(t,8.26,8.76,8.85,9.18)
 sag=.082*weight(t,2.18,2.73,22.1,23.45)+.127*wind+.145*dodge+.094*attack
 sag+=sum(.074*weight(t,h,h+.13,h+.2,h+.44)for h in blocks)
 sag+=.14*weight(t,21.76,22.16,22.52,23.53)
 hip=plant+Z*(.91-sag+.017*sin(t*5.7)+.27*((lfoot.z+rfoot.z)-.174))
 # Prevent reaching beyond the legs at the end of a stride.
 for s,ank in [(1,lfoot),(-1,rfoot)]:
  off=ank-(hip+V((0,.09*s,0)));maxh=sqrt(max(.36,.824**2-off.x**2-off.y**2));hip.z=min(hip.z,maxh+ank.z+.025)
 yaw=10+degreesafe(p[5]-p[13])*.48+12*sin(t*2.6)-wind*6-attack*27
 lean=Q(V((0,1,0)),radians(8+wind*19+dodge*34+attack*20+min(10,70*p[4].x)))
 chest=lean@rot(90+yaw)
 rb=rest['body'][0];anchor=lambda h:hip+chest@(h-rb)
 segment('body',hip,hip+Z,f,chest)
 neck=anchor(rest['head'][0]);segment('head',neck,neck+Z,f,rot(85+sin(t*3.1)*8)@Q(X,radians(19-10*wind-13*weight(t,10,11,20.5,21))))
 for s,n,f0,r0 in [(1,'l',lfoot,5),(-1,'r',rfoot,13)]:
  start=hip+rot(90)@(rest[n+'3'][0]-rb)
  knee=hinge(start,f0,.431,.401,X+V((0,.44*s,0)))
  segment(n+'3',start,knee,f);segment(n+'4',knee,f0,f);segment(n+'5',f0,f0+X,f,rot(90+(-36 if n=='r' else 5)))
  upper=anchor(rest[n+'1'][0]);aim,bladeaxis=reach(t)
  if n=='r':
   wrist=upper+aim
   factor=max([weight(t,h-.44,h-.2,h+.19,h+.44)for h in blocks+slashes]+[wind])
   wrist=wrist.lerp(upper+p[15]-p[13],.22*(1-factor))
  else:
   wrist=upper+(p[7]-p[5])*.62+V((.071,.056,-.042))
   wrist=wrist.lerp(upper+V((-.31,.16,-.224)),min(1,attack+.56*dodge))
   wrist=wrist.lerp(upper+V((.243,.117,.099)),wind)
  if (wrist-upper).length>.485:wrist=upper+(wrist-upper).normalized()*.485
  elbow=hinge(upper,wrist,.245,.25,V((-.27,s*.76,-1))+(p[r0+1]-p[r0])*1.53)
  segment(n+'1',upper,elbow,f);segment(n+'2',elbow,wrist,f)
  if n=='r':
   grip=wrist+(wrist-elbow).normalized()*.046
   point(blade,f,grip,bladeaxis.to_track_quat('Z','Y'))
   edge=grip+bladeaxis*.532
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
cam=obj('Principal',bp.data.cameras.new('35 mm'));sc.camera=cam;cam.data.lens=43;cam.data.clip_start=.06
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
for t,name in [(0,'Fork'),(2.94,'Pounce'),(3.43,'Block A'),(5.39,'Banyan'),(6.91,'Block B'),(7.32,'Cut A'),(9.30,'Cut B'),(11.41,'Thorn crown'),(13.15,'Vine'),(15.64,'Recoil'),(18.93,'Leap'),(20.31,'Vine B'),(21.48,'Final cut'),(23.6,'Exit')]:sc.timeline_markers.new(name,frame=round(t*fps)+1)
sc.render.filepath='//renders/Thorn_';sc.frame_set(1);bp.context.preferences.filepaths.save_version=0
for area in bp.context.screen.areas:
 if area.type=='VIEW_3D':
  area.spaces.active.region_3d.view_perspective='CAMERA'
  area.spaces.active.shading.color_type='MATERIAL';area.spaces.active.overlay.show_overlays=False
bp.ops.object.select_all(action='DESELECT');bp.ops.wm.save_as_mainfile(filepath=str(A/'Thorn.blend'),compress=True)
print('saved',flush=True)


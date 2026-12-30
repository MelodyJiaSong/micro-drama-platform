"""风雪惊变 · 同表演、同机位的近景试妆。独立于保留的场景和首轮渲染。"""
from pathlib import Path
import sys,os,time,random,json,hashlib,math,bpy
from math import exp,sin,cos,pi,sqrt
from mathutils import Matrix,Vector
import numpy as np
V=Path(__file__).resolve().parent
sys.path.insert(0,str(V))
from sitprobe import opening,root,dig,simple,save,read
base=V
exec(compile((V/'mergeH.py').read_text('utf8'),'mergeH.py','exec'))
def add(name,obj=None,P=None,xyz=(0,0,0)):
 o=bpy.data.objects.new(name,obj);s.collection.objects.link(o);o.parent=P;o.location=xyz
 return o
def surface(name,parent,pts,fs,materials,col=None):
 me=bpy.data.meshes.new(name);me.from_pydata(pts,[],fs);me.update()
 for mat in materials:me.materials.append(mat)
 me.polygons.foreach_set('use_smooth',np.ones(len(fs),'?'))
 if col is not None:me.polygons.foreach_set('material_index',np.asarray(col,'i'))
 return add(name,me,parent)
def weave(name,cc,rough=.64,velvet=.15,hair=False):
 if (old:=bpy.data.materials.get(name)):return old
 m=bpy.data.materials.new(name);m.diffuse_color=(*cc,1);m.use_nodes=True;nt=m.node_tree
 bs=nt.nodes.get("Principled BSDF")
 for k,value in [('Roughness',rough),('IOR',1.42),('Sheen Weight',velvet),('Specular IOR Level',.23 if hair else .31),('Anisotropic',.52 if hair else .025)]:
  if k in bs.inputs:bs.inputs[k].default_value=value
 bs.inputs['Base Color'].default_value=(*cc,1)
 if hair:return m
 def obj(kind):return nt.nodes.new('ShaderNode'+kind)
 def wire(A,out,B,inp):nt.links.new(A.outputs[out],B.inputs[inp])
 coord=obj('TexCoord')
 scale=obj('VectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(880,780,1730)
 wire(coord,'Object',scale,0)
 fine=obj('TexNoise');fine.inputs[2 if False else 'Scale'].default_value=.97;fine.inputs['Detail'].default_value=1.5;wire(scale,0,fine,0)
 mott=obj('TexNoise');mott.inputs['Scale'].default_value=44;mott.inputs['Detail'].default_value=5;mott.inputs['Roughness'].default_value=.56;wire(coord,'Object',mott,0)
 comb=obj('Math');comb.operation='MULTIPLY';wire(fine,0,comb,0);wire(mott,0,comb,1)
 mix=obj('MixRGB');mix.inputs[1].default_value=(*[d*.526 for d in cc],1);mix.inputs[2].default_value=(*[d*2.49 for d in cc],1);wire(comb,0,mix,0);wire(mix,0,bs,0)
 bump=obj('Bump');bump.inputs['Strength'].default_value=.34;bump.inputs['Distance'].default_value=.00073
 wire(fine,0,bump,'Height');wire(bump,0,bs,'Normal')
 return m
def swatch(name,o,tint=.85,rough=.68):
 mat=o.material_slots[0].material;col=tuple(float(c)*tint for c in mat.diffuse_color[:3])
 return weave(name+str(mat.name),col,rough)
def ribbon(name,parent,m,fn,n=90,d=22,thickness=.0,closed=False):
 verts=[];fs=[]
 for i in range(n+1):
  for j in range(d+1):
   verts.append(fn(i/n,j/d))
   if i*j:
    k=len(verts)-1;q=k-(d+1);fs.append((q-1,q,k,k-1))
 obj=surface(name,parent,verts,fs,[m])
 if thickness:
  mod=obj.modifiers.new('薄层','SOLIDIFY');mod.thickness=thickness
 return obj
def filaments(label,head,pts,radii,indices,shades,sections=3):
 # Vectorized tapered sections in each strand's tangent frame. Curls and stitches are true geometry.
 pts=np.asarray(pts,'f')
 if len(pts)==0:return
 N,M=pts.shape[:2]
 def norm(x):return x/np.maximum(1e-11,np.linalg.norm(x,axis=-1,keepdims=True))
 d=norm(np.gradient(pts,axis=1));l0=np.zeros_like(d);l0[:,:]=[.619,.45,-.64]
 x=norm(np.cross(d,l0));y=norm(np.cross(d,x))
 ar=np.arange(sections)*math.tau/sections
 verts=pts[:,:,None,:]+np.asarray(radii,'f')[:,:,None,None]*(x[:,:,None,:]*np.cos(ar)[None,None,:,None]+y[:,:,None,:]*np.sin(ar)[None,None,:,None])
 z=np.arange(N*M*sections).reshape(N,M,sections)
 a=z[:,:-1];b=np.roll(z,-1,axis=2)[:,:-1]
 fs=np.stack((a,b,b+sections,a+sections),-1).reshape(-1,4)
 colors=np.repeat(indices,sections*(M-1))
 # Foreach-set avoids Python tuple allocation for fine grooming.
 me=bpy.data.meshes.new(label)
 me.vertices.add(verts.size//3);me.vertices.foreach_set('co',np.asarray(verts,'f').ravel())
 me.loops.add(fs.size);me.loops.foreach_set('vertex_index',np.asarray(fs,'i').ravel())
 me.polygons.add(len(fs));me.polygons.foreach_set('loop_start',np.arange(len(fs),dtype='i')*4)
 for m in shades:me.materials.append(m)
 me.polygons.foreach_set('use_smooth',np.ones(len(fs),'?'))
 me.polygons.foreach_set('material_index',np.asarray(colors,'i'))
 me.update(calc_edges=True)
 return add(label,me,head)
def tube(name,p,pts,size,mat,n=6):
 return filaments(name,p,[pts],[[size]*len(pts)],[0],[mat],n)
def cubic(pts,n=100):
 a=list(map(Vector,pts));o=[]
 for i in range(n+1):
  t=i*(len(a)-1)/n;j=min(len(a)-2,int(t));t-=j
  u=a[max(0,j-1)];v=a[j];w=a[j+1];x=a[min(j+2,len(a)-1)]
  o.append(v+.5*t*((w-u)+t*((2*u-5*v+4*w-x)+t*((3*v-u)-3*w+x))))
 return np.array(o)
def unit(v):
 return v/np.maximum(1.e-11,np.linalg.norm(v,axis=-1,keepdims=True))
def hide(names,p):
 for ob in p.children:
  if simple(ob)in names:ob.hide_render=True;ob.hide_viewport=True

poles=[]

from mathutils import Quaternion,Euler,Matrix
from math import radians
def ka(o,prop,x,f):
 setattr(o,prop,x);o.keyframe_insert(prop,frame=f)
def krot(ob,q,f,angles={}):
 rot=q.to_euler('XYZ',angles.get(ob,ob.rotation_euler));angles[ob]=rot.copy()
 ka(ob,'rotation_euler',rot,f)
def move(o,pt,f):ka(o,'location',pt,f)
def ratio(o,x,f):ka(o,'scale',(x,x,x),f)
def span(o,a,b):
 for f,x in ((a-1,.00001),(a,1),(b,1),(b+1,.00001)):ratio(o,x,f)
def ease(t,a=0,b=1):
 t=max(0,min(1,(t-a)/(b-a)));return t*t*(3-2*t)
def interp(f,points):return float(np.interp(f,*zip(*points)))
def rod(n,p,a,b,r,m,k=11,r2=None):
 pts=[a,b]
 return filaments(n,p,[pts],[[r,r if r2 is None else r2]],[0],[m],k)
def wheel(n,p,at,profile,mat,num=44):
 v=[];fs=[]
 for i,(z,r)in enumerate(profile):
  for j in range(num):
   a=math.tau*j/num
   v.append((sin(a)*r,-cos(a)*r,z))
   if i:
    g=i*num+j;l=i*num+(j+1)%num;fs.append((g-num,l-num,l,g))
 o=surface(n,p,v,fs,[mat]);o.location=at
 return o
def egg(n,p,v,r,m,d=20):
 def place(x,y):
  t=math.pi*(.002+.996*y)
  return r[0]*math.sin(t)*sin(x*math.tau),-r[1]*math.sin(t)*cos(x*math.tau),r[2]*math.cos(t)
 ob=ribbon(n,p,m,place,d,d//2+1)
 ob.location=v;ob.data.flip_normals()
 return ob
def vessel(p,r=1,color=0):
 clay=weave('粗陶·靛青釉'if color==0 else '粗陶·灰釉',(.055,.093,.085)if color==0 else (.188,.101,.051),.246,.01)
 rim=weave('陶土',(.227,.147,.078),.351,.015)
 base=wheel('釉陶杯',p,(0,0,0),[(0,.0001),(0,.032),(.003,.035),(.009,.034),(.019,.044),(.051,.058),(.069,.066),(.073,.067),(.074,.065),(.072,.063),(.066,.062),(.036,.049),(.018,.034),(.013,.02),(.012,.0001)],clay)
 for z,x in [(.008,.035),(.068,.0663),(.072,.06704)]:
  wheel('唇边',p,(0,0,0),[(z-.0009,x-.0004),(z,x+.00045),(z+.0009,x-.0004)],rim)
 if r:wheel('温酒',p,(0,0,0),[(.020,.038),(.053,.055),(.053,.00001)],weave('酿酒',(.292,.097,.021),.142,.006))
 return base
def hand_build(k,j,label,point=False):
 shell=add('接触掌_%02d_%s'%(k,label));sign=-1 if j==0 else 1
 c={6:(.578,.331,.216),8:(.442,.235,.14),1:(.34,.161,.082),2:(.352,.169,.084),3:(.423,.225,.114)}[k]
 skin=weave('腕色'+str(k),c,.541,.014);nail=weave('指甲'+str(k),tuple(x*1.09+.085 for x in c),.375,.005)
 egg('掌背',shell,(.052,0,.001),(.058,.043,.023),skin)
 egg('掌心',shell,(.069,.006*sign,-.004),(.044,.037,.017),skin)
 egg('腕关节',shell,(.004,0,.003),(.034,.031,.0265),skin)
 rod('掌垫',shell,(.0001,.0,.005),(.04,.0,.0),.0257,skin,21,.024)
 def digit(pts,diam):
  a=cubic(pts,18);filaments('指节',shell,[a],[np.linspace(diam*1.19,.86*diam,len(a))],[0],[skin],10)
  egg('指尖',shell,a[-1],(diam*.872,diam*.877,diam*.84),skin,14)
  for t in (.41,.705):
   q=a[round(t*18)];egg('骨节',shell,q,(diam*1.07,diam*1.1,diam*1.1),skin,12)
 for i,(l,z) in enumerate(((.163,.0092),(.172,.0095),(.164,.00893),(.145,.0081))):
  y=sign*(.029-.019*i);tilt=(i-1.5)*sign*.0047
  if point and i>=int(point):
   digit([(.067,y,.003),(.102,y,.004),(.116,y,-.02),(.107,y,-.038),(.086,y,-.037)],z)
  else:
   h=-.015
   digit([(.061,y,.001),(.093,y*1.08,.0012),(.126,y*1.12-tilt*.32,-.005),(l-.016,y*1.16-tilt*.837,h+.0015),(l,y*1.19-tilt,h)],z)
   egg('甲面',shell,(l-.002,y*1.19-tilt,h+z*.878),(.0066,.0051,.00161),nail,12)
 thumb=[(.021,.015*sign,.0005),(.048,.045*sign,-.004),(.072,.065*sign,-.006),(.096,.069*sign,-.0145)]
 digit(thumb,.011)
 egg('拇甲',shell,(.096,.069*sign,-.0052),(.0062,.006,.00186),nail,12)
 return shell
def setup(people,k,j,shell,lo,hi):
 body=people[k].parent
 arms=sorted([o for o in body.children if o.type=='EMPTY' and simple(o)=='肩'],key=lambda a:-a.location.x)
 sub=lambda p,name:next(q for q in p.children if simple(q)==name)
 arm=arms[j];elbow=sub(arm,'肘');wrist=sub(elbow,'掌根')
 for part in ('握持位','指掌'):
  obj=sub(wrist,part)
  for f in (lo-1,hi+1):
   s.frame_set(f);ka(obj,'scale',obj.scale.copy(),f)
  for f in range(lo,hi+1):ratio(obj,.00001,f)
 span(shell,lo,hi)
 return k,j,body,arm,elbow,wrist,shell
def solve(rig,pt,rot,f,reach,roll=.05):
 k,j,body,arm,el,wrist,shell=rig
 goal=Vector(pt)
 inv=body.matrix_world.inverted_safe();zero=Vector((0,0,-1));ori=arm.location
 d=inv@goal-ori;dist=d.length;length=np.clip(dist,.047,.6045)
 nose=d.normalized();hint=Vector(((1-2*j)*(.944+roll),.15,-.28))
 if '压手'in shell.name:hint=inv.to_quaternion()@Vector((-.96,.0,.54))
 if '要酒'in shell.name:hint=inv.to_quaternion()@Vector((.94,-.48,-.6))
 if '拍案'in shell.name:hint=inv.to_quaternion()@Vector((-.85,-.29,.517))
 if '推碗'in shell.name:hint=inv.to_quaternion()@Vector((-1.,.64,-.024))
 if '划线'in shell.name:hint=inv.to_quaternion()@Vector((-1.,-.36,.069))
 if '倚桌'in shell.name or '收袖'in shell.name:hint=inv.to_quaternion()@Vector((.91,-.83,.1))
 if '接碗'in shell.name:hint=inv.to_quaternion()@Vector((1.,.32,.016))
 if '垂手'in shell.name:hint=inv.to_quaternion()@Vector((-.86,-.71,.13))
 if k==6 and j==0:hint=inv.to_quaternion()@Vector((-.29,.94,.27))
 if k==6 and j==1:hint=inv.to_quaternion()@Vector((-.21,-.91,.13))
 if k==8 and j==0:hint=inv.to_quaternion()@Vector((.35,-1.,.029))
 if k==8 and j==1:hint=inv.to_quaternion()@Vector((.41,1.,.176))
 # Avoid both forearm penetration of the tabletop and a lifted elbow on the upswing.
 side=(hint-nose*hint.dot(nose)).normalized()
 off=(length**2+.305**2-.30**2)/(2*length)
 mid=ori+nose*off+side*math.sqrt(max(.000001,.305**2-off**2))
 ar=zero.rotation_difference(mid-ori);fore=zero.rotation_difference(ori+nose*length-mid)
 krot(arm,ar,f);krot(el,ar.inverted()@fore,f);krot(wrist,fore.inverted()@inv.to_quaternion()@rot,f)
 move(shell,goal,f);krot(shell,rot,f)
 poles.append(dict(actor=k,joint=j,f=f,arm=(body.matrix_world@ori)[:],target=goal[:],scale=body.matrix_world.to_scale().x,center=(body.matrix_world@Vector((0,0,.393)))[:],axis=(body.matrix_world.to_quaternion()@Vector((1,0,0)))[:],rotation=rot[:]))
 reach.append((float(max(0,dist-length)),f,k,j))
def keys(s,head,k,target,angle,f,add=False):
 b=head.parent
 ka(b,'rotation_euler',tuple(radians(v)for v in angle),f)
 ka(head,'rotation_euler',tuple(radians(v)for v in target),f)
 ka(head,'delta_rotation_euler',(0,0,0),f)
def camera(s,pos,at,lens,f,focus=None,ap=2.93):
 o=s.camera;move(o,pos,f)
 q=(Vector(at)-Vector(pos)).to_track_quat('-Z','Y')
 if o.rotation_mode=='QUATERNION':ka(o,'rotation_quaternion',q,f)
 else:krot(o,q,f)
 ka(o.data,'lens',lens,f);ka(o.data.dof,'focus_distance',(Vector(focus or at)-Vector(pos)).length,f)
 ka(o.data.dof,'aperture_fstop',ap,f)

def cupping(k,j,s,tag):
 # Local X points inward toward a vertical axis .184m away. The four fingers follow the bowl, not a flat palm.
 mount=add('接触掌_%02d_%s'%(k,tag))
 side=1 if j==0 else -1
 colors={6:(.578,.331,.216),8:(.442,.235,.14)}
 tint=colors[k]
 skin=weave('指色'+str(k),tint,.603,.017)
 toe=weave('指节'+str(k),tuple(q*.885 for q in tint),.552,.016)
 nail=weave('甲色'+str(k),tuple(q*.819+.117 for q in tint),.455,.017)
 def form(name,ps,radii):
  line=np.array([(x,y*side,z)for x,y,z in ps])
  prof=cubic(line,(len(line)-1)*6)
  rr=np.interp(np.linspace(0,1,len(prof)),np.linspace(0,1,len(line)),radii)
  filaments(name,mount,[prof],[rr],[0],[skin],10)
  return prof
 egg('腕',mount,(-.006,.0,.0),(.037,.024,.023),skin)
 pad=egg('掌心',mount,(.047,.006*side,-.001),(.05645,.027,.033),skin);pad.rotation_euler.y=-.064
 shaft=egg('掌根',mount,(.018,.008*side,-.0015),(.046,.019,.026),skin)
 form('腕筋',[(0,.0,.0),(.025,.0064,-.002),(.057,.009,-.004),(.079,.005,-.003)],[.022,.026,.027,.018])
 egg('拇指根',mount,(.042,-.012*side,.012),(.038,.018,.022),skin)
 for i in range(4):
  # local rest Z is +.038 from the foot. Fingertips follow the taper from foot ring to bowl lip.
  z=.021-.017*i
  rho=(.10021,.08951,.07657,.06020)[i]
  phi=(.666,.722,.729,.654)[i]
  def at(a,r,dz=0):return (.184-r*cos(a),r*sin(a),z+dz)
  line=[(.031,.016,.85*z),(.058,.021,z),at(.278,rho+.014),at(.463,rho+.0041,.0016),at(phi,rho,.003)]
  route=form('指腹',line,[.011,.0099,.0089,.0082,.0075])
  x,y,w=route[-1];egg('指尖',mount,(x,y,w),(.00731,.00729,.00721),skin,12)
  tip=next(ob for ob in mount.children if simple(ob)=='指尖'and abs(ob.location.z-w)<.0001)
  tip['digit']=i
  fan=egg('甲片',mount,(x-.0058*cos(phi),y+.0058*sin(phi)*side,w+.00186),(.00185,.0064,.00513),nail,14)
  fan.rotation_euler.z=-phi*side
  bone=egg('关节',mount,route[12],(.0091,.00923,.00931),skin,13)
  a=route[10]
  seam=tube('指褶',mount,[(a[0]-.0088,a[1]-.0013*side,a[2]-.005),(a[0]-.0093,a[1]-.0014*side,a[2]),(a[0]-.0085,a[1]-.0011*side,a[2]+.004)],.00029,toe,5)
  if k==6 and j==1:
   mesh=next(ob for ob in mount.children if simple(ob)=='指腹' and not ob.get('finger_grid',False));mesh['finger_grid']=1
   bend=[(.031,-.016,.85*z),(.062,-.021,z),(.089,-.029,z+.0007),(.118,-.031,z+.0003),(.167,-.033,z)] if i==0 else [(.031,-.016,.85*z),(.068,-.018,z),(.104,-.032,z),(.107,-.065,z+.0014),(.086,-.069,z+.003)]
   path=cubic(bend,len(route)-1)
   diff=path-route
   h=mesh.shape_key_add(name='托碗');target=mesh.shape_key_add(name='竖起食指')
   for v in range(len(target.data)):target.data[v].co+=Vector(diff[v//10])
   states={tip:len(route)-1,fan:len(route)-1,bone:12,seam:10}
   baseline={o:o.location.copy()for o in states}
   for f in range(297,384):
    q=ease(f,301,327)-ease(f,360,382)
    ka(target,'value',q,f)
    for part,d in states.items():move(part,baseline[part]+Vector(diff[d])*q,f)
    v=-phi*side+(pi/2+phi*side)*q if i==0 else -phi*side+.481*q
    ka(fan,'rotation_euler',(0,0,v),f)
 line=form('拇指',[(.022,-.009,.014),(.047,-.026,.025),(.065,-.036,.045),(.082,-.036,.0603),(.090,-.033,.0606)],[.017,.015,.011,.0099,.0095])
 egg('拇指尖',mount,line[-1],(.0099,.0096,.009),skin)
 egg('拇指甲',mount,(.085,-.035*side,.0692),(.0076,.0056,.00186),nail,13)
 return mount
def porridge():
 root=add('一碗鸡汤')
 m=weave('粗陶 · 青灰',(.153,.136,.108),.359,.016)
 rim=weave('旧陶露胎',(.243,.149,.091),.556,.013)
 glaze=weave('白灰釉内碗',(.39,.352,.273),.321,.01)
 broth=weave('金汤',(.359,.174,.036),.133,.001)
 wheel('茶褐外壁',root,(0,0,0),[(0,.0001),(0,.043),(.002,.045),(.009,.045),(.012,.049),(.027,.066),(.053,.086),(.075,.099),(.087,.104),(.089,.103),(.09,.1),(.089,.098)],m,64)
 wheel('灰白内壁',root,(0,0,0),[(.089,.098),(.074,.093),(.051,.076),(.03,.058),(.022,.038),(.022,.0)],glaze,64)
 for z,x in [(.002,.0451),(.006,.0454),(.009,.0452),(.071,.0968),(.085,.1034),(.089,.1024)]:
  wheel('陶边',root,(0,0,0),[(z-.001,x-.0005),(z,x+.00064),(z+.001,x-.0004)],rim)
 # Separate animated liquid. Trim the glass of broth to the inside radius for each tilt toward the injured man.
 base=add('汤面水平',None,root,(0,0,.062))
 wheel('浓汤',base,(0,0,0),[(-.0009,.080),(.0,.086),(.0006,.082),(.0006,.0001)],broth,56)
 fat=weave('油星',(.797,.463,.118),.208,.051)
 rng=random.Random(731)
 for i in range(16):
  v=rng.uniform(0.,6.28);r=rng.uniform(.012,.074);d=rng.uniform(.0005,.0036)
  egg('汤花',base,(cos(v)*r,sin(v)*r,.00084),(d,d,.00041),fat,8)
 return root,base

def shed_act(s):
 heads={int(o['portrait']):o.parent for o in s.objects if o.get('portrait','')}
 # Keep the original bowl for comparison as a hidden prop. One piece of pottery now stays between the two actors through the cuts.
 for o in list(s.objects):
  if simple(o)=='陶碗':
   for ob in (o,*o.children_recursive):ob.hide_render=True;ob.hide_viewport=True
 cup,liquid=porridge()
 rigs={};gaps=[];marks=[]
 for k in (6,8):
  for j in (0,1):
   tag={6:['托底','扶沿'],8:['接汤','伤手']}[k][j]
   rigs[k,j]=setup(heads,k,j,cupping(k,j,s,tag),1,451)
 brush={k:heads[k].parent.parent for k in (6,8)}
 X,Y,Z=Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))
 def weight(f,a,b,c,d):return ease(f,a,b)-ease(f,c,d)
 def mix(a,b,t):return a+(b-a)*t
 def orient(o,xyz,f):ka(o,'rotation_euler',[radians(u) for u in xyz],f)
 def note(f,k):
  face=heads[k];lip=face.matrix_world@Vector((0.,-.114,-.002));return lip
 s.frame_set(452)
 for o in [brush[6],brush[8],heads[6],heads[8],heads[6].parent,heads[8].parent,s.camera]:
  for prop in ['location','rotation_euler','delta_location','delta_rotation_euler']:
   ka(o,prop,getattr(o,prop).copy(),452)
 for f in range(1,452):
  s.frame_set(f)
  stutter=weight(f,88,93,94,104)
  panic=weight(f,92,99,104,138)
  reach=weight(f,44,81,210,258)
  feed=weight(f,106,132,148,173)
  pause=weight(f,294,316,363,389)
  alert=weight(f,279,304,320,343)
  left=weight(f,228,253,296,337)
  blink=sin(.09*f)
  breath=sin(.109*f+1.1)
  swallowed=weight(f,129,139,145,153)
  young=weight(f,9,34,53,75)
  glance=weight(f,160,199,364,416)
  away=ease(f,337,415)
  tremor=sin(.652*f)*weight(f,69,86,110,121)
  flinch=weight(f,86,97,108,152)
  # Two different personal rhythms. He struggles to turn his right shoulder, she reaches toward him and stills him.
  move(brush[6],(-.577+.033*reach+.061*feed-.078*left-.173*away,-.225+.026*feed+.067*left+.112*away,-.354+.003*blink+.188*away+.054*feed),f)
  move(brush[8],(.518-.031*feed,.03,-.422+.0032*breath),f)
  for part in (heads[6].parent,heads[8].parent):
   ka(part,'delta_location',(0,0,0),f);ka(part,'delta_rotation_euler',(0,0,0),f)
  orient(brush[6],(0,0,99.+8.7*alert+6*left+25*away),f)
  orient(brush[8],(0,0,-76+1.1*breath),f)
  keys(s,heads[6],6,(-2+8*reach+4*panic-6*feed+.85*blink+4*left,-5*reach+2.5*left,1.5-6.5*reach+4*feed+41*alert-4*left-13*pause+38*away),(5.+5*reach+2.4*feed+4.4*flinch-3*alert-8*away,1.3*blink,1.6+3*feed-5*pause),f)
  keys(s,heads[8],8,(21-16*young+8*flinch-24*feed-9*swallowed-27*glance-9*away+2*breath,4.6+5.5*stutter-6*young,-7+6*feed+5*glance+2*alert+7*away+1.3*blink),(6.+3*reach+4*feed+4*panic+.5*blink,-3.3+1.5*breath+2*stutter,.2*breath-3.6*feed-6*away),f)
  bpy.context.view_layer.update()
  lip=note(f,8)
  # The vessel tilts out of his hand, then the rim makes two small, measured approaches to the lower lip.
  tilt=8.3*stutter+.661*tremor
  sip=weight(f,113,128,135,142)+.946*weight(f,138,147,152,167)
  incline=-.7*stutter+12.4*sip+2.7*feed
  rotation=Quaternion(Z,radians(12.1))@Quaternion(Y,radians(incline))@Quaternion(X,radians(tilt))
  dish=Vector((-.124+.128*ease(f,48,87)+.032*stutter+.067*ease(f,161,202),-.139+.031*ease(f,67,119)-.029*stutter,.758+.095*ease(f,47,81)-.051*stutter+.013*panic-.027*ease(f,178,222)+.003*tremor+.003*breath))
  rim=rotation@Vector((.101,0,.087))
  aim=lip-rim+Vector((-.0018,.0,-.002-.006*(1.-sip)))
  touch=weight(f,106,128,148,175)
  dish=dish.lerp(aim,touch)
  move(cup,dish,f);krot(cup,rotation,f)
  # Liquid is separate from the rim and settles after the catch.
  move(liquid,(-.009*sip,.001*tremor,.068-.027*ease(f,132,154)-.012*ease(f,165,190)),f)
  krot(liquid,Quaternion(X,radians(-tilt*.698))@Quaternion(Y,radians(-incline*.852)),f)
  ratio(liquid,1.-.151*ease(f,133,158)-.132*ease(f,154,187),f)
  hands=[]
  for k,j in [(6,0),(6,1),(8,0),(8,1)]:
   rig=rigs[k,j];mitt=rig[-1]
   phi={(6,0):140,(6,1):-154,(8,0):-58,(8,1):42}[k,j]
   if k==8 and j==1:phi+=9*panic
   vec=Quaternion(Z,radians(phi))
   grip=dish+rotation@vec@Vector((.184,0.,.038))
   palm=rotation@Quaternion(Z,radians(phi+180))
   if k==8:
    close=ease(f,53+8*j,81+4*j)
    if j==1:close-=.985*weight(f,86,98,151,200)
    else:grip+=rotation@vec@Vector((.0174,0.,.003))*weight(f,91,99,102,114)
    rest=Vector((.259,.203 if j else -.216,.795-.006*j+.011*panic+.003*blink))
    if j:rest+=Vector((-.062,-.063,.039))*feed
    grip=rest.lerp(grip,close)+rotation@vec@Vector((.037,0.,.029))*sin(pi*close);palm=Quaternion(Z,radians(198 if j else 152)).slerp(palm,close)
   else:
    release=ease(f,179+5*j,218+6*j)
    hold=.164*weight(f,81,88,89,96)
    wait=Vector((-.253-.203*away,-.086+.182*away if j==0 else -.346+.108*away,.795+.013*j+.24*away+.005*breath))
    # Leave the thumb just shy of the rim for a moment before catching it.
    grip+=vec@Vector((.088*hold,0.,.02*hold))
    grip=grip.lerp(wait,release)
    # Reach out clear of the end of the table before lowering either sleeve.
    grip+=Vector((-.022,.068 if not j else -.003,.043))*sin(pi*release)
    palm=palm.slerp(Quaternion(Z,radians(-36+41*j+away*31.))@Quaternion(Y,radians(7.)),release)
    if j==1:
     sign=weight(f,297,332,360,382)
     if 297<=f<=383:
      u=Quaternion(Z,radians(160))@Quaternion(Y,radians(-58))
      tip=note(f,6)+Vector((.019,-.014,.013+.003*blink))
      grip=grip.lerp(tip-u@Vector((.167,-.033,.021)),sign)+Vector((.009,-.021,.033))*sin(sign*pi)
      palm=palm.slerp(u,sign)
   solve(rig,grip,palm,f,gaps)
   hands.append(grip[:])
  marks.append([f,max([g for g in gaps[-4:]]),vquote(dish),vquote(lip),vquote(dish+rim),hands])
  if f<=72:
   q=ease(f,3,69)
   camera(s,(-.475+.083*q,-.928,1.123+.067*q),(.342,-.003,1.084+.027*q),53.5+4.5*q,f,tuple(lip),3.04)
  elif f<=168:
   q=ease(f,80,146)
   camera(s,(-.042-.083*q,-1.945+.194*q,1.36+.097*q),(-.032+.08*q,-.089,.976+.013*q),44+3.51*q,f,(.024,-.11,.973),5.76)
  elif f<=269:
   q=ease(f,194,240)
   camera(s,(-.431+.632*q,-1.052-.052*q,1.109+.045*q),(.354-.804*q,.006-.199*q,1.046+.021*q),57-16*math.sin(q*pi),f,tuple(lip.lerp(note(f,6),q)),3.93)
  elif f<=379:
   q=ease(f,287,347)
   camera(s,(.53-.105*q,-1.926+.588*q,1.248),(-.107-.436*q,-.038-.1*q,1.034+.104*q),39+7*q,f,tuple(note(f,6)),4.12)
  else:
   q=ease(f,384,448)
   camera(s,(-.326-.147*q,-1.128+.144*q,1.211-.073*q),(.214+.077*q,.011,.989+.053*q),49+9*q,f,tuple(lip),3.27)
 for f in (452,525):
  move(cup,(-.063,-.127,.728),f);krot(cup,Quaternion((1,0,0,0)),f)
  ratio(liquid,.00001,f)
 save(V/'retake'/Path(__file__).stem/'feed.json',marks)
 for f in range(452,526):
  s.frame_set(f)
  q=ease(f,454,516);look=ease(f,488,512)
  move(brush[6],(-.786+.14*q,-.427+.112*q,.013-.234*q),f)
  orient(brush[6],(0,0,94.-19*look),f)
  keys(s,heads[6],6,(17.+7.9*q-22*look,0,4.-4*look),(7.8+12*q,0,-2.1*look),f)
  bpy.context.view_layer.update()
  camera(s,(-.354+.281*q,-1.632+.133*q,1.317+.182*q),(.296-.591*q,-.072+.115*q,.907+.139*q),41-7*q,f,tuple(Vector((-.071,-.139,.81)).lerp(note(f,6),ease(f,479,523))),3.73)
 return gaps
def vquote(u):return [round(x,5) for x in u]


if __name__=='__main__':
 s,base,filename,record=opening('shed')
 gaps=shed_act(s)
 save(V/'retake'/Path(__file__).stem/'test.json',gaps)
 save(V/'retake'/Path(__file__).stem/'poles.json',poles)
 print('max',max(gaps),flush=True)
 for n in (6,8):
  for j in (0,1):print(n,j,max(x for x in gaps if x[2:]==(n,j)),flush=True)
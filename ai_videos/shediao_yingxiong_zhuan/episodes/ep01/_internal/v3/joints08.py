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
 c={1:(.34,.161,.082),2:(.352,.169,.084),3:(.423,.225,.114)}[k]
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
  if point and i:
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
 if '拍案'in shell.name:hint=inv.to_quaternion()@Vector((-.85,-.29,.27))
 if '推碗'in shell.name:hint=inv.to_quaternion()@Vector((-.98,-.42,-.18))
 if '划线'in shell.name:hint=inv.to_quaternion()@Vector((-.91,-.71,-.19))
 if '倚桌'in shell.name:hint=inv.to_quaternion()@Vector((.91,-.83,.1))
 if '接碗'in shell.name:hint=inv.to_quaternion()@Vector((1.,-.61,-.36))
 if '垂手'in shell.name:hint=inv.to_quaternion()@Vector((.816,-.644,-.13))
 # Avoid both forearm penetration of the tabletop and a lifted elbow on the upswing.
 side=(hint-nose*hint.dot(nose)).normalized()
 off=(length**2+.305**2-.30**2)/(2*length)
 mid=ori+nose*off+side*math.sqrt(max(.000001,.305**2-off**2))
 ar=zero.rotation_difference(mid-ori);fore=zero.rotation_difference(ori+nose*length-mid)
 krot(arm,ar,f);krot(el,ar.inverted()@fore,f);krot(wrist,fore.inverted()@inv.to_quaternion()@rot,f)
 move(shell,goal,f);krot(shell,rot,f)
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


def staging(s):
 heads={int(o['portrait']):o.parent for o in s.objects if o.get('portrait','')}
 def rig(k,j,tag,fr,to,point=False):
  return setup(heads,k,j,hand_build(k,j,tag,point),fr,to)
 for k in (1,2,3):heads[k].parent.parent.delta_location.z=.084
 # Compensate the sightline of the seated men. The doorway shots stay at eye height.
 for fr in (1,72,73,168,169,379,380,651,652,773,774,826,827,927,928,987):
  lift=0. if (fr>=928 or 652<=fr<=773 or fr<=72)else .086 if fr<=168 or 380<=fr<=651 else .041
  ka(s.camera,'delta_location',(0.,0.,lift),fr)
 # Clear a small crossing through the dishes. Keep actual service on the table.
 import bmesh
 counter=s.objects['陈设 · 曲三酒店'];counter.data=counter.data.copy()
 m=bmesh.new();m.from_mesh(counter.data)
 v=[u for u in m.verts if any(abs((counter.matrix_world@u.co).x-x)<.143 for x in (-2.35,-1.65))and abs((counter.matrix_world@u.co).y-1.48)<.143 and (counter.matrix_world@u.co).z>.815]
 assert len(v)==48,len(v)
 bmesh.ops.delete(m,geom=v,context='VERTS');m.to_mesh(counter.data);m.free()
 old=list(s.objects)
 for ob in old:
  if ob.type!='MESH' or ob.parent:continue
  nm=simple(ob);p=ob.location.copy()
  for name,a,b in [('蚕豆',-.161,.037),('咸花生',.133,.311),('豆腐干',.144,.236),('咸蛋',.0,.0)]:
   if nm==name or nm=='碟·'+name:ob.location+=Vector((a,b,0))
  if nm in ('黄酒壶','封口') and p.x< -2.35:ob.location+=Vector((-.09,.091,0))
  if nm=='第三只酒盏':ob.location=Vector((-1.452,1.828,.82))
 # Re-time a half-filled cup from his palm to the other side of the table.
 tilted=add('拍案 · 酒杯');vessel(tilted,False)
 aside=add('渡口 · 推杯');vessel(aside,True,1)
 oldcup=next(o for o in s.objects if simple(o)=='陶碗'and o.parent==heads[2].parent)
 for f in range(270,380):ratio(oldcup,.00001,f)
 other=add('张十五 · 放下');vessel(other,True,1);other.location=(-1.804,1.794,.82)
 span(other,169,987)
 for f,pt in [(1,(-2.274,1.123,.82)),(298,(-2.274,1.123,.82)),(320,(-1.926,1.148,.82)),(987,(-1.926,1.148,.82))]:
  move(aside,pt,f)
 # Hands are blocked in table space. The wrist is solved back to elbow and shoulder with the original lengths.
 trace=rig(3,0,'划线',169,269,True)
 passcup=rig(2,0,'推碗',270,379)
 accept=rig(3,0,'接碗',270,379)
 quiet=rig(3,1,'垂手',270,379)
 resting=rig(2,1,'倚桌',270,379)
 slam=rig(2,0,'拍案',774,927)
 stop=rig(1,1,'压手',827,927)
 distances=[]
 # Important azimuth values: inlet side for the two hunters, river side for the storyteller.
 Z=Vector((0,0,1));Y=Vector((0,1,0));X=Vector((1,0,0))
 for f in range(169,380):
  s.frame_set(f)
  if f<270:
   a=ease(f,182,202);w=ease(f,201,238);release=ease(f,242,267)
   keys(s,heads[3],3,(1+9*a*(1-release),-1.4,8-14*w+9*release),(5+8*a*(1-release),0,-7),f)
   bpy.context.view_layer.update()
   tip=Vector((-1.689-.188*w,1.168+.059*w,.83+.151*(1.-a)+.093*release))
   q=Quaternion(Z,radians(139.-18*w))@Quaternion(Y,radians(23.+3*w))
   wrist=tip-q@Vector((.163,.0416,-.015))
   solve(trace,wrist,q,f,distances)
   u=ease(f,169,201)-ease(f,234,265)
   camera(s,(-2.411+.071*w,2.01,1.245+.057*u),(-1.604-.078*u,.817+.089*u,1.113-.127*u),48-10*u,f,(-1.603,.802,1.078),4.0)
  else:
   lift=ease(f,270,282);go=ease(f,298,320);leave=ease(f,323,338)
   smile=ease(f,316,351)
   keys(s,heads[2],2,(4+8*sin(pi*go)-8*smile,2*math.sin(f*.17),-6-22*smile),(7+14*lift-9*leave,0,-13.-5*go),f)
   bpy.context.view_layer.update()
   p=Vector((-2.274+.348*go,1.123+.025*go,.82));move(aside,p,f)
   q=Quaternion(Z,radians(18+3*go))@Quaternion(Y,radians(6-6*leave))
   wrist=p+Vector((-.0623,-.012,.044))-q@Vector((.172,.0079,-.015))
   wrist+=Vector((-.166*leave-.035*(1-lift),-.144*leave,.079*(1-lift)+.032*leave))
   solve(resting,Vector((-2.22+.015*smile,.774,.551)),Quaternion(Z,radians(43.)),f,distances)
   meet=ease(f,297,321)
   ask=Quaternion(Z,radians(155.+6*meet))@Quaternion(Y,radians(6.))
   wait=Vector((-1.863+.114*(1.-meet),1.131-.199*(1.-meet),.864+.019*(1.-meet)))-ask@Vector((.172,.0079,-.015))
   solve(accept,wait,ask,f,distances)
   solve(quiet,Vector((-1.365,.785,.548)),Quaternion(Z,radians(148.)),f,distances)
   solve(passcup,wrist,q,f,distances,.17)
   camera(s,(-1.487+.042*go,1.999-.092*smile,1.274),(-2.287+.128*go,.828+.069*go,1.014+.081*smile-.025*math.sin(go*pi)),37.6+8.1*smile,f,(-2.316,.899,1.026),4.16)
 # One uninterrupted plan for the wrist from shot 18 into shot 19.
 for f in range(774,928):
  s.frame_set(f)
  down=1.-ease(f,774,776)
  recoil=math.exp(-max(0,f-776)*.12)*sin(max(0,f-776)*.73)
  hold=ease(f,775,781)-ease(f,784,801)
  nod=ease(f,791,810)
  meet=ease(f,831,846)
  swivel=ease(f,866,887)-.72*ease(f,901,922)
  # Reset the previous wide recoil pose before starting his counter-lean.
  root=heads[1].parent.parent
  move(root,(-2.02,2.28+.05*hold-.159*meet,root.location.z),f)
  ka(root,'rotation_euler',(0.,0.,radians(-14*meet)),f)
  keys(s,heads[2],2,(8+5*down+6*hold-14*nod,-.4,-5-2*hold+20*meet),(11+11.3*hold+.024*math.cos(.42*f),-2.,7.+3*hold),f)
  keys(s,heads[1],1,(-4-3.7*meet+2*sin(f*.33),-2,-12+7*meet+43*swivel),(3-7*hold+15.5*meet,0,3+3*swivel),f)
  bpy.context.view_layer.update()
  wrist=Vector((-2.421,1.232-.081*down,.8433+.206*down+.006*abs(recoil)))
  rot=Quaternion(Z,radians(66.5))@Quaternion(Y,radians(-11*down-1.9*recoil))
  solve(slam,wrist,rot,f,distances,.144)
  if f<827:
   # The first 2 frames catch the downswing. Camera floats up only after the cup hits.
   follow=ease(f,786,813)
   camera(s,(-1.426-.024*follow,1.603-.011*follow,1.407-.089*follow),(-2.31-.042*follow,1.021-.114*follow,.954+.123*follow),31.9+6.55*follow,f,(-2.292,1.256-.38*follow,.872+.173*follow),4.63)
  else:
   q=Quaternion(Z,radians(-108.-8*(1.-meet)))@Quaternion(Y,radians(2.8+9*(1.-meet)))
   x=Vector((-2.327+.121*(1.-meet),1.501+.401*(1.-meet),.888+.144*(1.-meet)))
   solve(stop,x,q,f,distances,.265)
   follow=ease(f,845,869)
   camera(s,(-1.541-.162*follow,.636+.242*follow,1.416-.180*follow),(-2.26+.124*follow,1.738+.283*follow,.943+.130*follow),33+11.8*follow,f,(-2.357+.208*follow,1.405+.51*follow,.876+.162*follow),4.71)
 # Tip first on the foot-ring and then rock onto the lip. Height comes from the actual two radii.
 start=Vector((-2.247,1.362,.82))
 wine=weave('黄酒 · 逆光',(.223,.078,.016),.139,.0)
 drink=wheel('未洒出的酒',tilted,(0,0,0),[(.016,.027),(.053,.055),(.054,.0001)],wine)
 for f in [1,*range(774,821),987]:
  impact=interp(f,[(775,0),(776,4),(778,27),(779,45),(781,69.2),(783,57),(786,69.2),(789,64),(792,69.2),(795,68),(798,69.2)])
  a=radians(impact);x=ease(f,775,782);roll=ease(f,779,808)
  shift=Vector((.049*x+.013*roll,-.027*x-.048*roll,max(.034*sin(a),.067*sin(a)-.072*cos(a))))
  q=Quaternion(Z,radians(-28+12*roll))@Quaternion(Y,a)@Quaternion(Z,.82*roll)
  krot(tilted,q,f);move(tilted,start+shift,f)
  ratio(drink,1-ease(f,776,781)+.00001,f)
 # Decelerating wet patch across the wood, with a few individual splashes under gravity.
 pool=add('摊开的酒痕',None,None,(-2.119,1.288,.82092))
 rng=random.Random(726)
 for j in range(6):
  pts=[(0,0,0)];fs=[]
  rr=1.-j*.112
  for i in range(83):
   a=i/83.*math.tau;r=1.+.135*sin(a*5+.71*j)+.084*sin(11*a)
   pts.append((.116*r*rr*cos(a)+.016*j,-.044*j+.086*r*rr*sin(a),.00003*j))
   fs.append((0,1+i,1+(i+1)%83))
  surface('酒渍',pool,pts,fs,[wine])
 for f in [1,777,*range(778,823),987]:ratio(pool,max(.00001,1-(1-ease(f,777,822))**4),f)
 for n in range(47):
  t0=rng.randint(778,782);vx=rng.uniform(.04,1.26);vy=rng.uniform(-1.36,.56);vz=rng.uniform(.31,1.39);r=rng.uniform(.0011,.0051)
  o=egg('溅酒',None,(0,0,0),(r,r,r*1.23),wine,9)
  for f in range(t0,t0+11):
   t=(f-t0)/24.;z=.889+t*vz-4.905*t*t
   if z<.822:break
   move(o,(-2.134+vx*t,1.309+vy*t,z),f)
  span(o,t0,f-1)
 return distances


def inspect():
 global s
 s,d,p,m=opening('inn');s.frame_set(1)
 gaps=staging(s);out=V/'retake'/Path(__file__).stem
 save(out/'solve.json',gaps)
 print('远限',max(gaps),flush=True)
 graph=[]
 hands=[o for o in s.objects if o.name.startswith("接触掌_")]
 sel=['划线','推碗','倚桌','拍案','压手','接碗','垂手']
 def find(name):return next(o for o in hands if o.name.endswith(name))
 for n,a,b in zip(sel,[169,270,270,774,827,270,270],[269,379,379,927,927,379,379]):
  pts=find(n);k=int(pts.name.split('_')[1]);j=int(n in ('倚桌','压手','垂手'))
  parent=next(o for o in s.objects if o.get('portrait','')==str(k)).parent.parent
  sh=sorted([o for o in parent.children if o.type=='EMPTY'and simple(o)=='肩'],key=lambda c:-c.location.x)[j]
  el=next(o for o in sh.children if o.type=='EMPTY'and simple(o)=='肘');wr=next(o for o in el.children if o.type=='EMPTY'and simple(o)=='掌根')
  for f in range(a,b+1):
   s.frame_set(f)
   elbow=el.matrix_world.translation;w=wr.matrix_world.translation;grip=pts.matrix_world.translation
   tips=[(obj.matrix_world.translation-Vector((0,0,.0086)))[:]for obj in pts.children if simple(obj)=='指尖']
   graph.append([n,f,(w-grip).length,elbow[:],w[:],tips,sh.matrix_world.translation[:],(parent.matrix_world@Vector((0.,0.,.382)))[:],{o.name.split('.')[0]:len(o.children)for o in sh.children}])
 save(out/'read.json',graph)
 print('腕差',max((r[2],r[1],r[0])for r in graph))
if __name__=='__main__':inspect()

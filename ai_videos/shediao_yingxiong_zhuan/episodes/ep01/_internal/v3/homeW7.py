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


def hair(face,k):
 h=face.parent
 if len(face.data.materials)>2 and k not in (1,):
  face.data.materials[2]=weave("发下赭黑",(.009,.0067,.0048),.779,.01,True)
 l=[x for x in h.children];uncovered=not any(simple(q) in ('布巾','盔','雪貂帽','护颊','顶盔')for q in l)
 if k==5:uncovered=True
 sideburn=k not in (5,6,8)
 # Continue skin under the ear, with a swept nape across the rear instead of a sawtooth edge.
 for poly in face.data.polygons:
  if poly.material_index==2 and poly.center.z<.076:
   poly.material_index=0
 if not uncovered:
  if k==1:
   indigo=weave('说书人的蓝布巾',(.022,.039,.053),.73,.16)
   tubeMat=weave('褪靛 · 外缘',(.047,.063,.083),.72,.18)
   hide(['布巾'],h)
   for i in range(4):
    def hood(v,t):
     a=v*math.tau+.84;off=.0028*sin(i*3+a*8)+.0012*sin(17*a-.3*t)
     r=.119-.007*i-.014*(i==3)*t+.0028*sin(2*pi*t)+.0011*sin(9*t+2.64*a)+off*.38
     z=.138+t*.043+.019*i+math.cos(i+a)*.0128+.0023*math.sin(5*a+1.1*t)
     return r*.912*sin(a),-r*cos(a)+.004,z
    if i==0:
     ribbon('包头布 · 里',h,indigo,lambda a,t:(.089*(1.-t)*cos(2*pi*a),.009+.102*(1.-t)*sin(2*pi*a),.203+.04*t),44,16,.0011)
    ribbon('攒巾 · 第%d折'%i,h,indigo,hood,108,20,.002)
    tube('巾缘',h,[hood(t/124,.063)for t in range(125)],.0017,tubeMat)
  return
 rng=np.random.default_rng(56906+k)
 hide(['顶发','发纹','后脑发束','髻纹','束发纹','鬓边','鬓丝'],h)
 if k in (3,5,6,8):hide(['束发散丝'],h)
 else:
  for obj in l:
   if simple(obj)=='束发散丝':
    import bmesh
    obj.data=obj.data.copy()
    bm=bmesh.new();bm.from_mesh(obj.data)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>.025],context='VERTS')
    bm.to_mesh(obj.data);bm.free()
 dark=[(.006,.0047,.0037),(.009,.0061,.0045),(.013,.0096,.0071),(.026,.018,.011),(.045,.033,.022),(.079,.058,.042),(.126,.091,.065)]
 mats=[weave('梳妆 · 靛墨%02d'%i,c,.548,.018,True)for i,c in enumerate(dark)]
 baseh=mats[1]
 width={5:.973,6:.968,8:.981,2:1.009,7:1.029,4:1.02}.get(k,1)
 def cap(a,t,floatoff=0,lat=0):
  # a measures temple direction from centre front, t climbs from occipital locks to the knot.
  a=a+.16*np.sin(np.pi*t)+.048*np.sin(2*np.pi*t+.7)+lat
  co=np.cos(a);sn=np.sin(a);front=np.maximum(0,co);back=np.maximum(0,-co)
  z0=.068+.080*front-.093*back+.00282*np.sin(a*9+1.18*k)+.00211*np.sin(18*a+.365*k)
  z0-=.0071*np.exp(-((co-.37)/.17)**2)+.0065*np.exp(-((sn+.038)/.135)**2)*front
  # smoother frontal hairline follows the actual head.
  z0+=.0275*front*(1-co*co)
  theta=t*np.pi*.4999
  rad=np.cos(theta)
  side=.089+.011*np.sin(t*np.pi)+.0037*(sn**4)*np.sin(t*np.pi)**.8+.002*np.cos(5*a+k)*np.sin(np.pi*t)+floatoff
  x=(side*rad)*sn*width+.008*np.sin(np.pi*t)
  y=-co*rad*(.109+.004*back+.003*front+floatoff)+.014*front-.019*(1-co**2)*(1-t)**2+.062*(t*t)-.007*np.sin(3.14159*t)
  y+=np.maximum(0,co)*.008*np.sin(theta)+.015*t**1.18
  y-=.029*back*back*np.minimum(0.,(t-.213)/.213)**2
  z=z0+( .220-z0)*np.sin(theta)**.94+.0062*np.sin(pi*t+.2)*front+.005*np.sin(pi*t)*np.cos(4*a+.32*k)+floatoff*np.sin(theta)
  # Slight height asymmetry keeps the hairline distinct for each actor.
  z+=.005*sn*np.sin(t*math.pi)*np.sin(k*4.13)
  return np.stack((x,y,z),-1)
 # Slight overlap behind ears: a closed backing avoids bare stripes between clumps.
 ribbon('盘发衬底',h,baseh,lambda g,t:cap(g*math.tau,.988*t+.012,-.0003),138,38,.0007)
 def disperse(num):
  return rng.choice(np.arange(len(mats)),size=num,p=[.25,.34,.24,.116,.036,.014,.004])
 N=1098
 groups=np.repeat(np.sort(rng.uniform(-math.pi,math.pi,N//6)),6)
 a=(groups+rng.normal(0,.015,N))[:,None]
 z=rng.uniform(.00004,.00155,(N,1))
 t=np.linspace(0,1,19)[None,:]
 t=t*(.992-rng.uniform(0,.034,(N,1)))+rng.normal(.003,.016,(N,1))*(1-t)**2
 t=np.maximum(t,0)
 full=cap(a,t,z+.00071*np.sin(11*t+groups[:,None]*24),.012*np.sin(12*t+groups[:,None]*24)+.005*np.sin(22*t+groups[:,None]*14+k))
 radius=rng.uniform(.000082,.000254,(N,1))*(.13+np.sin(pi*t)**.3)
 filaments('束发 · 螺旋发丝',h,full,radius,disperse(N),mats)
 # Fine strays continue onto the temple, tapering above the ear.
 # Fine root fibres break the silhouette at the temples and hairline.
 N=357;t=np.linspace(0.,1.,9)[None,:]
 a=rng.uniform(-1.53,1.53,(N,1));mu=t*.217
 path=cap(a,mu,.00084+.00058*np.sin(mu*math.pi*4),.008*np.cos(a*9-t*8))
 path[:,:,2]-=rng.uniform(.0021,.010,(N,1))*(1-t)**2
 path[:,:,1]-=np.cos(a)*.00042
 filaments("梳发 · 绒发",h,path,rng.uniform(.000027,.000148,(N,1))*(.022+.976*np.sin(t*pi)**.67),disperse(N),mats)
 N=144
 sign=np.where(np.arange(N)[:,None]%2==0,1,-1)
 phase=rng.random((N,1));t=np.linspace(0,1,12)[None,:]
 y0=-.055+phase*.032;z0=.135+rng.uniform(-.008,.023,(N,1))
 x=sign*width*(.087+.0054*np.sin(t*math.pi)-.008*phase**3-.0077*t*t)
 y=y0+.012*t-.004*np.sin(6*t+8*phase)
 z=z0-(.1 if sideburn else .082)*t-rng.normal(.0,.009,(N,1))*t**1.6
 filaments('鬓发 · 碎绒',h,np.stack((x,y,z),-1),rng.uniform(.000088,.000296,(N,1))*(1-.94*t**1.2),disperse(N),mats)
 if not any(simple(v)=='髻'for v in l):return
 for ob in l:
  if simple(ob)=='髻':ob.scale.x*=.97;ob.scale.y*=.961
  if simple(ob)=='簪子':
   for slot in ob.material_slots:slot.material=weave('胡桃木簪',(.122,.053,.015),.46,.03)
  if simple(ob)=='发圈':ob.scale.x*=1.022;ob.scale.y*=1.026;ob.scale.z*=1.17;ob.data.materials[0]=weave('亚麻束巾',(.165,.073,.024),.65,.23)
 for j in (-1,1):
  pts=[(.05974*math.sin(i*pi/64),.062+.0586*math.cos(i*pi/64),.239+j*.0064+.00082*math.cos(i*pi/32))for i in range(129)]
  tube('束发 · 边线',h,pts,.00112,weave('发带细线',(.33,.185,.083),.64,.15))
 N=414;t=np.linspace(0.,1.,15)[None,:]
 alpha=np.linspace(-pi,pi,N)[:,None]+.93*(t-.3)+rng.normal(0,.009,(N,1))
 roll=pi*(t-.5)
 rr=(.0558+rng.normal(0,.001,(N,1))+.002*np.cos(7*alpha-3*roll))*np.cos(roll)
 u=np.cos(alpha)*rr;v=np.sin(alpha)*rr+.062;w=.238+(.0602+.0026*np.sin(5*alpha))*np.sin(roll)
 filaments('髻 · 结绳',h,np.stack((u,v,w),-1),rng.uniform(.000123,.000364,(N,1))*(.38+.62*np.cos(roll)),disperse(N),mats)


def garment(face,k):
 b=face.parent.parent
 old=list(b.children)
 def part(name):return next((o for o in old if simple(o)==name),None)
 robe=part('交领袍')
 if not robe or k>9:return
 young=k in (5,6)
 W=.928 if young else .992
 cloak=bool(part('斗篷') or part('围脖'))
 coat=swatch('外衫 · ',robe,1.06)
 seams=swatch('袖线 · ',robe,1.52)
 dark=swatch('外衫 · 暗部 ',robe,.53)
 fold=swatch('主襟 · ',robe,.70)
 gold=weave('夹衣 · 旧棉布',(.389,.294,.197),.71,.18)
 low=weave('夹衣 · 内衬',(.174,.106,.063),.73,.14)
 thread=weave('夹衣 · 走线',(.617,.474,.294),.75,.09)
 hide(['领缘','滚边','袍缘','内襟','袍领'],b)
 # Inner crossed cotton and neck folds.
 def band(a,t):
  a=a*2*pi;fz=.003*sin(a*3+.913)*t*t+.0042*cos(a*9+.3*t)*t
  r=.161-.078*t+.0012*sin(23*t+1.7*sin(2*a))+fz
  return .995*r*sin(a),-r*.96*cos(a),.406+.134*t-.049*t*t*cos(a)+fz
 ribbon('交领 · 内衣',b,dark,band,176,37,.001)
 # Soft triangular facing with a folded overlap across the breast.
 inner=swatch("贴颈小衣",robe,.72)
 def wrap(x,t,ofs=0):
  a=(x-.5)*pi*1.12
  z=.348+.171*t-.024*t*max(0,cos(a))+.017*a*math.sin(t*3.)+.0085*math.sin(1.9*a-.21)*t+.002*math.cos(11*a-.41)*t
  fold=.0049*math.sin(26*t+3.9*a+.42*math.sin(7*a))*t+.0013*math.cos(39*t+7.1*a)
  rx=.166-.067*t+fold;ry=.169-.017*t-.069*t**4+fold
  return rx*math.sin(a),-ry*math.cos(a)-ofs,z
 ribbon("里襟 · 贴身布",b,inner,wrap,88,66,.002)
 for g in (.58,.813,.952):
  pts=[wrap(.181+i/172.,g,.001)for i in range(112)]
  tube("里襟 · 折线",b,pts,.0018,inner)
 for side in (-1,1):
  def gown(t,u):
   z=.129+.407*t
   a=.006+u*3.153
   rx=np.interp(z,[.129,.261,.355,.41,.462,.484,.499,.514,.536],[.16,.194,.248,.293,.284,.255,.208,.156,.082])*W
   ry=np.interp(z,[.129,.261,.355,.41,.462,.484,.499,.514,.536],[.138,.158,.156,.149,.136,.114,.091,.077,.061])
   # Fold lines climb from the sternum out to the sleeve seam.
   x=rx*sin(a);front=max(cos(a),0)
   wave=sin(132*z+x*39+.74*sin(2*a+4.3*t)+.73*cos(x*67-10*z))
   base=(.0013*wave+.0014*cos(z*161+35*a)+.0037*sin(27*z+16*a))*min(1,t*8+.34)
   x+=base*sin(a);y=-(ry+base)*cos(a)
   y*=1+.174*abs(sin(a))**2*t
   z+=.0014*wave*t**2+.0017*sin(12*a+6*t)*t
   return side*x,y,z-.042*front**4*max(0,(t-.84)/.16)
  # Cloth flows over deltoid instead of tracing a rigid ball joint.
  if not cloak:
   ribbon('平服 · 肩背褶',b,coat,gown,84,68,.0016)
   def capline(t):
    return np.array(gown(.728+.12*t,t*.832),float)+[.0019*side,0,.0007]
   pts=[capline(i/95) for i in range(96)]
   tube('肩上锁边',b,pts,.00091,seams)
   tube('肩缝',b,np.asarray(pts)+[.00075*side,0,-.003],.00055,dark)
  # Roll the lapel round the back, overlap true right beneath true left.
  c=cubic([(side*.059,.062,.539),(side*.085,.004,.539),(side*.098,-.066,.489),(side*.074,-.136,.436),(side*.034,-.163,.405),(side*.002,-.167,.357),(-side*.049,-.163,.302),(-side*.116,-.126,.214),(-side*.135,-.094,.144)],135)
  inside=side==1
  n=unit(np.column_stack((c[:,0]*2,c[:,1]*2,(c[:,2]-.436)*np.clip((c[:,2]-.391)/.125,0,1)*1.84)))
  vec=unit(np.gradient(c,axis=0));wd=unit(np.cross(n,vec))*side
  if wd[70,0]*side<0:wd=-wd
  n=unit(np.cross(vec,wd))*side
  if n[64,1]>0:n=-n
  c+=n*((.020 if not inside else .010)+.0054*np.sin(np.linspace(.7,3.2,len(c))))[:,None]
  c+=.00114*np.sin(np.linspace(0,18,len(c)))[:,None]*wd
  def point(i,z,amount=0):
   offset=.0048*math.cos(z*2.5)+.0011*math.sin(z*8.6+i*.21)+.00076*math.sin(i*.25)
   return c[i]+wd[i]*z*(.035 if k!=7 else .041)+n[i]*(offset+amount)
  limit=88 if inside else 135
  for x0,x1,color in [(-1,-.69,gold),(-.69,-.61,low),(-.61,1,fold)]:
   ribbon('袍襟 · 右衽',b,color,lambda t,v:point(round(limit*t),x0+(x1-x0)*v),limit,16,.0011)
  for z,amount,color in [(-1,.0013,thread),(-.711,.00094,low),(-.601,.00071,seams),(.89,.0017,dark)]:
   tube('领边 · 素绦',b,[point(i,z,.00042)for i in range(limit+1)],amount,color)
  stitches=[]
  for i in range(6,limit-4,2):stitches.append((point(i,-.805,.00088),point(i+1,-.807,.00086)))
  filaments('棉线针脚',b,stitches,[[.00046,.00039]]*len(stitches),[0]*len(stitches),[thread],4)

def shortcoat(face,k):
 b=face.parent.parent
 if k not in (2,3,4,5,6,8):return
 if any(simple(o)=='斗篷'for o in b.children):return
 robe=next((o for o in b.children if simple(o)=='交领袍'),None)
 if not robe:return
 # This is a separate short sleeve on the indigo outer waistcoat. A cut binding is inset into the cuff.
 wrap=swatch('夹衫棉 · ',robe,.922)
 trim=swatch('夹衫边 · ',robe,.514)
 stitch=swatch('夹衫线 · ',robe,1.68)
 braid=swatch('夹衫内 · ',robe,1.37)
 for sh in b.children:
  if simple(sh)!='肩':continue
  sign=1 if sh.location.x>0 else -1
  def point(t,u,x=.0):
   a=math.tau*u;psi=1.57*(1-min(1.,2*t))
   z=.081*sin(psi)-max(0,t-.5)*.153-.0051*sin(2*a-1.9)*t+.005*sin(3*a+1.8)*t
   r=cos(psi)*(.1073-.005*t+.0029*sin(a*7+.89*t)+.0021*sin(4*a+14*t)+.0011*cos(9*a-40*t)+.00068*sin(17*a+41*t)+.0012*sin(23*a+.2*t)+x)
   return r*cos(a),r*sin(a),z
  for a,dl,cloth in [(0,.853,wrap),(.853,.019,trim),(.872,.101,braid),(.973,.027,trim)]:
   ribbon('短褡 · 对袖',sh,cloth,lambda t,u:point(a+t*dl,u),max(4,int(dl*64)),104,.00092)
  for i in (.84,.886,.961,.998):
   tube('夹衫包边',sh,[point(i,u/127.,.00036)for u in range(128)],.0011 if i==.998 else .00055,stitch)
  pts=[[point(.907,i/116.,.00074),point(.939,(i+.205)/116.,.00074),point(.907,(i+.77)/116.,.00074)]for i in range(116)]
  filaments('套针',sh,pts,[[.00026,.00037,.00029]]*len(pts),[0]*len(pts),[trim],4)
  fore=next(o for o in sh.children if simple(o)=='肘')
  # Fold the inner cloth back before binding it at the wrist. Keep both hinge scales at 1.
  for o in list(fore.children):
   if simple(o)not in ('小袖','袖缘')or o.type!='MESH':continue
   o.data=o.data.copy()
   for vx in o.data.vertices:
    q=(o.matrix_local@vx.co)
    z=q.z;alpha=max(0.,min(1.,(-z-.175)/.101))
    scl=1.-alpha*alpha*.283-.038*max(.0,min(1.,-z/.082))
    vx.co.x*=scl;vx.co.y*=scl
  simplearm=next(o for o in fore.children if simple(o)=='小袖')
  offwhite=swatch("贴袖棉 · ",simplearm,.828)
  stripe=swatch("袖条 · ",simplearm,.639)
  dye=swatch("袖针 · ",simplearm,1.277)
  def tie(t,u,extra=0):
   a=u*math.tau
   z=-.281+.052*t+.0027*sin(a+2*t)+.0014*cos(4*a+5*t)
   r=.044+.017*t+.0014*sin(a*9+6*t)+.0007*sin(4*a-21*t)+.0014*sin(11*t)+extra
   return r*cos(a),r*sin(a),z
  ribbon('腕处扎口',fore,offwhite,tie,18,73,.0013)
  for t in (.013,.146,.789,.897):
   tube('束边',fore,[tie(t,i/76.,.0001)for i in range(77)],.00079,stripe if t<.2 else dye)

def groom(face,k):
 head=face.parent
 groups=[o for o in head.children if simple(o)=='颔须']
 if not groups:return
 sway=add('颚随动',None,head)
 rng=np.random.default_rng(58197+31*k)
 colors=[(.006,.004,.003),(.011,.007,.004),(.017,.011,.008),(.029,.019,.011),(.044,.032,.022),(.076,.051,.03),(.115,.092,.071),(.243,.208,.148),(.31,.27,.207)]
 mats=[weave('颔须·'+str(i),c,.551,.118,True)for i,c in enumerate(colors)]
 count=26
 ax=np.linspace(0,1,13)
 fibers=[];width=[];inks=[]
 for hi in groups:
  if hi.type=='MESH':
   hi.parent=sway;hi.scale.y*=.928;hi.scale.z*=.965
   continue
  line=hi.data.splines[0]
  select=line.bezier_points if line.type=='BEZIER'else line.points
  coords=[hi.matrix_local@Vector(x.co[:3])for x in select]
  if len(coords)<2:continue
  sp=cubic(coords,len(ax)-1)
  hi.parent=sway;hi.data=hi.data.copy();hi.data.bevel_depth*=.631
  for i in range(count):
   u,v=rng.normal(0,.0039,2)
   bend=rng.uniform(-.007,.006);lift=rng.uniform(-.006,.018)
   w=2*pi*rng.uniform(.51,1.55);p=rng.uniform(0,6.28)
   end=1.-.71*ax
   movement=np.column_stack([u+.0021*np.cos(w*ax+p)+bend*ax**3,v-.0031+.0027*np.sin(w*ax+p)-.0033*ax**3,-lift*ax**1.2])
   fibers.append(sp+movement)
   width.append(.00043*rng.uniform(.671,1.32)*(1-ax**3*.92))
   inks.append(rng.choice([4,5,5,6,7,1,5,1,8])if k==1 else rng.choice([0,0,1,1,2,3,4,6,1,3,1,1]))
 if fibers:filaments('须尖',sway,fibers,width,inks,mats,3)
 return sway

def living_eyes(face,k):
 h=face.parent
 def lit(n,c,r,spec):
  m=weave(n,c,r,0.,True)
  bs=m.node_tree.nodes.get('Principled BSDF')
  bs.inputs["Specular IOR Level"].default_value=spec
  bs.inputs["Anisotropic"].default_value=.0
  return m
 iris=[lit('深瞳',(.0017,.0009,.0006),.622,.041),lit('棕眸内环',(.011,.0048,.0027),.54,.063),lit('棕眸',(.031,.012,.0056),.499,.071),lit('虹膜外沿',(.0061,.0027,.0016),.54,.062)]
 tears=lit('瞳光',(.541,.415,.298),.19,.212)
 white=lit('白睛 · 薄红',(.307,.218,.162),.353,.179)
 bs=tears.node_tree.nodes.get("Principled BSDF")
 bs.inputs['Emission Color'].default_value=(.979,.906,.793,1)
 bs.inputs['Emission Strength'].default_value=1.61
 for aim in list(h.children):
  if simple(aim)=='巩膜':
   aim.data.materials[0]=white
  if simple(aim)!='目光':continue
  hide(['眼神光','瞳仁','虹膜'],aim)
  vertices=[];masks=[];polys=[]
  M=80
  circum=[(.00001,0),(.0028,0),(.0031,0),(.00342,1),(.0039,1),(.00464,2),(.00531,2),(.00574,2),(.00602,1),(.00649,3)]
  rng=random.Random(742+k)
  for i,(radius,col)in enumerate(circum):
   for j in range(M):
    a=j*2*pi/M;r=radius*(1.+.015*sin(23*a)*int(i in (2,3,4,5,7)))
    x=r*cos(a)-.0001;z=r*.996*sin(a)-.00072
    y=-math.sqrt(max(0.,1.-(x/.014)**2-(z/.01305)**2))*.01328-.000696+.000326*(r/.00649)**2
    vertices.append([x,y,z])
    if i:
     n=i*M+j;m=i*M+(j+1)%M
     polys.append((n-M,n,m,m-M))
     masks.append(1 if col==2 and rng.random()<.268 else col)
  ob=surface("眼 · 褐色虹膜",aim,vertices,polys,iris,np.asarray(masks,'i'))
  egg('瞳光 · 实景',aim,(-.00241,-.01375,.00148),(.000736,.000362,.000458),tears,12)
  egg('瞳光 · 余光',aim,(-.00136,-.01387,.00176),(.000262,.00021,.000247),tears,10)
 # The lash roots share the performers' shape-key weights. Follow the same eyelid rim, even while blinking.
 lashes=[lit('眼睫'+str(i),v,.592,.151)for i,v in enumerate([(.01,.0053,.003),(.018,.009,.005),(.029,.015,.01)])]
 key=face.data.shape_keys;src=key.key_blocks[0]
 ids=[1849,2505,1819,1813,2404,1818,1814,1815,1816]
 for sign in (-1,1):
  edge=[i if sign==1 else i-1542 for i in ids]
  base=np.array([src.data[i].co[:]for i in edge])
  assert np.all(base[:,0]*sign>.01)
  line=cubic(base,90)
  rng=np.random.default_rng(k*4180+sign)
  N=71;L=6
  wraps=np.sort(rng.choice(np.arange(6,88),N,replace=False))
  j=wraps[:,None]/90.
  t=np.linspace(0.,1.,L)[None,:]
  x=(.0031*sign*t*j+.00069*sign*t+rng.uniform(-.0006,.0006,(N,1))*t)
  y=-.00075-(.00483 if k in (5,6)else .00351)*t*np.sin(j*pi)**.75
  z=.00032-.00156*t*(1.-t)+.00146*j*t**3
  line0=np.stack((x,y,z),axis=-1)+line[wraps,None,:]
  strand=filaments('眼睑 · 随动睫毛',h,line0,rng.uniform(.000081,.000152,(N,1))*(1.-.904*t),rng.integers(0,len(lashes),size=N),lashes,4)
  strand.shape_key_add(name='本色')
  for action in list(key.key_blocks)[1:]:
   variant=cubic(np.array([action.data[i].co[:] for i in edge]),90)
   delta=variant[wraps]-line[wraps]
   if np.max(abs(delta))<.000116:continue
   layer=strand.shape_key_add(name=action.name)
   layer.slider_min=action.slider_min;layer.slider_max=action.slider_max
   for i,q in enumerate(layer.data):q.co+=Vector(delta[i//(L*4)])
   drv=layer.driver_add("value").driver
   drv.type='AVERAGE'
   var=drv.variables.new();var.name='blink';var.type='SINGLE_PROP'
   var.targets[0].id_type='KEY';var.targets[0].id=key;var.targets[0].data_path=action.path_from_id('value')


def speech(ob,k):
 """Fit a speech aperture by following separate skin loops. Height alone links vertices on opposite lips."""
 import heapq
 face=ob.data;N=len(face.vertices);assert N==3242
 basis=face.shape_keys.key_blocks[0]
 def coordinates(k):
  arr=np.empty((N,3),'f');k.data.foreach_get('co',arr.ravel());return arr
 vv=coordinates(basis)
 x,y,z=vv.T
 graph=[[]for i in range(N)]
 for e in face.edges:
  a,b=e.vertices;d=(face.vertices[a].co-face.vertices[b].co).length
  graph[a].append((b,d));graph[b].append((a,d))
 def dist(a):
  best=[24.]*N;best[a]=0.;heap=[(0.,int(a))]
  while heap:
   d,u=heapq.heappop(heap)
   if d>best[u]:continue
   for v,w in graph[u]:
    v=int(v)
    if d+w<best[v]:
     best[v]=d+w;heapq.heappush(heap,(d+w,v))
  return np.array(best)
 lo=dist(3082);hi=dist(3102)
 near=np.maximum(np.abs(x)-.014,0)
 oral=np.exp(-(near/.019)**2)*np.clip((-.077-y)*34,0,1)
 upper=np.clip((lo-hi)*183+.5,0,1)
 lower=1.-upper
 cheeks=np.exp(-(x/.042)**4)*np.clip((-.066-y)/.037,0,1)
 jaw=cheeks*lower*np.clip((.023-z)/.02,0,1)*np.clip((.114+z)/.045,0,1)
 jaw=np.maximum(jaw,oral*lower*np.exp(-(z/.019)**4))
 lip=oral*np.exp(-(z/.0123)**2)
 lowerL=lip*lower
 upperL=lip*upper
 # Reuse the original speaking channel. Add distinct rounding, opening, spread and animated reaction.
 keys=face.shape_keys.key_blocks;op=keys['发声'];op.slider_max=1.5
 def sculpt(k,dx,dy,dz):
  a=vv+np.column_stack((dx,dy,dz));k.data.foreach_set('co',a.astype('f').ravel())
 new=lambda n:ob.shape_key_add(name=n,from_mix=False)
 oval=new("圆唇");wide=new("展唇");reaction=new("眼角");grin=new("意会")
 sculpt(op,-.035*x*jaw,.0029*jaw+.0019*lowerL,-.0129*jaw+.0018*upperL)
 sculpt(oval,-.272*x*lip,-.0065*lip,-.00085*upperL+.00065*lowerL)
 sculpt(wide,.16*x*lip,.0029*lip,.00256*lip*np.clip((abs(x)-.005)/.015,0,1))
 x0=abs(x);side=np.sign(x)
 eyezone=np.exp(-((x0-.0345)/.017)**4)*np.exp(-((z-.079)/.011)**2)*np.clip((-.072-y)*47,0,1)
 eyelid=np.where(z>.079,-.0039,.00214)*eyezone
 sculpt(reaction,np.zeros(N),-.00095*eyezone,eyelid)
 cheek=np.exp(-((x0-.043)/.027)**2-((z-.037)/.021)**2)*np.clip((-.053-y)*23,0,1)
 corner=np.exp(-((x0-.021)/.014)**2-((z-.001)/.018)**2)*np.clip((-.072-y)*26,0,1)
 sculpt(grin,side*.0036*corner,-.00295*cheek+.00115*corner,.0077*corner+.0028*cheek)
 grin.slider_min=-1;grin.slider_max=1.4
 # The existing upper incisor and cavity objects stay parented to the skull.
 for obj in ob.parent.children:
  if simple(obj)=='口腔暗部':
   obj.location.z-=.002;obj.scale.z=1.35;obj.scale.x=1.32;obj.location.y=-.1062
  if simple(obj)=='上切齿':
   obj.location.z-=.00062;obj.scale.y=.65;obj.scale.x=1.115;obj.location.y=-.10953
   obj.data.materials[0]=weave("上齿内缘",(.348,.257,.176),.43,.01)
  if simple(obj)=='巩膜':
   obj.data.materials[0]=weave("眼白柔光",(.327,.243,.181),.29,.01)
  if simple(obj)=='目光':
   for eye in obj.children:
    if simple(eye)=='眼神光':
     m=weave("一点水光",(.54,.42,.27),.22,.0,True)
     bs=m.node_tree.nodes.get('Principled BSDF')
     bs.inputs['Emission Color'].default_value=(.83,.628,.398,1)
     bs.inputs['Emission Strength'].default_value=.67
     eye.data.materials[0]=m;eye.scale.x*=.94;eye.scale.z*=.81
 face.update()
 return [op,oval,wide,reaction,grin]
def animateSpeech(s,record,roster):
 assert dig(V/'retake/spoken_J.json')=='9ca617a56d3bb33dd8ed78bf8e3932d36718818ce15d48e17cbea0df963df437'
 dic=read(V/'retake/spoken_J.json');assert dic['source']==dig(V/'voices.json') and dic['script']==dig(V/'articulate.py')
 tline=read(V/'timeline.json')
 cues={}
 for t in dic['items']:cues.setdefault(t['sid'],[]).append(t)
 cast={int(a['portrait']):speech(a,int(a['portrait'])) for a in list(s.objects)if int(a.get('portrait','0'))in roster}
 chins={int(o.get('portrait')):next((ch for ch in o.parent.children if simple(ch)=='颚随动'),None) for o in s.objects if o.get('portrait','')}
 smile={'a21':{3:.68,2:.36},'a22':{2:.84,5:.78},'a23':{3:.32,5:.73,6:.52},'a24':{6:.19,3:.42},'a25':{3:.82,6:.504,5:.51},'a26':{2:.62,5:1.,6:.78,3:.84},'a27':{3:.27},'a28':{3:-.33,2:-.41},'a34':{4:.45},'a35':{2:.15},'a36':{4:.58},'a37':{2:-.22,3:-.32},'a38':{4:.33},'a39':{3:.49},'a40':{4:-.58},'b02':{3:-.4},'b03':{5:.61,6:.63},'b04':{5:.8,6:.63},'b05':{2:.28,5:.72,6:.83},'b06':{2:.64,3:.75},'c25':{5:.67,2:.66},'c26':{5:.81,2:.95},'c29':{6:-.41},'c30':{6:-.52,8:-.3},'c31':{6:-.36},'c32':{6:-.13},'d04':{8:-.29},'d05':{9:.18},'d06':{8:.26},'d08':{9:.71},'e25':{8:.34},'e26':{8:.26,6:-.36},'e29':{8:.13},'e32':{8:.41,6:-.43},'e35':{6:-.42},'a11':{1:.52},'a12':{3:.625},'a13':{2:1.08,3:.55},'a14':{3:.29},'a16':{2:-.22},'a17':{4:.33},'a18':{2:-.39},'a19':{1:-.18},'b08':{3:.635},'c14':{7:.25,3:.909},'c15':{6:.68,2:.97},'c16':{3:.93},'c17':{7:.26},'d02':{6:.34},'c34':{8:-.32},'c39':{6:.24},'c40':{6:.43},'d07':{8:.34},'e30':{6:-.37}}
 for sl in record['cuts']:
  sid=sl['sid'];start=sl['start'];end=sl['end'];frames=end-start+1
  q=tline[sl['n']-1];assert q['sid']==sid
  for k,knobs in cast.items():
   poses=np.zeros((frames,5))
   ss=np.linspace(0.,1.,frames)
   amt=smile.get(sid,{}).get(k,.0)
   if sid=='a14':m=amt*np.clip(1-ss*2.9,0,1)
   elif sid=='a13':m=amt*(.4+.6*np.sin(ss*pi)**.78)
   elif sid=='a12':m=amt*(np.clip((ss-.1)*1.73,0,1)**1.2)*(.74+.26*np.sin(ss*5.1))
   else:m=amt*(.68+.32*np.sin(ss*pi*1.31))
   poses[:,4]=m
   poses[:,3]=np.clip(.231+.105*np.sin(6*ss+.58*k)+.345*np.abs(m),0,1)
   if k==3 and sid=='a12':poses[:,3]*=.87
   if k==8 and sid=='c34':poses[:,3]=.63+.31*np.cos(ss*5.57)
   for cue in cues.get(sid,[]):
    if int(cue['key'])!=k:continue
    a=cue['enter']-q['frame'];b=cue['exit']-q['frame']
    assert 0<=a<b<=frames
    l=np.array(cue['shape'])
    l[:,0]*=1.16 if sid in ('a18','b25','d10','d23','e07')else .72 if sid in ('c34','c39','e26','e30')else 1.
    poses[a:b,:3]=l
   if chins[k]:
    chin=chins[k]
    for i,amount in enumerate(poses[:,0]):
     chin.location.z=-.0079*amount
     chin.location.y=.00165*amount
     chin.keyframe_insert('location',frame=i+start)
   for j,key in enumerate(knobs):
    isacting=poses[:,j].ptp()>.012 if hasattr(poses[:,j],'ptp')else np.ptp(poses[:,j])>.012
    for n in (range(frames) if isacting or j==0 else [0,frames-1]):
     key.value=float(poses[n,j]);key.keyframe_insert('value',frame=n+start)
 for a in list(s.objects):
  if int(a.get("portrait","0"))in roster:living_eyes(a,int(a["portrait"]))
 return cast

def pile(face,k):
 if k not in (3,8):return
 head=face.parent
 def pale(name,ob):
  kind={'雪貂帽':0,'帽耳':1,'貂领':2}[name]
  axes=np.array([(.133,.153,.085),(.027,.058,.139),(.130,.186,.081)][kind])
  n=[25400,4590,14920][kind]
  N=[6,5,6][kind]
  rng=np.random.default_rng(1594+11*kind+int(ob.location.x>0))
  hide(['雪貂绒','毛边','垂绒'],ob)
  if kind<2:
   col=[(.178,.131,.091),(.293,.245,.198),(.426,.391,.328),(.521,.482,.397),(.635,.583,.5),(.713,.674,.611),(.826,.799,.747)]
   title='杏白裘'
  else:
   col=[(.029,.016,.009),(.043,.025,.014),(.057,.041,.024),(.071,.043,.024),(.101,.063,.037),(.138,.094,.065),(.209,.133,.071)]
   title='冬栗褐'
  ob.data.materials[0]=weave('绒底 · '+title,col[2],.78,.34)
  shades=[weave(title+' · '+str(i),c,.617,.263,True)for i,c in enumerate(col)]
  # Sample roots on the ellipsoid with a small dither. Lay each in the tangent field, weighted by gravity.
  idx=np.arange(n);theta=idx*2.399963229728653+rng.normal(0,.27,n)
  w=(idx+rng.uniform(.074,.942,n))/n*2.-1.
  u,v=np.cos(theta)*np.sqrt(1-w*w),np.sin(theta)*np.sqrt(1-w*w)
  pt=np.column_stack([u,v,w])
  root=pt*axes
  north=unit(pt/axes)
  omega=unit(np.column_stack((-v,u,np.zeros(n))))
  down=unit(np.cross(omega,north))
  wave0=np.sin(6*theta+4*w+.662*np.sin(7*w))
  wave1=np.sin(theta*31.+24*w+wave0*1.03)
  fall=np.array(.87+.105*wave0+.057*wave1)[:,None]
  tangent=unit(down*fall+omega*(rng.normal(0,.11,n)+[.41,.23,.12][kind]+.116*wave0+.146*wave1)[:,None])
  L=[.020,.021,.034][kind]*(np.clip(rng.normal(.962,.193,n),.55,1.38)+.099*wave1+.068*wave0)
  r=rng.uniform(.00023,.00067,n)*[.94,.77,1.08][kind]
  # Flatten the undercoat down the contours. New longer tips catch the window key light.
  tilt=rng.uniform(.55,1.07,n)*[.82,.69,.94][kind]
  t=np.linspace(0,1,N)[None,:,None]
  curl=np.sin(t*3.9+theta[:,None,None]*11.9)*t
  angle=(np.sin(np.clip(t*2.04,0.,1.93))+.159*t*t)*tilt[:,None,None]
  drift=.067*curl+.018*rng.normal(size=(n,N,1))*t
  strand=root[:,None,:]+(angle*north[:,None,:]+(.69*t+.31*t**1.3)*tangent[:,None,:]+drift*omega[:,None,:])*L[:,None,None]
  strand-=north[:,None,:]*.0012
  shade_indices=np.clip(np.round(rng.normal(3.34 if kind<2 else 2.72,1.16,n)+.513*wave0+.363*wave1),0,len(shades)-1).astype('i')
  filaments(title+' · 顺毛',ob,strand,r[:,None]*(1.-.918*t[:,:,0]**1.4),shade_indices,shades,3)
 for obj in list(head.children)+list(head.parent.children):
  if simple(obj)in ('帽耳','雪貂帽','貂领'):pale(simple(obj),obj)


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

def swan(face,k):
 if k not in (6,7):return
 h=face.parent
 hide(['垂发'],h)
 # Loose strands at the temples. Each layer has its own parting and direction toward the tied hair.
 generator=np.random.default_rng(9384+19*k)
 colors=[(.0046,.0035,.0032),(.008,.0055,.0044),(.013,.0098,.008),(.019,.014,.008),(.029,.02,.014),(.051,.039,.026)]
 ms=[weave('丝光'+str(i),v,.562,.06,True)for i,v in enumerate(colors)]
 def strands(tag,ps,n,r0=.00023,dxy=.004,amp=.0016,fray=0.):
  spine=cubic(ps,20);l=len(spine)
  dt=unit(np.gradient(spine,axis=0));A=unit(np.cross(dt,[.432,.681,.608]));B=unit(np.cross(dt,A))
  t=np.linspace(0.,1.,l)[None,:]
  shift=generator.uniform(-pi,pi,(n,1))
  X=generator.normal(0,dxy,(n,1))*(1.-.57*t)+amp*np.cos(6.24*t+shift+.76*sin(dxy*512))
  Y=generator.normal(0,dxy,(n,1))*(1.-.35*t)+amp*np.sin(6.67*t+shift)
  route=spine+X[:,:,None]*A+Y[:,:,None]*B
  route[:,:,2]+=generator.normal(0,fray,(n,1))*t**2
  radius=generator.uniform(.58,1.19,(n,1))*r0*(1-.923*t**3)
  filaments(tag,h,route,radius,generator.choice([0,0,0,1,1,1,1,2,2,3,4,5],n),ms)
 if k==7:
  for j in (-1,1):
   for i in range(3):
    pts=[(.023*j,.061,.204),(.055*j,.101,.163),((.061+i*.012)*j,.114,.108),((.069+i*.009)*j,.127,.021),((.048+.017*i)*j,.147,-.065),((.049+i*.023)*j,.175,-.167),((.078+i*.017)*j,.189,-.259)]
    strands("道髻 · 垂发",pts,198,.00036,.0104,.0031,.022)
  return
 hide(['髻','发圈','发圈扣','簪子','束发 · 边线','髻 · 结绳'],h)
 # Wrap a braided low knot under the original crown, following her hairline.
 for j in (1,-1):
  for layer in range(3):
   a=layer-.48
   o=egg("发鬓 · 收束",h,(j*.069,.055,.0685-.004*a),(.0222+.0019*a,.059,.048+.0026*a),ms[0],24)
   o.rotation_euler.x=-.358
   pts=[(.003,-.081,.159+.008*a),(j*.058,-.071,.15+.009*a),(j*(.084+.004*a),-.037,.124+.008*a),(j*(.092+.002*a),.001,.095+.009*a),(j*(.087+.004*a),.055,.069+.013*a),(j*.063,.112,.046+.018*a),(j*.032,.144,.085+.016*a)]
   strands("挽发 · 斜梳",pts,173,.00031,.0051,.0012,.003)
  for t in range(5):
   a=(t-2)*.0086
   arc=[(j*.084,-.043,.136+a),(j*.093,-.012,.106+a),(j*(.101-a*a*23),.033,.07+a),(j*(.101-a*a*53),.07,.051+a),(j*.093,.095,.04+a),(j*.071,.119,.04+a),(j*.024,.144,.086+a)]
   strands("盘发 · 围髻",arc,99,.000295,.0044,.00156,.0053)
  p0=egg("双环 · 发髻",h,(j*.026,.116,.118),(.051,.058,.065),ms[1],30);p0.rotation_euler.x=.54
  tt=np.linspace(-pi,pi,33)[None,:]
  ctr=generator.uniform(-1,1,(396,1))
  r=.062+generator.normal(0,.0044,(396,1))+.0032*np.cos(tt*3.71+ctr)
  x=j*(.033+.031*ctr+.02*np.sin(.91*tt+ctr*1.76))
  y=.126+r*np.cos(tt)+.021*ctr
  z=.126+r*np.sin(tt)*1.013+.017*ctr
  filaments('发团 · 盘绕',h,np.stack([x,y,z],axis=-1),generator.uniform(.00015,.00042,(396,33)),generator.choice([0,0,1,1,1,2,3,4],396),ms)
  for i in range(4):
   a=i*.011
   hairline=[(j*(.068-a),.078,.073),(j*.087,.108,.082+a),(j*.085,.143,.131+a),(j*.062,.155,.186-a*.24),(j*.009,.157,.189-.3*a),(-j*.023,.146,.135)]
   strands("髻影",hairline,104,.000304,.005,.0028,.003)
  for i in range(3):
   x=j*(.087+i*.001)
   strands('绒发 · 耳畔',[(x*.773,-.062,.139),(x,-.055,.107),(x*1.023,-.053,.053+.004*i),(x*.987,-.051,-.002+.029*i),(x*.954,-.044,-.047+.027*i)],32,.000131,.00235,.0016,.013)
  strands("碎发 · 颈侧",[(j*.075,.075,.089),(j*.08,.083,.049),(j*.083,.062,-.004),(j*.075,.051,-.053),(j*.076,.039,-.1)],46,.000163,.00385,.00218,.022)
 pinmat=weave('檀木',(.189,.094,.034),.393,.001)
 tusk=weave('白木花',(.575,.446,.297),.456,.005)
 brass=weave('旧铜',(.424,.234,.068),.35,.0)
 pos=np.array((.095,.096,.134))
 tube('发簪 · 素木',h,[(.104,.094,.142),(.02,.107,.11),(-.083,.133,.098)],.0037,pinmat,11)
 for j in range(6):
  v=math.tau*j/6
  o=egg('素簪 · 花瓣',h,pos+np.array((-.0082*sin(v),.013*sin(v),.013*cos(v))),(.0046,.0078,.0104),tusk,12)
  o.rotation_euler=(-v,0,.405)
 egg('铜蕊',h,pos+np.array((.0015,-.002,0)),(.0041,.006,.0061),brass,14)

def cover(face,k):
 if k!=5:return
 h=face.parent
 hide(['布巾','发辫','巾结','束发散丝'],h)
 dye=weave('李萍 · 靛蓝土布',(.041,.035,.048),.763,.213)
 pale=weave('李萍 · 旧布边',(.087,.078,.102),.79,.147)
 thread=weave('李萍 · 缝口',(.137,.127,.136),.718,.201)
 # Cut a kerchief over the crown, with the high point behind the centre parting.
 def crown(u,v,lift=.0):
  a=(u-.5)*3.68
  t=v*1.994+.174
  gather=.0031*cos(14.6*a-2.61*v+.44)+.00197*cos(27*a+1.649*v)+.0009*sin(52.7*a-6.29*v)
  edge=.00237*sin(v*19+2.5*a)+.0041*cos(7*a+8*v)
  offset=lift+gather+edge
  x=(.121+.84*offset+.0049*v)*sin(a)*(.971+.09*v)
  z=.106+.136*(cos(a))*(.898+.103*sin(t*1.58))-.144*v**7+.007*sin(2*a-.2)+.010*sin(2*t+.6)*cos(a)+offset*cos(a)
  z-=.0567*(max(0,1.-2.77*v)**2)*max(.13,cos(a))**1.24
  y=(-.064+.254*v-.009*v*v)+.009*sin(4*a)*cos(1.57*v)-(.173*max(0.,v-.581)**2)
  y+=.034*(1.-cos(a))*(1.-v)-.054*(1.-cos(a))*v
  return x,y,z
 ribbon('双褶头巾',h,dye,crown,114,91,.0024)
 # Fold each selvedge back: the three seams remain visible across the top and upper ear.
 for i in range(3):
  def outer(u,v):
   t=.001+.095*i+.141*v
   r=.0026+.0022*sin(pi*v)+.00275*cos(i+1.5*u)
   x,y,z=crown(u,t,r)
   return x,y+.0025*sin(5*u+.43*i)-.005*cos(v*2.743),z
  ribbon('土布 · 折边',h,dye,outer,97,17,.0014)
  tube('锁边 · 深蓝',h,[outer(i/114,.014)for i in range(115)],.00114,pale,7)
 line=[[crown((n+r)/106.,.009,.0048)for r in (0.,.41,.76)]for n in range(106)]
 filaments('手工锁边',h,line,np.full((106,3),.00037),np.zeros(106,int),[thread],5)
 for u in (-1,1):
  def ties(t,j):
   angle=(j-.5)*pi
   return (u*(.035+.012*sin(t*3.11)+.017*t)-.027*(1.-t*t)*sin(angle),.125-.035*t+.004*cos(j*19+t*5)+.013*cos(angle)*(1.-t**2)+.007*sin(angle),.106-.136*t+.008*sin(2.7*j+u*.99)-.0017*cos(j*47.2))
  ribbon('巾角',h,dye,ties,36,29,.0018)
  for i in (.014,.986):tube('巾角 · 线',h,[ties(j/50,i) for j in range(51)],.00084,pale,6)
 rng=np.random.default_rng(2753)
 shades=[weave('辫丝·'+str(n),v,.51,.01,True)for n,v in enumerate([(.003,.002,.001),(.009,.0068,.005),(.014,.012,.009),(.029,.019,.012),(.043,.032,.021),(.076,.049,.026)])]
 def take(n):return rng.choice([0,1,1,1,2,2,2,3,4,5],n)
 for u in (-1,1):
  def braid(t,phase=0.,R=.0):
   rr=1.-.36*t
   a=math.tau*4.21*t+phase
   x=u*(.073+.052*np.sin(1.76*t)+.0088*np.cos(6*t)+(.0121+R)*rr*np.cos(a))
   y=.059+.0093*np.sin(6*t)-.266*np.minimum(1.,t*1.29)**1.28-(.0067+R)*rr*np.sin(2*a)
   z=0*a+.116-.376*t+.006*np.sin(7*t+u*.612)
   return np.stack((x,y,z),axis=-1)
  for braidno in range(3):
   phase=math.tau/3*braidno
   t=np.linspace(0.,1.,127)
   filaments('鬓边 · 编发',h,[braid(t,phase)],[.0139-.0056*t],[braidno],shades,12)
   t=np.linspace(0.,1.,70)[None,:];w=67
   a=rng.uniform(-pi,pi,(w,1))+.21*np.sin(t*12)
   path=braid(t,phase+.11*np.cos(a+.31),rng.uniform(-.001,.0023,(w,1)))
   r=(.0141-.0057*t)*rng.uniform(.91,1.17,(w,1))
   path[:,:,0]+=r*np.cos(a)
   path[:,:,1]+=r*np.sin(a)
   filaments('鬓辫 · 散丝',h,path,rng.uniform(.00013,.00034,(w,1))*(1-.48*t),take(w),shades)
  end=braid(np.array([1.]))[0]
  end[0]-=u*.0074;end[1]+=.001
  for i in range(4):
   points=[(end[0]+.0167*cos(2*pi*v/34.),end[1]+.0166*sin(2*pi*v/34.),end[2]+.0011+.0029*i+.0013*cos(v*.372+i))for v in range(35)]
   tube('缠线',h,points,.0022,pale if i%2 else thread,7)
  n=209;t=np.linspace(0.,1.,10)[None,:]
  a=rng.uniform(-pi,pi,(n,1))
  r=rng.uniform(.002,.017,(n,1))*(.832+.272*t)
  xx=end[0]+r*np.cos(a+.69*t)+u*.013*t
  yy=end[1]+r*np.sin(a+.22*t)-.041*t
  zz=end[2]+.0056-rng.uniform(.03,.087,(n,1))*t
  filaments('发尾 · 齐结',h,np.stack((xx,yy,zz),-1),rng.uniform(.00016,.00038,(n,1))*(1-.844*t),take(n),shades)
  n=63;t=np.linspace(.0,1.,18)[None,:]
  a=rng.uniform(-1,1,(n,1))
  x=u*(.043+.031*t+.012*np.sin(t*pi)+.002*np.cos(13*t+a)+.005*a)
  y=-.062-.028*np.sin(t*pi)+.0024*np.cos(9*t+.4*a)+.001*a
  z=.193-rng.uniform(.151,.263,(n,1))*t
  filaments('李萍 · 额发',h,np.stack([x,y,z],-1),rng.uniform(.000096,.00019,(n,1))*(1.-.876*t**2),take(n),shades)

def helm(face,k):
 if k!=9:return
 h=face.parent
 # A laced iron dome, functional brow guard, cloth backing and brass fastenings.
 hide(['盔','护颊','铜钉','盔缨','盔顶','鬓边','发纹','鬓丝','顶发','束发散丝','束发纹','后脑发束'],h)
 iron=weave("段天德 · 锻铁",(.059,.048,.043),.395,.015)
 dark=weave("段天德 · 暗铁",(.016,.014,.012),.414,.012)
 gold=weave("段天德 · 磨铜",(.316,.164,.051),.413,.019)
 brass=weave("段天德 · 旧铜",(.156,.062,.018),.471,.021)
 hide0=weave("段天德 · 皮料",(.049,.022,.011),.667,.08)
 darkRed=weave("盔冠 · 结",(.158,.016,.005),.68,.15)
 for m,v in ((iron,.681),(brass,.693),(gold,.751),(dark,.721)):
  m.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=v
 def dome(a,t,w=.0):
  psi=t*pi*.489;ang=a*math.tau
  rx=(.129-.0025*t)*cos(psi)+w
  ry=(.145+.0061*t)*cos(psi)+w
  x=sin(ang)*rx
  y=-cos(ang)*ry+.008+.018*t
  z=.135+.153*sin(psi)**1.11+.007*t+.016*cos(ang)*(1.-t)**2+w*sin(psi)
  return x,y,z
 ribbon("铁盔 · 胎",h,dark,dome,105,32,.0039)
 for i in range(10):
  def sector(a,t):
   return dome((i+a*.99+.005)/10.,t*.972,.001+.0021*sin(a*pi))
  ribbon('十瓣铁盔',h,iron if i%3 else dark,sector,21,31,.0025)
  tube("盔脊",h,[dome(i/10,j/34.,.003)for j in range(35)],.0029,brass,9)
  for j in range(6):
   r=.0036-.00027*j
   egg("盔脊铜钉",h,dome(i/10.,.063+.128*j,.005),(r,r,r),gold,10)
 def brow(a,t,r=.0086):
  x,y,z=dome(a,0.,r)
  psi=a*2*pi
  return x,y,z-.025+.038*t-.011*sin(psi*3)**2-.023*abs(sin(psi*.5))**2+.01*max(0.,cos(psi))**16*cos(psi*11)
 ribbon('眉庇',h,hide0,brow,156,15,.005)
 for t in (0.,.128,.893,1.):tube('铜沿 · 眉庇',h,[brow(a/224,t,.011)for a in range(225)],.0012 if .1<t<.91 else .0033,gold if t<.93 else brass)
 for n in range(36):
  egg('眉庇 · 铆钉',h,brow((n+.5)/36.,.50,.012),(.0029,.0029,.0034),gold,10)
 for t in range(3):
  egg('盔花',h,(0.,-.149-.003*t,.152),(.029-.0063*t,.005,.025-.0068*t),brass if t!=1 else gold,20)
 for i in range(10):
  a=2*pi*i/10.
  o=egg('盔花 · 瓣',h,(.013*sin(a),-.157,.152+.013*cos(a)),(.0033,.004,.006),gold,12)
  o.rotation_euler.y=a
 for u in (-1,1):
  def guard(t,a,d=.0):
   phi=-.862+1.876*a+.155*t
   x=(.132-.024*t+d)*cos(phi)
   y=(.128-.015*t+d)*sin(phi)+.014*t
   z=.134-.198*t+.013*sin(a*pi*2.)+.013*cos(a*3.+1.47)*t
   return u*x,y,z
  ribbon('皮护颊',h,hide0,guard,29,33,.006)
  for i in range(4):
   def layer(v,a):return guard(.204*i+.139+.223*v,.025+.95*a,.0033+.00198*sin(v*3.14))
   ribbon('铁顿项',h,iron,layer,15,28,.0025)
   tube('甲沿',h,[layer(.985,j/33.)for j in range(34)],.0017,brass)
   for j in range(6):egg('甲钉',h,layer(.662,.112+.151*j),(.0035,.0036,.004),gold,10)
  for j in (.009,.997):tube('护颊镶边',h,[guard(i/35,j,.004)for i in range(36)],.0024,gold)
 # The crest is bound at its root and falls backward in an arc.
 wheel("盔顶",h,(0,.026,.285),[(-.006,.034),(.003,.036),(.008,.027),(.016,.021),(.025,.02),(.029,.01),(.018,.001)],brass,36)
 egg("缨根",h,(0,.025,.315),(.017,.017,.022),darkRed,18)
 rng=np.random.default_rng(173)
 stages=cubic([(0,.029,.312),(.0,.055,.348),(-.006,.143,.322),(-.018,.203,.269),(-.037,.214,.17),(-.038,.216,.093)],22)
 colors=[weave('马尾'+str(j),col,.521,.02,True)for j,col in enumerate([(.081,.002,.002),(.141,.005,.001),(.22,.009,.002),(.31,.019,.005),(.042,.001,.001)])]
 t=np.linspace(0.,1.,len(stages))[None,:]
 n=821;x=rng.normal(0,.017,(n,1));y=rng.normal(0,.013,(n,1));z=rng.normal(0,.026,(n,1))
 strands=stages[None,:]+np.stack([x+.003*np.cos(14*t+271*x),y+.004*np.sin(t*13+y*97),z*t+.02*np.cos(t*3.15+33*x)],-1)*(.218+.81*np.sin(pi*.83*t))[:,:,None]
 filaments('朱缨 · 马尾',h,strands,rng.uniform(.000137,.00036,(n,1))*(1.-.921*t**3.3),rng.integers(0,len(colors),size=n),colors)

def coat_metal(face,k):
 if k!=9:return
 body=face.parent.parent
 iron=weave("山文甲 · 锻铁",(.047,.042,.039),.411,.026)
 light=weave("山文甲 · 旧角",(.083,.073,.056),.405,.056)
 dark=weave("山文甲 · 铁底",(.016,.016,.019),.529,.032)
 copper=weave("山文甲 · 铜钩",(.276,.119,.041),.419,.016)
 twine=weave("山文甲 · 红绳",(.143,.022,.012),.613,.04)
 skin=weave("山文甲 · 熟皮",(.076,.034,.014),.609,.041)
 for m,w in [(iron,.76),(dark,.655),(light,.735),(copper,.724)]:
  m.node_tree.nodes.get("Principled BSDF").inputs["Metallic"].default_value=w
 for sh in list(body.children):
  if simple(sh)!='肩':continue
  u=math.copysign(1,sh.location.x)
  def lamellar(a,t,d=0):
   phi=(a*1.64-.828)*pi
   lift=sin(max(0.,.343-t)*pi*1.461)
   r=(.132-.011*t)*sqrt(max(.0001,1.-.971*lift**2))+d
   x=u*r*cos(phi)
   y=r*sin(phi)
   z=.114*lift-.217*max(0.,t-.324)-.0256*t*cos(phi*1.73+.17)-.005*sin(9*phi+3*t)*t
   return x,y,z
  ribbon('护肩 · 底革',sh,skin,lamellar,76,37,.003)
  for j in range(5):
   start=.174*j+.023;h=.196 if j!=4 else .248
   for n in range(11):
    def cap(a,t):
     return lamellar(.05+.9*(.015+.97*a+n)/11,start+h*t,.006+.00235*sin(pi*a)+.0015*sin(pi*t)+.001*(5-j))
    ribbon('披膊 · 铁叶',sh,light if (j+n)%4==0 else iron,cap,6,7,.0027)
    if j>=1 and n%2==0:
     egg('甲钉',sh,cap(.49,.618),(.0046,.0043,.004),copper,10)
   tube('披膊 · 边革',sh,[lamellar(.048+.907*v/72.,start+h,.0102)for v in range(73)],.00281,copper if j==4 else dark)
  for n in (.052,.124,.887,.952):
   tube('披膊 · 侧缘',sh,[lamellar(n,.2+.73*v/38.,.0121)for v in range(39)],.00364,copper if n in (.052,.952) else twine)
  el=next(x for x in sh.children if simple(x)=='肘')
  def vambrace(a,t,d=0.):
   psi=a*pi*2
   r=.105-.0294*t+.00263*sin(7*psi+.52*t)+d
   x=r*cos(psi);y=r*sin(psi)
   return x,y,-.108-.131*t+.0191*(.5-t)*cos(psi*2)
  ribbon("臂鞲",el,skin,vambrace,63,18,.0046)
  for t in (.023,.108,.86,.96):
   tube("臂鞲 · 压边",el,[vambrace(i/84,t,.0021)for i in range(85)],.00283,copper if .053<t<.92 else dark)
  for j in range(16):
   def plate(a,t):return vambrace((j+a*.96+.013)/16,.144+.688*t,.004+.00285*sin(pi*a))
   ribbon('臂鞲 · 铁叶',el,iron,plate,5,7,.002)
   for t in (.211,.801):egg('臂鞲 · 铜钉',el,plate(.5,t),(.00378,.00364,.0046),copper,10)
 def cuirass(a,t,d=0.):
  z=.17+.255*t
  phi=1.219*(a*2.-1.)
  rx=.213+.021*t+d;ry=.159+.045*t-.0271*t*t+d
  return rx*sin(phi),-ry*cos(phi),z-.052*cos(phi)**4*t**3
 for j in range(5):
  for i in range(11):
   def plate(u,t):return cuirass((i+.028+.933*u)/11,(j+.97*t)/5,.006+.003*sin(pi*u))
   ribbon("胸甲 · 札片",body,iron if i%2 else light,plate,6,6,.0021)
   for a in (.251,.763):
    pin=plate(a,.127)
    egg('胸甲铜钉',body,pin,(.0041,.0039,.0044),copper,9)
  tube('札甲 · 横绦',body,[cuirass(i/100,(j+.962)/5,.0125)for i in range(101)],.0035,twine)
 for i,(r,m) in enumerate([(.083,dark),(.08,copper),(.077,iron),(.067,light),(.062,iron),(.026,copper),(.021,light)]):
  egg('圆护心',body,(0.,-.194-i*.0023,.311), (r,.0088,r),m,34)
 for i in range(14):
  a=i*math.tau/14.
  egg("护心扣",body,(.071*cos(a),-.2035,.311+.071*sin(a)),(.0031,.003,.003),copper,9)


def texture_wood(n,c,axis=0):
 m=weave(n,c,.482,.02)
 bs=m.node_tree.nodes.get('Principled BSDF')
 if m.get('grain'):return m
 m['grain']=True
 for el in m.node_tree.nodes:
  if el.type=='VECT_MATH':
   v=[211.,303.,427.];v[axis]=4.7;el.inputs[1].default_value=v
  if el.type=='BUMP':el.inputs['Strength'].default_value=.477;el.inputs['Distance'].default_value=.0012
 return m
def box(n,p,v,d,m,bevel=.003):
 verts=[(x*d[0]*.5,y*d[1]*.5,z*d[2]*.5)for z in (-1,1)for x,y in [(1,1),(-1,1),(-1,-1),(1,-1)]]
 fs=[(0,3,2,1),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4)for i in range(4)]
 q=surface(n,p,verts,fs,[m]);q.data.polygons.foreach_set('use_smooth',np.zeros(len(fs),'?'));q.location=v
 if bevel:
  b=q.modifiers.new('手工倒棱','BEVEL');b.segments=2;b.width=bevel;b.harden_normals=True
 return q

class Inlay:
 def __init__(self,name,parent):
  self.name=name;self.root=parent;self.materials=[];self.verts=[];self.fs=[];self.slot=[]
 def put(self,xyz,size,m,rot=None):
  # The timber is one piece per board, preserving its individual bevel and joinery.
  i=len(self.verts)
  if m not in self.materials:self.materials.append(m)
  self.slot.extend([self.materials.index(m)]*6)
  v=np.array([[x*size[0]*.5,y*size[1]*.5,z*size[2]*.5]for z in (-1,1)for x,y in [(1,1),(-1,1),(-1,-1),(1,-1)]])
  if rot is not None:
   R=np.array(Euler(rot).to_matrix())if isinstance(rot,tuple)else np.asarray(rot)
   v=v@R.T
  self.verts.extend((v+np.array(xyz)).tolist())
  self.fs.extend([(i,i+3,i+2,i+1),(i+4,i+5,i+6,i+7)]+[(i+j,i+(j+1)%4,i+(j+1)%4+4,i+j+4)for j in range(4)])
 def line(self,a,b,thick,depth,m):
  axis=Vector(b)-Vector(a)
  normal=axis.to_track_quat('X','Z').to_matrix()
  self.put((Vector(a)+Vector(b))*.5,(axis.length,depth,thick),m,normal)
 def bake(self,bevel=.0008):
  if not self.fs:return
  ob=surface(self.name,self.root,self.verts,self.fs,self.materials,self.slot)
  ob.data.polygons.foreach_set('use_smooth',np.zeros(len(self.fs),'?'))
  if bevel:
   b=ob.modifiers.new('倒角 · 边光','BEVEL');b.width=bevel;b.segments=2;b.harden_normals=True
  return ob
def patina():
 return [texture_wood('水乡 · '+n,d,k)for n,d,k in [
 ('雕板',(.088,.037,.014),0),('格档',(.097,.053,.025),2),('桐油',(.137,.071,.041),1),('屋角',(.043,.021,.011),0),('花梨',(.121,.06,.027),0),('乌檀',(.037,.021,.016),2),('柜檐',(.171,.081,.029),0),('柏木',(.233,.132,.061),1),('柳钉',(.082,.038,.019),1),('楼面',(.159,.078,.039),0),('檐面',(.064,.044,.036),0)]]
def metal(name,rgb,v=.5,rough=.439):
 m=weave(name,rgb,rough,.021)
 m.node_tree.nodes.get("Principled BSDF").inputs['Metallic'].default_value=v
 return m
def emit(name,col,power=.25):
 m=weave(name,col,.673,.031)
 bs=m.node_tree.nodes.get("Principled BSDF")
 bs.inputs["Emission Color"].default_value=(*col,1)
 bs.inputs["Emission Strength"].default_value=power
 return m
def shine(name,xyz,at,energy,tint,w,h=None,directional=False):
 data=bpy.data.lights.new(name,'SUN'if directional else 'AREA')
 data.energy=energy;data.color=tint
 if directional:data.angle=radians(w)
 elif h:data.shape='RECTANGLE';data.size=w;data.size_y=h
 else:data.shape='DISK';data.size=w
 p=add(name,data,None,xyz)
 p.rotation_euler=(Vector(at)-p.location).to_track_quat('-Z','Y').to_euler()
 return p
def latticed(grid,x0,x1,y,z0,z1,woods,ink,width=.163,bar=.014,inside=False,diagonal=True):
 W=x1-x0;H=z1-z0
 assert W>.04 and H>.05
 if ink:grid.put(((x0+x1)/2,y+.041,(z0+z1)/2),(W,.005,H),ink)
 for x in [x0,x1]:grid.put((x,y,(z0+z1)/2),(.041,.054,H+.037),woods[1])
 for z in [z0,z1]:grid.put(((x0+x1)/2,y,z),(W,.066,.042),woods[0])
 nx=max(2,int(round(W/width)));nz=max(3,int(round(H/(width*1.67))))
 for j in range(1,nx):grid.put((x0+W*j/nx,y,(z0+z1)/2),(bar,.039,H-.019),woods[1])
 for j in range(1,nz):grid.put(((x0+x1)/2,y-.004,z0+H*j/nz),(W-.036,.043,bar+.001),woods[0])
 if diagonal:
  for j in range(nx):
   for i in (0,nz-1) if not inside else range(nz):
    x=x0+j*W/nx;z=z0+i*H/nz
    a=[(x,y,z+H*.5/nz),(x+W*.5/nx,y,z+H/nz),(x+W/nx,y,z+H*.5/nz),(x+.5*W/nx,y,z)]
    for n,p in enumerate(a):grid.line(p,a[(n+1)%4],bar*.627,.022,woods[4])
def field(s,pl):
 # Original objects remain in this file as a hidden comparison layer. The room has a new shell.
 anchors=read(V/'sets'/pl/'scene.json')['anchors']
 for o in list(s.objects):
  if o.name in anchors or simple(o)in ('坐凳','椅凳','椅背'):
   if o.name.startswith(('碗沿','釉陶')):continue
   o.hide_render=True;o.hide_viewport=True;o['先前置景']=True
  if o.type=='LIGHT':o.hide_render=True;o.hide_viewport=True
 g=add('嘉兴 · 客店二楼'if pl=='last'else '牛家村 · 郭家内室')
 return g
def prep(g):
 for ob in g.children_recursive:
  if ob.type in ('MESH','CURVE'):ob['location_asset']=True
def seats(g,woods,x,y,r=.0,back=True):
 p=add('空座',None,g,(x,y,0));p.rotation_euler.z=r
 wood=Inlay('榫卯 · 木椅'if back else '长凳',p)
 for j in (-1,1):
  for u in (-1,1):
   h=.964 if back and j==1 else .418
   wood.put((.188*j,.183*u,h*.5),(.043,.046,h),woods[1])
   for z in (.046,.065,.375):wood.put((.188*j,.183*u,z),(.048,.051,.012),woods[4])
  for z in (.167,.383):wood.put((0,.183*j,z),(.379,.037,.031),woods[0])
  for z in (.136,.371):wood.put((.188*j,0,z),(.038,.359,.035),woods[2])
 for n in range(5):wood.put((0.,(n-2)*.088,.426),(.45,.086,.035),woods[4 if n%2 else 0])
 if back:
  for n in (-1,0,1):wood.put((.189,n*.066,.682),(.026,.034,.492),woods[1])
  for z in (.861,.912):wood.put((.19,0,z),(.051,.37,.026),woods[2])
  for u in (-1,1):wood.line((.19,u*.102,.533),(.19,u*.166,.693),.016,.018,woods[1])
  spine=[(.189+.025*sin(t*pi),.518*(t-.5),.951+.022*sin(t*pi))for t in np.linspace(0.,1.,15)]
  tube("椅背",p,spine,.0282,woods[0],16)
  for i in (0,-1):egg("扶手圆头",p,spine[i],(.0283,.0218,.0282),woods[0],14)
 wood.bake(.00225)
 return p
def furniture(g,woods):
 p=Inlay("客桌 · 包边与榫头",g)
 for n in range(5):p.put((0.,-.412+.236*n,.71),(.72,.2349,.0355),woods[0 if n in (0,2,3)else 4])
 for side in (-1,1):
  p.put((.363*side,.06,.693),(.012,1.187,.068),woods[8])
  p.put((0,.06+.589*side,.693),(.728,.012,.068),woods[8])
  for z in (.652,.608):
   p.put((.282*side,.06,z),(.039,1.096,.038),woods[1])
   p.put((0,.06+side*.498,z),(.593,.036,.031),woods[4])
  for j in (-1,1):
   x,y=side*.281,.06+j*.493
   p.put((x,y,.3435),(.063,.065,.687),woods[1])
   p.line((x,y,.481),(x,y-.144*j,.624),.03,.043,woods[1])
   for z in (.068,.091,.537,.58):p.put((x,y,z),(.071,.072,.012),woods[3])
 p.bake(.0018)
def cup_art(s,g,woods):
 for o in list(s.objects):
  if simple(o)=='釉陶':
   m=weave("柴烧 · 盏身",(.176,.147,.104),.377,.038)
   o.data.materials[0]=m
  if simple(o)=='金扣' and o.parent and simple(o.parent)=='陶碗':
   o.data.materials[0]=weave("柴烧 · 滴釉",(.037,.021,.011),.481,.035)
 m=weave('茶壶 · 龙泉青瓷',(.057,.117,.091),.287,.006)
 foot=weave('素胎',(.177,.091,.046),.798,.012)
 root=add('客店 · 茶具',None,g,(-.142,.467,.728))
 wheel('一壶',root,(0,0,0),[(.0,.039),(.011,.042),(.027,.059),(.04,.065),(.052,.064),(.065,.061),(.075,.049),(.083,.041),(.089,.043),(.092,.044),(.094,.034),(.093,.001)],m,42)
 wheel('壶盖',root,(0,0,0),[(.088,.041),(.094,.045),(.097,.041),(.103,.034),(.108,.013),(.108,.001)],m,40)
 egg('壶钮',root,(0,0,.116),(.012,.012,.013),foot,14)
 path=cubic([(.041,0,.037),(.079,0,.041),(.103,0,.059),(.114,0,.088),(.128,0,.092)],29)
 filaments("流",root,[path],[np.linspace(.022,.0085,30)],[0],[m],10)
 rod("壶嘴",root,(.1278,0,.092),(.1286,0,.0922),.0061,woods[5],10)
 tube('把手',root,cubic([(-.047,0,.041),(-.086,0,.032),(-.104,0,.052),(-.097,0,.097),(-.068,0,.101),(-.042,0,.078)],29),.0077,m,12)
 for a in range(2):wheel('客盏',g,(.054+a*.089,.461+.058*a,.728),[(0,.015),(.008,.021),(.041,.036),(.046,.038),(.047,.034),(.019,.021),(.016,.0001)],m,32)

# Anatomical hand study. Native longitudinal axis X, thumb Y+, palm Z+.
_HAND=None
def hand_source():
 global _HAND
 if _HAND is None:
  file=V/'retake/hand-geo.json'
  geo=read(file);v=np.load(V/'source/Hand  - Realistic.npy')
  assert geo['source']==dig(V/'source/head-hand.blend')=='263b06bb6cc0a523da45e8d415574affba43563b3edfa4ddca91da6f6df57e37'
  assert len(v)==831 and len(geo['f'])==820
  pts=np.stack((-v[:,2],v[:,0],v[:,1]),axis=1)*1000
  _HAND=(pts,geo)
 return _HAND
def pose_palm(j,gender=1.,flex=(0.,0.,0.,0.),reach=(0.,0.,0.,0.),spread=1.,thumb=.0,thumbside=None):
 raw,geo=hand_source()
 x=raw[:,0].copy();y=raw[:,1].copy();z=raw[:,2].copy()
 side=1-2*j if thumbside is None else thumbside
 # Space the metacarpals naturally. Dampen extension at the forearm where sleeves take over.
 wrist=np.clip((-x+1.)/45,0,1)
 seed=(.805+.025*gender)
 r=np.clip((x-60)/99,0,1)
 x2=x*(1.-.36*wrist)
 y2=y*(.968-r*.046+.051*r*spread)
 z2=z
 v=np.array([x2,y2,z2]).T
 digit_info=[(33.,.238,97.,139.,168.),(7.,.109,99.,148.,177.),(-15.,.026,95.,141.,169.),(-34.,-.213,83.,121.,144.)]
 u=np.stack([np.abs(y-(a+b*(x-x0)))for a,b,x0,x1,x2 in digit_info])
 tag=np.argmin(u,axis=0)
 # Thumb and thenar mass.
 th=(y>44.+np.clip((x-63)*.42,0.,17.))&(x<117.)
 def step(a,lo,hi):
  t=np.clip((a-lo)/(hi-lo),0,1);return t*t*(3.-2.*t)
 if thumb!=0:
  angle=step(y,31.,64.)*thumb
  a=y-37.;b=z-12.
  v[:,1]=37.+np.cos(angle)*a-np.sin(angle)*b
  v[:,2]=12.+np.sin(angle)*a+np.cos(angle)*b
  v[:,0]-=9.*np.sin(angle)
 for i,(a,b,m0,m1,m2)in enumerate(digit_info):
  # Approximate the original scan's MCP, PIP and DIP centres. Bend inward from distal to proximal.
  t=(~th)&(tag==i)
  amt=flex[i]
  sideaxis=a+b*(np.maximum(x,m0)-m0)
  adv=step(x,m0-5,m2+9)
  v[t,1]+=(spread-1.)*adv[t]*(sideaxis[t]-3.)
  for h,z0,wt in [(m2,[6,9,15,18][i],.24),(m1,[.0,-.2,3.,11.][i],.43),(m0,[1.,-.3,3.,9.][i],.33)]:
   ang=amt*wt*step(x[t],h-9,h+8)
   c=np.cos(ang);s0=np.sin(ang);aa=v[t,0]-h;bb=v[t,2]-z0
   v[t,0]=h+c*aa-s0*bb;v[t,2]=z0+c*bb+s0*aa
  v[t,2]+=reach[i]*adv[t]
 v[:,1]*=side
 v*=seed*.001
 seam=np.clip((-v[:,0]-.008)/.019,.0,1.)
 v[:,0]*=1.-.702*seam
 v[:,1:]*=(1.-.381*seam)[:,None]
 return v
def palm_mat(k):
 tone={1:(.309,.142,.078),2:(.359,.167,.087),3:(.4,.205,.127),4:(.341,.167,.091),5:(.486,.247,.17),6:(.58,.343,.226),7:(.321,.177,.103),8:(.496,.255,.154),9:(.354,.152,.079)}.get(k,(.341,.175,.093))
 for name in ('肤色 · ','指甲 · '):
  is_nail=name=='指甲 · '
  c=tuple(.054+q*1.062 for q in tone)if is_nail else tone
  m=weave(name+str(k),c,.345 if is_nail else .53,.019)
  if not m.get('指腹'):
   m['指腹']=1
   for b in m.node_tree.nodes:
    if b.type=='BUMP':b.inputs['Strength'].default_value=.14;b.inputs['Distance'].default_value=.00017
    if b.type=='BSDF_PRINCIPLED':
     b.inputs['Subsurface Weight'].default_value=.027
     b.inputs['Subsurface Radius'].default_value=(.003,.001,.00045)
  if not is_nail:skin=m
 return skin,m
def native_palm(host,k,j,wrist,options):
 raw,geo=hand_source()
 side=options.get('thumbside',1-2*j)
 skin,nail=palm_mat(k)
 # Openings along the wrist are under the cuff. Orient normals after reflection.
 vertices=pose_palm(j,.09 if k in (5,6)else 1.,**options)
 faces=[list(reversed(f)) if side==1 else f for f in geo['f']]
 tags=np.zeros(820,'i')
 for i,poly in enumerate(geo['f']):
  if max(poly)<30:tags[i]=1
  if min(poly)<29 and max(poly)>=30 and all(id<30 or raw[id,0]>139 for id in poly):
   center=raw[np.array(poly)].mean(axis=0)
   if np.mean(np.array(geo['n'])[poly],axis=0)[1]<-.31:tags[i]=1
 ob=surface('掌骨与皮肤 · 丹',host,vertices,faces,[skin,nail],tags)
 ob.location=wrist
 ob['asset']='Hand  - Realistic · Dan Ulrich, CC0'
 m=ob.modifiers.new('指腹曲面','SUBSURF');m.render_levels=1;m.levels=1
 return ob
def palm_keys(ob,k,j,poses):
 basis=ob.shape_key_add(name='原掌',from_mix=False);basis.interpolation='KEY_LINEAR'
 for name,options,keys in poses:
  points=pose_palm(j,.09 if k in (5,6)else 1.,**options)
  new=ob.shape_key_add(name=name,from_mix=False);new.data.foreach_set('co',points.astype('f').ravel());new.interpolation='KEY_LINEAR'
  for f,w in keys:ka(new,'value',w,f)

poles=[]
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
 if '抚襟' in shell.name or '送客' in shell.name or '收花' in shell.name:roll=-1.
 nose=d.normalized();hint=Vector(((1-2*j)*(.944+roll),.15,-.28))
 if '压手'in shell.name:hint=inv.to_quaternion()@Vector((-.96,.0,.54))
 if '要酒'in shell.name:hint=inv.to_quaternion()@Vector((.94,-.48,-.6))
 if '拍案'in shell.name:hint=inv.to_quaternion()@Vector((-.85,-.29,.517))
 if '推碗'in shell.name:hint=inv.to_quaternion()@Vector((-1.,.64,-.024))
 if '划线'in shell.name:hint=inv.to_quaternion()@Vector((-1.,-.36,.069))
 if '倚桌'in shell.name or '收袖'in shell.name:hint=inv.to_quaternion()@Vector((.91,-.83,.1))
 if '接碗'in shell.name:hint=inv.to_quaternion()@Vector((1.,.32,.016))
 if '垂手'in shell.name:hint=inv.to_quaternion()@Vector((-.86,-.71,.13))
 if k==6 and j==0:hint=inv.to_quaternion()@Vector((-.29,.94,-.617))
 if k==6 and j==1:hint=inv.to_quaternion()@Vector((-.21,-.91,-.739))
 if k==8 and j==0:hint=inv.to_quaternion()@Vector((.35,-1.,-.92))
 if k==8 and j==1:hint=inv.to_quaternion()@Vector((.41,1.,-.74))
 if roll==-1:hint=Vector((.48-1.*j,.25,-1.38))
 if '柴门前' in shell.name:hint=inv.to_quaternion()@Vector((.508,.783 if j else -.629,.046))
 if '挽袖' in shell.name and k==2:hint=inv.to_quaternion()@Vector((-.39,-1.25,-.25))
 if '挽袖' in shell.name and k==3:hint=inv.to_quaternion()@Vector((.46,.37,-.631))
 if '添盏'in shell.name or '_b08'in shell.name:hint=inv.to_quaternion()@Vector((-.728 if j==0 else .837,-.43,-.682))
 if '招待'in shell.name and k==7:hint=inv.to_quaternion()@Vector((.271,.45,-.641))
 if '问脉'in shell.name and k==6:hint=inv.to_quaternion()@Vector((.74,.132,-.095)if j else (.69,.18,-.162))
 if '问脉'in shell.name and k==7:hint=inv.to_quaternion()@Vector((.766,.138,-.266) if not j else (-.826,.174,-.35))
 if '拢袖'in shell.name:hint=inv.to_quaternion()@Vector((.39 if k==6 else -.6,.86 if j==0 else -.86,-.11))
 if '持粥'in shell.name:hint=inv.to_quaternion()@Vector((.241 if k==3 else -.234,(.65 if j==0 else -.65)*(1. if k==6 else -1.),-.511))
 if '亮刃'in shell.name and k==3:hint=inv.to_quaternion()@Vector((.124,.34,-1.022))
 if '擒拿'in shell.name and k==7:hint=inv.to_quaternion()@Vector((.659,.512,-.704))
 if '听蹄'in shell.name and k==7:hint=inv.to_quaternion()@Vector((-.773,.44,-.763))
 if '酒兴'in shell.name and k==7:hint=inv.to_quaternion()@Vector((.76 if j==0 else -.791,-.181,-.06))
 if '举凳'in shell.name and k==2:hint=inv.to_quaternion()@Vector((-.728 if j==0 else .86,-.192,-1.227))
 if '试衣'in shell.name and k==3:hint=inv.to_quaternion()@Vector((-.019,-1.,-.82) if not j else (.323,.875,-.721))
 if '试衣'in shell.name and k==6:hint=inv.to_quaternion()@Vector((-.319,.905 if not j else -.784,-.574))
 if '收衣'in shell.name and k==6:hint=inv.to_quaternion()@Vector((-.848,-.286,-.433))
 if '携手' in shell.name:
  hint=inv.to_quaternion()@Vector((.289,.667,-.738) if k==3 else (-.572,.738,-.764))
 if '不回头' in shell.name:hint=inv.to_quaternion()@Vector((.785,.214,-.762))
 # Avoid both forearm penetration of the tabletop and a lifted elbow on the upswing.
 side=(hint-nose*hint.dot(nose)).normalized()
 off=(length**2+.305**2-.30**2)/(2*length)
 mid=ori+nose*off+side*math.sqrt(max(.000001,.305**2-off**2))
 ar=zero.rotation_difference(mid-ori);fore=zero.rotation_difference(ori+nose*length-mid)
 krot(arm,ar,f);krot(el,ar.inverted()@fore,f);krot(wrist,fore.inverted()@inv.to_quaternion()@rot,f)
 move(shell,goal,f);krot(shell,rot,f)
 poles.append(dict(actor=k,joint=j,f=f,arm=(body.matrix_world@ori)[:],target=goal[:],scale=body.matrix_world.to_scale().x,center=(body.matrix_world@Vector((0,0,.393)))[:],axis=(body.matrix_world.to_quaternion()@Vector((1,0,0)))[:],rotation=rot[:]))
 reach.append((float(max(0,dist-length)),f,k,j))
 return body.matrix_world@mid
def new_holder(s,k,j,root,from_frame,to_frame,kind):
 heads={int(o['portrait']):o.parent for o in s.objects if o.get('portrait')}
 tag=root.name
 rig=setup(heads,k,j,root,from_frame,to_frame)
 return rig
def bust(s):return {int(o['portrait']):o.parent for o in s.objects if o.get('portrait')}
def delete_display(o):
 for part in [o,*o.children_recursive]:
  part.hide_viewport=True;part.hide_render=True
def hide_between(s,t,lo,hi):
 for f in [lo-1,hi+1]:
  s.frame_set(f);ka(t,'scale',t.scale.copy(),f)
 for f in range(lo,hi+1):ratio(t,.00001,f)
def gauntlet(p,k,j):
 brown=weave('腕革 · '+str(k),(.071,.039,.023) if k!=7 else (.079,.101,.148),.537,.087)
 braid=weave('窄油皮带',(.16,.087,.047)if k!=7 else (.155,.204,.216),.521,.126)
 strap=add('小袖 · 混缠',None,p)
 strap.rotation_euler.y=.5*pi
 wheel('护腕窄革',strap,(0,0,0),[(-.084,.057),(-.042,.048),(-.027,.039),(-.021,.038),(-.008,.036),(.003,.034),(.007,.03),(.006,.025),(-.003,.023)],brown,36)
 for z,r in ((-.009,.036),(-.033,.044),(-.024,.04)):
  wheel('缠带 · 压边',strap,(0,0,0),[(z-.0022,r-.0036),(z,r+.0013),(z+.002,r+.0021),(z+.003,r-.0007)],braid,36)
def near_grip(host,j,k,r):
 skin,nail=palm_mat(k)
 sig=1.-2*j
 def arc(points,z,d):
  pts=cubic([(sig*x,y,z+h)for x,y,h in points],22)
  radii=d*np.linspace(1.18,.838,23)
  filaments('指腹 · 扣紧',host,[pts],[radii],[0],[skin],10)
  for n in [0,6,14,22]:egg('指节',host,pts[n],(radii[n],)*3,skin,10)
  return pts
 egg('掌背',host,(sig*.011,r+.026,.0),(.032,.028,.047),skin)
 egg('手腕',host,(sig*.001,r+.06,.003),(.032,.041,.029),skin)
 for i in range(4):
  z=.029-i*.019
  thick=.0106-.00042*i
  t=r+thick+.0007
  a=arc([(.016,r+.034,0),(.019,r+.021,.001),(t,.009,.0008),(t,-.005,.0),(.016,-t+.004,-.0014),(.0,-t,-.002),(-t*.823,-t*.58,-.003)],z,thick)
  n=egg('外指甲',host,a[-1]+np.array([-.005*sig,-.005,0]),(.0021,.0062,.0057),nail,13)
  n.rotation_euler.z=sig*.619
  egg('甲横沟',host,(sig*t,r*.54,z+.0007),(.0117,.0111,.011),skin)
 u=arc([(-.009,r+.043,0),(-r-.011,r+.012,.011),(-r-.015,.002,.021),(-r-.013,-r,.009),(-.011,-r-.021,-.002)],.018,.0127)
 egg('扣拇',host,u[-1]+np.array([0,-.009,0]),(.0079,.0021,.0064),nail,12)

def sleeve_palm(wr,holder,k,lo,hi,flat=False):
 # Replace the wrist sphere and the old metacarpal by actual wrist cloth crossing the joint.
 el=wr.parent
 for p,n in [(el,'腕骨'),(wr,'掌腕')]:
  for o in p.children:
   if simple(o)==n:hide_between(s,o,lo,hi)
 cc={2:(.074,.062,.051),3:(.025,.053,.094),7:(.068,.118,.189),8:(.021,.032,.053),6:(.407,.341,.251),5:(.071,.094,.118)}.get(k,(.085,.048,.022))
 cloth=weave('束袍 · '+str(k),cc,.594,.079)
 edge=weave('束袍 · 明线'+str(k),tuple(.036+a*1.31 for a in cc),.651,.064)
 watch=add('袖内 · 束口',None,el)
 span(watch,lo,hi)
 wheel('包裹',watch,(0,0,0),[(-.322,.0001),(-.321,.023),(-.318,.033),(-.306,.034),(-.30,.035),(-.293,.035),(-.284,.040),(-.265,.047),(-.241,.049)],cloth,34)
 for z,r in ((-.307,.035),(-.29,.039),(-.282,.043)):
  wheel('针口',watch,(0,0,0),[(z-.00141,r-.0034),(z,r+.0004),(z+.0013,r-.0021)],edge,34)
 if not flat:
  b=add('束口 · 交压',None,holder)
  b.rotation_euler.y=pi*.5
  b.scale.y=1.103
  wheel('过腕',b,(0,0,0),[(-.031,.0001),(-.028,.019),(-.023,.030),(-.005,.032),(.002,.029),(.008,.028),(.012,.025),(.009,.008)],cloth,38)
  wheel('缝缀',b,(0,0,0),[(.004,.0265),(.005,.0289),(.006,.0285),(.007,.0263)],edge,38)

def improve_fur(s):
 for ob in list(s.objects):
  if simple(ob)=='貂领':
   ob.location.z-=.031
   ob.scale.z*=.881
def clamp_profile(j,p=.12):
 """Palm plane across the two flats of the blade."""
 side=1-2*j
 opts=dict(flex=(.108,.124,.151,.189),reach=(-2.4,-2.2,-1.1,.0),thumb=.068,spread=.683)
 opens=dict(flex=(.11,.234,.327,.498),thumb=.187,spread=1.05)
 pts=pose_palm(j,1.,**opts)
 phi=math.radians(37.1 if j==0 else -14)
 sign=1 if j==0 else -1
 C=cos(phi);S=sin(phi)
 # first hand reaches diagonally across the blade. Counter hand above. Blade adjoins Y side.
 R=np.array([[-C,S*sign,0],[0,0,sign],[S,C*sign,0]])
 orig=np.array([1.437 if j==0 else 1.461,0,-.056 if j==0 else .024])
 pp=pts@R.T+orig
 x,y,z=pp.T;rho=np.abs(z)
 width=np.interp(x,[1.245,1.31,1.311,1.337,1.384,1.453,1.489],[.018,.021,.013,.035,.031,.012,.00012])
 thick=np.interp(x,[1.245,1.31,1.311,1.337,1.384,1.453,1.489],[.018,.021,.013,.014,.011,.005,.00012])
 side=np.sqrt(np.maximum(.0,width*width-z*z))
 extent=np.where(x<1.311,side,thick*(1-rho/width))
 support=np.where((extent>=0)&(x<1.488),extent+y*sign,-9)
 orig[1]=-sign*(support.max()+.001)
 return R,orig,opts,opens

def beam_room(s,heads):
 # Yang's room: keep floor, beams, camera, stove space and eyelines. Remove the tavern wings and its wine counter.
 woods=patina()
 for o in list(s.objects):
  if simple(o)in ('陈设 · 曲三酒店','实景校订 · 曲三酒店','挂篮','前壁','纸窗','窗格','瓦罐','腊肠','木墙','草鞋带','草鞋'):
   delete_display(o)
 woods[3].name='白蜡 · 旧门框'
 plum=weave('夯土 · 暖褐',(.187,.12,.073),.852,.049)
 blue=weave('窗布 · 灰蓝',(.069,.122,.148),.898,.177)
 silk=weave('软布 · 月白',(.414,.366,.275),.812,.171)
 straw=weave('稻草 · 暗黄',(.216,.134,.061),.839,.115)
 pale=weave('稻草 · 剖篾',(.313,.232,.126),.782,.139)
 umber=weave('陶瓶 · 酱青',(.031,.068,.059),.291,.14)
 earth=weave('坛子 · 赤土',(.161,.059,.028),.561,.076)
 stone=weave('炉灶 · 浇土',(.155,.139,.119),.817,.061)
 night=emit('麻纸 · 月下蓝',(.078,.16,.267),.362)
 night2=emit('麻纸 · 映雪',(.217,.304,.32),.328)
 bay=add('杨家 · 进门见炉')
 frame=Inlay('室 · 粉墙与梁架',bay)
 grill=Inlay('阁扇 · 梅花槅',bay)
 # Rear elevation and the household shelf.
 frame.put((0.,3.45,1.74),(10.,.152,3.67),plum)
 frame.put((-4.262,.0,1.714),(.14,7.12,3.61),plum)
 for x in [-4.123,-3.243,-2.231,-1.222,-.343,.667,2.074,3.945]:
  frame.put((x,3.294,1.841),(.107,.157,3.689),woods[1])
  frame.put((x,3.238,.217),(.143,.19,.395),stone)
  for sign in [-1,1]:
   frame.line((x,3.224,2.479),(x+.425*sign,3.224,2.817),.061,.079,woods[0])
 for z,kind in [(.096,5),(.768,6),(.863,4),(2.294,6),(2.772,1),(2.819,8)]:
  frame.put((-.264,3.229,z),(8.277,.101,.086 if z!=.096 else .19),woods[kind])
 for z in np.arange(.225,.761,.097):
  frame.put((-2.238,3.303,z),(3.877,.051,.094),woods[4])
 for x in np.arange(-3.917,3.97,1.061):
  frame.put((x,-.071,2.902),(.092,6.653,.115),woods[1])
 for y in np.arange(-3.26,3.13,.696):
  frame.put((-4.16,y,1.57),(.075,.089,3.14),woods[1])
 for z in (.265,.715,2.036,2.675):
  frame.put((-4.107,0,z),(.093,6.738,.086),woods[0])
 # Windows northeast and west have their own lattice so reverse angles keep their geography.
 for i,x in enumerate((-3.189,-2.175,-1.171)):
  latticed(grill,x,x+.887,3.219,.916,2.223,woods,night if i in (0,2)else night2,.123,.018,False,True)
  for z in (1.272,1.849):grill.put((x+.438,3.194,z),(.903,.038,.036),woods[1])
 for x0,x1 in ((-4.112,-2.793),(-.759,4.922)):
  frame.put(((x0+x1)/2,-3.412,1.636),(x1-x0,.104,3.33),plum)
 for x in (-3.97,-2.78,-.758,.29,1.343,2.421,3.486):
  frame.put((x,-3.315,1.596),(.117,.152,3.237),woods[3])
 for z in (.169,.744,2.396,2.674):
  for x,w in ((-3.43,1.36),(1.938,5.391)):frame.put((x,-3.297,z),(w,.098,.132),woods[0])
 for x in [-2.748,-.781]:frame.put((x,-3.318,1.168),(.096,.201,2.315),woods[7])
 for z in (.101,2.287):frame.put((-1.767,-3.269,z),(2.094,.225,.144),woods[1])
 for k,x in enumerate((-.691,.353,1.431,2.511)):latticed(grill,x,x+.911,-3.296,.841,2.17,woods,night,.143,.019)
 for index,(x,sign)in enumerate([(-2.744,1.),(-.798,-1.)]):
  leaf=add('门扉 · 左右',None,bay,(x,-3.281,0));side=Inlay('门板 · 花榫',leaf)
  latticed(side,min(.059*sign,.909*sign),max(.059*sign,.909*sign),-.02,.888,2.179,woods,night2,.131,.017)
  for j in (0,1):side.put(((.038+j*.882)*sign,0,1.21),(.078,.077,2.061),woods[5])
  for z in [.259,.773,.857,2.192]:side.put((.482*sign,.006,z),(.863,.076,.054),woods[1])
  for j in range(5):side.put(((.139+.168*j)*sign,-.019,.535),(.166,.041,.593),woods[2])
  side.bake(.0021)
  for f,v in ((1.,.024),(48,.024),(80,1.493),(212,1.493),(229,.041),(3240,.041)):
   ka(leaf,'rotation_euler',(0,0,v*sign),int(f))
 # Wall hooks, kitchen storage and a full masonry stove in the west bay.
 for x in [-4.037,-3.127]:
  frame.put((x,2.931,1.143),(.089,.112,2.339),woods[7])
  for z in [.516,1.093,1.656,2.269]:
   frame.line((x,2.941,z-.199),(x,2.693,z),.058,.078,woods[2])
 for z in [.517,1.097,1.647,2.274]:
  frame.put((-3.596,2.966,z),(1.041,.539,.051),woods[4])
  frame.put((-3.596,2.683,z-.014),(1.046,.041,.065),woods[5])
 frame.put((-3.846,1.158,.316),(.631,1.564,.624),stone)
 frame.put((-3.803,1.131,.62),(.783,1.628,.061),woods[1])
 frame.put((-3.517,.955,.182),(.078,.549,.351),woods[5])
 for z in range(4):frame.put((-3.486,.955,.077+z*.074),(.033,.528,.024),woods[1])
 frame.bake(.0045);grill.bake(.0012)
 # Preserve measured support planes so the bowl and inscription continue to land on the table.
 table=Inlay('长条凳 · 榫架',bay)
 for x in (-2.723,-1.277):
  for y in (1.092,1.868):
   table.put((x,y,.379),(.094,.1,.758),woods[5])
   table.put((x,y,.079),(.103,.107,.122),woods[3])
   table.put((x,y,.692),(.106,.112,.017),woods[4])
  for z in (.168,.676):table.put((x,1.482,z),(.066,.804,.089),woods[0])
 for y in (1.096,1.871):
  table.put((-2.,y,.687),(1.468,.047,.09),woods[4])
  table.put((-2.,y,.628),(1.451,.057,.011),woods[1])
 for j in range(6):
  table.put((-2.,1.08+.16*j,.775),(1.674,.1594,.086),woods[[4,2,4,4,2,4][j]])
 for x in (-2.827,-1.173):table.put((x,1.48,.777),(.027,.96,.086),woods[4])
 for y in (.68,2.28):
  table.put((-2.,y,.398),(1.514,.263,.064),woods[4])
  table.put((-2.,y,.288),(1.197,.05,.066),woods[0])
  for x in (-2.588,-1.412):
   table.put((x,y,.198),(.073,.209,.396),woods[7])
   table.put((x,y,.046),(.101,.246,.092),woods[3])
 table.bake(.00175)
 grain=texture_wood('饭桌 · 皂角油',(.108,.047,.022),0)
 box('桌沿 · 亮边',bay,(-2.,1.48,.81889),(1.643,.958,.00218),grain,.00058)
 def pot(x,y,z,r,mat,k=0):
  a=add('瓦罐 · 煨火',None,bay,(x,y,z));a.scale=(r,r,r)
  wheel('粗窑',a,(0,0,0),[(0,.01),(.01,.657),(.074,.681),(.23,.762),(.81,.988),(1.28,.96),(1.397,.834),(1.588,.464),(1.675,.446),(1.677,.54),(1.758,.561),(1.763,.48),(1.70,.366),(1.21,.856),(.2,.61),(.1,.09)],mat,24)
  wheel('泥坯',a,(0,0,0),[(.867,.981),(.883,1.008),(.931,1.012),(.942,.982)],earth,24)
  if k:wheel('盅盖',a,(0,0,0),[(1.739,.496),(1.785,.568),(1.882,.41),(1.925,.181),(2.025,.139),(2.046,.044)],woods[8],21)
 for x,r in [(-3.85,.157),(-3.514,.149),(-3.257,.088)]:pot(x,2.864,.543,r,earth,True)
 for i in range(4):
  pot(-3.914+.199*i,2.796,1.673,.062+.022*(i%2),umber if i%2 else earth,True)
 for x,y,z,r in [(-3.769,1.43,.65,.186),(-3.721,.64,.65,.133),(-2.973,3.014,0,.214),(-.076,2.51,0,.197),(-2.619,2.976,0,.128)]:
  pot(x,y,z,r,umber,True)
 for i in range(6):
  cup=add('叠放青盏',None,bay,(-3.826+.34*(i//3),2.829,1.127+i%3*.036))
  cup.scale=(1.424,1.424,1.327);vessel(cup,False,i//3)
 # Baskets, onions, an old winnowing fan, drying herbs and farm tools.
 for j in (0,1):
  b=add('编篓',None,bay,(-1.056-.292*j,2.876,.023))
  wheel('编篓 · 衬里',b,(0,0,0),[(0,.058),(.008,.121),(.209,.151),(.215,.145),(.02,.115)],straw,29)
  n=np.arange(129)*2.*pi/128
  for a in range(24):
   z=.007+.0088*a;r=.122+.031*a/24
   tube('竹篾 · 滚边',b,[(cos(t)*r,sin(t)*r,z+.00117*cos(a*pi+t*12))for t in n[::2]],.0043,pale if a%5 else straw,5)
  for a in range(23):
   yaw=a*math.tau/23
   rod('经条',b,(cos(yaw)*.124,sin(yaw)*.124,.009),(cos(yaw)*.159,sin(yaw)*.159,.213),.0027,woods[7],4)
  tube('弓把',b,[(.155*cos(t),0,.211+.167*sin(t))for t in n[:65:3]],.009,woods[7],8)
 brown=weave('花生衣',(.194,.077,.018),.737,.098)
 for k in range(10):
  x=-.34+.184*k;z=2.156+.094*cos(k*1.872)
  tube('编蒜 · 绳头',bay,[(x,2.645,z-.121),(x,2.65,z+.129),(x+.05,2.729,2.579)],.004,pale)
  for j in range(6):
   t=j*1.941
   egg('编蒜 · 蒜头',bay,(x+.029*cos(t),2.653+.029*sin(t),z-.058*j),(.034,.037,.05),brown if k%2 else pale,11)
 for k in range(3):
  stem=add('靠墙的农具',None,bay,(-3.905+.126*k,-.714-.387*k,.074));stem.rotation_euler.y=-.125
  length=1.265+.153*k
  wheel('木柄',stem,(0,0,0),[(-.02,.022),(length,.019),(length+.017,.011)],woods[7],16)
  box('铁箍',stem,(0,0,.074),(.073,.045,.081),woods[3],.004)
  box('器刃',stem,(.011,-.054,.002),(.162,.157,.019),stone,.002)
 return bay,woods

def for_frames(objects,a,b):
 for edge in (a-1,b+1):
  if edge<1 or edge>s.frame_end:continue
  s.frame_set(edge)
  for q in objects:
   for chan in ('location','rotation_euler','scale'):ka(q,chan,getattr(q,chan).copy(),edge)
def outside(bay,heads,wood):
 # The road continues across the sight line between the two brothers in b07.
 floor=add('门外 · 望见桥头',None,bay)
 span(floor,52,224)
 snow=emit('门口残雪',(.198,.26,.298),.243)
 blue=emit('对岸雾',(.092,.143,.184),.4)
 dark=weave('枯桑',(.029,.022,.022),.729,.015)
 edge=emit('篱头 · 余雪',(.276,.342,.412),.301)
 wall=Inlay('门外路肩',floor)
 wall.put((-1.25,-7.1,-.085),(9.,7.39,.16),snow)
 wall.put((-1.3,-12.12,1.768),(18.711,.272,6.027),blue)
 for i in range(23):
  x=-5.+.337*i
  h=.741+.126*sin(i*2.389)
  wall.put((x,-7.678,h*.504),(.091,.06,h),wood[7],(.0,.014*cos(i*1.117),.0))
  wall.put((x,-7.676,h+.01),(.097,.078,.05),edge)
 for z in (.163,.482):
  wall.put((-1.,-7.563,z),(8.,.068,.09),wood[0]);wall.put((-1.,-7.549,z+.062),(8.,.073,.04),edge)
 wall.bake(.004)
 for j in range(7):
  x=-5.001+j*1.112;y=-8.544-j*.178
  tube('树干',floor,cubic([(x,y,0),(x+.074,y,.96),(x+.151*sin(j),y,2.48),(x-.073,y,3.88)]),.066,dark,9)
  for k in range(7):
   a=k*2.4+j*.923
   z=.837+.223*k
   rod('细梢',floor,(x,y,z),(x+.833*cos(a),y+.516*sin(a),z+.511),.029,dark,6,.008)
 priest=heads[7].parent.parent
 mask=add('行雨 · 笠',None,heads[7])
 span(mask,87,151)
 mat=weave('油笠',(.088,.055,.039),.621,.177)
 wheel('笠面',mask,(0.,0,.137),[(.0,.13),(.034,.296),(.051,.316),(.084,.263),(.118,.174),(.161,.094),(.167,.002)],mat,36)
 wheel('帽顶薄雪',mask,(0.,0,.18),[(.013,.301),(.046,.263),(.086,.157),(.113,.075),(.129,.009)],edge,32)
 thigh=sorted([t for t in priest.children if simple(t)=='膝上'],key=lambda o:o.location.x)
 shin=[next(a for a in leg.children if simple(a)=='胫')for leg in thigh]
 for_frames([priest,*thigh,*shin],87,151)
 for f in range(87,152):
  phase=(f-87)*.327
  t=(f-87)/64
  move(priest,(-3.307+2.432*t,-5.667+.321*t,.014+.036*sin(phase)**2),f)
  ka(priest,'rotation_euler',(.074,0,1.616),f)
  for j,h in enumerate(thigh):
   a=phase+j*pi
   ka(h,'rotation_euler',(.091+.427*sin(a),.031*(1-2*j),0),f)
   ka(shin[j],'rotation_euler',(-.116-.53*max(0,cos(a)),0,0),f)
 rim=shine('飘雪反光',(-1.9,-5.32,3.1),(-2.,-6.,1.219),65,(.454,.676,1.),2.291,1.429)
 for f,p in ((1,0.),(79,0.),(86,65.),(153,65.),(221,54.),(231,0.)):ka(rim.data,'energy',p,f)
def have_supper(bay,wood):
 # A brazier, a fan leaning against it, a wine jug and tea ware by the brazier.
 metalpot=metal('铜壶 · 总角',(.163,.094,.057),.733,.453)
 clay=weave('灶灰',(.078,.074,.07),.613,.014)
 glow=emit('压火 · 余炭',(.876,.171,.044),1.003)
 moss=weave('青釉',(.032,.082,.073),.263,.066)
 stove=add('茶炉',None,bay,(-1.011,-.326,.0))
 wheel('闷火炉',stove,(0,0,0),[(0,.02),(.002,.132),(.129,.156),(.168,.144),(.308,.155),(.334,.169),(.349,.158),(.325,.138),(.221,.132)],clay)
 for i in range(17):
  a=2*pi*i/17.
  rod('炭枝',stove,(.019*cos(a),.019*sin(a),.269),(.128*cos(a+.21),.128*sin(a+.21),.323),.029,glow if i%4 else wood[5],7)
 wheel('提梁 · 铜壶',stove,(.004,0,.327),[(0,.124),(.046,.15),(.117,.161),(.162,.116),(.188,.077),(.191,.1),(.23,.078),(.251,.02),(.275,.021),(.28,.004)],metalpot,29)
 tube('铜梁',stove,[(.123*cos(k*pi/22),0,.466+.201*sin(k*pi/22))for k in range(23)],.009,wood[4],8)
 tube('壶嘴',stove,cubic([(.111,0,.422),(.196,0,.467),(.202,0,.526),(.238,0,.543)],32),.029,metalpot,12)
 holder=add('桌上酒壶',None,bay,(-2.625,1.193,.82))
 span(holder,1,2440)
 wheel('酒提 · 温过',holder,(0,0,0),[(0,.002),(.003,.052),(.021,.05),(.039,.066),(.081,.075),(.128,.069),(.182,.041),(.225,.035),(.236,.047),(.244,.042),(.235,.031),(.197,.031)],moss)
 tube('酒提 · 扣环',holder,[(-.039-.07*cos(-pi*.516+t*pi/22),0,.128+.069*sin(-pi*.516+t*pi/22))for t in range(23)],.007,moss,11)
 tube('酒提 · 细嘴',holder,[(.057,.0,.068),(.096,.0,.084),(.106,.0,.119),(.119,.0,.153),(.147,.0,.164)],.011,moss,9)
 spoon=add('筷箸',None,bay,(-2.54,1.86,.824))
 for j in range(2):
  rod('长箸',spoon,(0,.013*j,0),(.281,.018*j,0),.0031,wood[7],9,.0047)
 for i in range(3):
  crease=add('炭边竹篮',None,bay,(-.458,2.557,.0))
  wheel('炭边大缸',crease,(0,0,0),[(0,.04),(.018,.164),(.14,.198),(.331,.217),(.391,.193),(.404,.172),(.328,.157)],clay,34)
  break
 return
def bedding(heads,bay,woods):
 # The table remains in the front room. During the night the camera is looking into the adjacent bed alcove.
 for o in list(s.objects):
  if simple(o)in ('长条凳 · 榫架','桌沿 · 亮边','筷箸','灯脚','灯芯','油盘','茶炉','灯火')or o.name in ('陶碗','陶碗.001','陶碗.002','陶碗.003'):
   hide_between(s,o,2987,3240)
 room=add('里间 · 床帐',None,bay);span(room,2987,3240)
 textile=weave('靛蓝衾',(.018,.042,.078),.893,.346)
 flax=weave('旧麻',(.223,.144,.077),.703,.351)
 silk=weave('帐子 · 旧纱',(.228,.253,.249),.749,.321)
 bed=Inlay('木榻 · 里间',room)
 bed.put((-1.44,1.626,.407),(2.681,1.405,.086),woods[1])
 bed.put((-1.44,2.295,1.0),(2.691,.079,1.178),woods[4])
 bed.put((-1.44,1.026,2.21),(2.744,.089,.16),woods[3])
 for x in (-2.731,-.141):
  for y in (1.013,2.228):bed.put((x,y,1.14),(.081,.092,2.281),woods[1])
 for y in (1.02,2.233):bed.put((-1.44,y,.347),(2.64,.135,.162),woods[4])
 bed.bake()
 box('褥子',room,(-1.43,1.573,.51),(2.563,1.38,.133),textile,.048)
 box('半掀的衾',room,(-1.647,1.552,.657),(1.486,.965,.174),flax,.072)
 for i in range(2):
  box('双枕',room,(-.399,1.39+.537*i,.68),(.409,.482,.213),silk,.104)
 for j in (0,1):
  x=-2.657+2.43*j
  def pleat(t,u):
   fold=sin(t*79.1+.719*sin(u*3.13))
   w=1.078-.943*sin(pi*u*.84)
   return (x+(.996-j*2.)*t*w,.984-.074*fold-.024*u,2.182-1.664*u+.022*sin(14.*t))
  ribbon('寝帐 · 翻卷',room,silk,pleat,81,17,.002)
 ledge=add('檐下 · 窗缝',None,room)
 span(ledge,3049,3122)
 bars=Inlay('取景窗',ledge)
 bars.put((.0,0.,1.416),(.104,.057,1.47),woods[4])
 bars.put((.092,.06,1.356),(.049,.03,1.486),woods[3])
 bars.put((.045,.03,.933),(.809,.049,.053),woods[7])
 bars.bake()
 for f,x in ((3049,.055),(3069,.103),(3095,.11),(3119,.057)):move(ledge,(x,-.764,.0),f)
 strip=shine('夜火 · 窗口',(-.12,-1.44,1.86),(-.425,.268,1.499),.0,(1.,.333,.076),.496,1.32)
 for f,v in [(1,0),(2986,0),(2987,6),(3049,3),(3073,43),(3099,24),(3114,35),(3129,29),(3153,54),(3174,41),(3194,51),(3230,37),(3240,53)]:ka(strip.data,'energy',v,f)
 # Spring. At the waist the robe opens over the child. Let the cloth overlap the girdle, edged in the same colour.
 parent=heads[6].parent
 shell=add('春 · 月份渐大',None,parent)
 span(shell,2650,3240)
 cloth=swatch('交领主色',s.objects['交领袍.002'],.961)
 def drape(t,u):
  a=(u-.5)*pi*1.004
  swell=sin(pi*t)**.89
  ripple=.0047*sin(34.*a)*t
  return (.181*sin(a),-.119*cos(a)-(.107*swell+.048+.017*t**3+ripple)*cos(a)**2,.238-.463*t)
 ribbon('渐宽衣襟',shell,cloth,drape,46,58,.0021)
 tint=weave('腹带 · 软缎',(.062,.145,.137),.706,.176)
 ribbon('腹带',shell,tint,lambda t,u:drape(.128+.064*t,u),6,57,.0041)

def cupping(k,j,s,tag):
 # Local X points inward toward a vertical axis .184m away. The four fingers follow the bowl, not a flat palm.
 mount=add('接触掌_%02d_%s'%(k,tag))
 side=1 if j==0 else -1
 colors={3:(.4,.205,.127),6:(.578,.331,.216),8:(.442,.235,.14)}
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
  if False:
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
def porridge(stew=True):
 root=add('一碗热粥')
 m=weave('住处 · 青釉',(.063,.132,.139),.359,.016)
 rim=weave('旧陶露胎',(.243,.149,.091),.556,.013)
 glaze=weave('白灰釉内碗',(.39,.352,.273),.321,.01)
 broth=weave('粥水',(.632,.463,.274),.133,.001)
 wheel('茶褐外壁',root,(0,0,0),[(0,.0001),(0,.043),(.002,.045),(.009,.045),(.012,.049),(.027,.066),(.053,.086),(.075,.099),(.087,.104),(.089,.103),(.09,.1),(.089,.098)],m,64)
 wheel('灰白内壁',root,(0,0,0),[(.089,.098),(.074,.093),(.051,.076),(.03,.058),(.022,.038),(.022,.0)],glaze,64)
 for z,x in [(.002,.0451),(.006,.0454),(.009,.0452),(.071,.0968),(.085,.1034),(.089,.1024)]:
  wheel('陶边',root,(0,0,0),[(z-.001,x-.0005),(z,x+.00064),(z+.001,x-.0004)],rim)
 # Separate animated liquid. Trim the glass of broth to the inside radius for each tilt toward the injured man.
 base=add('汤面水平',None,root,(0,0,.062))
 wheel('稠粥',base,(0,0,0),[(-.0009,.080),(.0,.086),(.0006,.082),(.0006,.0001)],broth,56)
 if not stew:
  delete_display(base)
  wine=weave('曲酒 · 琥珀',(.129,.061,.013),.138,.0)
  wheel('斟酒',root,(0,0,0),[(.058,.077),(.061,.084),(.0612,.0001)],wine,48)
  return root,base
 fat=weave('米粒',(.721,.554,.422),.208,.051)
 rng=random.Random(731)
 for i in range(119):
  v=rng.uniform(0.,6.28);r=rng.uniform(.012,.074);d=rng.uniform(.0005,.0036)
  egg('细米',base,(cos(v)*r,sin(v)*r,.00084),(d,d*.63,.00067),fat,8)
 return root,base



def hold_ceramic(people,k,j,lo,hi,tag):
 holder=cupping(k,j,s,tag+'_'+str(j))
 rig=setup(people,k,j,holder,lo,hi)
 sleeve_palm(rig[5],holder,k,lo,hi,True)
 return rig
def actpalm(heads,k,j,lo,hi,name,values,flat=False):
 holder=add('接触掌_%02d_%s_%d'%(k,name,j))
 obj=native_palm(holder,k,j,(0,0,0),values)
 rig=setup(heads,k,j,holder,lo,hi)
 sleeve_palm(rig[5],holder,k,lo,hi,flat)
 return rig,obj
def turn(x=0,y=0,z=0):
 return Euler(tuple(map(radians,(x,y,z))),'XYZ').to_quaternion()
def clink(people,gaps):
 # b08. The bowls are 208 mm in diameter. The wrist attachment is 184 mm from the centre.
 if '檐柱.002'in s.objects:delete_display(s.objects['檐柱.002'])
 rig=[hold_ceramic(people,3,j,152,230,'b08')for j in (0,1)]
 bowl,liquid=porridge(False);bowl.name='主人 · 第三只碗'
 span(bowl,152,230)
 for f in range(152,231):
  s.frame_set(f)
  t=ease(f,151,169);u=ease(f,177,198);h=ease(f,198,212);w=ease(f,212,230)
  pt=Vector((-1.727-.022*t-.042*u-.032*h,.916+.074*t+.11*u+.052*h,.913+.064*t-.083*u-.073*h+.0022*sin(f*.623)*(1.-h)))
  move(bowl,pt,f)
  for j,unit in enumerate(rig):
   a=(52 if not j else 153)+6.52*t-4.1*u
   rot=turn(z=a)
   palm=pt+rot@Vector((-.184,0,.038))
   solve(unit,palm,rot,f,gaps)
 # It stays there through the cut. The priest's sip in b15 has its own prop.
 for a,b in [(231,445),(547,1282)]:
  stand,_=porridge(False);stand.location=(-1.823,1.152,.821);span(stand,a,b)
def warm_table(people,bay):
 clay=weave('小食 · 绿釉',(.071,.123,.111),.325,.022)
 ivory=weave('小食 · 内白',(.325,.297,.231),.401,.051)
 cut=weave('鸡肉 · 熟',(.408,.262,.11),.378,.021)
 scallion=weave('葱叶',(.117,.171,.042),.531,.126)
 date=weave('椒盐',(.225,.044,.017),.494,.087)
 r=random.Random(1227)
 for x,y,a,b,size in [(-2.362,1.31,1,1282,1.),(-1.379,1.407,1,1282,.792),(-2.366,1.299,1283,1818,.923),(-1.374,1.451,1283,2440,.783)]:
  stack=add('下酒菜 · 白斩鸡',None,bay,(x,y,.822));span(stack,a,b)
  wheel('平底盘',stack,(0,0,0),[(0,.0001),(0,.079*size),(.005,.08*size),(.026,.139*size),(.042,.153*size),(.044,.151*size)],clay)
  wheel('凹盘',stack,(0,0,0),[(.044,.151*size),(.041,.146*size),(.016,.081*size),(.013,.001)],ivory)
  for j in range(7):
   yy=(j-3.)*.027*size
   o=box('鸡块',stack,(.002+r.uniform(-.003,.002),yy,.039+.004*sin(3.*j)),((.155-.046*abs(j-3.)/3.)*size,.031*size,.036),cut,.01)
   o.rotation_euler.x=.42;o.rotation_euler.z=.122*sin(j)
  for j in range(17):
   v=egg('浇头',stack,(r.uniform(-.058,.058)*size,r.uniform(-.081,.081)*size,.061+r.uniform(.0,.005)),(.013,.004,.0041),scallion if j%4 else date,9)
   v.rotation_euler.z=r.uniform(.0,pi)
 for x,y,a,b in [(-2.395,1.109,1,363),(-2.395,1.111,446,982),(-1.534,1.137,1,151),(-1.534,1.137,231,546)]:
  cup,base=porridge(False);cup.location=(x,y,.821);span(cup,a,b)
 for x,y in [(-2.177,1.079),(-1.301,1.691)]:
  stick=add('竹箸 · 家常',None,bay,(x,y,.826));span(stick,1,1282)
  for j in range(2):rod('箸',stick,(j*.017,0.,0),(.046+.021*j,.232,0),.0044,cut,8,.0026)

def consult(heads,gaps):
 # Four real attachments. The flexed index and middle finger touch the radial side for a full rest beat.
 for k,j in ((6,1),(7,0)):
  for sid in ('c13','c14'):
   delete_display(s.objects['接触掌_%02d_%s_%d'%(k,sid,j)])
 relax=dict(flex=(.124,.18,.223,.269),spread=.738,thumb=.318,reach=(-5.,-7.,-13.,-16.))
 woman,skin=actpalm(heads,6,1,1283,1459,'问脉',dict(flex=(.096,.14,.217,.314),spread=.729,thumb=.262),True)
 doctor,fingers=actpalm(heads,7,0,1283,1459,'问脉',dict(flex=(.568,.423,1.923,2.304),reach=(-7.,-6.,.0,.0),spread=.721,thumb=.382))
 lhs,_=actpalm(heads,6,0,1283,1459,'问脉',relax)
 rhs,_=actpalm(heads,7,1,1283,1459,'问脉',relax)
 cuff=add('抚脉 · 小臂',None,woman[-1]);cuff.rotation_euler.y=.5*pi
 tone,nail=palm_mat(6)
 wheel('露腕 · 诊脉',cuff,(0,0,0),[(-.045,.029),(-.025,.027),(-.018,.024),(-.006,.022),(.008,.020),(.02,.019),(.024,.014)],tone,34)
 # Roll the outer cuff back, then bridge the skin along the true forearm axis.
 elbow=woman[4]
 for node in list(elbow.children):
  if simple(node)in ['小袖','袖缘','腕处扎口','束边','袖内 · 束口']:hide_between(s,node,1283,1459)
 slip=add('问脉 · 退袖',None,elbow)
 span(slip,1283,1459)
 wool=weave('问脉 · 外袖',(.432,.356,.272),.697,.573)
 lining=weave('问脉 · 翻白',(.519,.448,.391),.762,.513)
 wheel('褶袖',slip,(0,0,0),[(-.25,.033),(-.244,.049),(-.23,.055),(-.217,.054),(-.211,.06),(-.183,.061),(-.11,.078),(-.079,.083),(.025,.079),(.044,.061),(.05,.001)],wool,37)
 wheel('翻口',slip,(0,0,0),[(-.249,.035),(-.248,.046),(-.239,.058),(-.228,.056),(-.219,.058),(-.214,.055)],lining,39)
 wheel('折肘',slip,(0,0,0),[(-.312,.014),(-.305,.022),(-.286,.024),(-.241,.03),(-.222,.042)],tone,36)
 release=[]
 for f in range(1283,1460):
  s.frame_set(f)
  come=ease(f,1291,1316);press=ease(f,1317,1324);rel=ease(f,1371,1403);rise=ease(f,1387,1429)
  p=Vector((-1.955-.021*come+.051*rel,1.924-.04*come+.068*rel,.911+.022*come-.06*rel+.0016*sin(f*.34)))
  solve(woman,p,turn(x=-5,y=5.-4.7*rel,z=-104.+6*rel),f,gaps)
  # The leading fingertips fall 53 mm below the wrist. Lift in a shallow arc when he speaks.
  contact=Vector((-.142-.053*(1.-come)-.163*rel,.043+.041*(1.-come)+.02*rel,.076+.061*(1.-come)-.0036*press+.038*(1.-rise)*rel-.041*rise+.0013*sin(f*.52)))
  target=contact+p
  rot=turn(180-21*rel,7.1+6*(1.-come)+3.*rel,-13.-43*rel)
  solve(doctor,target,rot,f,gaps)
  release.append((f,rel*.86))
  solve(lhs,(-1.579+.006*sin(f*.08),1.857-.025*come,.858+.017*rel),turn(176,6.,-106.),f,gaps)
  solve(rhs,(-2.412+.006*sin(f*.073),1.886+.011*rise,.861+.004*rise),turn(186.,6.7,-69.),f,gaps)
 palm_keys(fingers,7,0,[('收手',dict(flex=(.41,.518,.605,.711),spread=.804,thumb=.34),release)])

def vectorrot(axis,hint):
 z=Vector(axis).normalized();x=Vector(hint).cross(z).normalized()
 assert x.length>.94
 y=z.cross(x)
 return Matrix([x,y,z]).transposed().to_quaternion()
def gripkey(people,k,j,name,a,b,r=.017):
 glove=add(name)
 near_grip(glove,j,k,r)
 rig=setup(people,k,j,glove,a,b)
 sleeve_palm(rig[5],glove,k,a,b,True)
 return rig
def clutched(rig,f,gaps,p,rot,r=.017):
 point=Vector(p);w=point+rot@Vector((0,.058+r,.0))
 solve(rig,w,rot,f,gaps);move(rig[-1],point,f)
def shift_actor(heads,k,lo,hi,func):
 a=heads[k].parent.parent
 for_frames([a],lo,hi)
 for f in range(lo,hi+1):move(a,func(f),f)
def knife_prop(bay,lo,hi):
 knife=add('小刀 · 倏然出手',None,bay)
 span(knife,lo,hi)
 steel=metal('匕首 · 刀面',(.494,.512,.584),.749,.24)
 edge=metal('匕首 · 磨痕',(.638,.725,.803),.774,.16)
 grip=texture_wood('梨木柄',(.14,.067,.021),2)
 brass=metal('云头 · 铜',(.35,.168,.047),.749,.292)
 wheel('短匕柄',knife,(0,0,0),[(-.11,.016),(-.084,.018),(-.063,.016),(0.,.017),(.078,.016),(.10,.019)],grip,19)
 for z in [-.112,-.108,-.01,.093,.101]:
  wheel('铜箍',knife,(0,0,0),[(z-.004,.015),(z-.003,.021),(z+.003,.021),(z+.004,.016)],brass,22)
 box('云鳞',knife,(0,0,.096),(.125,.034,.019),brass,.0082)
 edge1=wheel('双刃',knife,(0,0,0),[(.103,.021),(.224,.026),(.269,.021),(.323,.001)],steel,4)
 edge1.scale.y=.211;edge1.data.polygons.foreach_set('use_smooth',np.zeros(len(edge1.data.polygons),'?'))
 for j in (-1,1):
  tube('亮刃',knife,[(j*.0204,0,.104),(j*.0256,0,.224),(j*.0206,0,.269),(j*.00042,0,.323)],.00175,edge,7)
 return knife
def dagger_act(heads,bay,g):
 # b18. Seat, rise, trap the pommel below the web of the knife hand, recoil.
 def step(f):
  t=ease(f,660,681);l=ease(f,671,690);r=ease(f,705,729)
  return (-2.01+.104*l-.052*r,2.28-.264*l+.087*r,-.426+.429*t-.014*l+.006*r)
 shift_actor(heads,7,659,769,step)
 shift_actor(heads,3,659,769,lambda f:(-.99-.033*ease(f,659,676),1.01+.104*ease(f,659,676),0))
 steel=knife_prop(bay,659,769)
 right=gripkey(heads,3,1,'亮刃 · 右',659,708)
 catch=gripkey(heads,7,0,'擒拿 · 左',659,769)
 # One opponent's hand has let go. His fingers spring open after the palm breaks contact.
 jerk,skin=actpalm(heads,3,1,709,769,'亮刃退手',dict(flex=(.236,.308,.447,.582),spread=.99,thumb=.41))
 palm_keys(skin,3,1,[('脱手',dict(flex=(1.92,1.941,1.836,1.716),spread=.721,thumb=.626),[(709,.71),(714,.04),(735,.22),(769,.142)])])
 guard,hand=actpalm(heads,7,1,659,769,'酒兴',dict(flex=(.36,.46,.55,.668),spread=.74,thumb=.361))
 left,_=actpalm(heads,3,0,659,769,'护家',dict(flex=(.69,.777,1.073,1.282),spread=.732,thumb=.67))
 for f in range(659,770):
  s.frame_set(f)
  a=ease(f,659,676);b=ease(f,675,688);c=ease(f,685,695)
  cut=ease(f,669,685);knock=ease(f,692,705);snap=ease(f,701,714);back=ease(f,709,732);drop=ease(f,738,769)
  p=Vector((-1.185-.071*a-.242*b-.05*c-.129*back,1.172+.103*a+.149*b+.047*c-.016*knock+.244*back+.073*drop,1.129+.256*a+.068*b-.035*c+.019*knock-.112*back-.183*drop))
  axis=Vector((-.234-.424*b+.396*knock+.48*snap,.075+.445*b-.772*knock,.887-.546*b+.536*knock-.459*drop)).normalized()
  rot=vectorrot(axis,(.619,.192,-.097))
  move(steel,p,f);krot(steel,rot,f)
  if f<=708:
   handrot=vectorrot(axis,(.819,-.56,-.342))
   pt=p+axis*.046
   clutched(right,f,g,pt,handrot)
   last=pt+handrot@Vector((0,.075,0))
  else:
   spring=ease(f,708,723);shock=ease(f,722,752)
   dst=Vector((-1.239+.133*shock,1.309+.064*shock,1.419-.315*shock))
   solve(jerk,last.lerp(dst,spring),turn(118.-41*spring,-11.+19*shock,138.+18*shock),f,g)
  hit=ease(f,668,695)
  grip=p-axis*.062
  init=Vector((-1.895+.071*a,1.969-.066*a,.995+.202*a))
  grip=init.lerp(grip,hit)
  clutched(catch,f,g,grip,vectorrot(axis,(-.452,.894,.324)))
  height=step(f)[2]
  solve(guard,(-2.202-.072*b,1.826-.068*c,1.313+height-.234*b),turn(177.,-6.,-71.),f,g)
  solve(left,(-1.218-.059*cut,.73-.071*cut,.921+.12*b),turn(117.,19.,137.),f,g)
def knockdown(heads,bay):
 packet=s.objects['圆包'];knot=s.objects['乌纱']
 for f in range(547,597):
  fall=1.-ease(f,546,555)
  slide=ease(f,547,566)
  roll=(ease(f,555,559)-ease(f,559,565))
  # At rest the 119 mm round bottom is tangent to a tabletop 820 mm above the floor.
  move(packet,(-2.118+.17*slide,1.811-.285*slide,.938+.364*fall+.025*roll),f)
  ka(packet,'rotation_euler',(.073*roll,.159*fall,-.23*fall+.02*roll),f)
  move(knot,(-.096,.146,-.008+.114*fall+.031*roll),f)
  ka(knot,'rotation_euler',(.031,.088,-.443*slide),f)
 # The parcel holds its place on the visible portion of the table during the fight.
 board=add('桌上 · 行囊留景',None,bay,(-1.948,1.526,.94))
 span(board,597,846)
 def copyset(o,p):
  q=o.copy();q.animation_data_clear();s.collection.objects.link(q);q.parent=p
  if o==packet:q.location=(0,0,0);q.rotation_euler=(0,0,0);q.scale=(1,1,1)
  if o==knot:q.location=(-.096,.146,-.008)
  for ch in list(o.children):copyset(ch,q)
 s.frame_set(596);copyset(packet,board)
def hush(heads,g):
 index=dict(flex=(.117,2.55,2.77,2.75),reach=(-4.,.0,.0,.0),thumb=.43,spread=.732)
 rig,palm=actpalm(heads,7,1,1192,1282,'听蹄 · 示静',index)
 palm_keys(palm,7,1,[('指未伸',dict(flex=(1.331,1.418,1.606,1.715),thumb=.489,spread=.795),[(1192,1.),(1200,.92),(1210,.02),(1214,.0),(1269,.0),(1282,.36)])])
 for f in range(1192,1283):
  s.frame_set(f)
  t=ease(f,1194,1216);w=ease(f,1245,1278)
  head=heads[7];q=head.matrix_world.to_quaternion()
  axis=(q@Vector((.161-.088*t,.196-.116*t,.758))).normalized()
  u=(q@Vector((.847,-.726,.0)))
  z=axis.cross(u).normalized();v=z.cross(axis)
  rot=Matrix([axis,v,z]).transposed().to_quaternion()
  tip=head.matrix_world@Vector((-.019-.01*w,.0-.157-.045*w,.029-.025*w))
  end=tip-rot@Vector((.143,-.031,.014))
  init=Vector((-2.246,1.876,.902))
  p=init.lerp(end,t)
  p.y-=.108*sin(t*pi);p.x-=.039*sin(t*pi)
  solve(rig,p,rot,f,g)

def long_spear(s,lo,hi):
 wood=texture_wood('家传枪 · 浸油白蜡',(.234,.104,.042),2)
 brass=metal('下箍 · 古金',(.348,.182,.056),.625,.272)
 bright=metal('枪刃 · 银霜',(.491,.51,.538),.773,.224)
 red=weave('枪缨 · 红',(.308,.022,.014),.531,.513)
 silk=weave('枪缨 · 散光',(.517,.041,.023),.468,.571)
 shaft=add('墙边 · 杨家枪')
 span(shaft,lo,hi)
 wheel('析木',shaft,(0,0,0),[(-1.227,.011),(-1.213,.016),(-.631,.018),(.07,.017),(.616,.015),(.692,.012)],wood,21)
 for c in [-1.201,-1.188,.614,.643,.665]:
  wheel('嵌铜箍',shaft,(0,0,0),[(c-.007,.0161),(c-.004,.019),(c+.003,.02),(c+.006,.017)],brass,23)
 blade=wheel('海棠头',shaft,(0,0,0),[(.669,.016),(.684,.027),(.727,.037),(.809,.031),(.949,.0003)],bright,4)
 blade.scale.x=.366;blade.data.polygons.foreach_set('use_smooth',np.zeros(len(blade.data.polygons),'?'))
 for i in (-1,1):tube('开脊',shaft,[(0,i*.026,.685),(0,i*.036,.729),(0,i*.031,.809),(0,0,.948)],.0018,brass,5)
 rng=random.Random(984)
 strands=[];radii=[];tint=[]
 for j in range(86):
  a=j*2.4;d=rng.uniform(.046,.077);e=rng.uniform(.439,.552)
  track=cubic([(.017*cos(a),.017*sin(a),.644),(.031*cos(a+.38),.042*sin(a+.137),.612),(.057*cos(a+.04),.063*sin(a+.05),.551),(d*cos(a-.146),d*sin(a-.226),e)],11)
  strands.append(track);radii.append(np.linspace(.0054,.0016,12));tint.append(int(j%5 in (0,2)))
 filaments('绒缨 · 红',shaft,strands,radii,tint,[red,silk],5)
 return shaft
def standin(heads,k,lo,hi):
 hip=heads[k].parent.parent
 pair=[obj for obj in hip.children if simple(obj)=='膝上']
 for j,leg in enumerate(sorted(pair,key=lambda o:o.location.x)):
  shin=next(o for o in leg.children if simple(o)=='胫')
  for_frames([leg,shin],lo,hi)
  for f in range(lo,hi+1):
   t=ease(f,lo,lo+18)
   w=1.-2*j
   ka(leg,'rotation_euler',(.17*w+.29*(1.-t),w*.096,-.126*w),f)
   ka(shin,'rotation_euler',(-.139-.253*(1.-t),.0,0),f)
def bench_key(f):
 a=ease(f,769,795);b=ease(f,788,811);c=ease(f,810,845)
 loc=Vector((-1.856+.327*a-.064*c,.782+.051*a-.046*b,1.002+.189*a+.046*b-.033*c))
 axis=Vector((1.,-.192+.089*a,.335-.439*a+.316*b-.29*c)).normalized()
 return loc,axis
def bench_shot(heads,bay,g):
 # Guo steps into the gap at left. Horizontal bar stays fixed to both hands. The seat acts as the face of a shield.
 plank=texture_wood('仓促提凳 · 旧榆',(.219,.092,.033))
 end=texture_wood('木榫 · 斜撑',(.108,.047,.022),2)
 nails=metal('锈',(.117,.054,.022),.483,.644)
 bench=add('郭家 · 提凳')
 span(bench,770,846)
 box('长凳面',bench,(0,.167,.004),(1.098,.062,.252),plank,.012)
 for sign in (1,-1):
  x=.405*sign
  box('凳腿',bench,(x,-.016,.0),(.068,.398,.15),end,.009)
  for a in [-1.,1.]:
   rod('木钉',bench,(x,.193,.067*a),(x,.204,.067*a),.009,nails,9)
  rod('三角支撑',bench,(x,.024,.0),(.297*sign,.145,.0),.028,end,8)
 # The underside of the seat points toward the brothers. The crossbar is locally +X.
 rod('凳横枨',bench,(-.417,0,0),(.417,0,0),.0201,end,14)
 grips=[gripkey(heads,2,j,'举凳 · 弓步',770,846,.0201)for j in range(2)]
 lance=long_spear(s,770,846)
 hold=gripkey(heads,3,1,'枪杆 · 提起',770,846)
 middle,_=actpalm(heads,3,0,770,846,'门口护持',dict(flex=(.393,.388,.565,.767),thumb=.39,spread=.739))
 def shift2(f):
  t=ease(f,771,796);l=ease(f,791,817)
  return (-1.974+.339*t+.04*l,.443+.039*t-.035*l,-.169+.149*t+.012*l)
 def shift3(f):
  t=ease(f,774,798);w=ease(f,796,826)
  return (-.961+.285*t-.117*w,1.006+.208*t+.154*w,.03*sin(t*pi)**2)
 shift_actor(heads,2,770,846,shift2);standin(heads,2,770,846)
 shift_actor(heads,3,770,846,shift3)
 for f in range(770,847):
  s.frame_set(f)
  loc,axis=bench_key(f)
  z=axis.cross(Vector((0,1.,.079))).normalized()
  y=z.cross(axis)
  move(bench,loc,f);krot(bench,Matrix([axis,y,z]).transposed().to_quaternion(),f)
  for j,r in enumerate(grips):
   rot=vectorrot(axis,(-.251 if not j else .3,-1.,-.272))
   clutched(r,f,g,loc+axis*(-.231 if j==0 else .231),rot,.0201)
  a=ease(f,770,793);b=ease(f,791,809);c=ease(f,818,846)
  x,y,z=shift3(f)
  loc=Vector((x-.266+.146*a-.044*b,y+.318+.087*a+.044*b,1.244+.179*b-.064*c))
  axis=Vector((-.188+.288*a-.407*b-.278*c,.046-.087*b,.964-.16*c)).normalized()
  rot=vectorrot(axis,(1.,-.37,.0))
  move(lance,loc,f);krot(lance,rot,f)
  clutched(hold,f,g,loc,rot)
  solve(middle,(x-.383+.148*a,y-.28-.113*a,1.112+.067*b),turn(93,22,212),f,g)

def replica(root,title,lo,hi,at,rot):
 clip=add(title,None,None,at);span(clip,lo,hi)
 def copyitems(o,p):
  for child in list(o.children):
   q=child.copy();q.animation_data_clear();s.collection.objects.link(q);q.parent=p
   copyitems(child,q)
 copyitems(root,clip);clip.rotation_euler=rot.to_euler()
 return clip
def promise(s,heads,bay,g):
 # Tie the pair of names on the wooden hilts to the same swords in the following two cuts.
 s.frame_set(2005)
 values=['绿鞘短剑','绿鞘短剑.001']
 for j,n in enumerate(values):
  replica(s.objects[n],['郭靖 · 席间','杨康 · 席间'][j],2127,2242,(-2.262,1.343+.213*j,.861),turn(0,90.,0))
 replica(s.objects[values[0]],'郭靖 · 举杯前',2243,2349,(-2.23,1.352,.861),turn(0.,90.,0))
 gift=replica(s.objects[values[1]],'问过孩子的名字 · 杨康',2243,2349,(-1.497,1.176,.927),turn(0,90.,0))
 # Guo leans into the same shot during his answer. The cut to the brother's toast then shows the exchange.
 shift_actor(heads,2,2243,2349,lambda f:(-2.068+.059*ease(f,2243,2266)-.041*ease(f,2273,2301),.623,-.435+.01*sin(f*.076)))
 grabs=[gripkey(heads,6,j,'护住 · 初次见面礼',2243,2349,.029 if not j else .021)for j in [0,1]]
 for f in range(2243,2350):
  s.frame_set(f)
  a=ease(f,2243,2274);b=ease(f,2283,2301);c=ease(f,2310,2348)
  # Hold horizontal as the name turns in the light. Keep the thumb clear of the guard.
  axis=Vector((.94,-.052-.119*a-.016*c,.021+.103*a-.081*b-.049*c)).normalized()
  p=Vector((-1.45-.081*a+.029*c,1.139-.139*a-.051*b+.066*c,.861+.071*a-.047*c+.011*b))
  orient=vectorrot(axis,(.007,-.351,.72))
  move(gift,p,f);krot(gift,orient,f)
  for j in [0,1]:
   rot=vectorrot(axis,(.379 if j else -.141,-.85,-.69))
   clutched(grabs[j],f,g,p+axis*(.244 if j else .021),rot,.021 if j else .029)

def bowl_line(f):
 t=ease(f,2443,2494)
 settle=ease(f,2497,2540)
 pause=ease(f,2549,2576);relief=ease(f,2615,2648)
 return Vector((-1.954-.122*t-.044*settle-.033*pause+.015*relief,.755+.011*t-.016*pause+.005*sin(f*.085),.891+.031*t-.032*settle+.037*pause-.034*relief+.0021*sin(f*.159)))
def breakfast(s,heads,bay,gaps):
 # Two bowls. Her hands take the weight before he lets go. The fourth cup visible in the earlier interior is kept separate.
 for name in ['陶碗.008','陶碗.009','陶碗.010']:delete_display(s.objects[name])
 dish,_=porridge()
 span(dish,2441,2649)
 second,_=porridge();second.location=(-2.133,1.351,.821)
 span(second,2441,2649)
 hold={}
 for k in [3,6]:
  for j in (0,1):
   end=2541 if k==3 else 2649
   rig=hold_ceramic(heads,k,j,2441,end,'持粥')
   hold[k,j]=rig
   if k==3 and j==0:
    for i in range(2):egg('沾米',rig[-1],(.069+(.009*i),-.03,.0585+i*.006),(.003,.00185,.0012),weave('白米',(.69,.559,.372),.483,.032),9)
 for f in range(2441,2650):
  s.frame_set(f)
  c=bowl_line(f)
  move(dish,c,f)
  a=ease(f,2454,2493);b=ease(f,2503,2535);d=ease(f,2534,2571)
  for k,j in hold:
   if k==3 and f>=2542:continue
   angle=35.+2.*sin(f*.143)+6.26*d
   yaw=(180.-angle if not j else 180.+angle) if k==3 else (-angle if not j else angle)
   side=1.-2*j
   rot=turn(z=yaw)
   pt=c+rot@Vector((-.184,0,.038))
   # Slight inward roll before release. Feet of both cups are at a consistent level.
   roll=.0
   if k==6:
    pt+=Vector((-.099,.014*side,-.096))*(1.-a)
    roll=(1.-a)*9.
   else:
    pt+=Vector((.151,-.079*side,-.148))*b
    roll=b*13.
   rot=turn(side*roll,.37*roll,yaw)
   solve(hold[k,j],pt,rot,f,gaps)
 # Between visits the red tassel and hem of Yang's outer coat remain visible on the wall.
 shaft=long_spear(s,2441,2986)
 shaft.location=(-.53,-.404,1.234)
 shaft.rotation_euler=turn(-5.,6.,9.).to_euler()

def tailor_coords(f):
 # The sleeve is on his left arm. Extend, let her measure, turn gently to stop the sewing.
 a=ease(f,2658,2707);b=ease(f,2735,2786);c=ease(f,2791,2827);d=ease(f,2830,2875)
 u=sin(f*.116)
 wrist=np.array([-1.909-.088*a-.061*b+.032*c+.077*d,.654-.076*a-.094*b+.041*c+.029*d,.781+.098*a+.033*b+.006*u+.057*c-.087*d])
 end=np.array([-1.606-.042*a-.063*b+.048*c+.033*d,.607-.06*a-.025*b+.032*c,.76+.103*a+.051*b+.009*u+.039*c-.081*d])
 return wrist,end

def basis_hand(axis,normal):
 x=Vector(axis).normalized();y=Vector(normal).cross(x).normalized();z=x.cross(y)
 return Matrix([x,y,z]).transposed().to_quaternion()
def measuring(s,heads,bay,gaps):
 delete_display(s.objects['量袖'])
 male=dict(flex=(.157,.273,.356,.427),spread=.717,thumb=.198)
 arm,left=actpalm(heads,3,0,2650,2875,'试衣',male)
 support,right=actpalm(heads,3,1,2650,2875,'试衣',dict(flex=(.221,.345,.477,.561),spread=.671,thumb=.375))
 hold1,a=actpalm(heads,6,0,2650,2875,'试衣',dict(flex=(.33,.45,1.318,1.619),spread=.683,thumb=.457))
 hold2,b=actpalm(heads,6,1,2650,2875,'试衣',dict(flex=(.61,.759,1.019,1.143),spread=.669,thumb=.411))
 tape=add('比齐 · 贴袖')
 span(tape,2650,2875)
 outer=weave('补衣 · 月白',(.164,.248,.328),.778,.425)
 light=weave('织尺线 · 油纸',(.663,.472,.264),.644,.179)
 dark=weave('细分寸线',(.084,.033,.017),.517,.141)
 royal=weave('蓝绢 · 新袖',(.029,.059,.129),.713,.379)
 def wrap(t,u,off=0):
  q=t*.294
  w=.054+.031*ease(q,.013,.186)+.007*ease(q,.159,.294)
  w+=.0024*sin(56.*q+.7*sin(6.28*u))+.0021*sin(32.*u-28.*q)+off
  return (q,w*cos(u*math.tau),w*sin(u*math.tau))
 ribbon('试衣 · 蓝布',tape,royal,wrap,41,50,.0021,True)
 for d in (.003,.032,.048,.935):
  ribbon('白线 · 翻袖',tape,outer,lambda t,u:wrap(d+t*.008,u,.002),4,50,.00084,True)
 # Compare the length of an already patched sleeve. Distances are in the plane of the sleeve.
 def on_top(t):
  x,y,z=wrap(t,.25,.016+.009*sin(pi*t));return Vector((x,y,z))
 def ruler(t,u):return tuple(on_top(t)+Vector((0,(u-.5)*.023,0)))
 ribbon('裁衣 · 麻尺',tape,light,ruler,36,5,.0012)
 for i in range(31):
  t=i/30.
  pt=on_top(t)+Vector((0.,.011,.0019))
  rod('分寸 · 墨线',tape,pt,pt+Vector((0,-.014 if i%5 else -.021,.0)),.00091 if i%5 else .00148,dark,5)
 def repair(t,u):return wrap(.441+t*.308,.104+u*.103,.0022)
 ribbon('同色暗补',tape,outer,repair,16,13,.0009)
 for i in range(7):
  a=(i+.17)/7.;b=(i+.77)/7.
  for x in (.071,.931):
   rod('一针',tape,repair(a,x),repair(b,x),.00094,light,5)
   rod('一线',tape,repair(x,a),repair(x,b),.00091,light,5)
 # Sleeve, seam, fingertips and ruler use the same forearm transform at every frame.
 for f in range(2650,2876):
  s.frame_set(f)
  wrist=Vector(tailor_coords(f)[0])
  lift=ease(f,2658,2702);drag=ease(f,2759,2811);r=ease(f,2827,2866)
  wp=basis_hand((-.82,.24,.21-.37*r),(-.081,-.703,-.632))
  mid=solve(arm,wrist,wp,f,gaps)
  axis=(mid-wrist).normalized()
  rot=basis_hand(axis,(.01,-.923,.732))
  move(tape,wrist,f);krot(tape,rot,f)
  start=wrist+rot@on_top(.086)
  end=wrist+rot@on_top(.38+.507*drag-.343*r)
  reach=ease(f,2657,2694)
  u=Vector((-.071,-.049,-.128))*(1.-reach)
  v=Vector((-.074,.097,-.134))*(1.-reach)
  p0=basis_hand((.65,-.803,-.209),(.21,.171,-.973))
  p1=basis_hand((.795,.392,-.276),(.062,-.34,-.742))
  goal=start-p0@Vector((.134,.021,.026))+v
  solve(hold1,goal,p0,f,gaps)
  goal=end-p1@Vector((.137,-.022,.038))+u+Vector((.0,-.021,.047))*r
  solve(hold2,goal,p1,f,gaps)
  # He brings up his other hand to stop her at the end of his line.
  catch=ease(f,2801,2834)
  pt=Vector((-1.783-.104*lift-.082*catch,.903-.135*lift-.089*catch,.648+.139*lift+.126*catch))
  solve(support,pt,turn(-137.,-12.,-141.+23*catch),f,gaps)

def departure(s,heads,bay,g):
 for n in ['接触掌_03_d12_1','接触掌_06_d12_0']:
  if n in s.objects:delete_display(s.objects[n])
 man,mp=actpalm(heads,3,1,3123,3240,'携手',dict(flex=(.264,.318,.431,.469),spread=.731,thumb=.164))
 wife,wp=actpalm(heads,6,0,3123,3240,'携手',dict(flex=(.206,.229,.241,.339),spread=.716,thumb=.208))
 palm_keys(mp,3,1,[('收指',dict(flex=(.504,.544,.599,.871),spread=.67,thumb=.461),[(3123,.31),(3177,.012),(3191,.11),(3205,.594),(3240,.371)])])
 palm_keys(wp,6,0,[('贴手',dict(flex=(.496,.587,.741,.777),spread=.621,thumb=.246),[(3123,.824),(3172,.09),(3190,.172),(3209,.763),(3240,.544)])])
 shaft=long_spear(s,3123,3240)
 grasp=gripkey(heads,3,0,'持枪 · 不回头',3123,3240)
 clothes,_=actpalm(heads,6,1,3123,3240,'收衣',dict(flex=(.288,.536,.776,.917),spread=.709,thumb=.352))
 patch=add('从家里带走 · 未缝完的衣服');span(patch,3123,3240)
 iron=weave('布包 · 靛青',(.021,.053,.104),.835,.321)
 dye=weave('靛青 · 旧袖口',(.123,.168,.217),.643,.235)
 textile=box('未缝完的衣裳',patch,(0.,.0,.0),(.266,.11,.229),iron,.051)
 for v in [-1,0,1]:
  def cloth(t,u):
   z=.118-.302*t+.033*u
   x=-.117+.214*u+.038*v+.034*t*t
   y=-.047-.01*v-.017*sin(11*u+.9*v+t*2.8)-.006*sin(28*u+2*t)
   return x,y,z
  ribbon('衣折 · 下垂',patch,iron,cloth,22,37,.0024)
  if v==1:
   ribbon('翻边 · 旧布',patch,dye,lambda t,u:cloth(.884+t*.031,u),7,38,.0021)
 for f in range(3123,3241):
  s.frame_set(f)
  p=ease(f,3133,3174);q=ease(f,3202,3240)
  wave=sin(.076*f)
  point=Vector((-.273+.116*p-.047*q,-.081-.073*p+.044*q,1.249+.038*p+.019*wave))
  offer=ease(f,3127,3160)
  receive=ease(f,3156,3190)
  loose=ease(f,3216,3240)
  squeeze=ease(f,3191,3204)
  a=Vector((-.871+.044*loose,-.033+.037*loose+.006*wave,1.112-.041*loose+.011*squeeze+.004*wave))
  left=Vector((-1.011,-.043,.958)).lerp(a+Vector((-.087,-.014,.026-.004*squeeze)),offer)
  right=Vector((-.457,-.04,.868)).lerp(a+Vector((.091,.008,-.027+.004*squeeze)),receive)
  left.z+=.029*sin(pi*offer)+.021*(offer-receive)
  left.y-=.016*sin(pi*offer)
  right.z+=.039*sin(pi*receive)
  solve(man,right,basis_hand((-.991,.018,.032+.16*(1.-receive)),(.012,-.133,.92)),f,g)
  solve(wife,left,basis_hand((.986,.104,-.031-.128*(1.-receive)),(.001,.111,-.986)),f,g)
  rot=vectorrot((.136-.171*p,.033-.091*q,1.),(-.71,.732,.061))
  move(shaft,point,f);krot(shaft,rot,f)
  clutched(grasp,f,g,point,rot)
  w=Vector((-1.362-.014*p,.011-.026*p,1.037+.061*p+.008*wave-.08*q))
  move(patch,w,f);krot(patch,turn(-9.+12*p,7.+12*p,-19.+8*q),f)
  solve(clothes,w+Vector((-.124,-.084,-.056)),turn(-71.,-21.,12.),f,g)
def second_table(s,heads,bay):
 for act in [promise,breakfast,measuring,departure]:
  g=[];act(s,heads,bay,g)
  print(act.__name__,max(g),flush=True)
 s.frame_set(1)
def workbasket(bay):
 basket=add('女红 · 留在桌上的活计',None,bay,(-2.139,1.498,.823));span(basket,2650,2986)
 cane=weave('旧篾篮',(.217,.108,.044),.738,.542)
 edge=weave('竹丝',(.302,.178,.072),.717,.315)
 azure=weave('新生衣 · 靛蓝',(.023,.058,.107),.811,.271)
 fire=weave('新生衣 · 翠边',(.199,.253,.211),.731,.32)
 thread=weave('线轱辘 · 赭',(.147,.049,.016),.643,.314)
 yellow=weave('线轱辘 · 姜黄',(.211,.113,.051),.718,.339)
 steel=metal('绣花针',(.488,.478,.442),.753,.152)
 wheel('编篮',basket,(0,0,0),[(0,.0001),(0,.086),(.008,.092),(.069,.127),(.081,.124),(.082,.12),(.021,.089),(.008,.001)],cane,49)
 for i in range(8):
  off=.01+i*.009
  rr=.091+off*.533-.009*ease(i,6,7)
  tube('挑起 · 篾丝',basket,[((rr+.0017*sin(j*.5*pi+i*pi))*cos(j*pi/60.),(rr+.0017*sin(j*.5*pi+i*pi))*sin(j*pi/60.),off) for j in range(121)],.0036,edge if i in (0,7) else cane,4)
 for i in range(30):
  a=math.tau*i/30.
  tube('竹经',basket,[((.092+.0049*j+.003*(-1)**j)*cos(a),(.092+.0049*j+.003*(-1)**j)*sin(a),.01+.009*j) for j in range(8)],.0026,edge if i%4 else cane,5)
 for i,x in enumerate((-.061,-.001,.056)):
  m=[azure,thread,yellow][i]
  z=.046+.004*cos(i)
  r=wheel('绣线 · 茧',basket,(x,.038,z),[(-.022,.001),(-.013,.021),(.033,.022),(.044,.018),(.051,.001)],m,14)
  spindle=wheel('线轴 · 竹芯',r,(0,0,.048),[(-.011,.006),(.013,.007),(.015,.003),(.013,.001)],edge,9)
  for j in range(4):
   wheel('缠线',r,(0,0,.013*j),[(-.003,.021),(.001,.0229),(.003,.022)],m,14)
 def fabric(t,u,h=0):
  fold=.0046*sin(11*t+6*u)+.002*sin(23*t+4*u)+.0038*sin(35*t-1.*u)
  top=.039+.057*ease(u,0,.239)+fold
  z=top-.013*ease(u,.224,.441)-.081*ease(u,.407,.646)
  return -.095+.172*t+.014*sin(4*u)+.047*u*u,-.028-.263*u+.006*cos(t*5+u),z+h
 def cloth(t,u,h=0):
  x,y,z=fabric(t,u)
  return x,y,.006+.5*(z+sqrt(z*z+.00017))+h
 ribbon('新衣 · 垂落',basket,azure,cloth,42,37,.0029)
 for u in (.833,.855,.931):
  ribbon('匀边',basket,fire,lambda t,d:cloth(t,u+.013*d,.0021),38,5,.0007)
 tube('未剪的线头',basket,[cloth(.238+.147*sin(8.36*t),.664+t*.264,.0022)for t in [j/40. for j in range(41)]],.00069,thread,4)
 rod('针',basket,(.003,.023,.076),(.018,.034,.121),.00091,steel,5)

def reprise(heads):
 # Eased reaction before the next speaker. Each actor preserves independent speech, blink and eye target.
 colors=[
 (3,1,86,.34,.19,.016,.18),(3,152,230,.692,.91,-.19,.361),(2,87,151,.131,.737,.042,.512),
 (7,231,363,-.183,.085,.51,.37),(2,364,445,.493,.427,-.11,.331),
 (7,446,546,.281,.291,.036,.317),(6,597,658,-.391,.886,.008,.917),
 (3,659,769,-.329,.324,.776,.419),(7,659,769,-.069,.292,.533,.441),
 (3,1092,1191,.76,.66,-.208,.295),(7,1192,1282,-.226,.517,.605,.63),
 (7,1367,1459,.524,.391,-.071,.183),(6,1367,1459,.441,.432,-.165,.542),(3,1367,1459,.925,.976,-.224,.508),
 (2,1460,1578,.921,.534,-.164,.061),(6,1460,1578,.531,.337,-.196,.128),
 (3,1579,1700,.686,.39,-.142,.054),(7,1701,1818,.306,.411,.017,.064),
 (2,1819,1956,-.417,.167,.394,.246),(7,2048,2126,.488,.265,-.11,.087),
 (3,2127,2242,.753,.56,-.104,.144),(6,2243,2349,.648,.694,-.165,.195),
 (2,2350,2440,.791,.498,-.092,.115),(3,2350,2440,.932,.517,-.208,.118),
 (3,2441,2541,.547,.457,-.142,.089),(6,2542,2649,-.126,.282,.33,.069),
 (3,2650,2755,.547,.318,-.159,.107),(6,2756,2875,.524,.216,-.175,.101),
 (3,2876,2986,.792,.442,-.18,.197),(6,2876,2986,.656,.494,-.195,.111),
 (6,2987,3048,-.297,.791,.384,.932),(3,3049,3122,-.267,.463,.62,.67),
 (6,3123,3240,-.558,.516,.591,.73),(3,3123,3240,.098,.375,.446,.409)]
 for k,lo,hi,wish,raised,winced,alert in colors:
  face=next(o for o in heads[k].children if o.get('portrait'))
  keys=face.data.shape_keys.key_blocks
  keys['蹙眉'].slider_min=-.36
  for f in range(lo,hi+1):
   u=(f-lo)/(hi-lo);swing=sin(pi*u)**1.2
   t=.463+.537*swing
   if lo==1367 and k==6:t=ease(f,1395,1443)
   if lo==152:t=.68+.321*sin(pi*u*1.83+.41)
   if lo==1192:t=.392+.608*ease(f,1196,1212)
   if lo==2243:t=.69+.301*sin(u*5.17+.112)
   sm=wish*t
   for n,v in [('意会',sm*.92),('嘴角',sm*.27),('展颜',max(.0,sm*.48)),('眉峰',raised*(t*.76+.214)),('蹙眉',winced*t),('警觉',alert*t)]:
    ch=keys[n];ka(ch,'value',v,f)

def stage_players(s,heads,bay):
 gaps=[]
 clink(heads,gaps);warm_table(heads,bay)
 consult(heads,gaps)
 print('诊脉',max(gaps),flush=True);gaps.clear()
 hush(heads,gaps);print('示静',max(gaps),flush=True);gaps.clear()
 knockdown(heads,bay);dagger_act(heads,bay,gaps)
 print('夺刀',max(gaps),flush=True);gaps.clear()
 bench_shot(heads,bay,gaps)
 print('举凳',max(gaps),flush=True);gaps.clear()
 reprise(heads)
 if 'second_table'in globals():second_table(s,heads,bay)

def special(s,pl):
 assert pl=='home'
 s.frame_set(1);heads=bust(s)
 improve_fur(s)
 bay,woods=beam_room(s,heads)
 outside(bay,heads,woods);have_supper(bay,woods);bedding(heads,bay,woods);workbasket(bay)
 if 'stage_players' in globals():stage_players(s,heads,bay)
 s.frame_set(1)
def stage_hero(s,pl):special(s,pl)

def makeup(face,k):
 hair(face,k);garment(face,k);shortcoat(face,k);groom(face,k);pile(face,k);swan(face,k);cover(face,k);helm(face,k);coat_metal(face,k)
def device():
 prefs=bpy.context.preferences.addons['cycles'].preferences
 prefs.compute_device_type='OPTIX';prefs.get_devices()
 assert any(d.type=='OPTIX' for d in prefs.devices)
 for d in prefs.devices:d.use=d.type=='OPTIX'
def try_look(pl,actors,frames):
 global s
 s,base,filename,record=opening(pl)
 device();s.frame_set(1)
 for obj in list(s.objects):
  k=int(obj.get('portrait','0'))
  if k in actors:makeup(obj,k)
 animateSpeech(s,record,actors)
 if 'special'in globals():special(s,pl)
 bpy.context.view_layer.update()
 d=V/'retake'/Path(__file__).stem/pl;d.mkdir(exist_ok=True,parents=True)
 batch_mesh(s);s.render.use_persistent_data=True
 s.cycles.samples=int(os.getenv('PP','10'));s.render.resolution_percentage=int(os.getenv('PT','86'))
 for n in frames:
  s.frame_set(n);p=d/('%04d.jpg'%n)
  s.render.filepath=str(p);s.render.use_overwrite=True;t=time.time()
  bpy.ops.render.render(write_still=True)
  print(p.name,round(time.time()-t,2),flush=True)
if __name__=='__main__':
 for arg in sys.argv[sys.argv.index('--')+1:]:
  pl,actors,frames=arg.split('.')
  try_look(pl,list(map(int,actors.split(','))),list(map(int,frames.split(','))))

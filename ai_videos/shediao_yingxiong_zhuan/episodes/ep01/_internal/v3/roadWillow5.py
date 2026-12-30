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
 if '迫下马'in shell.name:hint=inv.to_quaternion()@Vector((-.649 if not j else .446,-.441,-.683))
 if '拦截' in shell.name:hint=inv.to_quaternion()@Vector((.473,.176 if not j else -.934,-1.12))
 if '护后' in shell.name:hint=inv.to_quaternion()@Vector((.932,.834,-.551))
 if '折柳' in shell.name:hint=inv.to_quaternion()@Vector((.931,-.791,-.799))
 if '柳下' in shell.name:hint=inv.to_quaternion()@Vector((-.876,.737 if not j else -.806,-.652))
 if '指路' in shell.name:hint=inv.to_quaternion()@Vector((.449,.422,.537))
 if '挥断' in shell.name:hint=inv.to_quaternion()@Vector((-.556 if not j else .653,-.468,-.339))
 if '缰' in shell.name:hint=inv.to_quaternion()@Vector((-.423,.941 if not j else -.837,-.756))
 if '上马' in shell.name:hint=inv.to_quaternion()@Vector((-.545 if k==3 else .676,-.517,-.524 if k==3 else -.495))
 if '护腰' in shell.name:hint=inv.to_quaternion()@Vector((-.317,.836 if not j else -.887,-.615))
 if '拽缰' in shell.name:hint=inv.to_quaternion()@Vector((.562,.84 if not j else -.819,-.762))
 if '刺挑' in shell.name:hint=inv.to_quaternion()@Vector((-.738,-.868,-.498))
 if '向林' in shell.name:hint=inv.to_quaternion()@Vector((-.727,-.513,-.619))
 if '回首' in shell.name:hint=inv.to_quaternion()@Vector((-.765,-.763,-.662))
 if '弯弓' in shell.name:hint=inv.to_quaternion()@Vector((-.561,.682 if j else -.751,.272 if j else -.528))
 if '接人' in shell.name:hint=inv.to_quaternion()@Vector((-.712,-.946 if j else .937,-.741))
 if '勒马'in shell.name:hint=Vector((.794 if not j else -.86,.231,-.748))
 if '劝行'in shell.name:hint=inv.to_quaternion()@Vector((-.223,-.744,-.922))
 if '引马'in shell.name:hint=inv.to_quaternion()@Vector((.641 if j==0 else -.667,.274,-.619))
 if '拢袍'in shell.name:hint=inv.to_quaternion()@Vector((.395 if j==0 else -.793,.229,-.781))
 if '牵绳'in shell.name:hint=inv.to_quaternion()@Vector((-.663,-.61,.462))
 if '急坠'in shell.name:hint=inv.to_quaternion()@Vector((.461 if j==0 else -.817,-.449,-.849))
 if '向肩'in shell.name:hint=inv.to_quaternion()@Vector((.057,.598 if not j else -.85,-.793))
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

def for_frames(objects,a,b):
 for edge in (a-1,b+1):
  if edge<1 or edge>s.frame_end:continue
  s.frame_set(edge)
  for q in objects:
   for chan in ('location','rotation_euler','scale'):ka(q,chan,getattr(q,chan).copy(),edge)

def actpalm(heads,k,j,lo,hi,name,values,flat=False):
 holder=add('接触掌_%02d_%s_%d'%(k,name,j))
 obj=native_palm(holder,k,j,(0,0,0),values)
 rig=setup(heads,k,j,holder,lo,hi)
 sleeve_palm(rig[5],holder,k,lo,hi,flat)
 return rig,obj
def turn(x=0,y=0,z=0):
 return Euler(tuple(map(radians,(x,y,z))),'XYZ').to_quaternion()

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

def basis_hand(axis,normal):
 x=Vector(axis).normalized();y=Vector(normal).cross(x).normalized();z=x.cross(y)
 return Matrix([x,y,z]).transposed().to_quaternion()

def motivation(heads,colors):
 for k,lo,hi,wish,raised,winced,alert in colors:
  face=next(o for o in heads[k].children if o.get('portrait'))
  keys=face.data.shape_keys.key_blocks
  keys['蹙眉'].slider_min=-.36
  for f in range(lo,hi+1):
   u=(f-lo)/(hi-lo);swing=sin(pi*u)**1.2
   t=.463+.537*swing
   sm=wish*t
   for n,v in [('意会',sm*.92),('嘴角',sm*.27),('展颜',max(.0,sm*.48)),('眉峰',raised*(t*.76+.214)),('蹙眉',winced*t),('警觉',alert*t)]:
    ch=keys[n];ka(ch,'value',v,f)

def clean_old(k,j,ids):
 for sid in ids.split():
  q=s.objects.get('接触掌_%02d_%s_%d'%(k,sid,j))
  if q:delete_display(q)
def clean_wrist(k,ids):
 for j in (0,1):clean_old(k,j,ids)
def mark(k):
 return s.objects['演员%02d'%k]
def basis(q):return q.matrix_world.to_quaternion()
def shoulder(g):
 return g[3].matrix_world.to_translation()
def rigfit(p,q,limit=.584):
 u=shoulder(q)
 d=p-u
 return u+d.normalized()*min(d.length,limit)
def checklogs(tag,g):
 top=max(g)if g else (0,)
 print('关节',tag,top,'超出',sum(t[0]>.001 for t in g),flush=True)
def naval(h,k,lo,hi):
 torso=h[k].parent
 close=next(x for x in torso.children if simple(x)=='交领袍')
 coat=swatch('交领 · 续袍',close,1.028)
 trim=swatch('衣摆 · 收线',close,.742)
 lower=add('宽袍 · 月份渐长',None,torso)
 span(lower,lo,hi)
 def fit(t,u,off=.0):
  yaw=pi*(u-.5)*1.155;st=sin(yaw);ct=cos(yaw)
  z=.181-.491*t-.046*ct*t
  r=.172+.137*t*t+.014*sin(pi*t)
  v=.151+.129*sin(2.213*t)**1.49+.039*t*t
  fl=.0091*t*sin(16*yaw-3*t)+.005*sin(14*t+3*yaw)*t+.002*sin(36*yaw+t)
  return st*(r+fl+off),-.013-ct*(v+fl+off),z+.005*t*sin(26*yaw)
 ribbon('袍身 · 有孕',lower,coat,fit,50,82,.0027)
 for a in (.059,.953):
  ribbon('裙缘 · 走线',lower,trim,lambda t,u:fit(t,a+.012*u,.0028),47,6,.0015)
 r=swatch('宽腰封',close,.372)
 def ribbon_top(t,u,off=0):
  a=2.*pi*u;z=.158+.071*t+.009*sin(a+.277)+.006*sin(2.*pi*t+a)
  return (.186+off)*sin(a),-.014-(.169+off)*cos(a),z
 ribbon('宽腰封 · 衣带上移',lower,r,ribbon_top,13,88,.0013,True)
 for q in (.121,.871):
  ribbon('腰线 · 移到腹上',lower,trim,lambda t,u:ribbon_top(q+.041*t,u,.002),3,77,.0015,True)
 return lower
def common_road(h):
 improve_fur(s)
 for k in [6,5]:
  if k in h:
   face=next(o for o in h[k].children if o.get('portrait'))
   for name in ('展颜','意会','嘴角'):face.data.shape_keys.key_blocks[name].slider_min=-.991
def plain_spear(lo,hi):
 p=add('牛家村夺来 · 素矛')
 span(p,lo,hi)
 timber=texture_wood('矛杆 · 榆木',(.139,.059,.027),2)
 iron=metal('素矛 · 一线白',(.326,.357,.432),.744,.312)
 dark=metal('制式铁箍',(.084,.091,.117),.652,.341)
 twist=weave('皮条 · 握柄',(.086,.041,.027),.571,.162)
 wheel('铁木长柄',p,(0,0,0),[(-.637,.009),(-.617,.0175),(.035,.017),(.941,.0148),(1.121,.0142)],timber,19)
 for a,r in [(-.616,.0185),(.937,.0158),(1.064,.0164),(1.106,.019)]:
  wheel('固箍',p,(0,0,0),[(a-.017,r-.0009),(a-.013,r+.001),(a+.013,r+.001),(a+.019,r-.0009)],dark,21)
 for j in range(17):
  z=1.064-.006*j
  tube('缠 · 黑麻绳',p,[(.0151*cos(a*pi/7),.0151*sin(a*pi/7),z-.006*a/14)for a in range(15)],.0034,twist,4)
 blade=wheel('矛锋',p,(0,0,0),[(1.097,.017),(1.128,.021),(1.168,.038),(1.241,.023),(1.332,.0009)],iron,4);blade.scale.y=.28
 blade.data.polygons.foreach_set('use_smooth',np.zeros(len(blade.data.polygons),'?'))
 for j in (-1,1):
  tube('矛锋 · 刃口',p,[(j*.0168,0,1.097),(j*.021,0,1.128),(j*.038,0,1.168),(j*.023,0,1.241),(j*.00016,0,1.332)],.00112,iron,5)
 return p
def block(h,sid,lo,hi):
 old='矛'if lo==1 else '矛.001'
 delete_display(s.objects[old])
 clean_wrist(3,sid)
 shaft=plain_spear(lo,hi)
 grips=[gripkey(h,3,j,'拦截 · 破围',lo,hi)for j in [0,1]]
 g=[]
 for f in range(lo,hi+1):
  s.frame_set(f)
  t=f-lo;v=ease(t,4,14);snap=ease(t,14,22);back=ease(t,23,43);swivel=ease(t,31,52)
  z=1.071+.135*v+.055*snap-.116*back
  if lo==1:
   mid=Vector((.04+.247*v-.123*back,-.795+.113*v+.071*snap-.101*back,z))
   d=Vector((.808-.149*swivel,.243+.299*v+.177*back,.064-.172*v-.103*snap-.121*back)).normalized()
  else:
   mid=Vector((-.81+.204*v+.083*snap-.251*back,-.213-.053*v+.014*back,z+.049))
   d=Vector((.841,.109-.113*v+.14*back,.077-.161*v-.158*snap-.114*back)).normalized()
  torso=h[3].parent.matrix_world@Vector((0.,0.,.314))
  normal=Vector((d.y,-d.x,0.)).normalized()
  mid+=normal*max(.0,.283-normal.dot(mid-torso))
  rot=vectorrot(d,(.012,-.874,.164))
  move(shaft,mid,f);krot(shaft,rot,f)
  for j in range(2):
   hand=mid+d*((-.159 if j else .172)+.041*(1-v+back))
   rot=vectorrot(d,(-.483,.93 if not j else -.82,-.374 if not j else .071))
   clutched(grips[j],f,g,hand,rot)
 checklogs(sid,g)

def play_road(h):
 motivation(h,[(3,1,53,-.57,-.16,.912,.714),(6,1,53,-.301,.566,.702,.887),
 (6,54,135,-.409,.431,.614,.49),(3,54,135,-.491,.382,.961,.489),
 (6,136,221,-.307,.651,.596,.612),(3,136,221,-.315,.394,.64,.464),
 (3,222,295,-.77,-.071,.89,.03),(6,222,295,-.515,.153,.863,.41),
 (6,296,396,-.672,.514,.83,.326),(3,296,396,-.539,.146,.826,.387),
 (3,397,511,-.56,.139,.831,.603),(6,397,511,-.46,.271,.749,.341),
 (6,512,614,-.72,.72,.62,.411),(3,512,614,-.56,.212,.587,.194),
 (3,615,686,-.41,.468,.672,.579),(6,615,686,-.617,.578,.884,.31),
 (5,754,820,-.47,.166,.926,.698),(3,821,875,-.388,.14,.873,.713),
 (5,821,875,-.24,.612,.647,.746),(3,876,939,-.424,.282,.718,.601),(5,876,939,-.372,.651,.436,.392),
 (3,940,1009,-.469,.14,.705,.419),(3,1010,1093,-.656,.471,.847,.679),
 (5,1094,1175,-.48,.429,.691,.682),(3,1176,1228,-.383,.337,.791,.724),
 (3,1229,1310,-.449,.464,.681,.543),(3,1311,1363,-.857,.116,.929,-.183),
 (5,1311,1363,-.438,.73,.512,.83),(3,1364,1417,-.721,.317,.886,.813),
 (3,1418,1532,-.523,-.141,.657,-.492),(5,1418,1532,-.679,.51,.79,.84)])

def lovers(h):
 clean_wrist(3,'e02 e03 e04 e05 e06 e07 e08')
 clean_wrist(6,'e02 e03 e04 e05 e06 e07 e08')
 # She gains half a step while turning to show him which way they went.
 base=mark(6)
 for f in range(100,222):
  s.frame_set(f)
  yieldto=ease(f,112,164)-ease(f,176,219)
  move(base,base.location.copy()+Vector((.157,-.045,.008))*yieldto,f)
 # A small step by both actors, then a still moment before the two paths divide.
 for k in (3,6):
  base=mark(k)
  for f in range(512,615):
   s.frame_set(f)
   extra=ease(f,526,559)-ease(f,589,614)
   dv=Vector((-.026,-.009,-.008)if k==3 else (.025,.013,.0))
   move(base,base.location.copy()+extra*dv,f)
 # Left hand does the pointing, right hand keeps the pole arm on the far side of the frame.
 longhand=gripkey(h,3,1,'护后 · 留矛',54,753)
 spear=plain_spear(54,753)
 open1=dict(flex=(.13,.218,.291,.418),spread=.838,thumb=.227)
 shut1=dict(flex=(.517,.643,.983,1.162),spread=.553,thumb=.716)
 seize=dict(flex=(.938,1.501,1.802,1.835),spread=.716,thumb=.784)
 point=dict(flex=(.049,1.75,1.965,2.071),spread=.757,thumb=.531)
 shelter,palm=actpalm(h,3,0,54,686,'折柳 · 托住',open1)
 hold,hand=actpalm(h,6,1,54,686,'柳下 · 揪衣襟',open1)
 call,ask=actpalm(h,6,0,54,686,'柳下 · 回去',open1)
 palm_keys(palm,3,0,[('轻握',shut1,[(54,.48),(69,.08),(94,.622),(151,.161),(226,.436),(394,.462),(441,.77),(507,.39),(556,.081),(598,.497),(615,.094),(686,.11)]),('指路',point,[(614,.0),(624,.722),(643,.96),(668,.883),(685,.036)])])
 palm_keys(hand,6,1,[('抓住',seize,[(54,.08),(72,.16),(93,.416),(135,.16),(153,.0),(194,.0),(212,.131),(273,.436),(331,.612),(405,.623),(426,.246),(457,.027),(527,.221),(569,.141),(605,.288),(616,.171),(635,.14),(651,.058),(686,.313)]),('左岔道',point,[(133,0.),(151,.399),(167,.942),(195,.841),(221,.041),(227,.0)])])
 palm_keys(ask,6,0,[('搂住',shut1,[(54,.39),(76,.143),(100,.516),(129,.283),(150,.011),(199,.019),(238,.529),(319,.479),(368,.796),(409,.613),(458,.782),(534,.417),(593,.669),(658,.42),(686,.23)])])
 gap=[];gap2=[];centers=[]
 for f in range(54,754):
  s.frame_set(f)
  # The lower ferule clears the ground. Return the spear to an underarm running hold as he accelerates.
  a=ease(f,623,712);b=ease(f,679,705);running=ease(f,710,740)
  u=sin(f*.084);v=sin(f*.422)
  root=mark(3).matrix_world.to_translation()
  ori=shoulder(longhand)
  aim=Vector((-.105+.062*u,.087+.032*u,1.)).normalized().lerp(Vector((.862,.458,.181+.081*v)),b).normalized()
  grasp=ori+Vector((-.016+.205*a,.172-.381*b,-.382+.028*u+.039*running*v))
  rotate=vectorrot(aim,(.774-.583*a,-.421+.835*b,.296-.521*b))
  # Grip 132 mm above mid point. Keep point away from the other actor.
  move(spear,grasp-aim*.176,f);krot(spear,rotate,f)
  clutched(longhand,f,gap2,grasp,rotate)
  if f>=687:continue
  one=shoulder(shelter);two=shoulder(hold);three=shoulder(call)
  far=Vector((.0,-.243,-.132))+root
  arm=Vector((-.106,-.049,-.196))
  handright=Vector((-.196,-.121,-.384))
  a6=mark(6).matrix_world.to_translation()
  if f<136:
   a=ease(f,54,76);b=ease(f,93,133)
   p0=one+Vector((-.113,-.03,-.449))
   p=p0.lerp(two+Vector((.049,-.101,.063)),a*(1.-b*.889))
   r=basis_hand((-.731,.319,-.204),(.131,.873,-.072))
   y=two+Vector((.16,-.115,-.293))
   # Both hands meet below the collarbone and then separate enough to see her eyes.
   collar=h[3].parent.matrix_world@Vector((.058,-.214,.28+.016*u))
   w=y.lerp((one+Vector((-.184,0.,-.091))).lerp(collar+Vector((-.123,-.036,-.024)),ease(f,87,109)),a)
   v=basis_hand((.828,.339,.135),(.0,1.,-.12))
   e=three+Vector((.16,.121,-.278))
   q=e.lerp(ori+Vector((-.088,.065,-.074)),a-.273*b)
   z=basis_hand((.926,-.043,.192),(.029,-.729,.243))
  elif f<296:
   a=ease(f,137,165);b=ease(f,188,221)
   pierce=ease(f,220,262)
   p=one+Vector((-.096,-.127,-.51+.026*u))
   r=basis_hand((-.124,.132,-.957),(-.121,.796,-.056))
   collar=h[3].parent.matrix_world@Vector((.058,-.214,.28+.016*u+.046*pierce))
   w=collar+Vector((-.123+.025*ease(f,182,212),-.036,-.023))
   v=basis_hand((.652,.282,.407),(.142,.878,-.398))
   q=(three+Vector((.219,.078,-.306))).lerp(three+Vector((-.482,-.043,.128+.021*u)),a-b)
   z=basis_hand((.828,.129,.243),(-.031,-.823,.12)).slerp(basis_hand((-.93,-.052,.115),(-.036,.097,-.911)),a-b)
   if f<222:
    gesture=ease(f,136,162)-ease(f,190,219)
    q0=three+Vector((.219,.078,-.306))
    q=q0.lerp(collar+Vector((-.058,.071,-.039)),gesture)
    z=basis_hand((.828,.129,.243),(-.031,-.823,.12)).slerp(basis_hand((.751,-.517,.121),(.021,-.631,-.612)),gesture)
    w=w.lerp(two+Vector((-.468,-.186,.12+.024*u)),gesture)
    w.y-=.226*sin(pi*gesture)
    v=v.slerp(basis_hand((-.938,-.052,.118),(.017,-.042,-.933)),gesture)
  elif f<397:
   a=ease(f,295,324);b=ease(f,344,392)
   elbow=Vector((.041,-.626,1.046+.021*u))
   p=Vector((.073-.124*a,-.686,1.022+.216*a-.042*b))
   r=basis_hand((-.119,.025,-.872),(-.086,.927,-.07))
   w=(two+Vector((.281,-.012,-.059))).lerp(p+Vector((-.133,-.014,.064)),.48+.52*a)
   v=basis_hand((.841,.073,-.314),(.075,.126,-.82))
   q=elbow+Vector((-.146,.154,-.029-.046*b))
   z=basis_hand((.771,-.391,.171),(.22,-.045,.912))
  elif f<512:
   a=ease(f,396,427);b=ease(f,427,483);c=ease(f,485,512)
   mid=Vector((-.116-.058*b,-.634-.031*a,1.068+.174*a-.084*b-.071*c+.009*u))
   p=mid+Vector((.074,-.011,.011+.079*(1.-a)))
   r=basis_hand((-.934,-.028,-.147+.099*c),(.013,.158,-.892))
   w=mid+Vector((-.084,.011,-.032))
   v=basis_hand((.894,.077,.142),(.053,-.276,.87))
   q=three+Vector((.193,-.061,-.292+.191*b))
   z=basis_hand((-.12,-.316,.739),(-.773,-.249,-.036))
  elif f<615:
   a=ease(f,512,533);b=ease(f,535,565);c=ease(f,574,605)
   mid=Vector((-.115-.041*b+.019*c,-.612-.019*b,1.065-.059*a+.013*b+.022*c+.004*u))
   p=mid+Vector((.079,.0,-.023))
   r=basis_hand((-.922,.042,-.021),(.007,-.169,.922))
   w=mid+Vector((-.083,-.013,.023+.012*(1.-b)))
   v=basis_hand((.956,.087,.029),(.006,.155,-.937))
   q=three+Vector((.177,-.076,-.176+.061*b))
   z=basis_hand((-.17,-.491,.727),(-.895,-.21,-.351))
  else:
   a=ease(f,615,639);b=ease(f,638,669);c=ease(f,647,685)
   p1=Vector((-.05,-.627,1.021))
   p2=one+Vector((-.465,.115,.096+.061*u))
   p=p1.lerp(p2,a).lerp(one+Vector((-.193,.064,-.391)),c)
   r=basis_hand((-.784,.013,.021),(-.064,.027,.938)).slerp(basis_hand((-.931,.449,.238),(.076,.033,-.97)),a).slerp(basis_hand((-.414,.106,-.731),(.012,.739,.05)),c)
   w=(p1+Vector((-.159,-.017,.05))).lerp(two+Vector((.514,-.09,.032-.191*b)),a)
   v=basis_hand((.849,.197,.095),(.079,-.21,.91))
   q=three+Vector((.218+.111*b,-.042,-.214-.121*b))
   z=basis_hand((.662,-.37,.132),(-.271,-.823,-.045))
  for rig,key,vect in [(shelter,p,r),(hold,w,v),(call,q,z)]:
   solve(rig,rigfit(key,rig,.563) if (rig is hold or rig is call) and f<222 else key,vect,f,gap)
  centers.append([f,*p,*w])
 checklogs('折柳 · 素矛',gap2);checklogs('折柳 · 握手',gap)
 if max(gap)[0]>.001:
  for a,b in [(54,135),(136,295),(296,396),(397,511),(512,614),(615,686)]:
   print('校位',a,b,[(k,j,round(max(t[0]for t in gap if a<=t[1]<=b and (t[2],t[3])==(k,j)),3))for k,j in [(3,0),(6,0),(6,1)]],flush=True)

def close_belts(h,actors):
 for k in actors:
  b=h[k].parent
  for stash in b.children:
   if simple(stash)=='束带':delete_display(stash)
  if k==8:continue
  tint=(.029,.063,.094)if k==3 else (.039,.079,.109) if k==5 else (.089,.149,.166)
  cloth=weave('束带 · 活结'+str(k),tint,.763,.467)
  trim=weave('结头绣线'+str(k),tuple(.041+.717*c for c in tint),.79,.37)
  brass=metal('扣针 · 黄铜',(.297,.147,.056),.42,.32)
  q=add('绦带 · 系结',None,b,(-.153,-.108,.083))
  q.rotation_euler.z=-.815
  for i in [-1,1]:
   egg('结耳',q,(.017*i,-.019,.016*i),(.029,.021,.022),cloth,18)
   def tail(t,u,off=0):
    l=.107 if i==-1 else .161
    return (.038*t+.016*t*t+.007*sin(7*t))*i+(u-.5)*.036,-.014-.101*t+.019*sin(5*t)-off,-l*t+.008*u
   ribbon('布绦',q,cloth,tail,23,7,.0028)
   for x in (.053,.912):ribbon('结线',q,trim,lambda t,u:tail(t,x+.035*u,.0027),24,4,.0013)
  egg('结眼',q,(0,-.023,.0),(.012,.024,.014),brass,12)
  tube('锁眼',q,[(.024*cos(i*pi/15),-.038,.019*sin(i*pi/15))for i in range(31)],.004,trim,6)
def tipping(h,k,a,b,fn):
 head=h[k]
 for f in range(a,b+1):
  s.frame_set(f)
  x,y,z=fn(f)
  if abs(x)+abs(y)+abs(z)<1.e-8:continue
  rot=head.rotation_euler.copy()
  rot.x+=x;rot.y+=y;rot.z+=z
  ka(head,'rotation_euler',rot,f)
def dislodged(h):
 for sid,lo,hi,name in [('e01',1,53,'军士腰刀'),('e11',821,875,'军士腰刀.001')]:
  # The sword turns once in flight, glances off the path and lies on its side.
  blade=s.objects[name];start=lo+15;s.frame_set(start)
  pos0=blade.matrix_world.translation
  q0=basis(blade)
  free,palm=actpalm(h,10,1,start+1,hi,'脱刀 · 空掌',dict(flex=(.393,.281,.348,.522),thumb=.254,spread=.932))
  old=s.objects['接触掌_10_'+sid+'_1'];hide_between(s,old,start+1,hi)
  palm_keys(palm,10,1,[('掌松',dict(flex=(2.1,2.3,2.5,2.75),thumb=.67,spread=.673),[(start+1,.52),(start+5,.0),(hi,.068)])])
  g=[]
  for f in range(start+1,hi+1):
   s.frame_set(f)
   flight=min(1.,(f-start)/15.)
   rebound=sin(pi*min(1.,max(0.,(f-start-15)/5.)))
   slide=ease(f,start+15,start+24)
   dest=Vector((1.503 if sid=='e01'else .633,-.811 if sid=='e01'else -.983,.032))
   point=pos0.lerp(dest,flight)+Vector((.158*slide,-.021*slide,flight*(1.-flight)*1.793+.061*rebound))
   qf=vectorrot((.891,-.314,.004),(.03,.795,.029))
   q=q0.slerp(qf,flight)@turn(.0,.0,266.*(1.-flight))
   axis=q@Vector((0,0,1))
   point.z=max(point.z,.034-.812*axis.z)
   move(blade,point,f);krot(blade,q,f)
   shoulderpt=shoulder(free)
   u=ease(f,start+1,start+11)
   target=pos0.lerp(shoulderpt+Vector((-.294+.316*slide,-.129,.283-.256*slide)),u)
   solve(free,rigfit(target,free,.581),basis_hand((-.531,.037,.587-.736*slide),(.111,-.913,.047)),f,g)
  checklogs('脱刀 · '+sid,g)

def drama_road(h):
 close_belts(h,(3,5,6))
 tipping(h,6,54,135,lambda f:(-.174+.084*ease(f,97,131),.024,.543*(1.-ease(f,81,124))))
 # Match her hand to his forearm in the reverse. He looks at her, then at the torch lights.
 tipping(h,3,222,295,lambda f:(.058*ease(f,245,273),.045,-.044))
 tipping(h,3,397,511,lambda f:(-.039,.012,-.047+.264*ease(f,455,495)))
 dislodged(h)

def tether(n,p,mat,r):
 return wheel(n,p,(0,0,0),[(-.001,r),(.001,r),(.998,r),(1.001,r)],mat,8)
def along(o,f,a,b):
 v=b-a
 move(o,a,f)
 q=Vector((0.,0.,1.)).rotation_difference(v.normalized())
 krot(o,q,f);ka(o,'scale',(1.,1.,max(.001,v.length)),f)
def brood(k):return s.objects[['坐骑','坐骑.001'][k]]
def oldrein():
 for p in list(s.objects):
  if simple(p)in ['缰尾','革索','缰绳','牵绳','牵绳段']:delete_display(p)
def equip_horse(horse,black=False,seed=61):
 # A head-and-neck pivot at the base of the neck carries cheek straps, ears and bit rings.
 pivot=Vector((0,-.456,1.211))
 root=add('项背 · 随步点首',None,horse,pivot)
 head=add('口衔 · 鬃毛',None,root,-pivot)
 tail=add('尾根 · 随步',None,horse,(0,.776,1.313))
 tailhair=add('尾毛',None,tail,(0,-.776,-1.313))
 a=0
 for o in list(horse.children):
  n=simple(o)
  if n in ['马头','鼻孔','竖耳','耳窦','络头','眼神光','颊肌','马唇','马眼','马眼睑','马颈','鬃毛']:
   o.parent=head
  if n=='马尾':o.parent=tailhair
  if n=='铜环':
   if o.type=='CURVE':
    arr=[tuple(l.co)for k in o.data.splines for l in list(k.bezier_points)+list(k.points)]
    if arr and np.mean([v[1]for v in arr])<-.906:o.parent=head
  if n in ('马身','马颈','马头','马腿','颊肌'):
   base=swatch('马皮 · 顺毛',o,1.13)
   bs=base.node_tree.nodes.get('Principled BSDF')
   bs.inputs['Sheen Weight'].default_value=.087;bs.inputs['Roughness'].default_value=.489
   for no in base.node_tree.nodes:
    if no.type=='VECT_MATH'and no.operation=='MULTIPLY':no.inputs[1].default_value=(469.,52.,311.)
   o.data=o.data.copy();o.data.materials.clear();o.data.materials.append(base)
  if n=='鬃毛' or n=='马尾':delete_display(o)
 leather=weave('马具 · 油皮',(.039,.023,.017),.413,.067)
 patina=weave('马具 · 麻线',(.361,.242,.11),.593,.41)
 iron=metal('兽环 · 旧铜',(.313,.211,.089),.672,.259)
 brass=metal('金位',(.553,.289,.091),.742,.261)
 soot=weave('黑鬃',(.008,.005,.004),.592,.121,True)
 umber=weave('黄骠 · 鬃毛',(.042,.021,.009) if not black else (.016,.013,.009),.55,.119,True)
 warm=weave('马鬃 · 丝',(.131,.064,.019)if not black else (.038,.022,.013),.859,.177,True)
 rng=random.Random(seed);pts=[];colors=[];radii=[]
 for j in range(468):
  u=rng.random()
  side=1 if rng.random()<.29 else -1
  x=rng.uniform(.006,.058)*side;y=-1.036+.62*u;z=1.951-.439*u+.033*sin(u*pi)
  length=rng.uniform(.115,.327);t=rng.random()**1.8
  form=([[x,y,z-.087],[x*.73,y-.036,z+.036*t],[side*(.017+.075*t),y-.04,z+.045*t],[side*(.081+.077*u),y-.023,z-.019],[side*(.111+.088*u),y+.021,z-.08-.029*t],[side*(.146+.076*u),y+.127+.061*t,z-length*.842],[side*(.177+.073*u),y+.173+.104*t,z-length]])
  data=cubic(form,12)
  for i in range(2,13):
   data[i,2]+=.0049*sin(.686*i+u*6*pi)+.002*rng.random();data[i,0]+=.003*sin(.622*i+u*5*pi)
  pts.append(data);colors.append(rng.choices([0,1,2],[.67,.29,.04])[0]);radii.append(np.linspace(rng.uniform(.0024,.0062),.00017,13))
 for j in range(133):
  x=rng.uniform(-.077,.077);c=rng.uniform(.069,.175)
  pts.append(cubic([(x,-.982,1.921),(x,-1.033,2.001),(x*1.109,-1.121,1.996),(x*1.089,-1.223,1.938),(x*1.317,-1.305,1.937-c)],12))
  colors.append(rng.choice([0,0,0,0,1,1,1,2]));radii.append(np.linspace(.00318,.00014,13))
 filaments('鬃毛 · 分束',head,pts,radii,colors,[soot,umber,warm],5)
 pts=[];colors=[];radii=[]
 for j in range(323):
  a=rng.uniform(-.062,.062);b=rng.uniform(-.058,.058);c=rng.uniform(.187,.389)
  pts.append(cubic([(a,.747,1.36),(a*1.234,.919,1.258+b),(a*1.331,.97+b,1.071),(a*1.483,.986+b,.856),(a*1.764,1.022+b*1.4,.53),(a*1.953,1.05+b*2.23,c)],15))
  colors.append(rng.choice([0,0,0,0,1,1,1,1,2]));radii.append(np.linspace(.0093,.00069,16))
 filaments('尾毛 · 甩鬃',tailhair,pts,radii,colors,[soot,umber,warm],4)
 for j in [-1,1]:
  brow=[(0,-1.185,1.942),(.087*j,-1.136,1.945),(.146*j,-1.086,1.881)]
  tube('马具 · 额带',head,brow,.0185,leather)
  edge=[(x*1.069,y-.012,z+.003)for x,y,z in brow]
  tube('马具 · 边线',head,edge,.0038,iron)
  for i in range(5):
   t=i/4.
   egg('钉扣',head,(j*(.14+.011*t),-1.24+.141*t,1.726+.127*t),(.007,.009,.008),brass,8)
  for i in range(5):
   x=(.271+.047*sin(i*.69))*j;y=-.687+.105*i;z=1.249+.035*i
   egg('鞅扣 · 旧铜',horse,(x,y,z),(.011,.017,.018),iron,10)
  # Layered saddle skirt and brass rivets on the saddle.
  for y,z in ((-.234,1.394),(.304,1.375)):
   egg('鞍扣',horse,(j*.324,y,z),(.019,.023,.023),brass,12)
  def blanket(t,u,h=.0):
   x=.316+.043*sin(pi*t)+.018*sin(pi*u)+.014*t+.003*sin(29*t+9*u)+h
   y=-.299+.763*u-.009*t
   z=1.419-.269*t+.076*(abs(u-.5)*1.843)**2+.014*cos(u*5.951)*t
   return x*j,y,z
  dark=weave('鞍下 · 青毡'if black else '鞍下 · 褐毡',(.031,.043,.058)if black else (.091,.033,.019),.694,.643)
  ribbon('鞍下覆毡',horse,dark,blanket,14,24,.0048)
  for l in (.045,.858,.921):
   ribbon('缝心 · 麻边',horse,patina,lambda t,u:blanket(l+.018*t,u,.004),4,24,.0011)
  for u in (.073,.932):
   ribbon('毡 · 收边',horse,patina,lambda t,w:blanket(t*.942,u+.011*w,.0041),13,4,.0014)
 return horse,pivot,root,tail,leather
def gallop(mount,f,rate,gait,nudge=.0):
 horse,p,neck,tail,leather=mount
 a=rate*f+.81;w=sin(a)
 bob=(.009+.055*gait)*w+.014*sin(.19*f)+.017*nudge
 bend=(.013+.027*gait)*sin(a-.517)
 q=turn(math.degrees(bob),math.degrees(.012*sin(a/2)),math.degrees(bend))
 krot(neck,q,f)
 krot(tail,turn(6.+(4.+7.*gait)*sin(a-.875)+19.*gait,4.*sin(a*.7),5.*sin(a*.931)),f)
 return q
def make_reins(mount,lo,hi):
 horse,p,root,tail,leather=mount
 bound=add('勒马 · 两缰',None,horse)
 span(bound,lo,hi)
 arc=[[tether('缰 · 接口',bound,leather,.0086)for i in range(7)]for j in [0,1]]
 ring=add('双缰 · 余绳',None,bound)
 tube('空绳 · 一绾',ring,[(0,.004,0),(.006,.131,-.073),(.028,.194,-.232),(.057,.164,-.263),(.048,.128,-.233),(.014,.029,-.075),(.004,.004,.0)],.0091,leather,8)
 return arc,ring
def lead_lines(mount,q,arc,ring,f,dests):
 h,p,root,tail,l=mount
 u,v=dests
 for j in range(2):
  side=1-2*j
  a=Vector((side*.113,-1.336,1.59))
  b=Vector((side*.183,-1.181,1.559))
  c=Vector((side*.202,-.927,1.574))
  a,b,c=[p+q@(t-p) for t in (a,b,c)]
  aim=dests[j]
  ctrl=c.lerp(aim,.48)+Vector((side*.076,-.011,-.044+.009*sin(.25*f)))
  coords=[a,b,c,*[Vector(w)for w in cubic([c,ctrl,aim],5)[1:]]]
  for segment,left,right in zip(arc[j],coords,coords[1:]):along(segment,f,left,right)
 move(ring,u,f)
def hold_ride(grip,mount,f,pt,g,side=1):
 h=mount[0]
 above=vectorrot((.072,-.843,-.383),(.491*side,.322,.947))
 q=basis(h)@above
 target=h.matrix_world@pt
 clutched(grip,f,g,target,q,.011)

def saddle_cloth(h,k,lo,hi):
 base=mark(k)
 for o in base.children:
  if o.get('fitted_cloth',-1)==k or '开衩长衫'in o.name:hide_between(s,o,lo,hi)
  if simple(o)=='膝上':
   for j in o.children:
    if simple(j)=='下摆':hide_between(s,j,lo,hi)
 host=add('坐骑 · 压裙布%02d'%k,None,base)
 span(host,lo,hi)
 facing=next(x for x in h[k].parent.children if simple(x)=='交领袍')
 palette=swatch('骑袍 · 衬',facing,.955)
 edge=swatch('骑袍 · 缘',facing,.413)
 seam=swatch('骑袍 · 线',facing,1.279)
 opal=weave('盘扣 · 旧棉',(.397,.336,.201),.847,.317)
 female=k in (5,6)
 if female or k in (3,8):
  # Continuous top of the front panel, bias over the knee, bordered at the hem.
  def lap(t,u,off=0):
   a=pi*(u-.5)
   x=(.168+.229*t)*sin(a)
   y=-.024-(.162+.139*t-.013*t*t)*cos(a)
   z=1.033-.112*t-.035*abs(sin(a))*t+.009*sin(12*a)*t
   return (x,y-off,z)
  ribbon('压襟 · 膝上',host,palette,lap,18,33,.005)
 for j in (1,-1):
  def side(t,u,off=.0):
   waist=ease(t,-.004,.246);fold=ease(t,.188,.449);gather=.0124*sin(8.*u+4.*t)+.006*sin(18.*u+3.*t)+.0039*sin(37.*u+5.*t)
   # Round the knee where the real boot and stirrup push the robe outward, with different tension at the thigh and rump.
   knee=exp(-((u-.213)/.217)**2)
   bulge=(.057+.047*ease(t,.55,.94))*knee
   r=.169-.011*cos(math.tau*u)+(.276-.039*u)*waist+(.029+bulge)*fold-.018*ease(t,.648,.951)
   r+=.021*fold*ease(u,.723,.971)
   x=(r+(.003+gather)*(.381+.618*waist)+off-(.029 if u>.5 else .086)*(2.*u-1.)**2)*j
   y=-.172+.32*u+(-.238+.351*u)*waist+.093*fold*ease(u,.57,.941)+.019*sin(51*u+4*t)*fold
   z=1.052-(.623 if female else .563)*t+.073*sin(4.215*u+.711*t)*fold+.013*cos(11.4*u)*fold-.012*sin(pi*u)*waist-.044*t*t*ease(u,.552,.943)+.038*fold*knee
   return x,y,z
  ribbon('坐骑 · 外摆',host,palette,side,38,61,.0045)
  # Trace the bias of the cloth with an inner seam; fold the back underneath at the saddle.
  def foldback(t,u):
   x,y,z=side(t,.998)
   return x-.169*j*u,y-.123*u*u,z-.064*u
  ribbon('后衩 · 折褶',host,palette,foldback,33,7,.0037)
  for v in (.333,.787):
   ribbon('压针 · 偏缝',host,seam,lambda t,u:side(t,v+.004*u,.003),38,3,.0014)
  # Fold the front edge back under each leg rather than ending in a cut plane.
  def tuck(t,u):
   x,y,z=side(t,.004)
   return (x-.208*j*u,y+.165*u*u,z-.057*u)
  ribbon('坐骑 · 垂边',host,palette,tuck,34,9,.0041)
  for t,fab,w in ((.835,edge,.037),(.875,seam,.006),(.937,edge,.01),(.967,edge,.03)):
   ribbon('压线 · 下摆',host,fab,lambda d,u:side(t+w*d,u,.0041),5,60,.0021)
  for n in [0,.02]:
   ribbon('垂褶 · 前襟',host,edge,lambda t,w:side(t,n+.013*w,.003),28,4,.0022)
  for y in (.051,.107,.184):
   egg('骑袍 · 缀扣',host,side(.862,y,.0053),(.004,.007,.008),opal,7)
 # An actual thigh under each panel catches the light when the skirt lifts.
 for side in (-1,1):
  pack=egg('曲膝 · 袍底',host,(side*.236,-.067,.851),(.173,.242,.117),palette,25)
  pack.rotation_euler.y=side*.264
  hip=egg('掩胯',host,(side*.127,.023,.932),(.093,.128,.095),palette,23)
  hip.rotation_euler.y=side*.334
 return host

def plain_hand(h,k,j,lo,hi,label,mode=.0):
 pose=dict(flex=(.199+.797*mode,.282+.981*mode,.331+1.134*mode,.437+1.265*mode),thumb=.342+.296*mode,spread=.733)
 return actpalm(h,k,j,lo,hi,label,pose)
def secure(h,k,lo,hi,label):
 return gripkey(h,k,0,label,lo,hi,.011)
def by_hand(hand,pt,ori,f,g,d=.56):
 solve(hand,rigfit(pt,hand,d),ori,f,g)
def aid_climb(h):
 # Yang's right hand catches Li's sleeve, pulls it up and gives way when she is on the saddle.
 g=[]
 lower,lhand=plain_hand(h,5,1,876,939,'上马 · 扶腕',.184)
 upper,rhand=plain_hand(h,3,1,876,939,'上马 · 接人',.251)
 stable,_=plain_hand(h,5,0,876,939,'上马 · 按鞍',.293)
 for palm,k in [(rhand,3),(lhand,5)]:
  palm_keys(palm,k,1,[('借力',dict(flex=(1.245,1.586,1.774,1.917),thumb=.713,spread=.62),[(876,.217),(883,.044),(896,.667),(917,.701),(925,.258),(932,.054),(939,.632)])])
 for f in range(876,940):
  s.frame_set(f)
  a=ease(f,876,893);b=ease(f,911,934);v=ease(f,898,919);t=ease(f,921,939)
  s1=shoulder(upper);s2=shoulder(lower)
  d=(s2-s1).normalized()
  touch=s1.lerp(s2,.531)+Vector((.01,-.078,.026+.017*sin(f*.124)))
  rot=basis(brood(0))
  drop=rot@Vector((-.047,-.089,-.334))
  p=s1+rot@Vector((-.139,.086,-.309))
  q=s2+Vector((.068,-.053,.079))
  lead=p.lerp(touch-d*.089,a).lerp(s1+rot@Vector((-.133,-.352,-.185)),b)
  reached=q.lerp(touch+d*.088+Vector((0,-.012,-.021)),a).lerp(s1+drop,t)
  above=basis_hand(d+Vector((.021,-.039,.026)),(.102,-.719,-.576)).slerp(rot@turn(65.,9.,-81.),b)
  below=basis_hand(-d+Vector((.031,.045,.042)),(-.07,.647,.614)).slerp(rot@turn(136.,11.,-69.),t)
  by_hand(upper,lead,above,f,g,.597)
  by_hand(lower,reached,below,f,g,.561)
  target=brood(0).matrix_world@Vector((-.276+.403*v,.394-.334*v,1.451+.117*v))
  by_hand(stable,target,rot@basis_hand((.041,-.805,-.118),(.046,.184,-.89)),f,g)
 checklogs('踏镫',g)
def gripwaist(h,lo,hi):
 hands=[plain_hand(h,5,j,lo,hi,'护腰 · 共马',.357)[0]for j in range(2)]
 g=[]
 for f in range(lo,hi+1):
  s.frame_set(f)
  body=h[3].parent.matrix_world.copy()
  slip=ease(f,1421,1454)
  hurt=ease(f,1311,1338)-ease(f,1354,1376)
  for j,rig in enumerate(hands):
   side=1-2*j
   aim=body@Vector(((.237+.039*hurt)*side,.128-.059*hurt,.223+.079*hurt))
   v=shoulder(rig)
   dt=aim.lerp(v+Vector((side*.198,-.192,-.265)),slip)
   norm=body.to_quaternion()@basis_hand((-.179*side,-.947,-.013),(-.849*side,.0,-.374))
   by_hand(rig,dt,norm,f,g,.568)
 checklogs('同骑',g)
def no_one(h):
 # Li points past Yang's shoulder. He keeps the confiscated spear in hand when off the horse.
 high,palm=plain_hand(h,5,1,1010,1175,'向林 · 马颈',.261)
 palm_keys(palm,5,1,[('蹄印',dict(flex=(.074,1.559,1.637,1.786),thumb=.695,spread=.611),[(1010,.071),(1090,.041),(1104,.48),(1116,1.),(1153,.874),(1175,.227)])])
 stick=plain_spear(1010,1175)
 wrist=gripkey(h,3,1,'回首 · 古柳',1010,1175)
 wave,_=plain_hand(h,3,0,1010,1175,'拨柳',.092)
 g=[]
 for f in range(1010,1176):
  s.frame_set(f);rot=basis(brood(1))
  t=ease(f,1093,1114)-ease(f,1148,1175)
  a=ease(f,1010,1037);b=ease(f,1053,1089);c=ease(f,1120,1172)
  sh=shoulder(high)
  first=brood(1).matrix_world@Vector((-.149,-.378,1.711))
  dest=sh+Vector((.383,-.329,.068+.037*sin(.072*f)))
  pt=first.lerp(dest,t)
  q=(rot@turn(121.,9.,-73.)).slerp(basis_hand((.818,-.283,-.266),(.05,.063,-.975)),t)
  by_hand(high,pt,q,f,g,.564)
  v=shoulder(wrist)+Vector((.138-.222*c,-.203,-.271+.061*a-.172*b))
  d=(.13+.067*a,-.047+.163*c,.923)
  rq=vectorrot(d,(-.344,.941,.231))
  move(stick,v,f);krot(stick,rq,f);clutched(wrist,f,g,v,rq)
  tip=shoulder(wave)+Vector((-.17+.128*c,-.235,.192-.618*b-.281*(1.-a)))
  by_hand(wave,tip,turn(77.,-67.*(1-b),-57.),f,g,.58)
 checklogs('回到树下',g)
def mounted(h):
 oldrein()
 mare=equip_horse(brood(0),False)
 other=equip_horse(brood(1),False)
 # Matching saddle flaps remain on the moving pelvis of each rider. No proxy legs poking through.
 for k,lo,hi in ((3,876,1009),(5,921,1175),(3,1176,1532),(5,1176,1442)):saddle_cloth(h,k,lo,hi)
 for k in [3,5]:clean_wrist(k,'e11a e11b e12 e13 e14 e14a e15 e16 e16a e16b e17')
 g=[]
 for lo,hi,mount,actor in ((876,1009,mare,3),(1010,1175,other,5),(1176,1532,mare,3)):
  grip=secure(h,actor,lo,hi,'缰 · 左手控马')
  strands,tail=make_reins(mount,lo,hi)
  for f in range(lo,hi+1):
   s.frame_set(f)
   loud=(.941 if f>=1176 or 940<=f<=1009 else .12)
   nod=gallop(mount,f,.514,loud)
   v=sin(.391*f)
   t=ease(f,1310,1334)-ease(f,1359,1377)+ease(f,1412,1437)
   point=Vector((.117-.033*t,-.467+.017*v-.113*t,1.763+.018*sin(.273*f)-.157*t))
   # Leave 7 mm between reins; both disappear beneath the same closed index finger.
   lead_lines(mount,nod,strands,tail,f,[point,point+Vector((-.008,.008,.004))])
   hold_ride(grip,mount,f,point,g)
 checklogs('左手控马',g)
 aid_climb(h);gripwaist(h,940,1009);gripwaist(h,1176,1467)
 no_one(h)

def evo(f):
 def s(a,b):
  t=min(1.,max(0.,(f-a)/(b-a)));return t*t*(3.-2.*t)
 return -.112*(1.-s(1184,1194))-.205*s(1202,1211)+.079*s(1217,1226),-.114*s(1191,1199)-.21*s(1202,1211)+.318*s(1212,1225)
def wolf_club(lo,hi):
 p=add('金兵 · 狼牙棒');span(p,lo,hi)
 iron=metal('铁木芯 · 乌铁',(.093,.081,.069),.691,.459)
 nickel=metal('铁刺 · 旧钢',(.257,.254,.291),.717,.341)
 wood=texture_wood('胡桃木芯',(.077,.034,.017),2)
 wheel('棍柄 · 包铁',p,(0,0,0),[(-.119,.019),(-.099,.022),(.083,.022),(.139,.019),(.398,.026)],wood,19)
 for z in (-.101,.146,.193,.216):
  wheel('棍箍',p,(0,0,0),[(z-.007,.022),(z,.026),(z+.007,.022)],iron,17)
 wheel('狼牙铁身',p,(0,0,0),[(.207,.024),(.222,.064),(.239,.078),(.617,.078),(.655,.074),(.687,.047),(.699,.0007)],iron,27)
 for z in (.238,.277,.618,.645):
  wheel('棍箍',p,(0,0,0),[(z-.007,.074),(z,.081),(z+.007,.076)],nickel,27)
 for i in range(7):
  for j in range(7):
   a=math.tau*(j+.5*(i%2))/7.
   d=Vector((cos(a),sin(a),.0))
   z=.269+i*.056
   spike=wheel('狼牙 · 铁刺',p,d*.067+Vector((0,0,z)),[(0,.012),(.012,.018),(.017,.014),(.043,.00064)],nickel,6)
   spike.rotation_euler=Vector((0,0,1)).rotation_difference((d+Vector((0,0,.16))).normalized()).to_euler()
 return p
def wolf(h):
 g=[]
 clean_old(10,1,'e14')
 p=plain_spear(1176,1433)
 axe=wolf_club(1176,1272)
 grip=gripkey(h,3,1,'刺挑 · 搭枪',1176,1421)
 hold=gripkey(h,10,1,'反砸 · 寒铁',1176,1228,.022)
 # Never hide the animated source from the evaluator until all of its transforms have been sampled.
 contacts=[];marks=[];dist=[]
 for f in range(1176,1434):
  s.frame_set(f)
  gap=ease(f,1203,1211)-ease(f,1217,1225)
  if f<=1272:
   n='矛.002'if f<=1228 else '矛.004';m=s.objects[n]
   point=m.matrix_world.translation
   axis=(basis(m)@Vector((0.,0.,1.))).normalized()
   if f<=1228:
    da,db=evo(f)
    point.y+=da;point.x-=.127*gap
    hammer=s.objects['狼牙棒']
    x=hammer.matrix_world.translation+Vector((0.,db,.0))
    d=basis(hammer)@Vector((0.,0.,1.))
    rq=vectorrot(d,(.451,-.45,-.626))
    expected=x+rq@Vector((0,.08,.0))
    assert (expected-shoulder(hold)).length<.58,(f,(expected-shoulder(hold)).length)
    clutched(hold,f,g,x,rq,.022)
    if f==1228:x0=x.copy();d0=d.copy()
   else:
    point.y-=.124;point.x-=.027
    # Throw forward from the last physical grip. The larger end hits first, then the butt falls.
    u=(f-1228)/24.
    t=ease(f,1228,1243)
    rebound=sin(pi*ease(f,1238,1245))
    slip=ease(f,1240,1256)
    x=x0.lerp(Vector((1.298,-1.629,.081)),t)
    d=d0.lerp(Vector((-.961,.08,.069)),t).normalized()
    x.x+=.108*slip;x.y-=.153*slip
    x.z=max(.078,.121-.222*d.z,.097-.65*d.z,x0.z-.75*u-4.91*u*u)+.057*rebound
    x.z-=.023*ease(f,1248,1253)
    d.z+=.041*rebound
    d.normalize()
   move(axe,x,f);krot(axe,vectorrot(d,(.04,-.86,.327)),f)
  elif f<1364:
   a=ease(f,1305,1333);b=ease(f,1348,1363)
   # The weapon stays with him while he looks back at his passenger.
   t=brood(0).matrix_world
   point=t@Vector((-.39-.084*a+.034*b,-.411-.065*a+.084*b,1.498-.271*a+.132*b))
   axis=t.to_quaternion()@Vector((-.106,-.945,-.124-.196*a+.139*b)).normalized()
  elif f<1418:
   arm=s.objects['矛.005']
   point=arm.matrix_world.translation
   l=ease(f,1371,1391)-ease(f,1400,1416)
   point.x-=.086*l;point.y-=.167+.049*l;point.z-=.125*l
   axis=Vector((.97,-.368+.296*l,-.251+.198*l)).normalized()
  else:
   t=brood(0).matrix_world
   dt=(f-1418)/24.
   point=t@Vector((-.462,-.442+.479*dt,1.27-.28*dt-4.9*dt**2))
   point.z=max(.032,point.z)
   axis=Vector((.84,-.291,-.183+.18*ease(f,1421,1431))).normalized()
  r=vectorrot(axis,(-.271,.93,.618))
  if f<=1421:
   wp=point+r@Vector((0.,.075,.0))
   bounded=rigfit(wp,grip,.591)
   point+=bounded-wp
   clutched(grip,f,g,point,r)
  move(p,point,f);krot(p,vectorrot(axis,(.0,-.187,1.)),f)
  if 1176<=f<=1228:
   dst=min(((x+t*d)-(point+axis*max(-.63,min(1.331,axis.dot(x+t*d-point))))).length for t in np.linspace(.222,.666,182).tolist())
   contacts.append((f,round(dst,6)))
  if 1364<=f<=1417:
   tip=point+axis*1.332
   dist.append((f,round((tip-h[10].parent.matrix_world.translation).length,3)))
 hits=[a for a,b in contacts if b<.12]
 print('反拨 · 棒轴间距最近值',min(contacts,key=lambda v:v[1]),'相遇帧',hits,'击退',min(dist,key=lambda v:v[1]),flush=True)
 assert 1201 in hits and .091<min(b for a,b in contacts)<.109,(min(contacts,key=lambda v:v[1]),hits)
 for title in ('矛.002','矛.004','矛.005','狼牙棒','狼牙棒.001'):
  delete_display(s.objects[title])
 checklogs('狼牙棒 · 反拨',g)
 clash2(h,p);stagger(h)
 # She grips behind him. The spear lies in the stirrup strap during the lift.
 fixed=plain_spear(876,939)
 for f in range(876,940):
  s.frame_set(f);horse=brood(0)
  point=horse.matrix_world@Vector((.409,-.097,1.229))
  axis=basis(horse)@Vector((.008,-1.,.097))
  move(fixed,point,f);krot(fixed,vectorrot(axis,(.0,.0,1.)),f)
 advance=plain_spear(940,1009)
 grasp=gripkey(h,3,1,'刺挑 · 赶路',940,1009);g=[]
 for f in range(940,1010):
  s.frame_set(f)
  t=brood(0).matrix_world
  point=t@Vector((-.369,-.39,1.562+.024*sin(.339*f)))
  axis=t.to_quaternion()@Vector((.014,-.993,.107))
  r=vectorrot(axis,(-.274,.615,.889))
  wp=point+r@Vector((0,.075,.0));point+=rigfit(wp,grasp,.592)-wp
  move(advance,point,f);krot(advance,vectorrot(axis,(.0,.0,1.)),f)
  clutched(grasp,f,g,point,r)
 checklogs('返程',g)

def baton(a,b):
 p=add('腰刀 · 横格');span(p,a,b)
 steel=metal('出鞘 · 冷钢',(.369,.424,.461),.723,.307)
 trim=metal('出鞘 · 护手',(.223,.097,.028),.649,.321)
 grip=weave('牛皮 · 缠柄',(.071,.036,.024),.617,.136)
 wheel('柄',p,(0,0,0),[(-.143,.018),(-.137,.022),(-.056,.019),(.078,.018),(.082,.023)],grip,17)
 box('护手',p,(.008,0,.087),(.146,.058,.018),trim,.006)
 for z in [-.142,.068]:
  wheel('头铁',p,(0,0,0),[(z-.014,.019),(z,.026),(z+.009,.023)],trim,13)
 def edge(t,u):
  x=.097*ease(t,.627,.993)
  return (x+.058*(u-.5)*(1.-ease(t,.918,1.)),.0029*sin(pi*u),.084+.724*t)
 ribbon('单刀',p,steel,edge,47,7,.0056)
 tube('刀脊 · 泛白',p,[edge(i/45.,.92)for i in range(46)],.0029,steel,6)
 return p
def clash2(h,shaft):
 # Draw a short blade across the shaft as the second soldier steps aside. The point slides along the steel.
 p=baton(1364,1417)
 clean_wrist(10,'e16a')
 hand=gripkey(h,10,0,'刀手招架',1364,1417,.019)
 shield=plain_hand(h,10,1,1364,1417,'避锋',.33)[0]
 g=[];gap=[]
 for f in range(1364,1418):
  s.frame_set(f)
  t=ease(f,1367,1383);a=ease(f,1381,1392);b=ease(f,1399,1410)
  d=Vector((-.797+.695*t+.245*b,.317-.112*t-.066*b,.612+.504*t+.04*b)).normalized()
  stance=shoulder(hand)
  pt=stance+Vector((-.268-.132*t+.144*b,-.164+.06*t,-.298+.143*t))
  target=shaft.matrix_world@Vector((0,0,1.329))
  press=a*(1.-b)
  snap=target-d*.357+Vector((.031,-.002,.008))
  pt=pt.lerp(snap,press)
  # Thumb above leather. Edge perpendicular to attack, with point in front of shoulder.
  q=vectorrot(d,(.193,.943,.17))
  handrot=vectorrot(d,(.604,-.71,-.44))
  cp=pt+handrot@Vector((0,.077,.0))
  pt+=rigfit(cp,hand,.581)-cp
  clutched(hand,f,g,pt,handrot,.019)
  move(p,pt,f);krot(p,q,f)
  v=shoulder(shield)+Vector((-.218+.195*press,.228+.161*b,.082-.367*b))
  by_hand(shield,v,basis_hand((-.219,.696,.382),(-.81,-.18,-.11)),f,g)
  if press>.997:gap.append(round((pt+q@Vector((-.029,.0,.357))-target).length,5))
 checklogs('挥矛 · 格刀',g)
 print('格刀 · 兵刃相距',gap,flush=True)
def stagger(h):
 arm,hand=plain_hand(h,10,0,1176,1228,'护面',.136)
 direction=gripkey(h,11,1,'护后 · 敛杖',1176,1272)
 p=plain_spear(1176,1272)
 delete_display(s.objects['矛.003'])
 clean_old(11,1,'e14 e14a')
 g=[]
 for f in range(1176,1273):
  s.frame_set(f)
  stand=ease(f,1186,1201)
  swing=ease(f,1201,1218)
  pull=ease(f,1224,1252)
  pt=shoulder(direction)+Vector((-.311-.067*stand+.17*pull,.009+.124*pull,-.221-.131*swing+.221*pull))
  axis=Vector((-.161-.53*stand+.522*pull,.055-.106*pull,.832-.714*stand+.773*pull)).normalized()
  rot=vectorrot(axis,(.548,.485,-.69))
  move(p,pt,f);krot(p,rot,f)
  clutched(direction,f,g,pt,rot)
  if f>1228:continue
  c=shoulder(arm)+Vector((-.284+.052*swing,-.129-.126*stand,.179*stand-.317+.391*swing))
  by_hand(arm,c,basis_hand((-.819,.111,.482),(-.349,.688,-.204)),f,g)
 checklogs('接应 · 避矛',g)

def sharp_arrow(a,b):
 arrow=add('暗处一箭 · 离弦至中肩');span(arrow,a,b)
 reed=texture_wood('羽箭 · 硬竹',(.381,.215,.096),2)
 shaft=weave('箭尾 · 麻绳',(.378,.351,.247),.614,.098)
 goose=weave('白翎',(.579,.567,.532),.539,.322)
 grey=weave('灰翎',(.241,.205,.173),.497,.292)
 iron=metal('三棱 · 矢镞',(.248,.257,.265),.807,.363)
 wheel('箭杆 · 蜜蜡',arrow,(0,0,0),[(0,.008),(.01,.009),(.013,.0082),(.605,.0078),(.639,.008)],reed,11)
 for z in (.018,.133,.625):
  wheel('缠丝 · 护尾',arrow,(0,0,0),[(z-.006,.0083),(z,.0096),(z+.006,.0084)],shaft,11)
 wheel('三棱矢',arrow,(0,0,0),[(.62,.01),(.637,.014),(.689,.0001)],iron,4)
 for i in range(3):
  def vane(t,u,off=0):
   angle=math.tau*i/3.+t*.271
   rad=.006+.024*u*(.989-.482*t-.519*ease(t,.71,1.))
   return rad*cos(angle),rad*sin(angle),.023+.105*t+.021*u+.001*sin(31*t)*u+off
  ribbon('翎 · 斜茬',arrow,goose,vane,17,5,.0013)
  for n in range(3):
   ribbon('雁翎纹',arrow,grey,lambda t,u:vane(.229*n+.119+t*.071,u,.00046),4,6,.0016)
 return arrow
def arrow_scene(h):
 # Head-high ambush from the rise. Keep the arrow at full size from nock through flight.
 for ob in list(s.objects):
  if simple(ob)=='羽箭':delete_display(ob)
 clean_wrist(12,'e15')
 shift_actor(h,12,1273,1310,lambda f:(-2.48,-.646,.461))
 ridge=add('埋伏处 · 高坎',None,None,(-2.516,-.791,.016));span(ridge,1273,1310)
 rock=weave('高坎 · 潮土',(.049,.035,.023),.809,.085)
 grass=weave('蒿草 · 青褐',(.066,.078,.037),.897,.32)
 for j in range(3):
  e=egg('坎石',ridge,(-.19+.231*j,-.168+.097*j,.041+.032*cos(j)),(.717,.631,.382),rock,21)
  e.rotation_euler.z=.167*j
 rng=random.Random(2816)
 for j in range(136):
  x=rng.uniform(-.534,.554);y=rng.uniform(-.566,.203)
  z=.312-.091*(x*x+y*y)
  rod('蒿草',ridge,(x,y,z),(x+rng.uniform(-.139,.142),y-.042,z+rng.uniform(.108,.476)),.0091,grass,4,.00073)
 shoot=sharp_arrow(1273,1532)
 bow=s.objects['角弓']
 arm=gripkey(h,12,1,'弯弓 · 弓把',1273,1310)
 fingers,flesh=actpalm(h,12,0,1273,1310,'弯弓 · 放弦',dict(flex=(.181,.284,.385,.634),thumb=.081,spread=.792))
 palm_keys(flesh,12,0,[('扣弦',dict(flex=(1.242,1.483,1.273,2.051),thumb=.642,spread=.714),[(1273,.911),(1287,.964),(1289,.038),(1293,.019),(1310,.47)])])
 s.frame_set(1291)
 body=h[3].parent.matrix_world.copy()
 spot=Vector((-.169,.114,.374))
 world_tip=body@spot
 center=Vector((-1.949,-.609,1.918))
 axis=(world_tip-center).normalized()
 up=Vector((0,0,1));cross=up.cross(axis).normalized()
 # Positive X side from bow plane to nock. Derive the strike from the actual offset of the arrow rest.
 origin=center+cross*.023
 axis=(world_tip-origin).normalized()
 cross=up.cross(axis).normalized()
 orient=Matrix((cross,-axis,cross.cross(-axis))).transposed().to_quaternion()
 normal=orient@Vector((0,0,1))
 dest=world_tip-.661*axis
 local=body.to_quaternion().inverted()@axis
 wires=[o for o in bow.children if simple(o)=='弓弦'];assert len(wires)==2
 g=[]
 for f in range(1273,1311):
  s.frame_set(f)
  lift=ease(f,1273,1284);loose=ease(f,1287,1289);retreat=ease(f,1289,1306)
  curve=.132+.409*lift*(1.-loose)
  place=center+Vector((-.058+.058*lift-.101*retreat,.023*(1.-lift),-.129*(1.-lift)-.187*retreat))
  angle=orient@turn(.0,-11.2*retreat,17.*retreat)
  move(bow,place,f);krot(bow,angle,f)
  pull=Vector((.023,curve,0.))
  for wire in wires:
   v=pull-wire.location
   krot(wire,Vector((0,0,1)).rotation_difference(v.normalized()),f)
   ka(wire,'scale',(1,1,v.length),f)
  notch=place+angle@pull
  handpose=vectorrot(angle@up,(-.731,-.642,.234))
  clutched(arm,f,g,place,handpose)
  if f<1289:
   hold=notch+Vector((-.072,-.053,-.066))
   handrot=basis_hand(axis,(.031,-.768,.347))
   if f==1287:start=hold
  else:
   jerk=ease(f,1288,1294)
   hold=start+Vector((-.123*jerk,.027*jerk,.055*jerk-.251*retreat))
   handrot=basis_hand((.892,.476,-.044-.48*retreat),(.128,-.872,.123))
  by_hand(fingers,hold,handrot,f,g,.588)
  if f<=1288:
   heel=notch
   if f==1288:exit=heel
  elif f<1291:
   t=(f-1288)/3.
   heel=exit.lerp(dest,t)+Vector((0,0,.009*sin(pi*t)))
  else:continue
  move(shoot,heel,f);krot(shoot,vectorrot(axis,(.0,.05,1.)),f)
 checklogs('暗处弓手',g)
 diffs=[]
 for f in range(1291,1533):
  s.frame_set(f)
  b=h[3].parent.matrix_world
  direction=(b.to_quaternion()@local).normalized()
  w=b@spot
  # Only 28 mm of the head is buried. The shaft oscillates and damps after impact.
  u=f-1291
  direction=(direction+Vector((0,0,.044*exp(-.23*u)*sin(2.17*u)))).normalized()
  exit=w-direction*.661
  move(shoot,exit,f);krot(shoot,vectorrot(direction,(.12,.028,1.)),f)
  diffs.append((exit+direction*.661-w).length)
 print('中箭后相对肩点 · 毫米',max(diffs)*1e3,flush=True)

def twist(h):
 # Li breaks free with a pull to either side. From the instant her grip opens the hemp obeys gravity.
 clean_wrist(5,'e10')
 g=[];cord=weave('乱麻 · 断头',(.228,.11,.035),.796,.327)
 for i in range(2):
  old=s.objects[['缚腕拖绳','缚腕拖绳.001'][i]]
  delete_display(old)
  loose=add('断腕绳 · 拧起')
  span(loose,754,820)
  wrist=gripkey(h,5,i,'挥断 · 拉绳',754,789,.012)
  hand,skin=plain_hand(h,5,i,790,820,'挥断 · 脱开',.056)
  palm_keys(skin,5,i,[('放绳',dict(flex=(1.637,1.755,1.891,2.221),spread=.681,thumb=.746),[(790,.84),(795,.163),(804,.0),(820,.147)])])
  plaited(loose,i,cord)
  side=1-2*i
  for f in range(754,821):
   s.frame_set(f)
   a=ease(f,759,779);b=ease(f,776,790);c=ease(f,790,816)
   l=shoulder(wrist)
   p=l+Vector((-.137+.346*side*a+.15*b,-.428+.164*a+.085*c,-.124+.426*a-.026*b-.403*c if i==0 else -.124-.107*a-.087*b+.016*c))
   if i:p.x+=.154*a
   if f<=789:
    axis=Vector((side*(.197+1.66*sin(3.224*a-.94)),.202-.418*a,-.847+1.583*b)).normalized()
    rot=vectorrot(axis,(-.242*side,.813,.201))
    pt=p+rot@Vector((0.,.07,.0))
    p+=rigfit(pt,wrist,.561)-pt
    clutched(wrist,f,g,p,rot,.012)
    move(loose,p,f);krot(loose,vectorrot(axis,(.16,.89,.42)),f)
    if f==789:
     start=p;w0=start+rot@Vector((0,.07,0));angle=axis
   else:
    u=ease(f,789,799)
    by_hand(hand,w0.lerp(p,u),basis_hand((.493*side,-.711,.956-1.544*c if not i else -.47),(.39*side,-.859,-.315)),f,g)
    dt=(f-789.)/24.
    x=Vector(start)+Vector((.487*side*dt,-.137*dt,.586*dt-4.9*dt*dt))
    drag=ease(f,789,806 if not i else 801)
    axis=angle.lerp(Vector((side,-.027,.031)),drag).normalized()
    if not i:x.x-=.184*c
    if x.z<.032:
     t=805 if i else 809
     x.z=.031+.024*sin(pi*ease(f,t,t+5))
     if f>=t:
      x.x=start.x+.487*side*(t-789)/24.-(.184*c if not i else .0)
      x.y=start.y-.137*(t-789)/24.
    move(loose,x,f);krot(loose,vectorrot(axis,(.16,.89,.42)),f)
 checklogs('断索',g)
 clean_wrist(10,'e17')
 # At the saddle edge the guard gets her right upper arm first. Both hands move with that arm.
 hand=[plain_hand(h,10,i,1418,1532,'迫下马',.517)[0]for i in range(2)]
 fingers=[plain_hand(h,5,i,1468,1532,'伸手呼救',.139 if i else .426)for i in range(2)]
 palm_keys(fingers[1][1],5,1,[('乱抓',dict(flex=(1.123,1.341,1.572,1.93),thumb=.52,spread=.69),[(1468,.74),(1477,.042),(1492,.12),(1506,.097),(1519,.862),(1532,.22)])])
 g=[]
 for f in range(1418,1533):
  s.frame_set(f)
  tug=ease(f,1421,1442)
  for j in range(2):
   caught=fingers[j][0]
   place=shoulder(caught)
   if f>=1468:
    reach=ease(f,1468,1486);sink=ease(f,1507,1532)
    if j:
     goal=place+Vector((.457+.062*reach,-.01-.044*reach,.089+.126*reach-.326*sink))
     by_hand(caught,goal,basis_hand((.879,.06,.57-.816*sink),(-.25,.146,.79)),f,g)
    else:
     goal=place+Vector((-.189,.077,-.226-.061*reach))
     by_hand(caught,goal,turn(31.,33.,-39.),f,g)
    wrist=place+Vector((-.167,-.02,.054))
    tip=basis_hand((.921,-.021,-.417),(-.046,.54 if j else -.69,-.832))
   else:
    arm=fingers[1][0];pos=shoulder(arm)
    fore=arm[4].matrix_world.translation
    follow=pos.lerp(fore,.534 if j else .07)
    goal=follow+Vector((.006 if j else -.167,-.184 if j else -.137,.057 if j else -.092))
    upper=shoulder(hand[j])
    wrist=(upper+Vector((.178,.246,.107-.124*j))).lerp(goal,tug)
    tip=basis_hand((.461 if not j else -.021,.892,.446 if not j else -.461),(.465 if j else -.644,.131,-.864))
   by_hand(hand[j],wrist,tip,f,g,.589)
 checklogs('拽下马',g)

def plaited(loose,i,cord):
 # The braid changes pitch down the trailing length, then splits into strands.
 color=weave('麻绳 · 起毛',(.149,.074,.037),.871,.313)
 dark=weave('麻绳 · 湿',(.088,.042,.018),.744,.188)
 def base(u):
  t=max(0.,(u-.13)/.87)
  return Vector((.087*t*sin(4.75*t-.39),.069*t*cos(5.*t+.19),.44*u-.078*t*t))
 for j in range(3):
  path=[]
  for a in range(73):
   u=a/72.
   x=math.tau*(j/3.+6.*u)
   path.append(base(u)+Vector((.0069*cos(x),.0069*sin(x),.0)))
  tube('散麻 · 三股',loose,path,.0066,[cord,color,dark][j],6)
  for c in range(5):
   z=3.46*j+1.721*c
   e=path[-1]
   v=Vector((.014*sin(z),.018*cos(z),.014))
   tube('散麻 · 断纤维',loose,[e,e+v,e+v*1.57+Vector((0,.004,.019))],.00173,c and cord or color,5)
def gloves(h,k,a,b):
 for j in (0,1):
  group=sorted([x for x in h[k].parent.children if simple(x)=='肩'],key=lambda x:-x.location.x)
  arm=next(x for x in group[j].children if simple(x)=='肘')
  leather=weave('解缚 · 红痕',(.172,.081,.043),.751,.171)
  wrist=add('缠腕 · 旧伤',None,arm)
  span(wrist,a,b)
  wheel('腕口',wrist,(0,0,0),[(-.329,.031),(-.321,.038),(-.305,.041),(-.296,.037),(-.252,.049)],leather,23)
def cower(h):
 for j in range(4):
  delete_display(s.objects['绳缚'+(''if j==0 else '.%03d'%j)])
 # Li throws the knot and tests them. Closest guard recoils, the second reaches for his weapon.
 for k in (10,11):
  hands=[plain_hand(h,k,j,754,820,'抵架',.173 if k==10 else .284)for j in [0,1]]
  g=[]
  for j in range(2):
   palm_keys(hands[j][1],k,j,[('躲闪',dict(flex=(.995,1.211,1.486,1.753),thumb=.681,spread=.67),[(754,.06),(764,.04),(793,.18),(813,.631),(820,.797)])])
  for f in range(754,821):
   s.frame_set(f)
   if k==10:
    a=ease(f,765,783);v=ease(f,785,796);b=ease(f,794,819)
    reach=[(-.292+.19*a,-.179,.068+.054*a-.323*b),(-.331+.147*a,.192,-.183+.513*a-.39*b)]
    angle=[(-.82,.104,.587-.814*b),(-.491+.268*a,.346,.747-.594*b)]
   else:
    a=ease(f,776,793);v=ease(f,789,802);b=ease(f,803,820)
    reach=[(-.048-.224*a,-.192,-.438+.647*a-.308*b),(-.226-.134*b,-.124,-.397+.056*v)]
    angle=[(-.421,-.042,.43-.527*b),(.03-.811*v,.381,-.884+.712*v)]
   for j in [0,1]:
    arm=hands[j][0]
    goal=shoulder(arm)+Vector(reach[j])
    rot=basis_hand(angle[j],(-.804,.35 if j else -.35,-.07))
    by_hand(arm,goal,rot,f,g)
  checklogs('急退'+str(k),g)
 tipping(h,10,754,820,lambda f:(-.079-.23*(ease(f,776,789)-ease(f,796,820)),.036,.312*ease(f,769,789)-.38*ease(f,808,820)))
 tipping(h,11,754,820,lambda f:(-.021+.331*(ease(f,778,795)-ease(f,801,820)),.017,.036))
def darkcloth(h,k,lo,hi):
 # A black kerchief tucked under the hood. Leave the eyes and upper nose legible.
 cap=add('黑衣 · 蒙面巾'+str(k),None,h[k])
 span(cap,lo,hi)
 black=weave('蒙面 · 缎',(.0128,.016,.019),.832,.31)
 indigo=weave('黑纱 · 缕',(.028,.033,.042),.612,.32)
 def guard(t,u,w=.0):
  a=math.tau*u;ct=cos(a)
  y=.007-.113*ct-.047*max(.0,ct)**5*(1.-.52*t)
  x=.099*sin(a)
  z=.052-.156*t+.009*ct-.024*(1.-t)*sin(a)**2-.023*t*max(ct,0.)
  wrinkle=.0032*sin(a*6+23*t-2.1*ct)+.0026*sin(9*a+t*37-.772*ct)
  return x+sin(a)*(w+wrinkle),y-ct*(w+wrinkle),z
 ribbon('巾底 · 遮口',cap,black,guard,31,61,.0017,True)
 for H in (.003,.947):
  ribbon('边线',cap,indigo,lambda t,u:guard(H+.024*t,u,.0017),5,67,.0012,True)
def lowarmor(h,k,a,b):
 # Worn lames tied over the old sleeves. Keep them simpler than the captain's.
 metal0=metal('兵卒 · 乌铁',(.071,.068,.052),.61,.417)
 metal1=metal('兵卒 · 旧钢',(.052,.057,.063),.654,.37)
 rod0=metal('兵卒 · 铜扣',(.287,.136,.046),.48,.46)
 strap=weave('兵卒 · 生革',(.056,.027,.018),.617,.083)
 body=h[k].parent
 for sh in [x for x in body.children if simple(x)=='肩']:
  root=add('覆肩甲',None,sh);span(root,a,b)
  u=1 if sh.location.x>0 else -1
  def lamellar(t,v,r=.0):
   phi=(v-.5)*pi*1.39
   lift=sin(max(.0,.336-t)*pi*1.486)
   rad=(.107-.007*t)*sqrt(max(.0001,1.-.95*lift**2))+r
   return (u*rad*cos(phi),rad*sin(phi),.117*lift-.152*max(.0,t-.327)-.019*t*cos(phi*1.83+.17))
  ribbon('肩甲 · 革底',root,strap,lamellar,24,33,.0026)
  for i in range(4):
   begin=.203*i+.095
   ribbon('肩甲 · 瓣',root,metal0 if i%2 else metal1,lambda t,v:lamellar(begin+t*.281,.008+.984*v,.004+.001*(4-i)+.0015*cos(22*v)),10,33,.0031)
   for j in range(7):egg('生铁铆钉',root,lamellar(begin+.223,.06+.88*j/6.,.014),(.0049,)*3,rod0,7)
  fore=next(y for y in sh.children if simple(y)=='肘')
  cuff=add('护臂',None,fore)
  span(cuff,a,b)
  wheel('皮扣',cuff,(0,0,0),[(-.254,.064),(-.251,.071),(-.131,.077),(-.126,.073)],strap,16)
  for z in (-.235,-.159):
   wheel('环扣',cuff,(0,0,0),[(z-.006,.073),(z,.081),(z+.006,.076)],metal0,16)
 belt=add('铜扣 · 跨胸',None,body)
 span(belt,a,b)
 for t in (.18,.241,.297,.36):
  for j in range(11):
   a0=(j-5)*.222
   egg('护心 · 边钉',belt,(.192*sin(a0),-.198*cos(a0),t+.013*cos(a0)),(.006,.009,.007),rod0,7)
def dress_extras(h):
 for k in (10,11,12):lowarmor(h,k,1,1532)
 darkcloth(h,10,1176,1272);darkcloth(h,11,1176,1272);darkcloth(h,12,1273,1310);darkcloth(h,10,1364,1532)
 cower(h)

def firebrands(lo,hi,pivot,target,seed,scale=.93,near=1.):
 # Two small separate bunches move across the back road. The flame is attached to the pole, not the lens.
 rng=random.Random(seed)
 stick=texture_wood('火把 · 焦木',(.019,.013,.009),2)
 core=emit('芯 · 远火',(.993,.427,.033),8.7)
 mantle=emit('焰 · 外层',(.986,.124,.007),2.49)
 smoke=weave('追兵 · 远甲',(.008,.009,.013),.814,.102)
 for j in range(3):
  q=add('岔道火点 · '+str(seed)+'_'+str(j));span(q,lo,hi)
  c1=(.41*j+.13*rng.random())*(-1 if pivot[0]<0 else 1)
  c2=.73*j+.258*rng.random()
  phase=rng.random()*5.1
  base=Vector((c1,c2,.119*sin(1.132+phase)))
  guard=add('远兵',None,q,(-.296,-.16,-1.591))
  egg('追兵 · 盔',guard,(0,0,1.412),(.143,.134,.189),smoke,11)
  wheel('追兵 · 甲',guard,(0,0,0),[(.282,.206),(.786,.169),(1.162,.219),(1.298,.186),(1.37,.066)],smoke,13)
  rod('举臂',guard,(.162,0,1.212),(.293,.161,1.274),.075,smoke,10)
  for sign in [-1,1]:
   rod('守卫 · 腿',guard,(.083*sign,.151*sign,-.074),(.033*sign,.064*sign,.554),.086,smoke,8)
  sticktop=add('举炬 · 竹头',None,q)
  wheel('把手',sticktop,(0,0,0),[(-.67,.024),(-.173,.027),(-.095,.054),(.0,.053)],stick,8)
  wick=add('炬芯',None,sticktop)
  for p in range(6):
   r=.0 if p==0 else .026
   off=Vector((cos(p*1.253)*r,sin(p*1.253)*r,0.))
   t=.238 if p==0 else .143+rng.random()*.154
   u=Vector((-.037-.024*sin(pi*p*.263),.018*sin(p*1.37),t*.65))
   rod('火影',wick,off-Vector((0,0,.014)),off+u,.031,core if p<3 else mantle,6,.016)
   rod('火尖',wick,off+u,off+Vector((-.134-.016*sin(p),.014,t)),.017,core if p<3 else mantle,5,.001)
  for f in range(lo,hi+1,3):
   t=(f-lo)/(hi-lo)
   p=Vector(pivot).lerp(Vector(target),t)+base
   p.z+=.038*sin(f*.551+phase)
   move(q,p,f)
   krot(sticktop,turn(5.*sin(f*.23+phase),5.*sin(f*.49+phase)-13.,.0),f)
   ka(wick,'scale',(scale*(.893+.29*sin(f*.573)),scale,scale*(1.+.36*sin(.824*f+phase))),f)
def littlefires(h):
 firebrands(1,221,(-3.,4.562,1.58),(-5.057,6.076,1.751),566,.871)
 firebrands(222,753,(6.329,7.881,1.897),(2.299,3.496,1.511),84,.727)
 # Scuffed soil just below the fork and a broken heel print.
 clay=weave('泥痕 · 老柳下',(.054,.036,.019),.675,.031)
 straw=weave('泥痕 · 败叶',(.077,.053,.029),.78,.12)
 host=add('拖痕 · 两行');span(host,1010,1175)
 r=random.Random(5217)
 for j in [-1,1]:
  for n in range(12):
   y=.143*j+r.uniform(-.046,.057)
   start=r.uniform(-.177,.27)
   t=r.uniform(.51,1.53)
   def scar(v,u):
    return (start+t*v,.347+y+.429*v+.161*v*v+.012*(u-.5)+.013*sin(6.*v),.004+.004*sin(pi*v)+.002*sin(v*32.))
   ribbon('水痕',host,straw if n%3 else clay,scar,28,4,.0008)
   for _ in range(3):
    v=r.random()
    egg('落泥',host,scar(v,1.),(r.uniform(.007,.037),.016,r.uniform(.008,.02)),clay,6)

def special(s,pl):
 assert pl=='road'
 s.frame_set(1);h=bust(s)
 common_road(h);play_road(h)
 naval(h,6,1,753);naval(h,5,754,875);naval(h,5,1468,1532)
 block(h,'e01',1,53);block(h,'e11',821,875)
 lovers(h)
 for f in ['mounted','wolf','arrow_scene','twist','drama_road','dress_extras','littlefires']:
  if f in globals():globals()[f](h)
 s.frame_set(1)
def stage_hero(s,pl):special(s,pl)

def makeup(face,k):
 if k>=10:return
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

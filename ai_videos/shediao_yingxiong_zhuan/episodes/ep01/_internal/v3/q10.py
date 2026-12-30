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
  return .995*r*sin(a),-r*.96*cos(a),.406+.146*t-.024*t*t*cos(a)+fz
 ribbon('交领 · 内衣',b,dark,band,176,37,.001)
 # Soft triangular facing with a folded overlap across the breast.
 inner=swatch("贴颈小衣",robe,.72)
 def wrap(x,t,ofs=0):
  a=(x-.5)*pi*1.12
  z=.348+.181*t+.017*a*math.sin(t*3.)+.0085*math.sin(1.9*a-.21)*t+.002*math.cos(11*a-.41)*t
  fold=.0049*math.sin(26*t+3.9*a+.42*math.sin(7*a))*t+.0013*math.cos(39*t+7.1*a)
  rx=.166-.067*t+fold;ry=.169-.009*t-.057*t**5+fold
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
  c=cubic([(side*.059,.062,.539),(side*.085,.004,.539),(side*.098,-.072,.505),(side*.074,-.136,.458),(side*.034,-.163,.405),(side*.002,-.167,.357),(-side*.049,-.163,.302),(-side*.116,-.126,.214),(-side*.135,-.094,.144)],135)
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
 dic=read(V/'retake/diction.json');assert dic['source']==dig(V/'voices.json') and dic['script']==dig(V/'articulate.py')
 tline=read(V/'timeline.json')
 cues={}
 for t in dic['items']:cues.setdefault(t['sid'],[]).append(t)
 cast={int(a['portrait']):speech(a,int(a['portrait'])) for a in list(s.objects)if int(a.get('portrait','0'))in roster}
 chins={int(o.get('portrait')):next((ch for ch in o.parent.children if simple(ch)=='颚随动'),None) for o in s.objects if o.get('portrait','')}
 smile={'a11':{1:.52},'a12':{3:.625},'a13':{2:1.08,3:.55},'a14':{3:.29},'a16':{2:-.22},'a17':{4:.33},'a18':{2:-.39},'a19':{1:-.18},'b08':{3:.635},'c14':{7:.25,3:.909},'c15':{6:.68,2:.97},'c16':{3:.93},'c17':{7:.26},'d02':{6:.34},'c34':{8:-.32},'c39':{6:.24},'c40':{6:.43},'d07':{8:.34},'e30':{6:-.37}}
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
 return cast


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
  if abs(p.x+1.52)<.102 and abs(p.y-1.274)<.103 and .851<=p.z<=.897 and nm!='咸蛋' and nm!='碟·咸蛋':
   ob.location+=Vector((.142,.154,0));print('咸蛋同盘',nm,flush=True)
  for name,a,b in [('蚕豆',-.166,.204),('咸花生',.133,.311),('豆腐干',.144,.236),('咸蛋',.142,.154)]:
   if nm==name or nm=='碟·'+name:ob.location+=Vector((a,b,0))
  if nm in ('黄酒壶','封口'):ob.location+=Vector((-.09,.091,0)if p.x< -2.35 else (.0,.111,0))
  if nm=='第三只酒盏':ob.location=Vector((-1.452,1.828,.82))
 # Re-time a half-filled cup from his palm to the other side of the table.
 tilted=add('拍案 · 酒杯');vessel(tilted,False)
 aside=add('渡口 · 推杯');vessel(aside,True,1)
 oldcup=next(o for o in s.objects if simple(o)=='陶碗'and o.parent==heads[2].parent)
 for f in range(270,380):ratio(oldcup,.00001,f)
 other=add('张十五 · 放下');vessel(other,True,1);other.location=(-1.804,1.794,.82)
 span(other,169,987)
 for f,pt in [(1,(-2.274,1.197,.82)),(298,(-2.274,1.197,.82)),(320,(-1.926,1.222,.82)),(987,(-1.926,1.222,.82))]:
  move(aside,pt,f)
 # Hands are blocked in table space. The wrist is solved back to elbow and shoulder with the original lengths.
 pour=rig(3,1,'要酒',1,72,2)
 trace=rig(3,0,'划线',169,269,True)
 passcup=rig(2,0,'推碗',270,379)
 accept=rig(3,1,'接碗',270,379)
 quiet=rig(3,0,'垂手',270,379)
 resting=rig(2,1,'倚桌',270,379)
 slam=rig(2,0,'拍案',774,927)
 guard=rig(2,1,'收袖',774,927)
 stop=rig(1,1,'压手',827,927)
 distances=[]
 # Important azimuth values: inlet side for the two hunters, river side for the storyteller.
 Z=Vector((0,0,1));Y=Vector((0,1,0));X=Vector((1,0,0))
 for f in range(1,73):
  s.frame_set(f)
  a=ease(f,5,24)-ease(f,47,70)
  extra=sin((f-22)*.29)*a
  ka(heads[3],'rotation_euler',(radians(-3+1.48*extra),0,radians(-51*a)),f)
  ka(heads[3],'delta_rotation_euler',(0,0,0),f)
  bpy.context.view_layer.update()
  pt=Vector((-1.295+.141*a,.904+.128*a,.631+.563*a+.011*extra))
  q=Quaternion(Z,radians(69.-4*extra))@Quaternion(Y,radians(-4.-62*a-4*extra))
  solve(pour,pt,q,f,distances)
 for f in range(169,380):
  s.frame_set(f)
  if f<270:
   a=ease(f,182,202);w=ease(f,201,238);release=ease(f,242,267)
   keys(s,heads[3],3,(1+9*a*(1-release),-1.4,8-14*w+9*release),(5+8*a*(1-release),0,-7),f)
   bpy.context.view_layer.update()
   tip=Vector((-1.689-.188*w,1.168+.059*w,.8282+.058*(1.-a)+.067*release))
   q=Quaternion(Z,radians(139.-18*w))@Quaternion(Y,radians(23.+3*w))
   wrist=tip-q@Vector((.163,-.0416,-.015))
   solve(trace,wrist,q,f,distances)
   u=ease(f,173,199)-ease(f,244,267)
   camera(s,(-2.411+.071*w,2.01,1.283+.039*u),(-1.604-.078*u,.817+.089*u,1.077-.217*u),42-7.9*u,f,(-1.603,.802,1.078),4.0)
  else:
   lift=ease(f,270,282);go=ease(f,298,320);leave=ease(f,323,338)
   smile=ease(f,316,351)
   keys(s,heads[2],2,(4+8*sin(pi*go)-8*smile,2*math.sin(f*.17),-15-28*smile),(6+5*lift-3*leave,0,-2.+6*go),f)
   glance=ease(f,289,308)-ease(f,322,350)
   ka(heads[3],'rotation_euler',(radians(2.1+16*glance-.92*smile),radians(-1.9-1.4*smile),radians(29-8.1*glance+7*smile)),f)
   ka(heads[3],'delta_rotation_euler',(0,0,0),f)
   bpy.context.view_layer.update()
   p=Vector((-2.274+.348*go,1.197+.025*go,.82));move(aside,p,f)
   q=Quaternion(Z,radians(4.-8*go))@Quaternion(Y,radians(6-6*leave))
   wrist=p+Vector((-.0621,-.002,.044))-q@Vector((.172,-.0143,-.015))
   wrist+=Vector((-.166*leave-.035*(1-lift),-.024*leave,.047*(1-lift)+.064*leave))
   solve(resting,Vector((-2.22+.015*smile,.774,.551)),Quaternion(Z,radians(43.)),f,distances)
   meet=ease(f,297,321)
   ask=Quaternion(Z,radians(174.-1.*meet))@Quaternion(Y,radians(6.))
   wait=Vector((-1.864+.114*(1.-meet),1.216-.138*(1.-meet),.864+.036*(1.-meet)))-ask@Vector((.172,.0143,-.015))
   solve(accept,wait,ask,f,distances)
   solve(quiet,Vector((-1.796,.735,.576)),Quaternion(Z,radians(148.)),f,distances)
   solve(passcup,wrist,q,f,distances,.17)
   up=ease(f,329,365)
   camera(s,(-1.525-.012*go,2.207-.194*up,1.342-.109*up),(-2.24+.130*go-.08*up,.972+.021*go-.097*up,.962-.048*go+.235*up),34.4-2.7*go+12.1*up,f,(-2.316+.161*go,.926+.184*go-.302*up,.998-.089*go+.268*up),5.56-2.3*up)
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
  wrist=Vector((-2.421,1.232-.081*down,.8604+.189*down+.006*abs(recoil)))
  rot=Quaternion(Z,radians(66.5))@Quaternion(Y,radians(5.73-16.73*down-1.9*recoil))
  solve(slam,wrist,rot,f,distances,.144)
  solve(guard,(-2.212+.022*hold,.746-.051*hold,.539+.033*hold),Quaternion(Z,radians(37.)),f,distances)
  if f<827:
   # The first 2 frames catch the downswing. Camera floats up only after the cup hits.
   follow=ease(f,789,815)
   camera(s,(-1.426-.024*follow,1.883-.298*follow,1.55-.232*follow),(-2.31-.042*follow,1.071-.164*follow,.876+.203*follow),35.7+2.55*follow,f,(-2.292,1.256-.38*follow,.872+.173*follow),4.63)
  else:
   q=Quaternion(Z,radians(-108.-8*(1.-meet)))@Quaternion(Y,radians(2.8+9*(1.-meet)))
   x=Vector((-2.331+.125*(1.-meet),1.48+.422*(1.-meet),.901+.131*(1.-meet)))
   solve(stop,x,q,f,distances,.265)
   follow=ease(f,854,882)
   camera(s,(-1.516-.187*follow,.812+.066*follow,1.462-.226*follow),(-2.26+.124*follow,1.738+.283*follow,.857+.216*follow),28.9+15.9*follow,f,(-2.357+.208*follow,1.405+.51*follow,.876+.162*follow),4.71)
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
def lighting(s):
 woods=[texture_wood(n,c,a)for n,c,a in [('乌木',(.06,.025,.009),2),('老杉',(.142,.065,.027),0),('竹梗',(.214,.108,.041),2),('松木',(.223,.111,.049),0),('槽木',(.09,.036,.014),0)]]
 jade=weave('土青釉',(.053,.105,.087),.238,.017)
 rattan=weave('藤黄',(.257,.142,.056))
 cord=weave('荨麻绳',(.211,.142,.068))
 iron=weave('黑铁',(.032,.025,.019),.351,.0)
 lid=weave('酒坛封布',(.308,.033,.011),.711,.18)
 grey=weave('麻幔',(.233,.163,.084),.784,.233)
 dark=weave('老酒坛',(.051,.018,.007),.287,.0)
 linen=weave('旧幌',(.268,.145,.047),.64,.07)
 def circle(p,center,r,d,m,g=0):
  pts=[(center[0]+r*cos(a),center[1]+r*sin(a),center[2]+g*math.sin(3*a))for a in np.linspace(0,math.tau,40)]
  return tube('竹络',p,pts,d,m,7)
 rng=random.Random(112)
 back=add("壁 · 酤酒")
 def jar(x,y,z,sz,p=back,capped=True):
  q=add("缸",None,p,(x,y,z));q.scale=(sz,sz,sz)
  wheel('罐',q,(0,0,0),[(0,.115),(.016,.122),(.109,.163),(.245,.186),(.29,.167),(.34,.074),(.39,.071),(.395,.086),(.411,.086),(.405,.062),(.324,.058)],dark if rng.random()>.133 else jade,27)
  circle(q,(0,0,.016),.122,.005,woods[4])
  if capped:
   wheel('封布',q,(0,0,0),[(.325,.131),(.354,.085),(.378,.077),(.406,.095),(.423,.076),(.424,.001)],lid,24)
   for j in range(3):circle(q,(0,0,.357+.009*j),.087,.0065,cord,.003)
  for j in range(3):circle(q,(0,0,.104+.069*j),.163+.0107*j,.005,rattan)
  for a in range(0,9):
   t=a*math.tau/9
   tube('扎篾',q,[(r*cos(t),r*sin(t),z) for z,r in ((.001,.115),(.105,.168),(.25,.19),(.296,.169),(.35,.076))],.0031,rattan)
 # Two units, both against real wall positions.
 for cx,y,z,unit in [(-2.944,4.449,0,2.09),(2.935,4.48,0,2.08)]:
  rack=add("酒格",None,back,(cx,y,z))
  for side in [-1,1]:
   box('格柱',rack,(side*unit*.5,0,.89),(.098,.451,1.78),woods[0],.009)
  for i in range(4):
   h=.025+.51*i
   box('架板',rack,(0,0,h),(unit+.16,.505,.059),woods[1],.006)
   box('沿',rack,(0,-.241,h+.034),(unit+.166,.025,.043),woods[2],.005)
   for k in range(5):
    if i==3 and k not in (0,3):continue
    if i==1 and k==2:continue
    jar(-.783+k*.391,.012+rng.uniform(-.07,.06),h+.03,rng.uniform(.564,.947),rack,rng.random()>.33)
  for n in range(4):
   box('背板',rack,(0,.237,.192+.401*n),(unit,.076,.366),woods[1])
 # Stack of wooden bowls, a pair of hanging herb bundles and pebble-stained wall.
 for j in range(4):wheel('叠起的食碗',back,(-2.929,4.36,.577+j*.018),[(0,.052),(.038,.081),(.068,.104),(.085,.11),(.087,.106),(.026,.048)],jade)
 leaf=weave('晾菜 · 褐绿',(.079,.068,.024))
 for i in range(3):
  cx=-2.813-.385*i;cy=4.13
  tube('晒索',back,[(cx,cy,2.195),(cx,cy,2.89)],.006,cord)
  for j in range(37):
   n=cx+rng.uniform(-.16,.16);d=cy+rng.uniform(-.102,.102)
   tube("菜梗",back,[(cx,cy,2.305),(n*.31+cx*.69,d*.3+cy*.7,2.17),(n,d,rng.uniform(1.81,2.015))],.006,rng.choice([leaf,rattan,leaf,woods[1]]))
   egg("菜叶",back,(n,d,rng.uniform(1.802,1.997)),(.013,.022,.104),leaf,7)
 # Lamp filaments are placed above the axes, not in the actors' eyelines.
 paper=weave('剪纸灯',(.467,.183,.044),.68,.21)
 bs=paper.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(1.,.334,.057,1);bs.inputs['Emission Strength'].default_value=2.73
 for x,y,z in [(-3.257,3.32,2.16),(1.528,3.842,2.073),(-3.48,-.92,2.103),(-1.084,4.216,2.406)]:
  c=add('笼烛',None,back,(x,y,z))
  tube('提灯线',c,[(0,0,.241),(0,0,1.21)],.006,iron)
  wheel('红绢',c,(0,0,0),[(-.203,.119),(-.164,.176),(-.081,.195),(.064,.193),(.159,.169),(.201,.109)],paper,37)
  for i in (-1,1):
   wheel("灯座",c,(0,0,0),[(i*.186,.139),(i*.209,.139),(i*.232,.103),(i*.233,.002)],woods[0])
   circle(c,(0,0,i*.173),.172,.007,iron)
  for i in range(11):
   a=i*math.tau/11;tube('灯骨',c,[(r*cos(a),r*sin(a),z)for z,r in ((-.202,.12),(-.163,.178),(-.08,.197),(.067,.195),(.157,.173),(.197,.111))],.0038,woods[4])
  d=bpy.data.lights.new('灯焰','POINT');d.color=(1,.381,.123);d.energy=27.;d.shadow_soft_size=.246
  add("檐下灯光",d,None,(x,y-.208,z-.179))
 # Old foot rails are just high enough that the seated men can put their soles down.
 for y,l in [(1.074,1.422),(1.826,1.091)]:
  box('踏脚',back,(-2.024,y,.045),(l,.389,.09),woods[4],.012)
 # Two real crutches beside Qu San's seat. Weathered feet and wound fabric underarm supports.
 for j in range(2):
  ends=((1.602+j*.177,3.907-j*.087,.032),(1.373+j*.191,4.145-j*.049,1.134-.053*j))
  a,b=map(Vector,ends);stick=add('曲三 · 木拐'+str(j+1),None,None,a)
  stick.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();stick.rotation_euler.rotate_axis('Z',-.634)
  h=(a-b).length
  rod('乌木拐杖',stick,(0,0,.0),(0,0,h-.041),.018,woods[0],16,.024)
  for u in (-1,1):
   rod('拐杖叉',stick,(0,0,h-.195),(u*.068,.0,h-.009),.014,woods[1],12,.016)
  rod('拐杖横梁',stick,(-.131,0,h),(.131,0,h),.027,woods[1],16)
  rod('藤缠',stick,(-.109,0,h),(.109,0,h),.031,cord,16)
  for k1 in range(14):rod('扎线',stick,(-.105+.016*k1,0,h),(-.101+.016*k1,0,h),.033,woods[2]if k1%2 else rattan)
  for z in (0.015,.061,h-.195,h-.219,h-.246):circle(stick,(0,0,z),.025,.004,iron)
  rod('拐杖足',stick,(0,0,-.026),(0,0,.044),.021,iron)
 # Let the architecture remember repeated use. Low wall rails, reed blind at the opening, scarred plank top.
 # Plank seams and rope handles on the low casks to camera left.
 for j in range(3):
  rack=add('后墙 · 斗柜',None,back,(-4.163,.042+1.041*j,.0))
  box('柜面',rack,(.084,.001,1.277),(.852,.991,.041),woods[1])
  box('斗柜前挡',rack,(.485,.0,.628),(.021,.984,1.238),woods[4])
  for i in range(8):
   box('老杉直板',rack,(.504,(i-3.5)*.12,.611),(.031,.116,1.175),woods[4 if i%3 else 0])
  for i in (-1,1):
   for k in (0,1):
    box('框',rack,(.527,i*(.035+k*.405),.611),(.042,.059,1.17),woods[1])
    box('门闩',rack,(.527,i*.238,.118+k*.998),(.035,.384,.089),woods[1])
   a=i*.101
   egg("铁铺首",rack,(.548,a,.734),(.024,.049,.051),iron,12)
   tube('扣环',rack,[(.574,a+.044*cos(t),.692+.047*sin(t)) for t in np.linspace(0,math.tau,32)],.0055,iron,8)
   for k in (.256,.981):
    box("护叶",rack,(.551,.410*i,k),(.006,.102,.043),iron)
    egg("铆钉",rack,(.560,.380*i,k),(.007,.009,.009),woods[2],7)
  for i in range(2):jar(.11,.449*i-.245,1.301,.87-.139*i,rack)
 for i in range(3):
  y=4.687
  box('横额',back,(-.001,y,2.758+.061*i),(1.861,.19,.085),woods[1],.008)
 for j in range(36):
  z=2.467+j*.0141
  rod('竹帘',back,(-.725,4.625,z),(.724,4.625,z),.0081,rattan if j%4 else woods[3],8)
 for j in (-1,1):rod('卷帘绳',back,(j*.482,4.612,2.459),(j*.482,4.612,2.966),.006,cord)
 for x in [-.716,.716]:
  box('包柱',back,(x,4.61,1.439),(.162,.149,2.859),woods[0],.017)
 box('外檐侧台',back,(0,5.269,.028),(2.67,1.81,.091),woods[3])
 for j in range(-5,6):
  box('楼外栏杆',back,(j*.523,6.132,.477),(.043,.045,.828),woods[0])
 box('岸栏',back,(0,6.132,.844),(5.321,.082,.073),woods[1],.014)
 for z in (.239,.557):box('望柱',back,(0,6.132,z),(5.291,.038,.051),woods[1],.01)
 # Narrow cracks between boards and broken reflected window light. Keep calibrated z=.820.
 for j in (1,2,3,4):
  box("案上木缝",back,(-2.,1+.192*j,.81991),(1.662,.00218,.00062),woods[0],0)
 for j in range(52):
  x=rng.uniform(-2.766,-1.33);y=rng.uniform(1.02,1.938)
  tube('刮痕',back,[(x,y,.82004),(x+.048,y+.0003,.82006),(x+.082,y+.001,.82004)],.00019,woods[2])
 for ob in s.objects:
  if ob.type=='LIGHT'and ob.data.type=='AREA':
   if '反光板'in ob.name:ob.data.energy*=.538
   if '格窗'in ob.name:ob.data.color=(1.,.762,.529);ob.data.energy*=1.07
 # The lintel opening above the door is a wooden transom with a paper backing under the eave.
 box('透光封檐',back,(0.,4.68,3.412),(2.01,.038,1.203),grey,.003)
 for h in (2.966,3.461,3.896):
  box('门楣木挡',back,(0.,4.591,h),(1.898,.126,.092),woods[0],.009)
 for ix in range(-7,8):
  box('气窗',back,(ix*.115,4.571,3.41),(.032,.071,.951),woods[1],.002)
 for x in (-.73,.73):
  box('门簪',back,(x,4.54,3.351),(.139,.185,1.337),woods[0],.013)
 for ix in range(2):
  c=[-.921,.884][ix]
  box('外檐',back,(c,6.075,1.751),(.12,.121,3.482),woods[0],.01)
 box('过梁',back,(0,6.141,2.723),(3.366,.165,.17),woods[0],.009)
 # Smaller objects just beyond the gate break up the edge of the river, keeping the doorway open.
 strawcols=[weave('江畔芦叶·'+str(j),c,.67,.2)for j,c in enumerate([(.092,.096,.028),(.194,.15,.054),(.295,.221,.108),(.126,.158,.051)])]
 rng2=np.random.default_rng(87634)
 stems=[];plumes=[];roots=[]
 for group in range(18):
  x=-3.111+6.156*group/17;y=6.833+.355*sin(group*1.637)
  s0=1.08-.398*math.exp(-((x-.377)/.512)**2)
  for n in range(18):
   h=rng2.uniform(.731,1.653)*s0;dx=rng2.uniform(.031,.554)
   foot=np.array([x+rng2.normal(0,.095),y+rng2.normal(0,.116),-.331])
   t=np.linspace(0.,1.,8)[:,None]
   stem=foot+t*np.array([rng2.uniform(-.188,.277),rng2.uniform(-.316,.308),h])+t*t*np.array([dx,0.,-.61*dx])
   stems.append(stem)
   for kx in (-1,1):
    leaf=stem[3]+t*np.array([kx*.195,.12*kx,.667*h])+t**2*np.array([.24,0.,-.412*h])
    roots.append(leaf)
   if n%4==1:
    for bx in range(9):
     plume=stem[-1]+t*(np.array([.092,.0,.184])+rng2.normal(0.,.033,3))
     plumes.append(plume)
 for label,parts,widths,shades in [('丰水岸',stems,[.0048,.0046,.0044,.0041,.0039,.0031,.0029,.0025],strawcols),('苇叶',roots,[.0018,.0054,.0082,.0089,.009,.008,.0049,.0004],strawcols),('芦花',plumes,[.0014,.0037,.0054,.0049,.0039,.0025,.0019,.00043],[grey,cord])]:
  filaments(label,back,parts,[widths]*len(parts),rng2.integers(0,len(shades),size=len(parts)),shades,4)
 for ob in list(back.children_recursive):
  if ob.type in ('MESH','CURVE'):ob['location_asset']=True
 return back


def makeup(face,k):
 hair(face,k);garment(face,k);shortcoat(face,k);groom(face,k)
def device():
 prefs=bpy.context.preferences.addons['cycles'].preferences
 prefs.compute_device_type='OPTIX';prefs.get_devices()
 assert any(d.type=='OPTIX' for d in prefs.devices)
 for d in prefs.devices:d.use=d.type=='OPTIX'
def try_look(pl,actors,frames):
 global s
 s,base,filename,record=opening(pl)
 device();s.frame_set(frames[0])
 for obj in list(s.objects):
  k=int(obj.get('portrait','0'))
  if k in actors:makeup(obj,k)
 animateSpeech(s,record,actors)
 if pl=='inn':
  lighting(s);print('IK',max(staging(s)),flush=True)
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

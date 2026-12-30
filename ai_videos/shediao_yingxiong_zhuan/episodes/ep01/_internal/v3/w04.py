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
 if k==6 and j==0:hint=inv.to_quaternion()@Vector((-.68,.497,-.18))
 if k==6 and j==1:hint=inv.to_quaternion()@Vector((-.21,-.91,.13))
 if k==8 and j==0:hint=inv.to_quaternion()@Vector((.64,-.881,-.098))
 if k==8 and j==1:hint=inv.to_quaternion()@Vector((.64,.826,-.059))
 if k==8:
  sidehint=Vector((((1-2*j)*.956),-.11,-.431))
  hint=hint.lerp(sidehint,ease(f,74,112))
 if k==6:
  # The arm is raised a second time to touch the paper flower.
  if j==0:hint=hint.lerp(Vector((.83,-.08,-.861)),ease(f,184,212)-ease(f,459,492))
  else:hint=inv.to_quaternion()@Vector((-.816,-.463,-.174))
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
   z=.114*lift-.293*max(0.,t-.324)-.0256*t*cos(phi*1.73+.17)-.005*sin(9*phi+3*t)*t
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
   return x,y,-.092-.155*t+.0191*(.5-t)*cos(psi*2)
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
 for u in (-1,1):
  def strap(t,a):
   x=.163-.026*t+(a-.5)*.071
   return u*x,-.142-.042*sin(t*pi)+.015*a,.303+.181*t-.031*a
  ribbon("袒甲 · 襻",body,skin,strap,25,21,.004)
  for a in (.086,.914):tube("袒甲铜边",body,[strap(i/29.,a)for i in range(30)],.0015,copper)
  for t in (.271,.563,.837):egg("铜钉",body,strap(t,.471),(.005,.005,.006),copper,10)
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

def waterfront(s,g,wood):
 rng=random.Random(52903)
 rr=np.random.default_rng(52907)
 # Canal cuts through the market. All architecture is three-dimensional, including behind the landing.
 tile=weave("水乡 · 青瓦",(.052,.057,.06),.6,.08)
 tileDark=weave("水乡 · 墨瓦",(.026,.024,.028),.811,.024)
 chalk=[weave('粉墙'+str(i),v,.79,.071)for i,v in enumerate([(.513,.412,.316),(.372,.312,.241),(.662,.57,.418),(.319,.232,.156)])]
 slab=weave("堤石",(.101,.086,.063),.872,.034)
 lower=weave("石缝",(.032,.027,.024),.849,.017)
 # Sky behind the roofs. Slow change in colour through the waterline.
 sky=emit("烟雨 · 天色",(.423,.511,.574),.97)
 cloud=box("薄雾 · 远天",g,(0,61,7),(182,.1,47),sky,0);cloud.visible_shadow=False
 e=sky.node_tree
 coord=e.nodes.new("ShaderNodeTexCoord");spl=e.nodes.new("ShaderNodeSeparateXYZ")
 e.links.new(coord.outputs["Generated"],spl.inputs[0])
 ramp=e.nodes.new("ShaderNodeValToRGB");e.links.new(spl.outputs[2],ramp.inputs[0])
 grad=ramp.color_ramp
 grad.elements[0].position=.316;grad.elements[0].color=(1.,.652,.349,1)
 grad.elements[1].position=.87;grad.elements[1].color=(.254,.435,.647,1)
 for st,cs in ((.367,(1.,.791,.547,1)),(.479,(.568,.573,.606,1))):grad.elements.new(st).color=cs
 e.links.new(ramp.outputs[0],e.nodes.get('Principled BSDF').inputs["Emission Color"])
 # The canal lies a floor below. Vary the geometry as well as its normals.
 water=weave("嘉兴 · 河水",(.053,.096,.093),.218,.036)
 nt=water.node_tree;bs=nt.nodes.get('Principled BSDF')
 bs.inputs['Roughness'].default_value=.204
 bs.inputs['Metallic'].default_value=.367
 bs.inputs['Specular IOR Level'].default_value=.472
 for el in nt.nodes:
  if el.type=='VECT_MATH':el.inputs[1].default_value=(3.6,32.,5.)
  if el.type=='BUMP':el.inputs['Strength'].default_value=.579;el.inputs['Distance'].default_value=.047
 def swell(t,u):
  x=(t-.5)*48;y=3.41+u*13.71
  return x,y,-3.186+.012*sin(x*2.473+32*y+.61*sin(x*3.14))+.006*sin(77*y+5*x)+.027*cos(14.179*y+sin(x*2.12))+.035*sin(.557*x+4.31*y)
 pond=ribbon("运河 · 晚照",g,water,swell,146,155)
 for f in (1,115,237,380,493,587):
  move(pond,(.11*sin(f*.014),-.24*f/587,.011*cos(f*.031)),f)
 stone=Inlay("河埠 · 石阶",g)
 stone.put((0.,15.33,-2.547),(46,1.14,1.72),lower)
 for j in range(4):
  for n in range(-22,23):
   stone.put((n*1.02+(j%2)*.47,14.721,-3.15+.411*j),(1.012,1.043,.406),slab if (j*n)%4 else wood[10])
 stone.put((0,16.,-1.541),(50.,4.4,.411),slab)
 for i in range(12):stone.put((3.752,14.96-.247*i,-1.414-.173*i),(3.42,.311,.221),slab)
 stone.bake(.017)
 lamps=emit("河埠人家 · 暖灯",(.771,.331,.094),.59)
 glass=weave("河埠人家 · 暗窗",(.015,.009,.005),.789,.06)
 houses=Inlay("河埠对岸 · 商铺与粉墙",g)
 tiles=Inlay("民居 · 叠瓦",g)
 for line in range(2):
  x=-30.5
  for n in range(14):
   width=rng.uniform(3.56,5.81)
   cx=x+width*.5;y=(17.6 if line==0 else 24.7)+rng.uniform(-.6,.2)
   height=rng.choice([2.88,4.89,5.44,5.74]) if line==0 else rng.uniform(6.3,8.64)
   top=height-1.36
   half=width*.5
   wall=rng.choice(chalk)
   houses.put((cx,y+1.502,(top-1.39)/2),(width,3.1,top+1.39),wall)
   for b in (x+.097,x+width-.097):
    houses.put((b,y-.111,(top-1.39)/2),(.144,.158,top+1.39),wood[1])
    if n%3:
     for j in range(3):
      houses.put((b,y+1.511,top+.224+j*.357),(.164,4.286-j*1.052,.386),wall)
      houses.put((b,y+1.511,top+.418+j*.357),(.214,4.377-j*1.052,.071),tileDark)
   for j in (1.,.36):
    if j<.9 and height<4.:continue
    z=top-(1.716 if j>.7 else 3.986)
    for a in range(4):
     x0=x+width*(a+.584)/4.205
     wi=(width-.44)/4
     houses.put((x0,y-.111,z+.462),(wi*.958,.074,1.021),lamps if rng.random()<.171 else glass)
     for dx in (-.484,-.224,.024,.267,.49):
      houses.put((x0+wi*dx,y-.182,z+.462),(.044,.096,1.129),wood[1])
     for zz in (-.059,.198,.827,1.021):
      houses.put((x0,y-.172,z+zz),(wi,.077,.047),wood[0])
    houses.put((cx,y-.228,z-.217),(width,.311,.169),wood[0])
   for sd in (1,-1):
    tiles.put((cx,y+1.512+sd*1.234,top+.301),(width+.377,2.722,.169),tile,(-sd*.318,0,0))
    if line:continue
    for i in range(round(width/.176)):
     tiles.put((x+.113+.176*i,y+1.512+sd*1.238,top+.416),(.073,2.787,.102),tileDark,(-sd*.318,0,0))
   tiles.put((cx,y+1.515,top+.814),(width+.42,.19,.243),tileDark)
   if height>4.5:
    tiles.put((cx,y-.601,.938),(width+.088,1.317,.105),tile,(.274,0.,0.))
    houses.put((cx,y-.091,1.191),(width+.122,.265,.147),wood[0])
   x+=width+.077
 houses.bake(0);tiles.bake(0)
 # Moored boat with bamboo awning. A shorter barge is seen through the next room's grating.
 shade=weave("篷 · 暗麻",(.267,.154,.066),.822,.081)
 def boat(x,y,z,ang,w):
  m=add('乌篷船',None,g,(x,y,z));m.rotation_euler.z=ang;m.scale=(w,w,w)
  b=Inlay("船弦 · 木构",m)
  for side in (-1,1):
   def profile(a,t):
    st=2*a-1
    return st*2.761,side*(.325+.326*t)*max(.0,1.-st**4)**.59,-.11+.432*t+.195*(st**4)
   ribbon('篷船 · 舷板',m,wood[3],profile,43,6,.032)
   tube('篷船 · 收边',m,[profile(n/36,1.)for n in range(37)],.031,wood[6],9)
  for i in range(-9,10):
   b.put((i*.242,0,.104+.171*(i/10.)**4),(.239,1.037*(1.-(i/10.)**4)**.577,.058),wood[8])
  b.bake()
  def roof(t,a):
   return (t-.51)*2.12,.644*cos(pi*a),.289+.853*sin(pi*a)
  ribbon("毛竹篷",m,shade,roof,16,38,.013)
  for i in range(8):
   tube('竹编',m,[roof(i/7,j/23.)for j in range(24)],.024,wood[7],7)
  rod("橹",m,(1.6,.1,.29),(2.929,-1.33,-.317),.041,wood[4],11)
  for f in (1,76,141,283,403,525,587):
   move(m,(x+.029*sin(.019*f),y,z+.008+.045*cos(.031*f)),f)
   ka(m,'rotation_euler',(.016*sin(.035*f),.0079*cos(f*.032),ang+.014*cos(f*.015)),f)
 boat(2.739,8.538,-3.154,.358,.97)
 boat(-5.662,11.915,-3.163,-.219,.81)
 boat(9.76,12.154,-3.14,-.181,1.071)
 evergreen=[weave('烟柳'+str(i),c,.716,.081) for i,c in enumerate([(.021,.038,.01),(.087,.113,.028),(.117,.138,.021),(.203,.163,.022),(.389,.269,.052)])]
 # Loose foliage, swept across both edges of the balcony. Use bent twigs, not camera cards.
 def willow(x,y,z,w,rootno):
  tree=add('岸柳',None,g,(x,y,z))
  tree.scale=(w,w,w)
  bark=wood[1]
  stem=[(0.,0.,-1.048),(.04,-.056,.23),(.14,.166,1.278),(.052,-.126,3.27),(.364,.161,3.701),(.317,.064,4.56),(.072,.016,5.657)]
  filaments('柳干',tree,[cubic(stem,31)],[np.linspace(.243,.078,32)],[0],[bark],12)
  stems=[];width=[];points=[];faces=[];idx=[]
  for j in range(9):
   a=math.tau*(j+.121)/9+.719*x;L=rng.uniform(1.074,2.411)
   p0=np.array((.292,.069,rng.uniform(3.597,4.139)))
   p1=np.array((cos(a)*L*.439,sin(a)*L*.481,4.92+rng.random()*.41))
   p2=np.array((cos(a)*L,sin(a)*L,5.273+rng.random()*.655))
   q=cubic([p0,p1,p2],19)
   filaments('柔枝',tree,[q],[np.geomspace(.113,.026,20)],[0],[bark],8)
   for i in range(20):
    t=8+i%12;P=q[t]
    v=rng.random()*1.13-.561
    scale=rng.uniform(.67,1.42)
    path=[]
    for b in np.linspace(0.,1.,12):
     l=P+np.array([.479*cos(a+v*2)*b+.04*sin(b*10+a),.493*sin(a+v*2)*b+.07*cos(b*7+v),.14*b-2.073*b**1.28*scale])
     path.append(l)
     if b<.05:continue
     for step in (-1,1):
      th=a+step+rng.uniform(-.49,.49)
      target=l+np.array([.114*step*sin(th),.049*cos(th),rng.uniform(-.25,-.081)])
      off=np.array([.021*cos(th),-.017*step*sin(th),rng.uniform(-.026,.026)])
      center=.55*target+.45*l;pt=len(points)
      points.extend([l,center+off,target,center-off])
      faces.append((pt,pt+1,pt+2,pt+3));idx.append(rng.choice([0,1,1,2,3,4]))
    stems.append(path);width.append(np.linspace(.0069,.001,12))
  leaves=surface('风中柳叶',tree,points,faces,evergreen,idx)
  twigs=filaments('垂柳',tree,stems,width,[0]*len(stems),[bark],5)
  for ob in (leaves,twigs):
   for f in range(1,588,13):
    ka(ob,'rotation_euler',(.008*sin(f*.045+rootno)+.004*cos(f*.023),.011*cos(f*.037+rootno),.012*sin(f*.028)),f)
 for idx,(x,y,z,w)in enumerate([(-2.576,5.723,-2.706,1.186),(4.269,5.152,-2.731,1.211),(-8.31,15.25,-1.43,.925),(6.623,15.126,-1.42,1.047)]):
  willow(x,y,z,w,idx)

def stay(s):
 g=field(s,'last');wood=patina()
 rng=random.Random(746)
 # The mouth of the corridor occupies x=[.34,1.81]. The table stays in the previous blocking.
 table=furniture(g,wood)
 seats(g,wood,-.681,.266,pi-.229,False)
 seats(g,wood,.719,.192,-.196)
 cup_art(s,g,wood)
 screen=Inlay('临水 · 落地长窗',g)
 deck=Inlay('临水 · 楼面',g)
 porch=Inlay('临水 · 外廊',g)
 lintel=Inlay('挂落 · 斗拱',g)
 paper=emit('油纸灯影 · 斜日',(.634,.471,.272),.193)
 blind=weave("挂帘 · 纱",(.379,.267,.152),.923,.213)
 p=weave("石灰泥墙",(.312,.23,.14),.832,.049)
 for i in range(33):
  y=-4.03+i*.251
  for j in range(-1,3):
   x=-1.55+3.41*j+.77*(i%3)
   deck.put((x,y,-.048),(3.406,.247,.086),rng.choice([wood[0],wood[2],wood[4],wood[9]]))
 for i in range(14):
  x=(i-6.5)*.823
  deck.put((x,.0,-.158),(.149,8.78,.149),wood[3])
 for y in (-3.986,1.876,3.81):
  deck.put((0.,y,-.212),(11.38,.268,.293),wood[3])
  deck.put((0.,y,2.799),(11.38,.221,.223),wood[3])
  deck.put((0.,y-.015,2.624),(11.38,.183,.046),wood[6])
  for x in (-4.4,-2.225,.222,1.946,4.414):
   h=6.867 if y>1.9 else 3.062
   rod('漆柱',g,(x,y,2.968-h),(x,y,2.968),.094,wood[5],22)
   for z in (.024,.069,2.467,2.538):deck.put((x,y,z),(.213,.211,.041),wood[0])
   for k in (1,-1):
    for j in range(3):lintel.put((x+k*(j*.053+.139),y,2.491+.067*j),(.143+j*.094,.199,.066),wood[j])
 deck.put((0.,-.591,3.062),(12.6,11.478,.133),wood[10])
 for i in range(23):
  x=(i-11)*.583
  deck.put((x,-.384,2.939),(.099,10.743,.108),wood[0])
  if i%3==0:deck.put((x,-.395,2.843),(.158,10.09,.174),wood[3])
 for u in (-1.,1.):
  x=4.469*u
  deck.put((x,-.713,1.348),(.181,5.419,2.762),p)
  for j in range(21):deck.put((x-.121*u,-3.047+j*.241,.416),(.066,.233,.846),wood[0])
  for j in range(5):deck.put((x-.113*u,-3.361+j*1.271,1.509),(.124,.124,2.941),wood[3])
 deck.put((0,-3.756,1.53),(10.4,.171,3.214),wood[0])
 deck.bake(.0028);lintel.bake(.0021)
 # Open casements to the left of the entrance. Small woodwork catches the edge of the setting sun.
 for x0,x1 in [(-4.36,-2.295),(-2.157,-1.071),(-.995,.147),(2.031,3.173),(3.226,4.343)]:
  W=x1-x0;mid=(x1+x0)*.5;y=1.876
  for i in range(8):
   screen.put((x0+W*(i+.5)/8,y,.308),(W/8-.005,.073,.615),wood[1 if i%3 else 3])
  for z in (.032,.576,.612,2.147,2.414):screen.put((mid,y,z),(W,.143,.047 if z!=.612 else .094),wood[0])
  for i in range(2):
   a=x0+(i+.028)*W*.5;b=x0+(i+.972)*W*.5
   latticed(screen,a,b,y,.689,2.133,wood,paper if x0< -1.01 or x0>2 else None,.134,.016)
  latticed(screen,x0,x1,y,2.195,2.524,wood,None,.192,.013)
 for x in (-1.037,.131,2.037,3.201):screen.put((x,1.876,1.242),(.073,.078,2.476),wood[1])
 screen.put((1.084,1.889,.026),(1.556,.157,.056),wood[4])
 screen.put((1.091,1.875,2.243),(1.617,.239,.139),wood[3])
 latticed(screen,.338,1.831,1.875,2.317,2.562,wood,None,.154,.013)
 screen.bake(.0021)
 for k in (-1,1):
  p0=add('铜铰 · 东扇'if k>0 else '铜铰 · 西扇',None,g,((1.831 if k>0 else .338),1.871,.003))
  p0.rotation_euler.z=radians(-102 if k>0 else 83.)
  leaf=Inlay("长窗门扇",p0)
  l,r=(.018,.737)if k<0 else (-.737,-.018)
  latticed(leaf,l,r,0,.738,2.062,wood,None,.155,.019)
  for x in (l,r):leaf.put((x,0,.354),(.048,.057,.761),wood[1])
  for z in (.053,.611,.703,.776,2.114):leaf.put(((l+r)*.5,0,z),(.754,.053,.066),wood[0])
  leaf.put(((l+r)*.5,.0,.35),(.695,.042,.57),wood[1])
  for z in (.148,.518):leaf.put(((l+r)*.5,-.019,z),(.521,.027,.035),wood[0])
  for x in [l+.114,r-.114]:leaf.put((x,-.018,.328),(.026,.032,.431),wood[1])
  warm=metal("门环 · 旧铜",(.22,.106,.024))
  tube("叩门",p0,[(-k*.622+.047*cos(i*pi/18),-.039,.761+.049*sin(i*pi/18))for i in range(37)],.007,warm,9)
  leaf.bake(.0018)
 # The corridor runs parallel to the water. It remains passable from the door to both sides.
 y=3.633
 for i in range(12):
  x=(i-5.5)*.818
  for u in (-1,1):
   porch.put((x+.324*u,y,.402),(.067,.079,.831),wood[1])
   porch.put((x+.324*u,y,.827),(.083,.126,.043),wood[4])
  for j in range(5):porch.put((x+(j-2)*.127,y,.334),(.035,.046,.497),wood[1])
  for z in (.127,.52,.586,.774):porch.put((x,y,z),(.819,.062,.039),wood[4])
  for u in (-1,1):
   porch.line((x-u*.038,y,.685),(x+.132*u,y,.596),.026,.037,wood[1])
   porch.line((x-u*.038,y,.685),(x+.132*u,y,.768),.026,.037,wood[1])
 porch.put((0.,y,.852),(10.419,.17,.086),wood[0]);porch.bake(.0031)
 # Reed blinds. Vary the hem from window to window.
 sand=Inlay("湘帘 · 竹丝",g)
 for j,(x0,x1)in enumerate([(-4.3,-2.291),(-2.167,-1.05),(-1.05,.118),(2.149,3.178)]):
  for i in range([51,31,16,42][j]):
   sand.put(((x0+x1)*.5,1.714,2.332-.0126*i),(x1-x0,.007,.0118),wood[6 if i%4 else 0])
  for k in range(3):sand.put((x0+(k+.5)*(x1-x0)/3,1.698,2.202-.053*j),(.0047,.0058,.401+.039*j),wood[3])
 sand.bake(0)
 waterfront(s,g,wood)
 # A small lacquered sideboard and river blossoms, separate from the actors and the two bowls.
 def stoneware(at,w,n):
  p=add(n,None,g,at);p.scale=(w,)*3
  blue=weave("汝色瓷",(.063,.137,.141),.293,.03)
  wheel("梅瓶",p,(0,0,0),[(0,.081),(.017,.084),(.04,.083),(.281,.126),(.314,.122),(.366,.061),(.393,.041),(.43,.044),(.439,.06),(.449,.061),(.45,.052),(.44,.046),(.389,.033),(.369,.006)],blue,36)
  twig=wood[3]
  buds=[weave('迎春'+str(j),c,.768,.23)for j,c in enumerate([(.92,.457,.063),(.997,.537,.104),(.897,.263,.031)])]
  for w0 in range(6):
   l=rng.uniform(.28,.57);q=.739+w0*2.331
   path=cubic([(0,0,.37),(.014*sin(q),.014*cos(q),.462),(.19*l*sin(q),.21*l*cos(q),.573),(.55*l*sin(q),.57*l*cos(q),.752),(.69*l*sin(q),.701*l*cos(q),.471+l)],22)
   filaments("斜枝",p,[path],[np.geomspace(.0061,.0011,len(path))],[0],[twig],6)
   for z in (10,14,17,19,21):
    bx=path[z]+np.array([rng.uniform(-.048,.053),rng.uniform(-.043,.064),rng.uniform(.031,.093)])
    rod("细枝",p,path[z],bx,.0028,twig,6,.0012)
    for i in range(5):
     q=i*2*pi/5+z
     ob=egg("落英",p,bx+np.array([.013*cos(q),.003,.012*sin(q)]),(.007,.0079,.0144),rng.choice(buds),7)
     ob.rotation_euler.y=-q
 cred=Inlay('描金柜',g)
 for x0 in (-1.771,2.686):
  cred.put((x0,1.47,.663),(1.083,.521,.060),wood[0])
  for u in (-1,1):
   for a in (1,-1):cred.put((x0+.428*u,1.47+.191*a,.309),(.054,.052,.633),wood[1])
   cred.put((x0,1.47+.187*u,.508),(.913,.056,.201),wood[1])
  cred.put((x0,1.47,.142),(.887,.451,.019),wood[0])
 cred.bake(.0027)
 stoneware((-1.681,1.361,.695),.809,'江南 · 迎春')
 stoneware((2.746,1.515,.695),.934,'嘉兴 · 插瓶')
 for j in range(6):
  x=-3.211+.619*j;W=.586;y=-2.31+.109*(j%2)
  panel=Inlay('客栈 · 隔扇',g)
  panel.put((x,y,.312),(W,.043,.618),wood[2])
  parch=emit('素纱 · 透光',(.387,.197,.086),.201+.019*j)
  latticed(panel,x-.291,x+.291,y,.635,1.774,wood,parch,.191,.012)
  for side in (-1,1):panel.put((x+.294*side,y,.927),(.031,.074,1.856),wood[9])
  for z in (.134,.566,1.758,1.821):panel.put((x,y,z),(W,.068,.043),wood[5])
  panel.bake(.0021)
 table2=Inlay('灯台',g)
 table2.put((-1.019,-1.813,.719),(.884,.428,.061),wood[0])
 for u in (-1,1):
  for a in (-1,1):table2.put((-1.019+u*.337,-1.813+a*.174,.343),(.043,.044,.681),wood[2])
 table2.bake(.004)
 stoneware((-1.297,-1.867,.752),.837,'隔扇 · 梅瓶')
 warm=emit('茶灯 · 烛芯',(1.,.33,.054),3.54)
 paperlamp=emit('茶灯 · 油纸',(.806,.247,.053),1.34)
 center=(-.844,-1.733,.749)
 p=add('长明灯',None,g,center)
 for i in range(5):
  wheel('灯座',p,(0.,0.,.019*i),[(0.,.075-.008*i),(.017,.071-.008*i),(.021,.073-.008*i)],wood[4])
 wheel('灯明',p,(0.,0.,.086),[(0.,.05),(.017,.099),(.065,.112),(.219,.112),(.266,.099),(.284,.05)],paperlamp,16)
 for z in (.099,.135,.299,.353):wheel('灯圈',p,(0.,0.,z),[(0.,.113),(.007,.112)],wood[2],18)
 for j in range(8):
  a=pi*j/4
  rod('灯骨',p,(.112*cos(a),.112*sin(a),.104),(.112*cos(a),.112*sin(a),.355),.003,wood[5],6)
 egg('烛火',p,(0.,0.,.312),(.018,.017,.082),warm,16)
 prep(g)
 return g
def settingSun(s):
 s.view_settings.exposure=-.093
 for ob in s.objects:
  if ob.type=='LIGHT':ob.data.energy=0.
 # Key from the balcony. Dappled sunlight through the timber screen throws a moving pattern on the table.
 key=shine("日落 · 斜阳",(.892,4.53,2.478),(-.72,-.39,.607),5.42,(1.,.603,.294),3.2,directional=True)
 soft=shine("日落 · 回光",(1.541,3.539,1.934),(-.614,.036,.682),580,(1.,.633,.324),2.14,1.68)
 shine("日落 · 廊灯",(-2.262,-.659,2.103),(.834,1.845,1.41),127.,(.658,.739,.916),1.954,1.426)
 shine("日落 · 面光",(.727,-1.851,1.762),(-.599,.216,.977),67.,(1.,.761,.568),1.574)
 shine("日落 · 水面",(-4.726,10.572,3.8),(-.617,12.,-.312),977.,(.904,.746,.619),8.,5.8)
 for ob in (key,soft):
  n=ob.data.energy
  for f,q in [(1,1.),(392,1.),(456,.936),(517,.887),(561,.724),(587,.623)]:ka(ob.data,'energy',q*n,f)

def swan_flower(face):
 h=face.parent
 # The paper blossom is on her left. A long axis of translucent paper folds, not a bead.
 hide(['白花','素簪 · 花瓣','铜蕊','发簪 · 素木'],h)
 pos=Vector((.094,.052,.136))
 root=add('纸剪白花',None,h,pos)
 root.rotation_euler=(.05,.07,-.387)
 paper=[weave('丧花 · 素纸'+str(i),c,.832,.198)for i,c in enumerate([(.701,.634,.548),(.589,.507,.399),(.823,.763,.659)])]
 for i in range(3):
  count=11-i*2
  for n in range(count):
   angle=n*math.tau/count+1.77*i
   def petal(t,u):
    a=angle+.18*t+.074*cos(7*u)*t
    r=.003+.045*(1.-.316*i)*t+.002*cos(8*u+4*n)*t
    w=(u-.5)*.021*(1.-.136*i)*sin(t*pi*.843)
    depth=.006+.008*i+.019*t**2+.0031*sin(12*u+2*n)*sin(pi*t*.831)-.007*sin(pi*t)
    return depth,r*cos(a)-w*sin(a),r*sin(a)+w*cos(a)
   ribbon('素纸 · 折瓣',root,paper[(n+i)%3],petal,13,11,.00043)
   tube('素纸 · 纸棱',root,[petal(v/15,.45)for v in range(16)],.00039,paper[2],5)
 for n in range(9):egg("纸花 · 蕊",root,(.031+.004*cos(3*n),.007*sin(.7*n),.006*cos(.7*n)),(.0058,.0052,.0056),paper[1],9)
 for n in (-1,1):
  def tail(t,u):
   return .002+.008*sin(5*t+.2)+.002*cos(9*u),n*(.025*u-.008)+.033*t,-t*(.074+.023*u)+.007*cos(3*u)
  ribbon("纸花 · 短绦",root,paper[0],tail,12,6,.00051)
 return root
def lyric(face):
 # Ruyi embroidery and a chin clasp along the same navy overcoat.
 if int(face['portrait'])!=8:return
 body=face.parent.parent
 hide(['云纹暗绣'],body)
 copper=metal('锦线 · 黯金',(.293,.152,.041),.51,.43)
 thread=weave('锦线 · 毛线',(.193,.098,.029),.53,.058)
 dark=weave('锦线 · 衫底',(.028,.016,.007),.611,.024)
 for u in (-1,1):
  def place(a,b):
   return u*(.144+a),-.167+.66*a+.74*b*.22+.441*(max(b,0))+.009*sin(13*b),.416+b
  for i in range(3):
   points=[]
   for j in range(70):
    th=j*.113+i*pi*.67
    r=.0191*(1.-.91*j/70.)
    a=r*cos(th)+.019*cos(i*pi*.67)
    b=r*sin(th)+.018*sin(i*pi*.67)
    points.append(place(a,b))
   tube("团花 · 云纹",body,points,.0021,copper,7)
   tube("团花 · 冠边",body,[(x,y-.0007,z+.0028)for x,y,z in points],.00082,thread,5)
  for i,r in enumerate((.05,.053,.055)):
   tube("云头",body,[place(r*cos(v*pi/42),r*sin(v*pi/42)) for v in range(85)],.00104,copper if i==1 else dark,7)
def stagger(s,b,p):
 # Keep the original first pose after the edit. Otherwise an unkeyed reset will interpolate across another shot.
 f=p;s.frame_set(f)
 for o in b:
  for prop in ('location','rotation_euler','delta_location','delta_rotation_euler','scale'):
   ka(o,prop,getattr(o,prop).copy(),f)
def cardan(o,x,y,z,f):
 ka(o,'rotation_euler',tuple(radians(q) for q in [x,y,z]),f)
def card(delta):
 a,b,c=delta
 return Quaternion(Vector((0,0,1)),radians(c))@Quaternion(Vector((0,1,0)),radians(b))@Quaternion(Vector((1,0,0)),radians(a))

def scene_last(s,pl):
 roles={int(o['portrait']):o for o in list(s.objects)if o.get('portrait')}
 heads={k:f.parent for k,f in roles.items()};p={k:h.parent.parent for k,h in heads.items()}
 m=read(V/'sets/last/scene.json')
 flower=swan_flower(roles[6])
 # Hold the matching place setting until its first keyed close-up. The old room only revealed it on the cut.
 s.frame_set(494)
 dish=next(ob for ob in s.objects if simple(ob)=='陶碗' and ob.name!='陶碗'and ob.type=='EMPTY'and not ob.parent)
 target=dish.location.copy()
 for o in [dish,*dish.children_recursive]:
  for prop in ['scale','location','rotation_euler','rotation_quaternion','hide_render','hide_viewport']:
   q=getattr(o,prop);q=q.copy()if hasattr(q,'copy')else q
   for fr in (1,493,494):
    if o==dish or prop in ('scale','hide_render','hide_viewport'):ka(o,prop,q,fr)
 for f in (1,162,493,494):
  s.frame_set(f);print('首尾陶碗',f,vquote(dish.location),vquote(dish.scale),flush=True)
 s.frame_set(1)
 lyric(roles[8])
 for leg in [c for c in p[6].children if simple(c)=='膝上']:
  for ob in leg.children_recursive:
   if ob.type=='MESH'and simple(ob)=='下摆':
    for v in ob.data.vertices:
     v.co.x*=.88
     if v.co.y>.071:v.co.y=.071+(v.co.y-.071)*.788
 # cover the left knee with an overlapping lap panel
 h=weave('衣摆 · 细布',(.456,.43,.377),.92,.141)
 def lap(x,u):
  r=.301-.022*x+.009*sin(8*x);a=pi*(u-.50)*.9
  return r*sin(a),-.069-.425*x,.87+.153*cos(a)-.114*x+.018*cos(12*a)*(1-x*.51)
 ribbon('孝衫 · 掩膝',p[6],h,lap,38,42,.0027)
 a={};gaps=[];rec=[];reached=[]
 legs=sorted([o for o in p[8].children if simple(o)=='膝上'],key=lambda q:-q.location.x)
 for k in (6,8):
  for j in [0,1]:
   name={6:['呼唤','倚案'],8:['告辞','开门']}[k][j]
   mitt=hand_build(k,j,name)
   a[k,j]=setup(heads,k,j,mitt,1,493 if k==6 else 390)
 def smooth(f,points):
  k=0
  while k+1<len(points)and points[k+1][0]<=f:k+=1
  t,x=points[k]
  if k==len(points)-1:return x
  v,y=points[k+1]
  return x+(y-x)*ease(f,t,v)
 def rangeclamp(rig,w,u,f,joint):
  # Compact the wrist to fit the arm. The hand itself always sits at the actual joint.
  k,j,b,arm,el,wr,mitt=rig
  inv=b.matrix_world.inverted()
  d=inv@w-arm.location
  if d.length>.604:
   reached.append((f,k,j,d.length))
   w=b.matrix_world@(arm.location+.603*d.normalized())
  solve(rig,w,u,f,gaps)
  return w
 s.frame_set(494)
 for k,fr in [(6,494),(8,391)]:
  path=[heads[k],heads[k].parent,p[k]]
  for j in (0,1):path.extend(a[k,j][3:6])
  stagger(s,path,fr)
 for ob in (s.camera,):
  stagger(s,[ob],494)
  for prop in ('lens',):ka(ob.data,prop,getattr(ob.data,prop),494)
  for prop in ('focus_distance','aperture_fstop'):ka(ob.data.dof,prop,getattr(ob.data.dof,prop),494)
 s.frame_set(1)
 for f in range(1,494):
  s.frame_set(f)
  def step(a,b):return ease(f,a,b)
  def window(a,b,c,d):return step(a,b)-step(c,d)
  awake=sin(f*.117+.42)
  river=window(9,32,47,67)
  listening=window(64,107,182,249)
  situp=step(174,198)-step(293,392)
  catch=window(179,213,227,267)
  call=window(177,208,244,271)
  hope=window(182,212,292,347)
  sink=window(356,408,433,483)
  remember=window(389,427,452,488)
  hide_eyes=step(433,477)
  wilt=step(421,462)
  sitback=step(451,493)
  rise=step(75,107)
  push=window(73,92,93,111)
  stride=window(94,114,153,177)
  pace=window(354,368,385,410)
  alpha=(f-96)*pi/13.5
  wave=sin(alpha)*stride+sin(.236*(f-351))*pace
  bend=window(283,309,337,360)
  returning=step(147,197)
  x=smooth(f,[(1,.655),(76,.659),(92,.576),(119,.662),(176,1.037),(351,1.047),(390,2.473)])
  y=smooth(f,[(1,.237),(66,.239),(106,.728),(176,2.123),(346,2.197),(390,2.535)])
  z=-.422+.416*rise-.019*(stride+pace)*sin(alpha*2.)**2
  turn=smooth(f,[(1,-76.),(71,-78.),(102,-139.),(128,-197.),(161,-186.),(184,-122.),(234,-88.),(338,-79.),(368,-195.),(390,-261.)])
  if f<=390:
   move(p[8],(x+.011*wave,y,z),f)
   cardan(p[8],.02,-1.04*wave,turn,f)
   for leg,t in zip(legs,(1.,-1.)):
    shin=next(o for o in leg.children if simple(o)=='胫')
    # Feet rise in opposition through the pivot.
    knee=(1.-rise)*86.+rise*6.4+29.*max(0,t*wave+.18*(stride+pace))+9.4*push
    femur=-87.+rise*82.4-21.1*wave*t-8.9*push
    cardan(leg,femur,t*(-4.6+2.*wave),t*1.1*push,f)
    cardan(shin,knee,0.,0.,f)
   head_to_woman=smooth(f,[(1,-4),(49,-6),(74,9),(93,26),(139,8),(172,49),(207,37),(260,35),(301,25),(332,26),(357,-13),(390,0)])
   ky=step(94,123)-step(152,190)
   keys(s,heads[8],8,(2.+.54*awake+6.3*push-6.*ky+3.7*returning-6.1*bend+1.9*wave,-4.+1.23*awake-5.1*bend,head_to_woman),(5.2+15.6*push+4.3*bend+1.7*stride,-2.11*wave+1.43*returning,8.78*returning+5*wave+4.*push),f)
   ka(heads[8].parent,'delta_location',(0,0,0),f);ka(heads[8].parent,'delta_rotation_euler',(0,0,0),f)
  yaw=84.+31.*listening+43.7*situp+26*sink-38.*sitback
  move(p[6],(-.61+.026*situp+.071*sitback,.25+.057*situp-.078*sitback,-.40385+.188*situp),f)
  cardan(p[6],0.,.0,yaw,f)
  head_look=5.-28*river+14*listening+4.2*hope+18.*sink-3.5*hide_eyes
  keys(s,heads[6],6,(.74*awake-5.-2.3*river-13.*listening-16.*situp+4.*sink+21*wilt,-1.-3.14*call-8.3*remember,head_look),(6.+4.4*river+6.*situp-3.*remember+1.9*wilt+1.*awake,-.6*awake+5*catch,-3.*river+3*catch),f)
  ka(heads[6].parent,'delta_location',(0.,0.,0.),f);ka(heads[6].parent,'delta_rotation_euler',(0.,0.,0.),f)
  bpy.context.view_layer.update()
  # She lowers her right hand and reaches with the left. Later this same hand returns to the paper flower.
  x6=Vector((-.296+.024*river,.304+.013*listening,.756+.0013*awake))
  sit6=Vector((-.219+.028*river,.264+.023*river,.777+.063*river))
  w=x6.lerp(sit6,river);q=card((-4.+15*river,1.-11.*river,-4.+17*river))
  reach=Vector((-.259+.042*catch,.735+.06*catch,1.116+.061*hope+.019*awake))
  w=w.lerp(reach,call);q=q.slerp(card((-83.,-11.,46.)),call)
  pe=flower.matrix_world@Vector((.03,.0,.002))
  finger=Vector((.163,-.041,-.015))
  # Left hand catches the folded edge with the index finger.
  direction=heads[6].matrix_world.to_quaternion()
  point=Vector((-.226,.462,.858)).normalized()
  normal=Vector((1.,.064,.013));normal=(normal-point*normal.dot(point)).normalized()
  side=normal.cross(point)
  u=direction@Matrix([point,side,normal]).transposed().to_quaternion()
  hand=pe-u@finger+direction@Vector((.0092,-.004,.0011))
  # A curved approach around the outside of the cheek. The palm faces inward.
  w=w.lerp(hand,remember)+direction@Vector((.105,-.039,.015))*sin(pi*remember)
  q=q.slerp(u,remember)
  end=step(463,493)
  w=w.lerp(Vector((-.168,.236,.882)),end)
  q=q.slerp(card((-5.,.0,-96.)),end)
  g=rangeclamp(a[6,0],w,q,f,'w')
  right=Vector((-.299+.012*call,-.191+.043*listening,.756+.0004*river+.003*situp))
  right=right.lerp(Vector((-.631,-.236,.617)),end)
  rangeclamp(a[6,1],right,card((.0,1.25,3+16*situp)),f,'w')
  rec.append([f,vquote(pe),vquote(g+q@finger),vquote(heads[6].matrix_world.translation)])
  if f<=390:
   for j in range(2):
    side=1-2*j
    rig=a[8,j];b=rig[2];shoulder=rig[3].matrix_world.translation
    rest=Vector((.305 if j else .298,.312 if j else -.189,.7563+.001*awake))
    rest+=Vector((.053,.009*side,.042))*push
    lift=step(75+7*j,108+3*j)
    swung=b.matrix_world.to_quaternion()@Vector((.088*side+.022*wave,-.103-.145*wave*side,-.539+.031*wave**2))
    target=shoulder+swung
    u=card((side*72.,68.,turn-83.-9.*wave))
    w=rest.lerp(target,lift)+Vector((.097,-.027,.063))*sin(pi*lift)
    q=card((2.2,1.1,175.+(1-j)*11.)).slerp(u,lift)
    if not j:
     greeting=window(265,294,319,342)
     low=shoulder+b.matrix_world.to_quaternion()@Vector((-.034,-.423,-.196+.066*bend))
     w=w.lerp(low,greeting);q=q.slerp(card((41.,24.,turn-89.)),greeting)
    rangeclamp(rig,w,q,f,'other')
  woman=heads[6].matrix_world.translation.copy();girl=woman+Vector((.0,.0,.04))
  man=heads[8].matrix_world.translation.copy()
  if f<=84:
   t=step(3,81);at=tuple((girl+man)*.5+Vector((.037,-.083,-.069)))
   camera(s,(-.542+.197*t,-2.278+.162*t,1.379-.047*t),at,36.+1.28*t,f,tuple(girl.lerp(man,.424)),6.74)
  elif f<=178:
   t=step(85,178)
   focus=man+Vector((0.,0.,.013))
   at=Vector((.49+.412*t,.373+1.632*t,1.204+.185*t))
   camera(s,(-.489-.276*t,-1.921+.856*t,1.303+.235*t),tuple(at.lerp(focus,.601)),42.+6.6*t,f,tuple(man),4.51)
  elif f<=262:
   q=step(187,258)
   camera(s,(1.401-.216*q,1.388+.092*q,1.479+.024*q),tuple(girl+Vector((-.016,.103,.0))),42+8*q,f,tuple(girl),3.73)
  elif f<=390:
   t=step(265,365);at=man.copy()
   at.z+=.054;at.x+=.018
   if f>363:
    at.x=.90+(at.x-.9)*.125
    at.y=min(2.176,at.y)
   camera(s,(-.024+.255*t,.425+.256*t,1.532+.025*t),tuple(at),53.+8.*t,f,tuple(man),3.219)
  else:
   t=step(390,488)
   camera(s,(-.315+.564*t,1.523-.142*t,1.261-.033*t),tuple(girl+Vector((.004,.003,.004))),50.2+4.13*t,f,tuple(girl),3.061)
 for f in range(494,588):
  s.frame_set(f)
  t=step(498,564)
  camera(s,(-.438-.112*t,-.978-.191*t,1.121-.008*t),(.061+.006*t,.011-.073*t,.822-.04*t),55.25-3.4*t,f,(-.013,-.014,.808),4.337)
 path=V/'retake'/Path(__file__).stem
 save(path/'gaps.json',gaps);save(path/'reach.json',reached);save(path/'pin.json',rec)
 print('腕缝',max(gaps),'范围',len(reached),max(reached,key=lambda q:q[-1],default=None),flush=True)
def vquote(v):return [round(q,6)for q in v]
def special(s,pl):
 assert pl=='last'
 stay(s)
 settingSun(s)
 scene_last(s,pl)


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

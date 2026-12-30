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
   col=[(.138,.092,.067),(.22,.165,.122),(.366,.267,.169),(.44,.316,.206),(.536,.415,.268),(.638,.507,.364),(.718,.615,.487)]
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
arm_json=V/'retake/elbows07.json'
assert dig(arm_json)=='070f1e67dbdbeedce72748e961a6c400c93e975cd190e7f6de7e870f7bab4236'
route=read(arm_json)['tracks']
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
 hint=inv.to_quaternion()@Vector(route[str(k*10+j)]['pole'][f-1])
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

def dishevel(face,k):
 if k!=8:return
 h=face.parent
 for o in list(h.children):
  if simple(o)=='束发 · 边线':o.hide_render=True;o.hide_viewport=True;continue
  if simple(o)in ('髻','髻 · 结绳','发圈','发圈扣','簪子','束发 · 边线'):
   if simple(o)=='髻 · 结绳':
    o.rotation_euler[1]=.155
    o.location.x=-.056;o.location.z-=.003
   else:
    o.location.x-=.018;o.location.z-=.008
    o.rotation_euler[1]+=.176
  if simple(o)=='发圈'and o.material_slots:o.material_slots[0].material=weave('系结·褐布',(.071,.042,.031),.651,.08)
 rng=np.random.default_rng(71268)
 colors=[(.0029,.0021,.0014),(.0051,.0032,.0023),(.009,.0061,.0047),(.014,.009,.006),(.018,.012,.008),(.039,.031,.02)]
 mats=[weave("淋湿发束"+str(i),v,.489,.013,True)for i,v in enumerate(colors)]
 def lock(name,ps,n,r0,w=.002,drift=.0015,ends=.009):
  line=cubic(ps,19);T=len(line)
  d=unit(np.gradient(line,axis=0));A=unit(np.cross(d,[.462,.722,.323]));B=unit(np.cross(d,A))
  t=np.linspace(0,1,T)[None,:]
  phase=rng.uniform(0,pi*2,(n,1))
  wave=drift*np.sin(8*t+phase)*(1.-.49*t)
  v=line+(wave+rng.normal(0,w,(n,1))*(1.-.51*t))[:,:,None]*A+(rng.normal(0,w*.73,(n,1))+.57*wave)[:,:,None]*B
  v[:,:,2]+=rng.normal(0,ends,(n,1))*t**3
  filaments(name,h,v,r0*rng.uniform(.54,1.28,(n,1))*(1.-.938*t**2.7),rng.choice([0,0,1,1,2,2,2,3,4,5],n),mats)
 for u in (1.,-1.):
  for i in range(4):
   a=.011*i
   line=[(-.026,.089,.252),(u*(.023+a),.102,.194),(u*(.041+a),.114,.098),(u*(.046+a),.11,.023),(u*(.05+a),.089,-.013),(u*(.041+a),.081,-.097),(u*(.057+a),.086,-.176-.009*i)]
   lock("伤后 · 鬓乱",line,192,.00036,.0109,.0025,.018)
  line=[(u*.058,-.022,.198),(u*.083,-.039,.143),(u*.09,-.041,.108),(u*.084,-.067,.062),(u*.086,-.061,-.005),(u*.073,-.047,-.088)]
  lock('散发 · 鬓角',line,93,.000186,.0042,.0017,.031)
  lock('碎发',[(u*.018,.004,.218),(u*.028,-.072,.184),(u*.051,-.088,.151),(u*.06,-.091,.12),(u*.055,-.103,.083),(u*.062,-.089,.048)],23 if u>0 else 39,.000153,.00185,.0014,.025)
  lock('散发 · 额角',[(u*.016,.039,.235),(u*.044,-.055,.191),(u*.063,-.076,.154),(u*.074,-.062,.134),(u*.068,-.091,.094),(u*.082,-.076,.034),(u*.087,-.074,-.029)],47,.000186,.0034,.0021,.033)
  for i in range(4):
   a=(i-1.5)*.012
   lock('散髻',[(a,.044,.235),(u*.012+a,.119,.213),(u*.051+a,.128,.146),(u*.069+a,.132,.053),(u*.056+a,.108,.003),(u*.048+a,.125,-.177)],69,.000252,.0057,.0045,.033)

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
 thumb=egg('拇指尖',mount,line[-1],(.0099,.0096,.009),skin)
 thumbNail=egg('拇指甲',mount,(.085,-.035*side,.0692),(.0076,.0056,.00186),nail,13)
 if k==6 and j==1:
  original=cubic([(.022,.009,.014),(.047,.026,.025),(.065,.036,.045),(.082,.036,.0603),(.090,.033,.0606)],24)
  shaped=cubic([(.022,.009,.014),(.047,.022,.013),(.063,.027,.018),(.083,.021,.028),(.099,.004,.028)],24)
  diff=shaped-original
  thumbTube=next(ob for ob in mount.children if simple(ob)=='拇指')
  thumbTube.shape_key_add(name='托碗');bent=thumbTube.shape_key_add(name='拇指内收')
  for v in range(len(bent.data)):bent.data[v].co+=Vector(diff[v//10])
  baseline={o:o.location.copy()for o in (thumb,thumbNail)}
  for f in range(297,384):
   q=ease(f,301,328)-ease(f,360,382)
   ka(bent,'value',q,f)
   for part in baseline:move(part,baseline[part]+Vector(diff[-1])*q,f)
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
  if simple(o)in ('陶碗','示意噤声','食指轻点'):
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
def woodshed(s):
 import bmesh
 group=add('柴房 · 风雪封窗')
 rng=random.Random(4242);rr=np.random.default_rng(39759)
 common=texture_wood("烘暖的老木门",(.105,.043,.015),2)
 split=texture_wood('柴刀 · 新切口',(.255,.125,.063),0)
 lightwood=texture_wood('柴刀 · 褪色',(.369,.194,.083),1)
 trunk=texture_wood('湿木',(.049,.026,.016),1)
 oak=texture_wood('栗壳',(.154,.064,.026),1)
 dark=texture_wood('焦木',(.021,.011,.006),1)
 logmat=[trunk,oak,common,split,lightwood,dark]
 old=s.objects['实景校订 · 杨家柴房'];old.data=old.data.copy()
 buf=bmesh.new();buf.from_mesh(old.data)
 v0=[v for v in buf.verts if (old.matrix_world@v.co).x<0.]
 assert len(v0)==1680
 bmesh.ops.delete(buf,geom=v0,context='VERTS');buf.to_mesh(old.data);buf.free()
 # Cut firewood. Taper the billets, bury the split pieces and retain cut faces, age rings and radial cracks.
 W=[];faces=[];col=[]
 def addface(face,i):
  faces.append(tuple(face));col.append(i)
 def billet(x,y,z,rad,length):
  ob=Vector((x,y,z));base=rng.uniform(0.,math.tau)
  step=16;Y=rng.uniform(-.037,.047);H=rng.uniform(-.038,.026)
  dx=rng.uniform(-.061,.061);dz=rng.uniform(-.061,.055)
  b=len(W)
  stretch=rng.uniform(.864,1.077);shrink=rng.uniform(.966,1.234)
  grains=[rng.uniform(.811,1.117)for _ in range(step)]
  pigment=rng.choice([0,1,1,2,0,0]);end=rng.choice([2,3,3,3,3,4])
  for i in range(6):
   f=i*.2
   for k in range(step):
    r=rad*grains[k]*(.936+.061*sin(2*pi*f+base+k*.107))*(1-.19*f)
    a=base+k*math.tau/step
    t0=cos(a)*r*stretch;t1=sin(a)*r*shrink
    W.append((x+t0+f*dx,y+length*f+Y*cos(a)+H*sin(a),z+t1+f*dz))
    if i:
     p=b+(i-1)*step+k;v=b+(i-1)*step+(k+1)%step
     addface((p,p+step,v+step,v),rng.choice([pigment,pigment,pigment,0,5] if k%5==0 else [pigment]))
  # The cross cut is never a perfect hexagon. Individual rings follow the bark.
  prev=b;crack=rng.randrange(step)
  for j,r in enumerate([.901,.884,.779,.753,.633,.608,.431,.401,.198,.164,.009]):
   cur=len(W)
   for k in range(step):
    basept=Vector(W[b+k]);p=basept*r+ob*(1-r)+Vector(((1.-r)*.012,-.002*(j%2),-.013*(1.-r)))
    W.append(tuple(p))
    h=(k+1)%step
    addface((prev+k,prev+h,cur+h,cur+k),5 if j==0 or (k==crack and j>2)else (end if j%2 else 2))
   prev=cur
  addface([prev+k for k in range(step)],2)
 for j in range(12):
  for i in range(18):
   if i>15 and j>(7 if i==16 else 5):continue
   if j>9 and i>10 and rng.random()>.32:continue
   x=-4.371+.192*i+.091*(j%2)+rng.uniform(-.017,.017)
   billet(x,rng.uniform(.39,.649),.117+j*.155+rng.uniform(-.019,.019),rng.uniform(.082,.106),rng.uniform(.986,1.398))
 logs=surface('薪柴 · 端纹、树皮、旧劈痕',group,W,faces,logmat,col);logs.data.polygons.foreach_set('use_smooth',np.zeros(len(faces),'?'))
 # A few split pieces lie inside the threshold.
 for x,y,h in [(-1.122,.409,.816),(-2.393,.41,1.178),(-3.758,.351,1.986)]:
  rod('拦薪木桩',group,(x,y,.002),(x-.069,y-.033,h),.049,common,13,.061)
 # Lattice under a cold, lee-side window; partial gaps really pass light.
 panel=add('窗前透气木格',None,group,(-.273,2.752,.047))
 for a in (-1,1):box('立柱',panel,(a*1.433,0,1.595),(.173,.181,3.383),common,.012)
 for z in [.19,.756,2.337,2.98]:box('横木',panel,(0,0,z),(3.041,.112,.128),common,.017)
 for i in range(16):
  x=-1.273+i*.17
  box('窗棂',panel,(x,-.022,1.54),(.043,.063,1.51),trunk,.003)
  for j in (0,1,2,3):
   z=.889+.408*j
   box('短横',panel,(x+.073,-.029,z),(.15,.048,.035),common)
 for i in range(14):
  for j in (0,1):box('挡木',panel,(-1.289+.198*i,.042,.393+2.318*j),(.196,.087,.668),trunk if i%3 else oak,.005)
 reed=weave("麻帘 · 旧",(.142,.089,.042),.911,.26)
 tie=weave("麻 · 梆线",(.249,.171,.071),.788,.33)
 string=weave('湿水麻绳',(.22,.118,.062),.751,.272)
 # In place of a solid wall, a cold gradient leaks through the knotted reed blind.
 blue=weave('晨光纸',(.039,.059,.079),.734,.229)
 bs=blue.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Emission Color'].default_value=(.186,.352,.763,1.)
 lum=bs.inputs['Emission Strength']
 for frame,amt in [(1,.113),(451,.113),(452,3.36),(525,3.28)]:
  lum.default_value=amt;lum.keyframe_insert('default_value',frame=frame)
 for i in range(14):
  box('挡风纸',panel,(-1.269+i*.194,.117,1.54),(.188,.012,1.671),blue,0.)
 for n in range(64):
  z=2.411-.016*n
  stick=rod('草帘',panel,(-1.419,-.162,z),(.428,-.165,z-rng.uniform(.0,.004)),.0078,reed,5)
 for n in (-1.331,-.727,-.143,.36):rod('帘线',panel,(n,-.169,1.38),(n,-.17,2.358),.0051,tie)
 # Bundles, chaff, straw bed and the start of the runner visible beside the table.
 dry=[weave('稻秆 %02d'%i,c,.923,.148) for i,c in enumerate([(.187,.101,.042),(.368,.174,.058),(.281,.143,.064),(.37,.25,.102),(.111,.068,.031),(.225,.157,.039)])]
 def bale(root,R,height,N,tilt=0):
  t=np.linspace(0,1,8)[None,:]
  ang=rr.uniform(0,2*pi,(N,1))
  width=R*rr.uniform(.24,1.05,(N,1))*(.69+1.831*(t-.396)**2)
  x=width*np.cos(ang)+.011*np.sin(t*4.2+ang*7)+.162*t**2*tilt
  y=width*np.sin(ang)+.013*np.cos(t*4.6+ang*5)-.049*t**2
  z=t*height*rr.uniform(.768,1.231,(N,1))
  wires=np.stack([x,y,z],-1)
  filaments('稻把',root,wires,rr.uniform(.002,.0057,(N,1))*(1-.588*t),rr.integers(0,len(dry),N),dry,3)
  for q in (.365,.389,.413):
   tube('粗麻捆',root,[(R*.732*sin(a)+.016,R*.732*cos(a),q*height+.012*sin(a*3))for a in np.linspace(0,2*pi,42)],.0088,string)
 for i,(x,y,z,h,r,t) in enumerate([(-1.208,.026,.01,.677,.26,-.35),(-1.693,.048,.01,.982,.213,-1.53),(-1.611,-.529,0,1.132,.204,.81),(.881,.869,.01,1.068,.228,.78),(1.322,.684,.0,1.141,.197,.5),(.69,1.476,.0,1.171,.251,1.3),(.227,1.744,0,.828,.219,-.63),(1.022,-.096,.0,.519,.187,.55),(-2.097,-.741,.0,1.119,.28,1.1)]):
  holder=add('缚稻',None,group,(x,y,z))
  bale(holder,r,h,502,t)
 # A litter of loose stalks catches low light behind the patient's shoulders.
 for n in range(4):
  holder=add('稻草枕',None,group,(.803+n*.098,-.496,.351+n*.107))
  holder.rotation_euler.x=-1.424
  bale(holder,.184,1.172,458,.277)
 scraps=[];tips=[]
 for a in range(1337):
  x,y=rr.uniform(-2.8,2.),rr.uniform(-1.5,2.12)
  L=rr.uniform(.063,.26);v=rr.uniform(-pi,pi);z=rr.uniform(.004,.033)
  scraps.append([(x+L*t*cos(v),y+L*t*sin(v),z+.013*np.sin(t*pi))for t in np.linspace(-1,1,4)])
 filaments('乱草跌落',group,scraps,[[.0021,.0033,.0029,.00071]]*len(scraps),rr.integers(0,len(dry),len(scraps)),dry,3)
 for ob in group.children_recursive:
  if ob.type in ('MESH','CURVE'):ob['location_asset']=True
 return group

def lamplight(s,group):
 iron=weave("熟铁",(.066,.043,.021),.399,.009)
 brass=weave("黄铜",(.218,.119,.041),.245,.006)
 wax=weave("黄白腊",(.633,.413,.183),.415,.17)
 # Reuse the visible practical and bulb. Move the flame onto a half-burned candle.
 for n in ('灯脚','油盘','高足灯座'):
  o=s.objects[n];o.data.materials[0]=iron
  if n=='灯脚':o.scale.x*=.427;o.scale.y*=.427
  if n=='油盘':o.scale.x*=.79;o.scale.y*=.79
 center=(.12,.517,1.093)
 for z,r in [(.741,.080),(.789,.044),(.946,.032),(1.043,.028),(1.075,.073)]:
  wheel('錾环',group,(.12,.517,z),[(-.004,r-.005),(-.002,r+.002),(.002,r+.002),(.004,r-.004)],brass)
 wheel('烛泪',group,center,[(-.011,.041),(.001,.043),(.006,.026),(.048,.024),(.097,.023),(.102,.018),(.093,.012),(.091,.001)],wax)
 wick=weave('烛捻',(.029,.019,.009),.468,.0)
 rod('烛捻',group,(.120,.517,1.176),(.121,.514,1.216),.0021,wick,9)
 for i in range(11):
  a=i*2*pi/11;r=.023
  egg('烛泪',group,(.12+r*sin(a),.517+r*cos(a),1.166-.012*(i%6)),(.0038,.0046,.008+.006*(i%4)),wax,8)
 for ob in list(s.objects):
  if ob.type=='LIGHT':
   key=simple(ob)
   if key=='夜灯':
    ob.location.z+=.11
    ob.data.color=(1.,.51,.224);ob.data.shadow_soft_size=.132
    for f in [*range(1,452,5),451,452,525]:
     ob.data.energy=(26.3+1.58*cos(.46*f)+1.15*sin(.237*f))if f<=451 else .0
     ob.data.keyframe_insert('energy',frame=f)
   elif ob.data.type=='AREA':
    old=ob.data.energy
    if key in ('反光板','顶返'):old*=.49
    if key=='轮廓':ob.data.color=(.402,.596,1.);old*=1.2
    if key=='窗光':ob.data.color=(.546,.676,.998)
    for f,amt in [(1,1.),(451,1.),(452,2.71),(525,2.71)]:
     ob.data.energy=old*amt;ob.data.keyframe_insert('energy',frame=f)
 flame=s.objects['灯芯']
 ka(flame,'delta_location',(0.,0.,.103),1)
 for f in [*range(1,452,4),451,452,525]:
  r=.74+.138*sin(.434*f)
  ka(flame,'delta_scale',(.839,.739,r)if f<=451 else (.0001,)*3,f)
  ka(flame,'delta_rotation_euler',(0,.14*cos(.321*f),0),f)
 # Light comes through a pinched broken blind, with a cold spill onto the patient's back.
 data=bpy.data.lights.new('柴墙漏光','AREA')
 data.shape='RECTANGLE';data.size=.972;data.size_y=.337;data.color=(.287,.573,1.)
 for f,w in [(1,128.),(451,129.),(452,531.),(525,571.)]:
  data.energy=w;data.keyframe_insert('energy',frame=f)
 light=add('柴墙漏光',data,None,(.442,2.541,1.584))
 light.rotation_euler=(Vector((-.7,-.168,.701))-light.location).to_track_quat('-Z','Y').to_euler()
 for ob in group.children_recursive:
  if ob.type in ('MESH','CURVE'):ob['location_asset']=True
def wound(s):
 face=next(o for o in s.objects if o.get('portrait','')=='8')
 body=face.parent.parent
 # The white bindings cover the same right shoulder as in the snow. They are not on the rescuer.
 for n in s.objects:
  if simple(n)=='裹布':
   n.hide_render=True;n.hide_viewport=True
 base=weave('止血布',(.292,.216,.141),.775,.21)
 edge=weave('止血布边缘',(.207,.16,.118),.819,.133)
 stain=weave('已干药血',(.121,.018,.009),.712,.04)
 for turn in range(2):
  q=cubic([(-.243,.072,.401),(-.221,.109,.469),(-.168,.08,.534),(-.133,.013,.535),(-.128,-.096,.507),(-.103,-.155,.444),(-.035,-.185,.388),(.033,-.177,.324),(.111,-.145,.256),(.162,-.131,.227)],98)
  q[:,0]+=.017*turn
  def xy(a,u):
   z=round(a*(len(q)-1));p=q[z];normal=np.array([-.23,-.879,.159])
   t=q[min(z+1,len(q)-1)]-q[max(z-1,0)];t=unit(t)
   W=unit(np.cross(normal,t))
   return p+W*(u-.5)*.069+normal*(.0012*sin(7*u+.26*z)+.0011*sin(17*u)+turn*.002)
  ribbon('包扎 · 右肩',body,base,xy,98,11,.002)
  tube('绷带磨损',body,[xy(i/98,.086)for i in range(99)],.00131,edge)
  tube('绷带边缘',body,[xy(i/98,.879)for i in range(99)],.00112,edge)
 for j in range(37):
  x=.013*sin(j*.522)*(.41+.109*(j%5));y=.019*cos(j*1.3)
  egg('敷药痕',body,(-.114+x,-.153+y*.024,.451+y),(.0037+.0013*(j%3),.00094,.0037),stain,8)


def special(s,pl):
 if pl!='shed':return
 group=woodshed(s);lamplight(s,group);wound(s)
 gaps=shed_act(s)
 save(V/'retake'/Path(__file__).stem/'test.json',gaps)
 print('接碗',max(gaps),flush=True)
 assert max(gaps)[0]<.0001


def makeup(face,k):
 hair(face,k);garment(face,k);shortcoat(face,k);groom(face,k);pile(face,k);swan(face,k);dishevel(face,k)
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

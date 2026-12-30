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
  side=.089+.009*np.sin(t*np.pi)+.002*np.cos(5*a+k)*np.sin(np.pi*t)+floatoff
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
   z=.094*sin(psi)-max(0,t-.5)*.191-.0061*sin(2*a-1.9)*t+.005*sin(3*a+1.8)*t
   r=cos(psi)*(.1132-.007*t+.0041*sin(a*7+.89*t)+.0021*sin(4*a+14*t)+.0011*cos(9*a-40*t)+.00068*sin(17*a+41*t)+.0012*sin(23*a+.2*t)+x)
   return r*cos(a),r*sin(a),z
  for a,dl,cloth in [(0,.853,wrap),(.853,.019,trim),(.872,.101,braid),(.973,.027,trim)]:
   ribbon('短褡 · 对袖',sh,cloth,lambda t,u:point(a+t*dl,u),max(4,int(dl*64)),104,.00092)
  for i in (.84,.886,.961,.998):
   tube('夹衫包边',sh,[point(i,u/127.,.00036)for u in range(128)],.0011 if i==.998 else .00055,stitch)
  pts=[[point(.907,i/116.,.00074),point(.939,(i+.205)/116.,.00074),point(.907,(i+.77)/116.,.00074)]for i in range(116)]
  filaments('套针',sh,pts,[[.00026,.00037,.00029]]*len(pts),[0]*len(pts),[trim],4)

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


def makeup(face,k):
 hair(face,k);garment(face,k);shortcoat(face,k);groom(face,k);pile(face,k)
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

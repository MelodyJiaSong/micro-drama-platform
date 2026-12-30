from pathlib import Path
import bpy,bmesh,sys,json,random,math,hashlib,time,os
from math import sin,cos,atan2,pi,sqrt
from mathutils import Vector as V, Euler, Quaternion,Matrix,noise
H=Path(__file__).resolve().parent;L=H.parent/'lotus_space116';E=H.parents[2]
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
dump=lambda p,d:p.write_text(json.dumps(d,ensure_ascii=False,indent=1),'utf8')
src=read(E/'previews/ep03_lotus_space116/preview.json')
cal=read(L/'calibration.json')
assert sha(L/'maze.blend')==cal['layoutSha256']
bpy.ops.wm.open_mainfile(filepath=str(L/'maze.blend'),load_ui=False)
s=bpy.context.scene;s.frame_set(1);s.timeline_markers.clear()
s.name='水阵 · 119 | 电影与位置'
for ob in list(bpy.data.objects):
 if int(ob.users_collection[0].name[:2])>5:bpy.data.objects.remove(ob,do_unlink=True)
old=list(bpy.data.objects)
def group(name):
 c=bpy.data.collections.new(name);s.collection.children.link(c);return c
ctrl=group('00 • 控制与摄影机');cine=group('01 • 电影预演 / 不上传');ref=group('02 • 位置参考 / 无标注')
Z=V((0,0,1));X=V((1,0,0));Y=V((0,1,0));O=V((0,0,0));D=(X+Y).normalized();R=(X-Y).normalized()
A=V(cal['anchors']['堤头']);U=V(cal['anchors']['裂柱']);S=V(cal['anchors']['石像6']);F=(-A).normalized()
random.seed(8421)
rng=random.uniform
def clamp(t):return max(0,min(1,t))
def sm(t):t=clamp(t);return t*t*(3-2*t)
def blend(a,b,t):return a+(b-a)*t
def rgb(v):return tuple(((int(v[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
def material(name,base,other=None,grain=5,rough=.61,metal=0,bump=0,fog=True,glow=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=rgb(base)
 nt=m.node_tree;ns=nt.nodes;lk=nt.links.new;bs=ns.get('Principled BSDF');out=ns.get('Material Output')
 bs.inputs['Base Color'].default_value=rgb(base);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 if glow:
  bs.inputs['Emission Color'].default_value=rgb(base);bs.inputs['Emission Strength'].default_value=glow
 if other:
  tx=ns.new('ShaderNodeTexNoise');tx.inputs['Scale'].default_value=grain;tx.inputs['Detail'].default_value=4;tx.inputs['Roughness'].default_value=.64
  co=ns.new('ShaderNodeTexCoord');lk(co.outputs['Generated'],tx.inputs[0])
  ramp=ns.new('ShaderNodeValToRGB');e=ramp.color_ramp.elements;e[0].position=.29;e[1].position=.71;e[0].color=rgb(base);e[1].color=rgb(other)
  lk(tx.outputs['Fac'],ramp.inputs[0]);lk(ramp.outputs[0],bs.inputs['Base Color'])
  if bump:
   bm=ns.new('ShaderNodeBump');bm.inputs['Strength'].default_value=.32;bm.inputs['Distance'].default_value=bump
   lk(tx.outputs['Fac'],bm.inputs['Height']);lk(bm.outputs[0],bs.inputs['Normal'])
 if fog:
  cam=ns.new('ShaderNodeLightPath');d=ns.new('ShaderNodeMapRange');d.inputs[1].default_value=1.9;d.inputs[2].default_value=105;d.inputs[3].default_value=0;d.inputs[4].default_value=.94
  lk(cam.outputs['Ray Length'],d.inputs[0]);mix=ns.new('ShaderNodeMixShader');lk(d.outputs[0],mix.inputs[0])
  em=ns.new('ShaderNodeEmission');em.inputs[0].default_value=(.58,.77,.85,1);em.inputs[1].default_value=1.09
  lk(bs.outputs[0],mix.inputs[1]);lk(em.outputs[0],mix.inputs[2]);lk(mix.outputs[0],out.inputs[0])
 return m
M=material
rock=M('潮石','343F3E','9AA5A1',6,.61,.12,.06);stone=M('白石','7A8986','D6CAB3',7,.57,.12,.037)
basalt=M('黛青','153438','566866',10,.48,.15,.046);moss=M('苔','142F24','718046',5,.9,0,.028)
metal=M('铜绿','184441','B69A5C',6,.37,.57,.016);edge=M('鎏金','A36431','F9D289',4,.28,.65)
sky=M('山','10373A','92ABA2',3,.96,0,.35);leaf=M('碧叶','0A4139','82AB45',4,.38,.10,.016)
vein=M('叶筋','87A85E','BAD583',5,.42);amber=M('渡叶','672E1F','E49C43',6,.34,.34,.016)
blossom=M('菡萏','B43361','FFD3D5',2,.31);pale=M('花尖','EC94A1','FFF4DE',2,.39)
flower=M('芯','EDD97D',glow=.24);white=M('籽','FBE7B6',glow=.3);beam=M('金脉','FFD35C',glow=5.8)
surf=M('湖水','06333B','196366',235,.145,.34,.046)
foam=M('薄水','A1D4DE',rough=.18,metal=.28);ripple=M('涟漪','6DA7AC',rough=.18,metal=.68)
linen=M('麻袍','9F7957','E8D1A6',15,.83,0,.003);iv=M('内衫','CDBAA1','FFF0CE',9,.86,0,.004)
leather=M('皮革','281912','573623',9,.54,0,.004);ink=M('墨布','131719','3E3637',13,.82,0,.006);hair=M('头发','0C0B0F','302222',6,.48)
skin=M('肤色','CC8160','F6C09B',2,.58);lip=M('唇','984F43')
steel=M('玄铁','142126','526467',7,.32,.76,.009);wood=M('木','402016','94532C',6,.45,.1,.007)
blue='2469CA';brown='C67F38';grey='ACB7BD';red='A7433C';dark='465463'
meshes={};duals=[];anim={};tmp=[]
def mesh(key,verts,faces,smooth=False):
 a=bpy.data.meshes.new(key);a.from_pydata(verts,[],faces);a.update()
 if smooth:
  for p in a.polygons:p.use_smooth=True
 return a
def template(k):
 if k in meshes:return meshes[k]
 b=bmesh.new()
 if k=='cube':bmesh.ops.create_cube(b,size=1)
 elif k=='sphere':bmesh.ops.create_uvsphere(b,u_segments=16,v_segments=10,radius=.5)
 elif k=='drop':bmesh.ops.create_icosphere(b,subdivisions=1,radius=.5)
 else:bmesh.ops.create_cone(b,cap_ends=True,cap_tris=False,segments=int(k),radius1=.5,radius2=.5,depth=1)
 a=bpy.data.meshes.new(k if type(k)==str else str(k));b.to_mesh(a);b.free()
 if k=='sphere':
  for p in a.polygons:p.use_smooth=True
 meshes[k]=a;return a
def empty(name,p=O,par=None):
 a=bpy.data.objects.new(name,None);ctrl.objects.link(a);a.empty_display_size=.07;a.parent=par;a.location=p;return a
def add(par,name,p,d,mat,k='cube',rot=None,bevel=0):
 refOnly=isinstance(mat,str)
 a=bpy.data.objects.new(name,k if isinstance(k,bpy.types.Mesh)else template(k))
 (ref if refOnly else cine).objects.link(a);a.parent=par;a.location=p;a.scale=d
 if rot is not None:
  if isinstance(rot,Quaternion):a.rotation_euler=rot.to_euler()
  else:a.rotation_euler=rot
 if refOnly:a.color=rgb(mat)
 else:
  if not a.data.materials:a.data.materials.append(mat)
  a.material_slots[0].link='OBJECT';a.material_slots[0].material=mat;a.color=mat.diffuse_color
 if bevel:
  m=a.modifiers.new('磨边','BEVEL');m.width=bevel;m.segments=2
 return a
def ball(par,name,p,d,mat):return add(par,name,p,d,mat,'sphere')
def rod(par,name,a,b,w,mat,k=12):
 a=V(a);b=V(b);v=b-a;return add(par,name,(a+b)/2,(w,w,v.length),mat,k,v.to_track_quat('Z','Y'))
def loft(par,name,rings,mat,N=24,flute=0):
 vv=[];ff=[]
 for j,r in enumerate(rings):
  z,x,y,*q=r
  for i in range(N):
   a=i*2*pi/N;wave=1+flute*(.67*sin(7*a+z*.74)+.33*sin(13*a+2*z))
   vv.append((x*cos(a)*wave+(q[0]if q else 0),y*sin(a)*wave+(q[1]if len(q)>1 else 0),z))
   if j:
    m=(i+1)%N;ff.append(((j-1)*N+i,(j-1)*N+m,j*N+m,j*N+i))
 ff.extend([tuple(reversed(range(N))),tuple(range(len(vv)-N,len(vv)))])
 return add(par,name,O,(1,1,1),mat,mesh(name,vv,ff,True))
def ring(par,name,p,r,w,mat,seg=48):
 key=('torus',round(w/r,4),seg)
 if key not in meshes:
  a=bmesh.new();vs=[];fs=[]
  for i in range(seg):
   for j in range(6):
    u=i*2*pi/seg;b=j*pi/3;rr=1+w/r*cos(b)
    vs.append((rr*cos(u),rr*sin(u),w/r*sin(b)));x=(i+1)%seg;y=(j+1)%6;fs.append((i*6+j,x*6+j,x*6+y,i*6+y))
  meshes[key]=mesh(name,vs,fs,True)
 return add(par,name,p,(r,)*3,mat,meshes[key])
def record(a,fr,p=None,e=None,scale=None):
 for k,v in [('location',p),('rotation_euler',e),('scale',scale)]:
  if v is not None:anim.setdefault(a,{}).setdefault(k,[]).append((fr,tuple(v) if not isinstance(v,(float,int))else(v,)*3))
def bake():
 for o,channels in anim.items():
  act=bpy.data.actions.new(o.name);o.animation_data_create();o.animation_data.action=act
  slot=act.slots.new('OBJECT',o.name);o.animation_data.action_slot=slot
  bag=act.layers.new('驱动').strips.new(type='KEYFRAME').channelbag(slot,ensure=True)
  for path,vals in channels.items():
   keys=sorted(dict(vals).items())
   for i in range(3):
    fc=bag.fcurves.new(data_path=path,index=i);fc.keyframe_points.add(len(keys))
    fc.keyframe_points.foreach_set('co',[z for f,v in keys for z in (f,v[i])])
    for k in fc.keyframe_points:k.interpolation='LINEAR'
    fc.update()
def pair(o,m,b):duals.append((o.name,m.name,b.name))
def block(par,n,p,d,mat,col=grey,k='cube',ang=0):
 a=add(par,n,p,d,mat,k,(0,0,ang),.025);b=add(par,'B.'+n,p,d,col,k,(0,0,ang));pair(par,a,b);return a

def lily(seed):
 vs=[];fs=[];n=62 if seed==0 else 26
 for j in range(12 if seed==0 else 5):
  r=max(.008,j/(11 if seed==0 else 4))
  for i in range(n):
   a=2*pi*i/n;rr=r*(1+.015*sin(7*a)+.008*cos(16*a)+.009*cos(25*a))
   h=.06*r**3+.033*r*r*sin(a*6+seed)+.024*r*r*cos(11*a+seed)+.008*sin(27*a)*r-.017*(1-r)**3
   vs.append((rr*cos(a),rr*sin(a),h))
   if j:fs.append(((j-1)*n+i,(j-1)*n+(i+1)%n,j*n+(i+1)%n,j*n+i))
 return mesh('起伏荷叶',vs,[tuple(reversed(poly))for poly in fs],True)
leaves=[lily(j) for j in range(3)]
def pad(par,r,copper=False,rich=False):
 mat=amber if copper else leaf
 disk=add(par,'B.荷叶',-Z*.065,(r*2,r*2,.13),brown if copper else '449965',48)
 body=add(par,'叶面',O,(r,r,.86),mat,leaves[0 if rich else random.randrange(1,3)]);pair(par,body,disk)
 m=body.modifiers.new('叶肉','SOLIDIFY');m.thickness=.142;m.offset=-1
 if rich:
  for j in range(15):
   a=2*pi*j/15;w=V((cos(a),sin(a),0));v=V((-sin(a),cos(a),0))
   def veinpoint(t):
    h=.06*t**3+.033*t*t*sin(a*6)+.024*t*t*cos(11*a)+.008*sin(27*a)*t-.017*(1-t)**3
    return w*r*t+Z*(.86*h+.003)
   for k in range(5):
    one=veinpoint(k*.18);two=veinpoint(k*.18+.18)
    rod(par,'脉',one,two,.008*(1-k*.14),edge if copper else vein,5)
    if k>0 and j%2==0:rod(par,'支脉',one,two+v*.088,.004,edge if copper else vein,5)
   ball(par,'露',veinpoint(rng(.25,.89))+Z*.013,(.035,.03,.017),foam)
  ball(par,'叶心',O,(.108,.108,.043),edge if copper else vein)
def lotus(pos,sz):
 g=empty('芙蓉',pos);g.scale=(sz,)*3
 ball(g,'蕊',Z*.091,(.135,.135,.12),flower)
 for j in range(16):
  a=j*2.4;v=V((cos(a),sin(a),0));angle=.96 if j<9 else .42
  b=add(g,'瓣',v*(.124 if j<9 else .06)+Z*(.083 if j<9 else .125),(.116,.055,.28),pale if j<9 else blossom,'sphere',(angle,0,a+pi/2))
def pillar(g,r,h):
 block(g,'柱身',Z*((h-.6)/2),(2*r,2*r,h+.6),stone,grey,8,pi/8)
 for z,r0,d,m in [(.012,1.026,.36,moss),(.31,1.03,.105,rock),(h-.4,1.03,.09,basalt),(h-.22,1.05,.18,rock),(h-.114,1.045,.035,metal),(h+.077,1.102,.15,stone)]:
  add(g,'柱线',Z*z,(2*r*r0,2*r*r0,d),m,8,(0,0,pi/8),.026)
 for i in range(8):
  f=V((cos(pi*i/4),sin(pi*i/4),0));add(g,'阳刻',f*r*.93+Z*(h*.49),(.029,r*.46,h*.59),rock,8,(0,0,i*pi/4))
  add(g,'菱花',f*r*.952+Z*(h*.68),(.032,.176,.176),metal,'cube',(.785,0,i*pi/4))
dynamic={}
frozen={}
for ob in old:
 n=ob.name;p=ob.location.copy();d=ob.scale.copy();a=ob.rotation_euler.z
 if n.startswith(('仙灵洞天','碑面','客房','床','枕','婶婶','伏地','莲蓬','莲茎','空孔','裂柱','花瓣','裂口','树冠','花','白衣','白玉','背光','苔石')):continue
 if n=='莲池':continue
 if n.startswith('C')and n[1:4].isdigit():
  if '顶'not in n:
   g=empty(n,p.xy.to_3d());pillar(g,d.x/2,p.z+d.z/2);frozen[n]=g
  continue
 if n.startswith(('青叶','双青叶','东岔青叶','藏符叶','侧径','小荷')):
  if '缘'in n:continue
  pos=p+Z*(d.z/2);g=empty(n,pos);frozen[n]=g
  pad(g,d.x/1.976,False,n in ['青叶01','青叶02','青叶03','青叶04','青叶05'])
  continue
 if n.startswith('树'):
  g=empty(n,p);block(g,'木',O,d,wood,'636B69',9)
  for j in range(5):
   v=V((rng(-1,1),rng(-1,1),rng(1.4,3)))
   add(g,'冠',v,(rng(1.4,3),2.4,rng(1.66,2.53)),blossom if p.x>0 else moss,'sphere')
  continue
 g=empty(n,p);frozen[n]=g
 b=bpy.data.objects.new('B.'+n,ob.data);ref.objects.link(b);b.parent=g;b.scale=d;b.rotation_euler=ob.rotation_euler;b.color=ob.color
 mat=basalt if n.startswith(('暗','林岸'))or n.endswith('.1')else rock if n.endswith('.0')else stone
 if n.startswith('暗砖'):mat=rock
 v=add(g,n,O,d,mat,ob.data,ob.rotation_euler,.009)
 pair(g,v,b)
 if n.startswith('暗砖'):
  for k in (-1,1):
   for j in (-1,1):add(g,'砖角',(k*.465,j*.465,.018),(.16,.16,.009),metal,'cube',(0,0,pi/4))
  ring(g,'暗纹',Z*.018,.34,.009,metal)
 if n.startswith(('入阵石堤','折堤','出阵石路')):
  g.rotation_euler.z=a;v.rotation_euler.z=0;b.rotation_euler.z=0
  for k in [-1,1]:
   for i in range(int(d.x/.86)):
    add(g,'堤沿',(-d.x*.5+(i+.5)*.86,k*(d.y/2-.14),d.z/2-.026),(.85,.269,.104),rock,'cube',bevel=.036)
  for j in range(int(d.x/1.42)):add(g,'砖缝',(-1.42*j+d.x/2-.04,0,d.z/2+.001),(.017,d.y-.51,.006),basalt)
 if n.startswith(('石台','八角台','转角','折堤口')) and n.endswith('.2'):
  for k in range(8):
   uv=V((cos(k*pi/4),sin(k*pi/4),0));len0=d.x*.38
   add(g,'台沿',uv*(.46194*d.x-.119)+Z*.02,(.22,len0,.115),rock,'cube',(0,0,k*pi/4),.017)
   add(g,'铜线',uv*(.46194*d.x-.281)+Z*.051,(.024,len0-.19,.015),metal,'cube',(0,0,k*pi/4))
for ob in old:bpy.data.objects.remove(ob,do_unlink=True)
for g in list(s.collection.children):
 if g not in [ctrl,cine,ref]:bpy.data.collections.remove(g)
lake=empty('池面',(0,0,-.215));block(lake,'莲池',-Z*.15,(363,363,.30),surf,'83AEB7')
for center in [A-D*4,A+D*3,A+D*8,U,S,O,D*11,D*26,D*37]:
 for side in [-1,1]:
  v=center+R*side*rng(4.1,6.9)
  for j in range(7):
   p=v+V((rng(-1.9,1.9),rng(-1.9,1.9),-.174))
   if (p-U).xy.length<3.6 or (p-S).xy.length<3.5 or (abs((p-S).dot(D))<1.91 and (p-S).dot(R)>0) or (p-A).xy.length<2.2 or (p-O).xy.length<4.34:continue
   if abs(p.dot(R))<2.64 or (abs(p.dot(D))<1.96 and p.dot(R)>0):continue
   if j%2==0:lotus(p,rng(1.25,2.1))
   else:add(None,'浮萍',p,(.61,.62,.61),leaf,random.choice(leaves))
# Blossom boughs beside the far bank, outside the bridge envelope
for i in range(16):
 z=1 if i%2 else -1
 v=D*(55.55+i*.65)+R*z*rng(2.25,3.3)
 rod(None,'桃枝',v-Z*.17,v+Z*2.98,.226,wood)
 for j in range(6):
  q=v+Z*rng(2.1,4.2)+D*rng(-1.05,1.14)+R*rng(-1.42,.6)*z
  rod(None,'虬枝',v+Z*1.35,q,.083,wood)
  ball(None,'桃花团',q,(rng(1.33,2.1),1.67,1.241),blossom if j%3 else pale)
for i in range(84):
 a=2*pi*i/84;rr=rng(122,145);ht=rng(23,60);u=V((cos(a),sin(a),0));v=u*rr
 m=add(None,'峰',v-Z*3,(rng(18,40),rng(18,40),ht*1.66),sky,'drop')
 m.rotation_euler.y=rng(-.35,.35)
for i in range(12):
 a=2*pi*i/12;v=V((cos(a),sin(a),0))*119
 add(None,'远山',v-Z*2,(65,52,21),sky,'sphere')
pool=empty('渡叶·主控制');pad(pool,1.31,True,True)
post=empty('裂柱·地标',U);pillar(empty('基',Y*.84,post),.65,1.90)
for a,b in [((-.18,1.69),(.08,1.35)),((.08,1.35),(-.12,1.21)),((-.12,1.21),(.11,1.03))]:
 rod(post,'裂口',.21*Y+a[0]*X+a[1]*Z,.21*Y+b[0]*X+b[1]*Z,.027,basalt)
sep=empty('裂瓣',.15*Y+Z*1.34,post)
pair(sep,add(sep,'朱瓣',O,(.17,.11,.29),blossom,'sphere',(0,.22,.32)),ball(sep,'B.朱瓣',O,(.17,.11,.29),'DC6988'))
rod(post,'茎',-Z*.24,Z*.65,.052,moss);rod(post,'B.茎',-Z*.24,Z*.65,.052,'327253')
loft(post,'莲蓬',[(.49,.029,.029),(.604,.126,.126),(.712,.213,.212),(.769,.195,.195)],moss)
add(post,'B.莲蓬',.675*Z,(.425,.425,.19),'497858',20)
for j in range(10):
 a=j*2*pi/9;v=V((cos(a),sin(a),0))*.138 if j else O
 ball(post,'籽孔',v+Z*.767,(.057,.057,.023)if j else(.106,.106,.037),ink)
ball(post,'B.孔',Z*.775,(.115,.115,.012),'202C21')
seed=empty('莲子·主控制');pair(seed,ball(seed,'籽',O,(.074,.076,.106),white),ball(seed,'B.籽',O,(.097,)*3,'FFFBE1'))
road=[]
for i in range(26):
 pitch=(54.3058-3.834)/26;g=empty('白柱%02d'%i,D*(3.834+(i+.5)*pitch));g.rotation_euler.z=pi/4;road.append(g)
 block(g,'桥柱',-Z*.835,(pitch-.019,2.31,1.67),rock,'BCC5C7')
 block(g,'顶面',-Z*.08,(pitch-.026,2.33,.159),stone,'DFDFDC')
 for k in (-1,1):
  add(g,'桥纹',Y*k*.967-.001*Z,(pitch-.028,.13,.019),metal)
  add(g,'滴水线',Y*k*1.16-Z*.26,(pitch-.10,.04,.073),edge)
 for k in (-1,1):
  add(g,'方章',(k*.58,0,.007),(.22,.22,.018),metal,'cube',(0,0,pi/4))
locks=empty('四方机关')
for axis in (0,pi/2):block(locks,'机关',O,(2.77,.056,.02),beam,'F7CF52','cube',axis)
for j in [1.55,1.59,2.25,3.25]:ring(locks,'阵纹',O,j,.013,beam,80)
for i in range(24):
 a=i*pi/12;v=V((cos(a),sin(a),0))*2.75
 for j in range(3):add(locks,'卦',v.normalized()*(2.56+j*.16),(.067,.394-.11*(j%2),.015),beam,'cube',(0,0,a))

def camera(i):
 c=bpy.data.objects.new('CAM.%03d'%i,bpy.data.cameras.new('Lens.%d'%i));ctrl.objects.link(c);c.data.lens=40;c.data.sensor_width=36;c.data.clip_start=.018;c.data.clip_end=355
 return c
def setup():
 s.render.fps=24;s.render.resolution_x=960;s.render.resolution_y=540;s.render.resolution_percentage=100
 s.render.engine='CYCLES';s.cycles.samples=4;s.cycles.preview_samples=6;s.cycles.use_denoising=True;s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=1
 s.cycles.use_light_tree=False
 for m in bpy.data.materials:m.cycles.emission_sampling='NONE'
 s.render.use_persistent_data=True;s.cycles.use_adaptive_sampling=False
 pref=bpy.context.preferences.addons['cycles'].preferences
 pref.compute_device_type='OPTIX';pref.refresh_devices()
 for dev in pref.devices:dev.use=dev.type=='OPTIX'
 print('DEVICES',[(a.name,a.type,a.use)for a in pref.devices],flush=True)
 s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
 s.render.image_settings.file_format='PNG';s.render.image_settings.compression=14
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.23
 s.world=bpy.data.worlds.new('薄雾晨光');s.world.use_nodes=True
 bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.57,.779,.935,1);bg.inputs[1].default_value=1.08
 sun=bpy.data.lights.new('朝阳','SUN');sun.energy=4.2;sun.angle=.145;sun.color=(1,.839,.617)
 a=bpy.data.objects.new('日',sun);cine.objects.link(a);a.rotation_euler=V((-.64,.54,-.85)).to_track_quat('-Z','Y').to_euler()
 ref.hide_render=True;ref.hide_viewport=True
 for k,pos in enumerate([U,S,A]):
  l=bpy.data.lights.new('柔光','AREA');l.energy=315;l.shape='DISK';l.size=5;l.color=(1,.91,.75);a=bpy.data.objects.new('补光',l);cine.objects.link(a);a.location=pos+Z*4-Y*1.45+X*1.5
 for scr in bpy.data.screens:
  for ar in scr.areas:
   if ar.type=='VIEW_3D':
    sp=ar.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.overlay.show_overlays=False;sp.shading.light='STUDIO';sp.shading.color_type='OBJECT'
def still(tag):
 s.render.filepath=str(H/(tag+'.png'));t=time.time();bpy.ops.render.render(write_still=True);print('STILL',tag,time.time()-t,flush=True)
setup()
if 'landtest' in sys.argv:
 pool.location=U-1.55*Y-.068*Z;seed.location=U+.806*Z;locks.location=-Z
 c=camera(0);s.camera=c
 for j,(a,t)in enumerate([(A-D*3+Z*2.26,A+D*3),(U+X*2.7-Y*1.17+Z*1.47,U+Z*.87),(R*17-D*4+Z*11,D*14)]):
  c.location=a;c.rotation_euler=(t-a).to_track_quat('-Z','Y').to_euler()
  still('val'+str(j))
 sys.exit()

# Local axes Y forward, Z up. Limb meshes share the rig's joint transforms.
hero=empty('少年 · 落点')
body=empty('身法',O,hero);head=empty('头',Z*.633,body);tail=empty('束发',(0,-.067,.227),head)
geo=add(hero,'B.少年',O,(.47,.36,1.78),blue)
coat=loft(body,'交领麻袍',[(-.11,.182,.137),(.07,.163,.121),(.19,.159,.116),(.31,.187,.137),(.429,.226,.133),(.491,.192,.111),(.543,.087,.077)],linen,36,.046)
pair(hero,coat,geo)
loft(body,'领',[(.48,.084,.082),(.53,.072,.065),(.69,.057,.063)],skin)
for sign in (-1,1):
 a=V((sign*.081,.034,.545));b=V((-sign*.036,.141,.31+(sign+1)*.031))
 rod(body,'衣领',a,b,.044,iv);rod(body,'襟边',a+X*sign*.016+Y*.016,b+X*sign*.013+Y*.007,.016,leather)
loft(body,'腰封',[(.018,.181,.137),(.039,.19,.149),(.103,.18,.14),(.16,.169,.129)],leather,32,.016)
for z in [.032,.076,.136]:loft(body,'束带',[(z,.19-z*.13,.154-z*.11),(z+.012,.19-z*.13,.154-z*.11)],ink,24)
skirt=empty('衣摆',(0,0,.03),body)
loft(skirt,'下裳',[(-.39,.287,.198),(-.35,.282,.192),(-.16,.223,.16),(-.015,.179,.14),(.028,.167,.127)],linen,44,.088)
rod(skirt,'衣襟',(0,.138,0),(-.115,.191,-.38),.015,leather)
for i in range(2):rod(skirt,'带尾',(.146,.084,0),(.18+i*.036,.125,-.411+i*.12),.028,leather)
# Sculpted oval head with a swept hairline, ears and tied topknot.
loft(head,'脸',[(-.055,.026,.033,0,.049),(-.026,.056,.066,0,.032),(.026,.078,.082,0,.015),(.092,.087,.092,0,.005),(.157,.082,.081),(.197,.049,.05)],skin,28)
ball(head,'乌发',(0,-.026,.12),(.192,.169,.23),hair)
for sign in [-1,1]:
 ball(head,'耳',(sign*.085,0,.047),(.027,.031,.051),skin)
 rod(head,'发鬓',(sign*.074,.036,.136),(sign*.081,.039,.009),.018,hair)
 rod(head,'发绺',(sign*.084,.041,.083),(sign*.10,.061,-.06),.006,hair,6)
 rod(head,'眉',(sign*.012,.098,.092),(sign*.061,.077,.096),.008,hair)
 ball(head,'眼',(sign*.035,.093,.070),(.032,.009,.010),hair)
 for i in range(9):
  t=i/8;rod(head,'发丝',(sign*.081*(1-t),.058+.023*t,.11+.061*t),(sign*.063*(1-t),-.036,.19+.026*t),.035,hair)
rod(head,'鼻',(0,.097,.092),(0,.111,.036),.019,skin)
ball(head,'唇',(0,.099,.001),(.048,.009,.008),lip)
ball(head,'髻',(0,-.053,.219),(.115,.117,.121),hair)
for z in (.184,.207):ring(head,'发绳',(0,-.056,z),.062,.009,leather)
for i in range(7):
 x=.014*(i-3);loft(tail,'马尾',[(-.407+abs(x),.009,.01,x*1.66,-.126+.012*i),(-.26,.023,.02,x*1.14,-.107),(-.105,.024,.026,x,-.048),(-.048,.021,.017,x,-.032),(0,.01,.014,x,0)],hair,9)
bag=empty('右后胯包',(.188,-.117,-.045),body)
pair(bag,ball(bag,'麻包',O,(.212,.222,.231),linen),add(bag,'B.麻包',O,(.195,.21,.24),'795C45'))
ball(bag,'包结',(0,0,.096),(.125,.125,.117),leather);ring(bag,'系绳',(0,0,.06),.089,.01,edge)
sword=empty('左腰佩刀',(-.191,.084,.077),body)
a=V((0,.158,.105));b=V((-.089,-.692,-.526))
pair(sword,rod(sword,'鞘',O,b,.053,leather),rod(sword,'B.腰刀',a,b,.058,'31343F'))
rod(sword,'刀柄',O,a,.038,ink);rod(sword,'护手',(-.013,-.055,.052),(.013,.055,-.052),.039,edge)
for v in [.034,.07,.89,.97]:rod(sword,'鞘箍',b*v,b*(v+.017),.057,edge)
bones={}
for sign in (-1,1):
 def bone(label):
  k=(label,sign);bones[k]=empty(label+str(sign),O,hero);return bones[k]
 thigh=bone('Thigh');calf=bone('Shin');foot=bone('Boot');arm=bone('Sleeve');wrist=bone('Wrist');hand=bone('Fist')
 loft(thigh,'裤管',[(-.04,.088,.106),(.28,.107,.111),(.82,.092,.088),(1.06,.077,.067)],ink,20,.055)
 loft(calf,'绑腿',[(-.086,.078,.084),(.11,.094,.087),(.35,.068,.071),(.68,.057,.055),(1.09,.051,.051)],ink,18,.066)
 for j in range(5):
  t=.27+j*.124;l=.088-.036*t
  loft(calf,'缠带',[(t,l,l),(t+.047,l+.003,l+.003)],leather,14)
 loft(foot,'靴',[(.015,.064,.142,0,.077),(.048,.063,.144,0,.076),(.082,.062,.118,0,.059),(.137,.058,.076,0,.008),(.216,.062,.061)],ink,22)
 loft(foot,'靴底',[(.002,.066,.149,0,.079),(.026,.068,.149,0,.079)],leather,22)
 loft(arm,'外袖',[(-.165,.065,.071),(.01,.103,.107),(.34,.117,.107),(.74,.108,.096),(.81,.113,.109)],linen,26,.08)
 loft(arm,'内袖',[(.45,.079,.074),(.92,.083,.087),(1.09,.067,.067)],iv,22,.094)
 loft(wrist,'袖口',[(-.11,.063,.07),(.09,.08,.084),(.41,.067,.075),(.55,.065,.069)],iv,18,.075)
 loft(wrist,'腕甲',[(.36,.062,.064),(.55,.058,.061),(.93,.043,.046),(1.02,.036,.04)],leather,18,.056)
 for j in range(5):
  t=.42+j*.113;l=.08-.037*t
  loft(wrist,'护腕',[(t,l,l),(t+.044,l,l)],ink,18)
 ball(hand,'掌',O,(.084,.09,.098),skin)
 for i in range(4):ball(hand,'指',((i-1.5)*.018,.024,-.031),(.022,.052,.061),skin)
 ball(hand,'拇指',(-sign*.034,.026,.005),(.032,.039,.055),skin)
hammer=empty('锤头主控');handle=empty('锤柄主控')
pair(hammer,add(hammer,'铁锤',O,(.29,.162,.147),steel,'cube',bevel=.11),add(hammer,'B.铁锤',O,(.29,.162,.147),red))
pair(handle,rod(handle,'裂柄',O,Z,.043,wood),rod(handle,'B.裂柄',O,Z,.049,'7D4036'))
for v in [-1,1]:add(hammer,'锤箍',X*v*.086,(.032,.174,.154),metal,'cube',bevel=.09)
for j in range(6):rod(handle,'缠绳',Z*j*.04,Z*(.027+j*.04),.05,leather)
def warrior(i,pos,front):
 root=empty('武士%02d'%i,pos);root.rotation_euler.z=-atan2(front.x,front.y)
 parts=[]
 for j in range(4):
  g=empty('石身%d.%d'%(i,j),Z*[0,.66,1.53,2.66][j],root);parts.append(g)
 g0,g1,g2,g3=parts
 block(g0,'座',Z*.103,(1.26,1.26,.206),basalt,'57666F',8,pi/8)
 for a in [-1,1]:
  ball(g0,'石靴',(a*.277,.095,.34),(.369,.678,.298),rock)
  rod(g0,'胫',(a*.277,0,.33),(a*.251,0,.666),.32,rock)
  rod(g1,'膝甲',(a*.251,0,-.05),(a*.222,0,.66),.402,rock)
  for h0 in (.511,.576):ring(g0,'云靴',(a*.276,0,h0),.169,.027,metal,18)
  ball(g1,'护膝',(a*.222,.173,.227),(.318,.187,.29),basalt)
  arm0=V((a*.453,0,.91));arm1=V((a*.63,.028,.402));arm2=V((a*.59,.187,-.014))
  rod(g2,'石袖',arm0,arm1,.353,rock);rod(g2,'臂甲',arm1,arm2,.24,basalt);ball(g2,'拳',arm2,(.218,.247,.268),rock)
  ball(g2,'肩甲',arm0,(.448,.51,.31),basalt)
  rod(g2,'交领',(a*.135,.114,1.089),(-a*.28,.252,.506),.108,stone)
 tunic=loft(g1,'石袍',[(.05,.491,.301),(.198,.532,.353),(.764,.372,.28),(.902,.329,.27)],rock,36,.122)
 loft(g2,'战袍',[(-.115,.319,.275),(.106,.39,.293),(.34,.354,.25),(.756,.491,.311),(.905,.52,.304),(1.12,.226,.197)],rock,32,.06)
 loft(g2,'玉带',[(.118,.397,.301),(.153,.411,.308),(.257,.404,.297)],basalt)
 ball(g2,'扣',(0,.32,.18),(.18,.103,.2),metal)
 loft(g3,'颅',[(-.04,.163,.141),(.105,.188,.207),(.33,.213,.201),(.413,.177,.162)],rock)
 ball(g3,'头盔',(0,-.035,.354),(.52,.503,.299),basalt);ball(g3,'髻',(0,-.019,.513),(.23,.23,.152),rock)
 for k in [-1,1]:rod(g3,'石眉',(0,.199,.227),(k*.158,.155,.259),.048,basalt)
 rod(g3,'面',(0,.205,.254),(0,.226,.121),.056,stone)
 for g,z,h,w in [(g0,.398,.43,.87),(g1,.44,.875,.892),(g2,.54,1.13,1.13),(g3,.29,.6,.518)]:
  add(g,'B.武士',Z*z,(w,w,h),dark,8,(0,0,pi/8))
 return root,parts
guards=[warrior(i,V(cal['anchors']['石像'+str(i)]),R if i==6 else -D)for i in range(1,7)]

spans=[(1,95)]
shots=[];frame=1
for part,(lo,hi)in enumerate(spans):
 for j in range(lo,hi+1):
  t=src['items'][j-1];l=round(t['t']*24);end=round(t['end']*24)
  shots.append(dict(n=j,key=t['key'],part=part,a=frame,b=frame+end-l-1,start=l,stop=end))
  frame+=end-l
s.frame_start=1;s.frame_end=frame-1
def ease(keys,t):
 if t<=keys[0][0]:return keys[0][1]
 for (a,x),(b,y)in zip(keys,keys[1:]):
  if a<=t<=b:return blend(x,y,sm((t-a)/(b-a)))
 return keys[-1][1]
def val(t,*v):return ease(list(zip(v[::2],v[1::2])),t)
def yaw(v):return -atan2(v.x,v.y)
def rz(a,u):return Matrix.Rotation(a,3,'Z')@u
def axis(u):return u.normalized().to_track_quat('Z','Y').to_euler()
def two(a,b,pole,l):
 v=b-a;d=max(.001,v.length);unit=v/d;h=sqrt(max(.00018,l*l-.25*d*d));return (a+b)/2+h*(pole-unit*pole.dot(unit)).normalized()
def move(o,a,b,w=1):
 e=axis(b-a);record(o,fr,a,e,(w,w,(b-a).length))
def stride(depart,arrival,fromS,toS,t,step=.59,lift=.165):
 m=max(2,round((toS-fromS)/step));k=clamp((t-depart)/(arrival-depart))*m;u=min(m-1,int(k));phase=k-u
 feet=[]
 for i in (-1,1):
  y=fromS+(toS-fromS)*max(0,u-1)/m
  z=0;roll=0
  if (u%2==0)==(i==1):
   y=blend(y,fromS+(toS-fromS)*(min(m,u+1)/m),sm(phase));z=lift*sin(pi*phase)**1.35;roll=.27*sin(2*pi*phase)
  else:y=fromS+(toS-fromS)*u/m
  # Complete the trailing step before starting a new stance.
  if (depart in (8.21,142.12,177.43,181.75,185.86,188.45)) and k>=m-1:
   arrive=arrival+{8.21:.40,142.12:.3,177.43:.34,181.75:.28,185.86:.21,188.45:.0}[depart]
   if u==m-1 and (u%2==0)!=(i==1):
    r=clamp((t-arrival+.021)/(arrive-arrival+.021)) if depart!=188.45 else clamp((t-189.98)/.43)
    y=blend(y,toS,sm(r));z=.088*sin(pi*r)
  feet.append([y,z,roll])
 return feet,k
def putfeet(ds):
 yy=sum(v[0]for v in ds)*.5
 return [V((sg*.117,q[0]-yy,q[1]))for sg,q in zip([-1,1],ds)],yy
def camPos(v,targ,az,h,width,lens=42):
 global eye,target,mm
 eye=targ+(az.normalized()+h*Z).normalized()*width*lens/36;target=targ;mm=lens
def fade(a,b,t):return sm((t-a)/(b-a))
def fxring(loc,time,dur,r):
 o=ring(None,'回波',loc,.345,.0034,ripple,54)
 a=round(time);e=a+int(dur*24)
 for k,x in [(a-1,.0001),(a,.34),(a+7,r*1.8),(e,r*3.3),(e+1,.0001)]:
  record(o,k,scale=(x,x,.56))
def at(n,delta=0):return next(k['a'] for k in shots if k['n']==n)+round(delta*24)
def splash(point,frame,force,count):
 for j in range(count):
  a=rng(0,2*pi);h0=rng(.11,.74)*force;dir=V((cos(a),sin(a),0));p=point+dir*rng(.11,.53)*force
  drop=add(None,'飞沫',p,(1,1,1),foam,'drop');start=frame+random.randrange(0,6)
  record(drop,start-1,p,scale=.00001)
  for k in range(9):
   u=k/8;w=force*.043*(1-u*.88)
   record(drop,start+k*2,p+dir*(.59*force*u)+Z*(4*h0*u*(1-u)),(0,u*pi,a),(w,w,w*2.2))
  record(drop,start+17,scale=.00001)
for n in [6,7,9,10,11]:
 ix={6:1,7:1,9:1,10:2,11:3}[n];p=frozen['青叶%02d'%ix].location
 for k in range(2):fxring(p-Z*.139,at(n,.41)+k*6,1.18,1.44)
 splash(p-D*.61-Z*.097,at(n,.43),.28,11)
for i,g in enumerate(road):
 f=at(87,.21)if not i else at(88,.024+.112*(i-1))
 for j,z in [(-1,-1.4),(0,-1.4),(4,-.54),(8,.047),(11,0)]:
  record(g,f+j,g.location+Z*z)
 for sg in [-1,1]:
  p=g.location+sg*R*1.19-Z*.19
  splash(p,f+5,.94,5)
  fxring(p-Z*.014,f+4,.79,.86)
for f,z in [(1,-.23),(at(86,.71),-.23),(at(86,1.15),-.007),(at(86,1.18),-.007),(at(86,1.45),.038)]:record(locks,f,Z*z)
# Additional dressings for the full rehearsal. All transforms shared.
G=V(cal['anchors']['观音']);K=V(cal['anchors']['符叶']);P=V(cal['anchors']['桃林']);B=V(cal['anchors']['林口']);T=V(cal['anchors']['双青叶']);J=V(cal['anchors']['东岔'])
guardp=[o.location.copy() for o,_ in guards]
faces=[-R,-D,-D,R,D,R]
for j,(base,parts)in enumerate(guards):
 base.rotation_euler.z=yaw(faces[j])
marble=M('白玉','C9DFDA','FFFDE6',4,.35,.16,.013,glow=.16)
jade=M('玉雕','559080','90BDB3',3,.5,.19)
pollen=M('金箔','CE8943','FFE4A0',5,.38,.37,glow=.17)
russet=M('朱砂','741C16','AA3A27',5,.64)
dress=M('被衾','732828','C06447',9,.77)
fig=empty('白玉像主控',G)
block(fig,'白玉八角地台',(0,0,-.31),(7.85,7.85,.62),stone,grey,8,pi/8)
# Lotus seat, hanging sleeves, hair, facial features and engraved pedestal.
pair(fig,loft(fig,'净瓶衣褶',[(1.31,.63,.54),(1.48,.669,.47),(1.79,.48,.39,0,-.104),(2.49,.34,.31,.059,-.03),(2.68,.342,.325),(3.09,.405,.347),(3.31,.44,.305),(3.59,.224,.214),(3.794,.185,.161)],marble,52,.08),add(fig,'B.白衣',2.58*Z,(1.34,1.21,2.43),'F3EFE3',16))
pair(fig,ball(fig,'白玉容颜',(0,-.07,4.006),(.56,.523,.687),marble),ball(fig,'B.白玉',Z*4.076,(.588,.59,.888),'E8EADF'))
for j in range(19):
 a=2*pi*j/19
 add(fig,'莲座花瓣',V((cos(a),sin(a),0))*.84+Z*1.465,(.29,.232,.45),marble,'sphere',(.93,0,a+pi/2))
for sign in (-1,1):
 rod(fig,'垂袖',(sign*.334,0,3.32),(sign*.609,-.155,2.626),.354,marble,16)
 rod(fig,'垂袖',(sign*.61,-.155,2.626),(sign*.169,-.424,2.954+.147*sign),.328,marble,18)
 ball(fig,'合掌',(sign*.069,-.44,3.179),(.126,.119,.372),marble)
 rod(fig,'眉',(sign*.03,-.339,4.059),(sign*.18,-.285,4.088),.018,jade)
 rod(fig,'闭目',(sign*.039,-.33,4.007),(sign*.141,-.305,4.021),.012,jade)
 rod(fig,'衣带',(sign*.31,-.206,3.42),(-.18*sign,-.345,2.91),.038,pollen)
 for j in range(7):
  a=.15+j*.106;rod(fig,'垂衣',(sign*a*.45,-.292,2.52),(sign*a*.59,-.473+.227*a*a,1.495),.046,marble)
ball(fig,'法髻',(0,.068,4.304),(.472,.409,.482),marble)
ball(fig,'冠',(0,.064,4.578),(.28,.266,.235),pollen)
rod(fig,'鼻梁',(0,-.31,4.068),(0,-.363,3.949),.05,marble)
rod(fig,'唇',(-.06,-.32,3.883),(.06,-.32,3.883),.016,jade)
for rr in (.85,.925):
 a=ring(fig,'光轮',(0,.428,3.972),rr,.0185,pollen,64);a.rotation_euler.x=pi/2
add(fig,'B.背光',V((0,.427,3.97)),(1.843,.078,1.843),'C4DCDA','sphere')
def writing(par,text,p,size,mat,angle=0):
 curve=bpy.data.curves.new('石刻','FONT')
 curve.body=text;curve.size=size;curve.extrude=.0035;curve.resolution_u=4;curve.align_x='CENTER';curve.align_y='CENTER'
 curve.font=font
 ob=bpy.data.objects.new('题字·'+text,curve);cine.objects.link(ob);ob.parent=par;ob.location=p;ob.rotation_euler=(pi/2,0,angle)
 curve.materials.append(mat);ob.color=mat.diffuse_color
 bpy.context.view_layer.update()
 m=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()));t=add(par,'石刻字',p,(1,1,1),mat,m,(pi/2,0,angle));bpy.data.objects.remove(ob,do_unlink=True)
 return t
font=bpy.data.fonts.load('C:/Windows/Fonts/simkai.ttf')
block(fig,'玉座铭板',(0,-.938,.689),(1.55,.054,.762),jade,'83968B')
for v in (-1,1):rod(fig,'铭板框',(-.784,-.984,.688+v*.38),(.784,-.984,.688+v*.38),.027,pollen)
writing(fig,'苦海无涯',(0,-.974,.855),.302,marble)
writing(fig,'回头是岸',(0,-.974,.53),.302,marble)
signpost=empty('林中苔石',P+R*1.44);signpost.rotation_euler.z=-pi/4
block(signpost,'石匾基',(0,0,.975),(1.22,.944,2.01),rock,dark,8,pi/8)
block(signpost,'洞天匾',(0,-.477,1.10),(.63,.097,1.56),stone,grey)
for j,ch in enumerate('仙灵洞天'):writing(signpost,ch,(0,-.549,1.62-j*.357),.335,ink)
# Forest floor & blossom grove
for j in range(160):
 q=random.choice([B,P]);v=q+D*rng(-9,16)+R*random.choice([-1,1])*rng(1.85,7.35)
 if q==P and (v-P).dot(D)<-.85:continue
 if q==B and (v-B).dot(D)>1:continue
 ball(None,'灌木',v+Z*rng(.12,.52),(rng(.65,1.89),rng(.65,1.28),rng(.6,1.47)),moss if j%2 or q==B else blossom)
for j in range(3):
 v=B-D*(5.9+j*.751)+R*(.55-j*.59)
 block(empty('落叶痕',v),'枯叶',(.11,0,.046),(.589,.332,.092),leather,'796244','sphere',j*.82)
for j in range(83):
 leaf0=ball(None,'落桃花',O,(.07,.106,.018),pale if j%3 else blossom)
 pos=P+D*rng(-4.2,4.83)+R*rng(-2.36,2.36)
 f0=at(92)+random.randrange(-45,174)
 record(leaf0,f0-1,scale=.00001)
 for u0 in range(16):
  tt=u0/15;record(leaf0,f0+u0*5,pos+R*(.68*sin(tt*4+j))+D*.43*tt+Z*(3.79-3.76*tt),(tt*6,j*.114,tt*5),(.067,.082,.01))
# Inn memory
bed=V((175,20,0));room=empty('旧日客栈',bed)
for z,dim,mat0 in [(-.17,(9,9,.33),wood),(.287,(2.73,1.64,.582),wood),(.64,(2.53,1.58,.174),iv)]:
 block(room,'床榻',Z*z,dim,mat0,'9B7963')
block(room,'床靠',(-1.345,0,.924),(.111,1.712,1.181),wood,'684632')
block(room,'客房木窗',(0,1.628,1.426),(7,.12,3.28),leather,'996854')
for j in range(19):add(room,'木棂',(-2.65+j*.291,1.49,1.41),(.047,.083,3.13),wood)
block(room,'枕',(-.877,.03,.838),(.65,1.174,.23),iv,'F1DBC6','sphere')
aunt=empty('李大娘呼吸',(.182,0,.841),room)
pair(aunt,ball(aunt,'被褥',O,(1.964,1.268,.433),dress),add(aunt,'B.病中',(0,0,.037),(1.84,.928,.434),'D5A344','sphere'))
ball(aunt,'肩',(-.65,.028,.098),(.467,.694,.278),linen)
for i in range(0):
 rod(aunt,'被边',(-.66,-.523+i*.143,.113),(-.43,-.52+i*.143,.13),.051,dress)
q=empty('病榻枕面',(-.869,.036,1.036),room);q.rotation_euler=(1.28,-.08,-pi/2)
pair(q,ball(q,'病容',O,(.239,.198,.32),skin),ball(q,'B.病容',O,(.27,.235,.33),'DEB454'))
ball(q,'盘发',(0,-.055,.072),(.274,.192,.298),hair)
ball(q,'发髻',(0,-.084,.195),(.184,.155,.164),hair)
for k in [-1,1]:
 rod(q,'闭眼',(.018*k,.094,.02),(.084*k,.07,.023),.01,ink)
 rod(q,'眉',(.014*k,.091,.062),(.085*k,.069,.069),.011,hair)
rod(q,'面',(.0,.083,.065),(0,.125,-.027),.028,skin);rod(q,'唇',(-.039,.092,-.072),(.039,.092,-.072),.012,lip)
for f in range(0,67,3):record(aunt,at(50)+f,(.188,0,.84+.014*sin(f*.109)),scale=(1,1,1+.042*sin(f*.109)))
talis=empty('五符主控')
for ix in range(5):
 ang=(ix-2)*.185
 add(talis,'灵符',rz(ang,.07*Y)+ix*.004*Z,(.106,.222,.004),pollen,'cube',(0,0,ang))
 for k in range(6):
  add(talis,'朱砂',rz(ang,V((0,k*.022,.0037+ix*.004))),(.057,.005,.002),russet,'cube',(0,0,ang+sin(k*2)))
add(talis,'B.五符',(0,.067,.008),(.168,.244,.035),'FCC22D')
second=empty('换叶站·对岸褐叶');pad(second,1.31,True,True)
deco=empty('换叶站·来路褐叶');pad(deco,1.31,True,True)
# Sheathing sword
blade=empty('还刀');pair(blade,rod(blade,'刃',O,Z*.762,.037,steel,7),rod(blade,'B.刃',O,Z*.762,.042,'40505A'))
rod(blade,'柄',-Z*.185,O,.038,ink);rod(blade,'格',-.081*X,.081*X,.027,metal)
for n in (16,17,18,19,36,57,58,59,65,66,77,78):
 v=V(cal['shots'][n-1]['view']['p']);v.z=-.209
 for ii in range(2):fxring(v,at(n,.16)+ii*4,.96,1.7)
hits=[at(26,.47),at(38,.83),at(40,.88),at(53,.102),at(61,.648),at(71,.52)]
for ij,(base,parts) in enumerate(guards[:5]):
 f=hits[ij]
 for idx,o in enumerate(parts):
  if idx==0:continue
  for df,v,ang in [(0,O,0),(4,-.056*Y,.04),(14,-.488*Y-.10*idx*Z,.32),(24,-1.18*Y-.38*idx*Z,.819),(32,-1.44*Y-.55*idx*Z,1.37)]:
   record(o,f+df,o.location+idx*v*.74,(ang,.069*idx*ang,.085*ang))
  record(o,f+23,scale=1);record(o,f+32,scale=.00001)
 for j in range(33):
  b=empty('石屑%d'%ij,O,base);r=rng(.094,.371)
  pair(b,add(b,'崩石',O,(1.36*r,1.18*r,1.23*r),rock if j%4 else basalt,'drop'),add(b,'B.崩石',O,(1.27*r,1.32*r,1.1*r),dark,'drop'))
  start=f+int(j*.39);v0=V((rng(-.32,.32),.09,rng(.71,2.62)))
  out=V((rng(-.92,1.21),rng(-1.92,.02),.08+r*.42))
  if ij in (0,1,2) and j%7==0:
   out.y=-3.02;out.z=-.5
   splash(base.location+rz(yaw(faces[ij]),out)+Z*.32,start+19,1.16,10)
  record(b,start-1,scale=.00001)
  for k in range(11):
   phase=k/10;record(b,start+2*k,blend(v0,out,phase**1.47)+Z*(.42*sin(pi*phase)),(j+phase*3,phase*5,j*.75),1)

for j,(b,parts) in enumerate(guards):
 if j==5:
  for ix,o in enumerate(parts):
   p=o.location.copy()
   for step,offset,angle in [(0,O,0),(5,V((.02,-.04,.007)),.03),(14,V((.03*ix,-.061*ix,-.06*ix)),.07*ix),(25,V((-.021*ix,-.24*ix,-.125*ix**2)),.24*ix),(38,V((.071*ix,-.56*ix,-.38*ix**1.55)),.53*ix)]:
    if ix:record(o,at(71,.52)+step,p+offset,(angle,.074*ix*angle,-angle*.09))
   if ix:
    record(o,at(71,.52)+33,scale=1);record(o,at(71,.52)+37,scale=.00001)
impact=at(71,.52)
for i in range(47):
 u=V((rng(-1,1),rng(-1.3,.25),0));rad=rng(.075,.35)
 g=empty('残甲%02d'%i)
 add(g,'碎甲',O,(rad*1.55,rad*1.3,rad*1.4),rock if i%3 else basalt,'drop')
 if i<20:add(g,'B.碎甲',O,(rad*1.44,rad*1.4,rad*1.36),dark)
 start=impact+(i%10)+(0 if i<19 else 12);p=S+Z*rng(.56,2.58)+R*.13
 dest=S+rz(yaw(R),u)*rng(.3,1.54)+Z*(rad*.51+.12)
 if i%7==0:dest=S-R*3.24+D*rng(-.8,.8)-Z*.5;splash(dest+Z*.36,start+15,.75,9)
 record(g,start-1,p,scale=.0001)
 for k in range(9):
  u0=k/8;record(g,start+round(k*2.6),blend(p,dest,u0)+Z*(.27*4*u0*(1-u0)),(u0*i*.28,i+u0*3,i*.6),1)
for i in range(10):
 o=ball(None,'落英',O,(.05,.08,.014),pale)
 for j in range(10):record(o,at(91)-26+j*10,D*(49+i*.53)+R*(sin(j*.8+i)*.62+(i%4-2)*.64)+Z*(3.4-.41*j),(j,i,j*.4))
def turn(v,tilt=0):return Euler((tilt,0,yaw(v)),'XYZ')
for row in shots:
 n=row['n'];c=camera(n);s.timeline_markers.new(row['key'],frame=row['a']).camera=c
 row['camera']=c.name;row['mid']=round(blend(row['a'],row['b'],{6:.54,7:.71,29:.53,30:.784,31:.278,32:.39,69:.35,70:.87,71:.314,72:.5,73:.66,74:.8,86:.58,87:.75,88:.94}.get(n,.5)))
 for fr in range(row['a'],row['b']+1):
  u=(fr-row['a'])/max(1,row['b']-row['a']);t=(row['start']+fr-row['a'])/24.
  bob=.008*sin(t*4);gait=0;lean=0;turnbody=0;nod=.09;look=0
  squat=0;tw=0;foot=[V((-.118,-.11,0)),V((.118,.12,0))];roll=[0,0]
  hands={};bal=0;fwd=0;drop=0;waterZ=.0
  raft=U-Y*1.51-Z*.068;floating=False
  seedpos=U+Z*.821;scaleSeed=1 if t<61.62 else .0001;hp=O;ht=Z*.4;hs=.00001;half=1
  v=cal['shots'][n-1]
  mark=V(v['view']['p']);dir0=V(v['view']['face'])
  def walk(start,end,q,e,step=.58,lift=.16):
   global foot,gait,roll,p,rot
   dir1=(e-q).normalized();rot=yaw(dir1)
   steps,gait=stride(start,end,0,(e-q).length,t,step,lift)
   foot,d0=putfeet(steps);roll=[k[2] for k in steps]
   p=q+d0*dir1
   if t>=end-.01:
    r=fade(end-.01,end+.28,t)
    foot=[blend(j,V((j.x,j.y*.28,0)),r)for j in foot]
    p=blend(p,e,r)
  def hold(pos=None,ang=-.61):
   global hs,hp,ht
   hs=1;hp=pos if pos is not None else V((.269,.09,.883));ht=hp+V((.035,.46*cos(ang),.46*sin(ang)));hands[1]=blend(hp,ht,.29)
  def angle(subject,off,width,h=.19,focal=44):camPos(c,subject,off,h,width,focal)
  def ride(origin,drift,face):
   global p,raft,rot,lean,look,nod,bal,squat
   raft=origin+drift*(u-.5);raft.z=-.068+.013*sin(t*4)
   rot=yaw(face);p=raft.copy();lean=.105+.044*sin(t*3);look=.31*sin(3*u+.47*n);bal=.47+.13*cos(4*t);nod=.16+.18*sin(t*1.8);squat=.064+.042*cos(t*4)
  if n<=3:
   walk(4.42,8.24,B-D*10,B+D*5,.927,.291)
   if t<4.43:
    p=B-D*10;rot=yaw(D);squat=val(t,0,.026,1.2,.403,2.48,.41,3.69,0);lean=squat*1.62+.107;nod=val(t,0,.28,1.7,.68,2.29,.29,3.44,.02)
    look=.257*sin(t*2);hands[-1]=V((-.26,.29+squat,.83-1.83*squat))
   else:lean=.23;nod=.022
   draw=fade(3.61,4.64,t)
   if t<=4.66:
    hand=blend(V((.35,.118,.871-squat)),V((-.141,.199,.963)),draw)
    hands[1]=hand;record(blade,fr,p+rz(rot,hand),axis(rz(rot,blend(V((.274,.518,-.198)),V((-.199,-.79,-.217)),draw))),1-fade(4.25,4.66,t)+.00001)
   else:record(blade,fr,scale=.00001)
   if n==1:angle(p+D*.429+Z*(.95-squat),R+.68*D,5.4-1.7*u,.51-.27*u)
   if n==2:angle(p+D*.477+Z*1.01,R+.056*D,3.972+2*u,.146,39)
   if n==3:angle(p+D*(1.31+2.18*u)+Z*1.19,-D+.05*R,8.2+8.4*u,.34+.59*u,30)
  elif 12<=n<=14 or n in (81,82):
   if n==81:p=F*-3.02;rot=yaw(F);nod=.22
   elif n==82:p=Z*.03;rot=yaw(F);nod=.61
   else:
    walk(25.27,27.72,-5.05*F,O,.688,.184)
    p.z=.031*fade(1.58,.72,p.length)-.067*fade(3.93,4.38,p.length)
    nod=val(t,25.4,.042,27.71,.43,28.54,.697,29.93,.06);squat=.11*sin(fade(27.62,28.43,t)*pi);look=.51*sin((t-28.2)*2)*fade(28.2,29.42,t)
   if n in (12,81):angle(p*.58+Z*.379,R-.72*F,10.44-u*2,1.24,36)
   if n in (13,82):angle(p+Z*.31+.181*F,R+.418*F,2.65-.78*u,1.12,53)
   if n==14:angle(p+F*(1.57+u*1.68)+Z*.693,-F+.329*R,6.1+6.26*u,.51,38)
  elif 15<=n<=20:
   if n==15:
    walk(30.58,31.71,O,V((-3.57,.54,0)),.75)
    lean=.46*u;nod=.42;squat=.138*u;raft=V((-5.162,.54,-.068))
    angle(p-X*1.78+.39*Z,-Y+.56*X,7.91-2.14*u,.756)
   else:
    f=val(t,31.58,0,32.73,.58,33.45,1)
    raft=V((val(t,31.5,-5.16,33.44,-5.179,35.73,-6.65,37.58,-7.36,39.16,-5.32,40.83,-3.22),val(t,31.6,.54,34.42,.54,36.3,3.47,39.12,10.49,40.91,13.64),-.068-.042*sin(f*pi)+.01*cos(t*3)))
    p=blend(V((-3.594,.54,0)),raft,fade(32.29,33.72,t))
    rot=yaw(-X)*(1-fade(34.13,36.84,t))-.39*fade(37,39,t)
    bal=val(t,31.74,.19,32.92,.71,33.54,.97,34.24,.415,34.54,.765,35.24,.403,36,.24)
    squat=.107+.148*sin(f*pi);nod=.536-.49*fade(34,35.14,t)+.386*sin(fade(36.1,39.92,t)*pi);lean=.162+.176*sin(f*pi)
    look=.67*sin((t-34)*1.63)*fade(33.93,34.57,t)
    for j in range(2):
     a0=fade(31.74 if j else 32.83,32.61 if j else 33.62,t)
     foot[j].y=blend(-3.54,raft.x+.624 if j and t<32.73 else raft.x-.17 if j else raft.x+.18,a0)*-1+p.x
     foot[j].y=max(-.48,min(.689,foot[j].y))
     foot[j].z=.204*sin(pi*a0)+raft.z*a0-p.z
    if n==16:angle(p-X*.67+Z*.113,-Y-.33*X,3.49-.39*u,1.18,51)
    if n==17:angle(p+.687*Z,-Y+.69*X,5.43+u,.36,44)
    if n==18:angle(p+.689*Z+X*.628,Y-.72*X,6.37+1.49*u,.56,39)
    if n==19:angle(p+.22*Z,X+.182*Y,2.86+.51*u,.96,47)
    if n==20:angle(p+1.213*Z,Y+.41*X,3.57-.88*u,.12,54)
  elif n in (21,22,37,39,42,43,52,56,68,76,77,78,83):
   direct={21:-Y,22:-Y,37:Y,39:X,42:-D,43:Y,52:-R,56:R,68:Y,76:-D,77:-X,78:Y,83:-D}[n]
   ride(mark,direct*({43:2.28,77:.88,78:.28,68:5.11}.get(n,4.033)),direct if n not in (77,78) else Y)
   if n in (43,77,78):
    nod=.489 if n!=43 else .34
    if n==43:angle(G-2.47*Y+Z*(u*1.162+1.491),-Y+.28*X,13.67-1.76*u,.2,37)
    if n==77:angle(G-3.68*Y-.215*Z,-Y+.097*X,4.87-u,.9,47)
    if n==78:angle(p+Z*(.997+.409*u),X+.69*Y,3.67-u,.09,55)
   else:
    if n in (37,39,52,68): 
     focus=guardp[{37:1,39:2,52:3,68:5}[n]]
     angle(p+(focus-p)*(.48+.061*u)+Z*.65,direct.cross(Z)*1.22-direct*.32,max(15.8,(focus-p).length*1.469)+.89*u,1.04,39)
    elif n==83:angle(p*.66+U*.34+Z*.9,X-Y*.42,13.5-.98*u,.613)
    else:angle(p+direct*.883+.662*Z,direct.cross(Z)-direct*.88,(18 if n in (21,56,76) else 9.1)+1.14*u,1.06-.43*u,37)
  elif n in (23,24,25,26,27,38,40,41,53,60,61,62,63,64):
   idx=0 if n<=27 else 1 if n==38 else 2 if n<=41 else 3 if n==53 else 4
   h=hits[idx];f=-faces[idx];side=f.cross(Z);base=guardp[idx];rot=yaw(f)
   if n<=24 or n==60:
    approach=val(t,45.56,2.61,46.55,1.67,49.5,1.147) if idx==0 else val(t,125.4,2.53,126.86,1.14)
    gait=t*2.372;foot[0].y=-.22*sin(gait*pi);foot[1].y=.22*sin(gait*pi)
    for j in range(2):foot[j].z=.125*max(0,cos(gait*pi)*(-1)**j)
   else:approach=1.146+.511*fade(h+4,h+25,fr)
   p=base-f*approach
   ready=fade(46.61,48.47,t)
   lift=fade(h-30,h-7,fr)*(1-fade(h-7,h,fr));hit=fade(h-7,h,fr)*(1-fade(h+3,h+24,fr))
   if n>=24:
    loc=blend(V((.209,-.093,.896)),V((.226,.168,.894)),ready)
    loc=blend(loc,V((.336,.156,1.622)),lift)
    loc=blend(loc,V((.103,.283,.848)),hit)
    hold(loc,-.68+1.89*lift+.592*hit+.519*sin(fade(49.41,52.64,t)*pi))
    hs=.00001+.99999*fade(46.94,47.911,t)
   nod=.34-.666*fade(h,h+20,fr)+.518*fade(h+27,h+51,fr);turnbody=-.29*lift+.215*hit;lean=.078+.34*hit;squat=.17*hit
   hands[-1]=V((-.381-.287*hit,.24,.906+.351*lift+.173*hit))
   if n==23:angle(base-.806*f+1.53*Z,side-f*.87,8.12-.63*u,.33)
   if n==24:angle(p+.225*f+1.096*Z,side+.24*f,3.28-.7*u,.29,50)
   if n in (25,26,61):angle(p+.721*f+Z*(1.18-.38*u),side-.26*f,3.59-1.13*u if n==25 else 2.19+.588*u,.18,47)
   if n in (27,38,40,41,53,60,62):angle(p+.977*f+(1.337-.48*u)*Z,side-.423*f,7.07+1.46*u,.31+.21*u)
   if n in (63,64):
    r=fade(130,131.4,t);hold(V((.188,.216,.91+.189*r)),-.56+1.02*r)
    nod=.55-.64*fade(132,133.69,t);look=-.348*fade(132.8,134,t)
    if n==63:angle(p+rz(rot,ht)+.091*Z-.115*f,side+.39*f,1.56-.51*u,.43,51)
    if n==64:angle(p+Z*1.334+.153*f,side+.713*f,2.5+.882*u,.064,50)
  elif n in (35,36,57,58,59):
   site=J if n<40 else T
   a,b=(75.98,78.26)if n<40 else(120.53,125.37)
   v1=site-2.32*X-Z*.068;v2=site+4.28*X-Z*.068
   if n==35:v1-=X*2.67*(1-sm(u))
   record(deco,fr,v1,scale=1);record(second,fr,v2,scale=1)
   start=clamp((t-a)/(b-a))*3
   ph=start%1
   p=blend(v1,v2,start/3);p.z+=.197*sin(pi*ph)**2;rot=yaw(X)
   gait=start;lean=.18;nod=.41;bal=.619+.311*sin(pi*ph)
   for i in range(2):
    foot[i].y=(-1)**i*.347*sin(start*pi);foot[i].z=.17*max(0,(-1)**i*sin(start*pi))
   if n==35:angle(p+1.891*X+.576*Z,-Y-.691*X,10.46+1.59*u,.72)
   if n in (36,57):angle(p+.619*Z+.44*X,-Y-.043*X,7.68-u,.53,37)
   if n==58:angle(p+.319*Z,-Y+.387*X,3.61,.65,40)
   if n==59:angle(p+.847*Z,-Y+.318*X,5.71+.72*u,.43,41)
  elif 44<=n<=51 or n==79:
   rot=0;p=G-Y*(1.64+.287*fade(100.32,101.48,t))
   if n==44:
    walk(92.97,94.62,G-Y*3.46,G-Y*1.64)
   lifted=fade(93.56,94.91,t)*(1-fade(95.157,97.26,t))
   hold(V((.257,.168,.868+.739*lifted)),-.703+1.69*lifted)
   lean=.079+.13*lifted;turnbody=-.198*lifted
   nod=val(t,93,.27,94.86,.125,95.86,.598,97,.496,99.71,-.789,100.53,-.759,102.43,.397,105,.57,108.9,.43,109.77,-.179)
   if n==44:angle(p+.738*Y+1.438*Z,X-.827*Y,7.222-1.82*u,.283)
   if n==45:angle(p+.138*Y+1.408*Z,X+.545*Y,2.56-.609*u,.193,51)
   if n in (46,79):
    if n==46:hold(V((.247,.038,.773)),-1.19)
    target=G-Y*.972+Z*(.709 if n==46 else .54)
    eye=target-Y*(.466-.047*u);mm=9.2 if n==46 else 10.42
   if n==47:angle(G+Z*(3.25+.319*u),-Y+.197*X,4.92-.589*u,-.105,50)
   if n==48:
    foot[0].z=.11*sin(pi*fade(100.32,101.48,t));angle(p+1.32*Z,X+Y*.56,3.11-.66*u,.244)
   if n in (49,50,51):
    take=fade(102.47,103.79,t)*(1-fade(107.65,108.916,t))
    hands[-1]=blend(V((.11,.141,.919)),V((-.181,.46,1.167)),take)
    rot=2.949*fade(109,110.32,t)
    seedpos=p+rz(rot,hands[-1])+Z*.069;scaleSeed=max(.00001,fade(.19,.623,take))
    if n==49:angle(seedpos+Z*.039,-X+Y*.44,1.55-.707*u,.767,52)
    if n==50:angle(bed-X*.595+Z*1.041,-Y+X*.41,2.16-.721*u,.706,57)
    if n==51:angle(p+1.132*Z,-X+Y*.4,3.767+1.464*u,.34)
  elif n in (54,55):
   walk(114.87,116.98,guardp[3]+R*1.91,V((-27.18,61.76,0)),.761)
   if n==55:foot[1].z=.195*sin(pi*u);foot[1].y+=.311*sin(pi*u)
   hold();lean=.199+.067*sin(pi*u);nod=.44-.475*fade(117.25,118.45,t)
   if n==54:angle(p-Y*1.05+.764*Z,X+.42*Y,7.761,.68)
   else:angle(p*.536+guardp[4]*.464+.791*Z,X+.37*Y,31.7+2*u,.83,36)
  elif 65<=n<=67:
   raft=K-2.414*Y-Z*.068;p=raft+.91*Y;rot=0
   v1=val(t,135.36,.08,136.49,.799,136.94,.797,137.51,.24,138.09,.122)
   nod=.762;squat=.331*v1;lean=v1
   a1=val(t,135.48,V((-.213,.096,.91)),136.483,V((-.152,.947,.127)),136.75,V((-.152,.962,.118)),137.52,V((-.208,.399,1.073)),138.035,V((.127,.127,.9)))
   hands[-1]=a1
   loc=blend(K-Y*.551+Z*.093,p+a1+Z*.119,fade(136.36,136.63,t))
   record(talis,fr,loc,(.17,.19,.28),scale=.00001+1-fade(137.74,138.076,t))
   if n==65:angle(p+.72*Y+.48*Z,X-.648*Y,6.43-2.1*u,.696)
   if n==66:angle(loc+Z*.074,X+.29*Y,1.77-.47*u,.864,45)
   if n==67:angle(loc+Z*.061,X+.689*Y,2.15,.555,45)
  elif n==80:
   p=U-Y*.755-Z*.067;rot=0;lean=.27;nod=.54;raft=U-Y*1.535-Z*.068
   angle(U+Z*.706,X-.834*Y,1.415-u*.34,1.193,50)
  elif n>=92:
   walk(195.02,198.2,P-7.08*D,P-.711*D,.682)
   if n>=94:walk(201.43,202.9,P-.711*D,P+.819*D,.494)
   rot=yaw(D)+val(t,195,.0,198,.06,199.22,-.84,201.17,-.878,202.16,.0,203.42,.0,204.83,.375)
   look=val(t,195,0,196.49,.735,197.17,.959,198.5,-.425,201.63,-.186,202.99,.069,203.47,.423,205.56,.06)
   nod=.096*sin(t*2);lean=.09
   if n==92:angle(p+D*.874+Z*.94,R-.72*D,9.16-2*u,.39)
   if n==93:angle(P+R*1.44+.991*Z-D*.514,-D+.033*R,4.72-1.192*u,.082,50)
   if n==94:angle(p+Z*1.298,D+R*.69,3.372-.74*u,.093,53)
   if n==95:angle(p+D*(.44+u*.652)+Z*1.322,-D-R*.449,4.74+1.22*u,.193,39)
  elif n<=11:
   rot=yaw(F);side=F.cross(Z)
   drop=val(t,14.6,0,15.28,-.074,16.41,0,17.05,-.043,17.6,0,20.3,0,20.92,-.056,21.67,0)
   for j in range(1,6):
    l=frozen['青叶%02d'%j];record(l,fr,l.location+Z*(drop if j==1 else .013*sin(4*t+j)))
   if t<14.201:
    steps,gait=stride(8.21,11.67,-5.5,-.28,t,.69)
    foot,dist=putfeet(steps);roll=[x[2]for x in steps]
    nod=val(t,8,.16,11,.29,12,.01,13.8,.49);look=.31*sin((t-11)*1.8)
   elif t<21.83:
    rstep=val(t,14.22,-.28,15.38,.48,16.94,.78)
    lstep=val(t,16.64,-.28,17.83,1.04)
    dist=val(t,14.21,-.28,15.44,-.116,16.31,.224,17.83,.886)
    foot=[V((-.128,lstep-dist,(.223*sin(pi*clamp((t-16.64)/1.19)))-( .068-drop)*fade(16.94,17.86,t))),V((.128,rstep-dist,.19*sin(pi*clamp((t-14.22)/1.16))-(.068-drop)*fade(14.49,15.38,t)))]
    squat=val(t,14.21,.01,15.6,.101,17.8,.04,19.6,0,20.87,.218,21.54,.015)
    bal=val(t,14.3,.05,16.67,1,17.48,.9,18.24,.4,19.69,.14,20.93,.63,21.82,.43)
    lean=.18+1.1*squat;nod=.47+.075*sin(t*5);look=.108*sin(t*6)
   else:
    steps,gait=stride(21.83,25.63,.886,7.38,t,.70,.18)
    foot,dist=putfeet(steps);roll=[x[2]for x in steps]
    foot=[q-.066*Z for q in foot];bal=.58+.19*cos(t*3);lean=.14
   p=A+F*dist
   if n>=7 and t<21.83:p.z=-.065*fade(16.92,17.74,t);foot=[q-Z*p.z for q in foot]
   elif t>=21.83:p.z=-.066;foot=[q-Z*p.z for q in foot]
   if n==4:camPos(c,p+F*(1.46-.32*u)+Z*.9,side-F*.72,.40,8.15-1.86*u,39)
   if n==5:camPos(c,p+F*(2.67+1.25*u)+Z*.79,-F+side*.288,.185+.334*u,7.85+3.09*u,29)
   if n==6:camPos(c,A+F*.275+.204*Z,side+F*.39,.429+.096*u,1.766-.18*u,54)
   if n==7:camPos(c,p+F*.315+.755*Z,side-F*.23,.531,5.36-.41*u,44)
   if n==8:camPos(c,p+1.06*Z,F+.84*side,.399,3.11-.31*u,51)
   if n==9:camPos(c,p+.184*Z,side+F*.388,1.02,2.87-.39*u,48)
   if n==10:camPos(c,p+Z*.84+F*.37,side+F*.39,.268,4.61+.32*u,45)
   if n==11:camPos(c,p+F*(3.05+1.34*u),side*.66-F,.77+.35*u,12.18+5.1*u,34)
  elif n<=34:
   floating=True
   offsets=[(57.29,(-.02,-4.52)),(59.19,(0,-1.56)),(63.41,(0,-1.56)),(64.69,(-2.508,-2.494)),(65.775,(-2.91,.71)),(65.79,(.868,-4.06)),(68.39,(0,-1.56)),(73,(0,-1.56))]
   raft=U+ease([(k,V((a,b,0)))for k,(a,b)in offsets],t)+Z*(-.068+.012*sin(t*3))
   approach=val(t,57.4,0,59.18,.769,62.99,.769,64.59,.108,66,.06,68.5,.769,73,.769)
   p=raft+Y*approach
   stride0=approach/.769
   foot=[V((-.137,.297*sin(2*pi*stride0)-.138,.108*max(0,-sin(2*pi*stride0)))),V((.133,-.103*sin(2*pi*stride0)+.105,.093*max(0,sin(2*pi*stride0))))]
   rot=val(t,57.28,-.39,59,0,63.34,0,64.88,1.07,65.77,1.41,65.79,.47,68.34,0,71.87,0,72.94,.722)
   look=.045*sin(t*3)+val(t,60.91,0,61.7,-.119,62.94,-.091,63.62,-.74,64.29,-.48,65.65,.18,67.98,0,69.78,0,70.67,.097,71.48,-.585,71.87,-.536,72.43,.702,72.92,.4)
   squat=val(t,58.26,0,59.68,.277,61.16,.277,62.08,.095,63.9,0,67.5,0,68.92,.286,69.78,.274,71.48,.028)
   lean=squat*1.79+.056;nod=val(t,57,.198,59.89,.33,60.9,.31,61.89,.479,62.41,.566,62.82,.398,63.76,.574,65.21,.041,68.73,.42,69.4,.36,70.46,-.33,70.93,-.268,71.49,.536,71.84,.453,72.39,.096)
   grab=val(t,58.93,V((.302,.085,.891)),60.64,V((.062,.636,.885)),61.121,V((.018,.749,.868)),61.55,V((.033,.546,1.05)),61.97,V((.102,.374,1.189)),62.92,V((.081,.363,1.163)),63.31,V((.231,.178,1.051)),63.82,V((.237,-.086,.956)),64.08,V((.24,-.084,.934)),64.55,V((.31,.086,.89)),68.26,V((.306,.117,.874)),69.138,V((.022,.702,.877)),69.46,V((.023,.696,.874)),69.82,V((.093,.576,.946)),70.53,V((.181,.491,1.003)),71.48,V((.224,-.096,.937)),71.88,V((.219,-.092,.943)),72.78,V((.275,.081,.888)))
   hands[1]=grab
   if 61.08<t<63.98:
    seedpos=blend(U+Z*.821,p+rz(rot,grab+Z*.081+Y*.026),fade(61.089,61.32,t))
    scaleSeed=1-.99999*fade(63.654,63.9,t)
   elif t>=63.98:scaleSeed=.00001
   if n==28:camPos(c,p*.616+U*.384+Z*.80,X*.28-Y,2.43-1.72*u,11.96-6.83*u,42)
   if n in (29,33):
    q=fade(69.31,70.59,t)
    camPos(c,U+Z*(.99+.214*q)-.06*Y,X-Y*.61,.59+.16*u- .439*q,1.79-.226*u,58)
   if n==30:
    camPos(c,seedpos+Z*.042-Y*.061,X-Y*.24,.513+.107*u,1.09-.498*fade(.03,.83,u),53)
   if n==31:
    trackOut=fade(63.32,65.78,t)
    centre=p+Z*(1.248-.102*fade(63.08,63.84,t))+.15*Y
    camPos(c,centre+trackOut*.298*Y,X+Y*(.376-.943*trackOut),.232+.82*trackOut,1.874+.443*u+4.796*trackOut,45)
   if n==32:camPos(c,p*.536+U*.464+Z*.685,X*.64-Y,2.98-2.38*u,10.54-5.17*u,42)
   if n==34:camPos(c,p+.264*Y+1.141*Z,X+.208*Y,.243,2.817+.514*u,49)

  elif n<=75:
   rot=yaw(-R);hs=1.
   steps,gait=stride(142.12,145.93,-8.7,-1.131,t,.628)
   foot,dist=putfeet(steps);roll=[x[2]for x in steps];p=S-R*dist
   if t>=145.93:
    newfeet=[V((-.158,-.145,0)),V((.158,.117,0))]
    foot=[blend(q,w,fade(145.93,146.31,t))for q,w in zip(foot,newfeet)]
    if t>155:
     steps,gait=stride(155.1,156.74,0,1.27,t,.43,.13);foot,dist=putfeet(steps);p+=R*dist
     for h in foot:h.y*=-1
   nod=val(t,142,.06,144,-.1,145,.26,146,.26,147,.041,148.3,.108,148.69,.35,150.9,.45,151.7,.51,152.47,.29,153,.62,154.56,.46,156.6,.037,158,-.09)
   look=.086*sin(t*4)+val(t,155,0,156.3,.31,157.11,1.01,158.45,-.78)
   squat=val(t,145,0,147,.1,148.32,-.012,148.7,.24,149.6,.088,150.63,.056,151.72,.478,152.53,.139,153.95,.478,155,0)
   lean=val(t,142,.108,146,.05,147.95,-.064,148.74,.459,149.6,.211,150.66,.166,151.73,.994,152.47,.236,153.94,.994,155,.081)
   lift=fade(145.6,147.9,t);hit=fade(148.293,148.70,t)
   hp=blend(V((.252,.168+.095*cos(gait*pi),.813)),V((.093,.381,1.68)),lift)
   hp=blend(hp,V((.09,.264,.862)),hit)
   angle=val(t,142,-.54,145.56,-.46,146.32,.48,147.9,2.18,148.31,2.38,148.72,-.043)
   ht=hp+V((.058,.462*cos(angle),.462*sin(angle)))
   ht.z+=.197*sin(pi*hit)
   hands[1]=hp+(ht-hp)*.347
   hands[-1]=blend(V((-.327,.116,.855)),hp+(ht-hp)*.116,fade(145.62,146.86,t))
   if fr>impact:
    # broken handle and head separate; lift the handle only
    r=clamp((fr-impact)/17);q=clamp((fr-impact-5)/19)
    tip=blend(V((.148,.726,.896)),V((.338,.427,.088)),r*r)+Z*.108*sin(r*pi*2)
    centre=blend(V((.105,.43,.872)),V((.022,.437,.039)),q*q)
    rise=val(t,151.68,0,152.45,1,152.86,1,153.9,0)
    centre=blend(centre,V((.161,.483,1.11)),rise)
    dir=V((.93,.29,.0)).normalized().lerp(V((.36,.51,.781)).normalized(),rise)
    dir=blend(V((.024,1,0)),dir,sm(q)).normalized()
    hp=centre-dir*.117;ht=centre+dir*.131
    hands[1]=ease([(148.71,V((.108,.486,.875))),(149.21,V((.385,.35,.924))),(150.55,V((.372,.097,.877))),(151.73,centre),(154.01,centre),(155.12,V((.328,.096,.86)))],t)
    if 151.73<=t<=154.01:hands[1]=centre
    hands[-1]=V((-.36,.123,.88-.98*squat))
    if t>155:hp+=Y*dist;ht+=Y*dist;tip+=Y*dist
   else:tip=ht
   if n==69:camPos(c,blend(p,S,.38)+1.36*Z,-D+.818*R,.407,11.47-4.36*u,40)
   if n==70:camPos(c,p+.4*Y+Z*(1.18+.199*u),-D-.34*R,.126-.227*u,3.67+.75*u,53)
   if n==71:camPos(c,S+.684*R+Z*(1.52-.471*fade(0,.38,u)),-D+.172*R,.033,4.14-.9*u,44)
   if n==72:camPos(c,S+.876*R+Z*.373,-D-.234*R,.51+.32*u,2.89-.67*u,58)
   if n==73:camPos(c,p-.32*R+Z*(.595+.35*u),-D-.41*R,.4,2.51,55)
   if n==74:camPos(c,p-.443*R+Z*(1.013-.841*fade(.41,1,u)),-.235*D-R,.86+.47*u,2.95-1.36*u,58)
   if n==75:camPos(c,(S+p)/2+1.06*Z,-D-R*.41,.173+.36*u,4.87+4.98*u,45)
  else:
   f=fade(174.04,177.47,t)
   raft=R*(10.35-5.36*f)-Z*(.067+.015*sin(t*4))
   rot=yaw(-R)-pi/2*fade(180.07,181.35,t)
   look=.23*sin(2.43*t)+val(t,174,0,180,0,180.86,-.48,181.3,0,184,.097,187,-.17,188.56,0)
   nod=val(t,174,.041,176,.32,178,.16,179.48,.53,180.6,.31,181.54,.012,182.51,.23,184,-.028,186.8,-.15,188.64,.15,189.68,.39,190.73,.146,193,.017,194.88,-.26)
   if t<177.43:
    p=raft-.375*R*f;bal=.33+.11*sin(t*2.62)
   elif t<180.44:
    steps,gait=stride(177.43,179.94,-4.615,.004,t,.664,.22)
    foot,dist=putfeet(steps);roll=[x[2]for x in steps];p=-R*dist
    p.z=-.067*(1-fade(177.52,178.04,t))
    for q in foot:q.z-=p.z
    for q in foot:q.z-=.067*(1-fade(-4.51,-3.65,dist+q.y))
    bal=.336*(1-fade(177.77,178.62,t));squat=.18*fade(179.53,179.92,t)-.176*fade(179.92,180.4,t)
   elif t<188.45:
    dd=val(t,181.6,0,183.1,1.27,185.6,1.28,187.95,3.245)
    steps,gait=stride(181.75,183.17,0,1.32,t,.45,.13)if t<185 else stride(185.86,188.21,1.32,3.317,t,.57,.117)
    foot,dist=putfeet(steps);p=D*dist
   else:
    steps,gait=stride(188.45,190.44,3.317,4.68,t,.665,.189)if t<190.44 else stride(190.44,192.75,4.68,14.78,t,1.06,.329)if n==90 else stride(192.67,195.34,45.5,54.46,t,.98,.288)
    foot,dist=putfeet(steps);roll=[x[2]for x in steps];p=D*dist
    lean=.056+.198*fade(190.18,190.81,t);bal=.371*(1-fade(189.33,190.51,t))
   if n==84:camPos(c,p*.59+Z*.56,D+.58*R,1.24-.47*u,16.7-5.87*u,40)
   if n==85:camPos(c,p+Z*.701-.32*R,D+.287*R,.613,4.59,47)
   if n==86:camPos(c,p+Z*(.58+.27*u),D*(.42+.462*u)-R,.995-.66*u,3.98+1.25*u,46)
   if n==87:camPos(c,D*(2.854+.672*u)+Z*.698,-R-.477*D,.18+.24*u,7.28+.87*u,44)
   if n==88:camPos(c,D*(7.06+14.11*u)+Z*.126,-R*.576-D,.42+.438*u,18.67+24.4*u,32)
   if n==89:camPos(c,p+D*.66+Z*.64,-R+.318*D,.35,4.68-.58*u,39)
   if n==90:camPos(c,p+D*(.6+u)+Z*1.05,-R-.76*D,.228+.38*u,6.17+6.85*u,36)
   if n==91:camPos(c,p+2.72*D+Z*1.56,-D-.46*R,.296-.257*u,10.42-2.22*u,39)

  if n>=84 and n<=88:p.z+=.032*fade(2.01,1.62,p.length)
  # One animated parent per subject, shared by both layers.
  if n not in (35,36,57,58,59):
   record(second,fr,scale=.00001);record(deco,fr,scale=.00001)
  if n<65 or n>67:record(talis,fr,scale=.00001)
  record(pool,fr,raft);record(seed,fr,seedpos,scale=scaleSeed)
  record(hero,fr,p,(0,0,rot))
  sh=sin(gait*pi);run=1 if n in (2,3,90,91) else 0
  legs=abs(foot[0].y-foot[1].y)
  pelvis=V((.036*sh,0,.913-squat+bob+.019*sh*sh-.09*legs+.079*run*sh*sh))
  twist=.123*(foot[0].y-foot[1].y)+turnbody
  record(body,fr,pelvis,(-lean,.032*sh,twist))
  record(head,fr,e=(-nod+.039*sin(4*t),.02*cos(t),look));record(tail,fr,e=(-.069-.131*run+.115*sin(4*t),.056*sin(t*5),0))
  record(skirt,fr,e=(lean*.74-.073*run,.03*sh,-twist*.35))
  height=pelvis.z+.864*cos(lean)
  record(geo,fr,V((0,.28*sin(lean),height*.5)),(0,0,0),(.452,.361,height))
  for idx,sg in enumerate((-1,1)):
   q=foot[idx];knee=pelvis+V((sg*.104,0,0));ankle=q+Z*.125
   mid=two(knee,ankle,Y+.225*sg*X,.414)
   move(bones['Thigh',sg],knee,mid);move(bones['Shin',sg],mid,ankle)
   record(bones['Boot',sg],fr,q,(roll[idx],0,-sg*.055))
   shoulder=pelvis+Euler((-lean,.032*sh,twist)).to_matrix()@V((sg*.185,0,.449))
   end=shoulder+V((sg*(.115+bal*.464),.078-(.73+.34*run)*q.y,.221*run-.542+.43*bal))
   end=hands.get(sg,end)
   if (end-shoulder).length>.697:end=shoulder+(end-shoulder).normalized()*.697
   el=two(shoulder,end,V((sg*.75,-.63,-.72)),.33)
   move(bones['Sleeve',sg],shoulder,el);move(bones['Wrist',sg],el,end)
   record(bones['Fist',sg],fr,end)
  project=lambda v:p+rz(rot,v)
  if n<69:tip=ht
  if n>=76:
   hs=1;tip=S+.704*R+.338*D;tip.z=.088
   hp=S+.694*R+.022*D+.039*Z;ht=hp+.124*D-.041*R;hp-=.111*D-.035*R
  else:hp=project(hp);ht=project(ht);tip=project(tip)
  move(handle,hp,hp+(ht-hp)*hs,hs);record(hammer,fr,tip,(0,0,rot if n<=68 else yaw(-R)),hs)
  record(c,fr,eye,(target-eye).to_track_quat('-Z','Y').to_euler());c.data.lens=mm
  def arr(v):return [round(z,6)for z in v]
  st=dict(fr=fr,p=arr(p),face=arr(rz(rot,Y)),height=round(height,5),eye=arr(eye),target=arr(target),lens=mm,raft=arr(raft),tip=arr(tip)if hs==1 else None,handle=arr(hp)if hs==1 else None)
  row.setdefault('samples',[]).append(st)
  if row['mid']==fr:row['sample']=st
bake();s.frame_set(1);s.camera=bpy.data.objects[shots[0]['camera']]
s.render.filepath='//cine/f####'
for fnt in list(bpy.data.fonts):
 if not fnt.users:bpy.data.fonts.remove(fnt)
bpy.context.preferences.filepaths.save_version=0
path=H/'full.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
dump(H/'track.json',dict(shots=shots,duals=duals,layout=sha(path),prior=cal['layoutSha256'],frames=s.frame_end))
if 'test'in sys.argv:
 for r in shots:
  if r['n']in (6,28,29,30,31,32,33,34,69,71,72,73,74,75,87,91):
   s.frame_set(r['mid']);still('q'+str(r['n']))
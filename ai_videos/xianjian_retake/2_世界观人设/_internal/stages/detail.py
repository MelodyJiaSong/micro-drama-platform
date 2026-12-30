import bpy,sys,math,random,json,collections,time
from pathlib import Path
from math import sin,cos,pi
from mathutils import Vector,Quaternion
D=Path(__file__).resolve().parent
reg=json.loads((D.parents[2]/'_internal/asset_registry.json').read_bytes())
tab={a['id']:Path(a['path']).resolve() for a in reg['assets']}
P=D/'edition04'
colors=dict(铜金='b19152',墨瓦='394349',栗木='874429',乌木='43291e',石青='536e75',细灰='a59b85',汉白='ddd5b7',砂金='c38140',苔='646631',竹='697439',叶='365533',叶尖='89a541',花='ffafae',绛='8b231c',陶='ae5538',米='ecdbb3',鱼='75959a',油='efa54b',紫='574262',靛='233f56',脊='8b8273',雪='dfe8eb')
def texture(m):
 m.use_nodes=True
 t=m.node_tree;n=t.nodes;link=t.links.new
 bs=n.get('Principled BSDF')
 if not bs:return
 rgb=m.diffuse_color[:3]
 metal=m.name in ('铜金','青铜','铁器')
 water=m.name=='水面'
 bs.inputs['Metallic'].default_value=.74 if metal else .03
 bs.inputs['Roughness'].default_value=.18 if water else .34 if metal else .71
 if m.name in ('油','灯火'):
  bs.inputs['Emission Color'].default_value=(1,.36,.08,1);bs.inputs['Emission Strength'].default_value=3
 co=n.new('ShaderNodeTexCoord');co.location=(-980,60)
 ma=n.new('ShaderNodeVectorMath');ma.operation='MULTIPLY';ma.location=(-740,60)
 ma.inputs[1].default_value=(1,8,4) if m.name in ('栗木','乌木','木材','深木') else (1,4,1) if water else (1,1,1)
 link(co.outputs['Object'],ma.inputs[0])
 f=n.new('ShaderNodeTexNoise');f.location=(-530,90);f.inputs['Scale'].default_value=3.7 if water else 8;f.inputs['Detail'].default_value=6
 link(ma.outputs[0],f.inputs['Vector'])
 ramp=n.new('ShaderNodeValToRGB');ramp.location=(-290,250)
 for e,k,i in zip(ramp.color_ramp.elements,[.68,1.17],[.24,.76]):e.position=i;e.color=(*(min(1,a*k) for a in rgb),1)
 link(f.outputs[0],ramp.inputs[0]);link(ramp.outputs[0],bs.inputs[0])
 b=n.new('ShaderNodeBump');b.location=(-250,-70);b.inputs['Strength'].default_value=.29;b.inputs['Distance'].default_value=.046 if water else .009
 link(f.outputs[0],b.inputs['Height']);link(b.outputs[0],bs.inputs['Normal'])
def geom(mat,points,polys):
 v,f=buf[mat];i=len(v);v.extend(points);f.extend(tuple(i+a for a in p) for p in polys)
def box(m,x,y,z,w,d,h,ang=0):
 geom(m,[(x+i*w*.5*cos(ang)-j*d*.5*sin(ang),y+i*w*.5*sin(ang)+j*d*.5*cos(ang),z+k*h*.5) for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)])
def rod(m,a,b,r,t=None,N=8):
 v=Vector(b)-Vector(a);q=v.to_track_quat('Z','Y')
 pts=[Vector(o)+q@Vector((u*cos(i*2*pi/N),u*sin(i*2*pi/N),0)) for o,u in [(a,r),(b,r if t is None else t)] for i in range(N)]
 geom(m,pts,[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)]+[tuple(reversed(range(N))),tuple(range(N,2*N))])
def pot(m,x,y,z,r,h):
 for a,b,c,d in [(0,.58,.5,1),(.5,1,.85,.68),(.85,.68,.92,.54),(.92,.54,1,.76)]:rod(m,(x,y,z+a*h),(x,y,z+c*h),b*r,d*r,16)
 rod('乌木',(x,y,z+h),(x,y,z+h+.004),r*.55,N=16)
def petal(m,x,y,z,a,r,h,w):
 v=Vector((x,y,z));u=Vector((cos(a),sin(a),0));t=Vector((-sin(a),cos(a),0))*w
 l=v+u*r*.55+Vector((0,0,h*.36))
 geom(m,[v,l+t,l-t,l+Vector((0,0,.035)),v+u*r+Vector((0,0,h))],[(0,3,1),(0,2,3),(3,4,1),(3,2,4)])
def flush(title):
 for m,(v,f) in buf.items():
  mesh=bpy.data.meshes.new(title);mesh.from_pydata(v,[],f);mesh.materials.append(bpy.data.materials[m]);mesh.update()
  o=bpy.data.objects.new(title+'·'+m,mesh);col.objects.link(o)
  if m in ['栗木','乌木','铜金','石青','汉白','细灰'] and len(v)<13500:
   mod=o.modifiers.new('手工收边','BEVEL');mod.width=.009;mod.segments=2;mod.limit_method='ANGLE'
 buf.clear()
def lantern(x,y,z,r=.22):
 rod('乌木',(x,y,z+.16),(x,y,z+.63),.018)
 for i in range(10):
  a=i*pi/10;b=a+pi/10
  rod('油' if i%2 else '陶',(x,y,z-.30*cos(a)),(x,y,z-.30*cos(b)),r*(.62+.44*sin(a)),r*(.62+.44*sin(b)),16)
 for t in [-.31,.31]:rod('铜金',(x,y,z+t-.024),(x,y,z+t+.024),r*.78,N=16)
 rod('绛',(x,y,z-.34),(x,y,z-.58),.016,.044)
def foliage(x,y,z,w,d,h,n=200):
 for j in range(n):
  a=R()*6.28;t=R()*2-1;u=(1-t*t)**.5*U(.6,1)
  petal(choice(['叶','苔','叶尖','叶']),x+u*w*cos(a),y+u*d*sin(a),z+t*h,a,U(.11,.42),U(-.17,.23),U(.06,.16))
def detail():
 for o in meshes:
  x,y,z=o.location;w,d,h=o.dimensions;n=o.name.split('.')[0]
  if n in ('立像','头冠','岩壁','树冠','灌木','花丛','荷叶','莲花','渡叶','莲叶'):
   for face in o.data.polygons:face.use_smooth=True
   m=o.modifiers.new('有机体面','SUBSURF');m.levels=1;m.render_levels=1
   if n in ('树冠','岩壁','灌木'):
    tex=bpy.data.textures.new('风化','CLOUDS');tex.noise_scale=.45
    m=o.modifiers.new('自然轮廓','DISPLACE');m.texture=tex;m.strength=min(w,h)*.27
  if n in ('树冠','灌木','花丛'):
   foliage(x,y,z,w*.48,d*.48,h*.48,320 if n=='树冠' else 70)
   if n=='树冠':
    for j in range(7):
     a=j*.9;rod('乌木',(x,y,z-h*.68),(x+w*.36*cos(a),y+d*.36*sin(a),z),.072,.021)
  if n=='立像':
   for i in (-1,1):
    rod('汉白',(x+i*.29,y,z+.64),(x+i*.39,y-.11,z+.15),.145,.18,16)
    rod('汉白',(x+i*.39,y-.11,z+.15),(x+i*.055,y-.37,z+.45),.18,.065,16)
    for j in range(8):
     rod('汉白',(x+i*.032*j,y-.28,z+.22),(x+i*(.032*j+.13),y-.3,z-1.14),.047,.059)
    for j in range(9):petal('铜金',x,y,z+1.685,j*.7,.24,.25,.07)
  if n=='莲花':
   for j in range(23):petal('花' if j%3 else '米',x,y,z-.12,j*2.4,.13+j*.005,.27-j*.008,.058)
  if n in ('渡叶','莲叶','荷叶'):
   for j in range(16):
    a=j*pi/8;rod('叶尖',(x,y,z+h*.5+.005),(x+.47*w*cos(a),y+.47*d*sin(a),z+h*.5+.01),.011,.002,5)
  if n in ('檐柱','门柱','墓柱','桥柱','柱','彩柱','迷阵石桩'):
   for t,k in [(.09,1.28),(.15,1.18),(.82,1.12),(.9,1.24)]:
    p=z+h*(t-.5);rod('铜金' if t==.82 or t==.15 else '石青',(x,y,p),(x,y,p+.049),w*k*.53,N=12)
   if n in ('桥柱','迷阵石桩'):
    pot('汉白',x,y,z+h*.5,w*.38,w*.72)
  if n=='檐梁':
   for i in range(-3,4):
    u=x+i*w*.143
    for j in range(3):box('铜金' if j==1 else '栗木',u,y,z-.27+j*.114,.26+j*.17,.53+j*.1,.102)
  if n=='脊瓦':
   for sign in [-1,1]:
    for j in range(9):
     def e(i):return(x+sign*(w*.41+i*.12),y,z+.06+i*i*.009)
     rod('墨瓦',e(j),e(j+1),.13-j*.009,.12-j*.009)
  if n in ('岩壁','岩柱') and h<10:
   for j in range(32):
    a=R()*6.28;l=U(.25,.74);u=x+w*.32*cos(a);v=y+d*.32*sin(a);q=z+U(-.47,.35)*h
    rod(choice(['石青','脊','墨瓦']),(u,v,q),(u+U(-.11,.11),v,q+U(.3,1.15)),l*.6,l*.23,6)
  if n in ('桌面','案面') and tag not in ['port','fruit','dry','crossing','lane','sustreet']:
   for j in range(3):pot('汉白',x-.42+j*.18,y+.12,z+h*.5,.063,.104)
  if n in ('桥面','山路','石径','崖道','石场','石岸','房基'):
   nx=max(2,int(w/1.05));ny=max(1,int(d/.68))
   for i in range(nx):
    for j in range(ny):
     box(choice(['细灰','脊','细灰'] if n not in ('山路','石径') else ['苔','脊']),x-w/2+(i+.5)*w/nx,y-d/2+(j+.5)*d/ny,z+h/2+.006,w/nx-.015,d/ny-.013,.015)
  if n in ('檐柱','岩壁','树干','坡瓦','门柱','墙板','案面','床榻','踏步','台阶','石阶'):
   mod=o.modifiers.new('柔边','BEVEL');mod.width=.023;mod.segments=3
 flush('构件与植被')

def finish(tag):
 global meshes,col,buf,base,R,U,choice
 b=reg['buildings'][tag];base=b['site'];folder=P/tag;folder.mkdir(parents=True,exist_ok=True)
 bpy.ops.wm.open_mainfile(filepath=str(tab[b['blender']['id']]))
 sc=bpy.context.scene
 col=bpy.data.collections.new('实景细化 · 04');sc.collection.children.link(col)
 buf=collections.defaultdict(lambda:([],[]))
 rng=random.Random(base);R=rng.random;U=rng.uniform;choice=rng.choice
 meshes=[o for o in sc.objects if o.type=='MESH']
 for m in bpy.data.materials:
  if base not in ('shuiyue','yuhang') or not m.use_nodes:texture(m)
 for name,h in colors.items():
  m=bpy.data.materials.get(name) or bpy.data.materials.new(name);m.diffuse_color=tuple((i/255)**2.2 for i in bytes.fromhex(h))+(1,);texture(m)
 detail();dress(base)
 sc.world=sc.world or bpy.data.worlds.new('天穹')
 sc.world.use_nodes=True
 bg=sc.world.node_tree.nodes.get('Background')
 if bg:
  bg.inputs[0].default_value=(.57,.72,.93,1);bg.inputs[1].default_value=.48
 for l in sc.objects:
  if l.type=='LIGHT' and l.data.type=='SUN':l.data.energy=3.3;l.data.angle=.13;l.data.color=(1,.79,.55);l.rotation_euler=(.64,-.75,-.17)
 sc.render.engine='CYCLES';sc.cycles.samples=48;sc.cycles.use_denoising=True;sc.cycles.max_bounces=5
 sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
 sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=100
 report=json.loads(tab[b['layout']['id']].read_bytes())
 for name in b['cameras']:
  for role,data in report[name]['views'].items():
   cam=sc.objects.get(data['camera'])
   if not cam:
    cam=bpy.data.objects.new(data['camera'],bpy.data.cameras.new(data['camera']));col.objects.link(cam)
   eye=Vector(data['eye']);target=Vector(data['target'])
   if role=='wide':
    rad=report[name]['views']['plan']['span']/3.83
    if base=='tower':target.z=8
    if base in ['mount','jade','opera']:target.z=3.15
    if base in ['port','sustreet','shore','canal']:eye=target+Vector((1.42,-1.49,1.12))*rad
    elif base in ['shuiyue','yuhang'] and name not in ('inn','stonegate','morning'):
     eye=target+Vector((-.64,-1.46,1.11))*rad
    else:eye=target+Vector((-.96,-1.76,1.22))*rad
    data.update(eye=list(eye),target=list(target),lens=32)
   cam.location=eye;cam.rotation_euler=(target-eye).to_track_quat('-Z','Y').to_euler() if role!='plan' else (0,0,0)
   cam.data.lens=data['lens'];cam.data.clip_end=500
   if role=='plan':cam.data.type='ORTHO';cam.data.ortho_scale=data['span']
 sc.timeline_markers.clear()
 sc.camera=sc.objects[report[next(iter(b['cameras']))]['views']['wide']['camera']]
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True;sp.overlay.show_overlays=False
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(folder/(tag+'.blend')),compress=True)
 (folder/'map.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
 print('BUILT',tag,len(meshes),sum(len(o.data.polygons) for o in col.objects if o.type=='MESH'),flush=True)
def dress(t):
 if t in ('port','sustreet','shore','canal'):
  for j in range(-9,10):
   y=j*2.9
   for i in range(3):box('石青',3.2,y+.1*(i%2),.04+i*.12,.23,2.85,.114)
   if j%2==0:
    rod('栗木',(3,y,-.3),(3,y,1.22),.11)
    for i in range(6):rod('砂金',(3,y,.66+i*.04),(3,y,.695+i*.04),.135,N=16)
  for y in (-18,-10,3,14):
   for i in range(13):box('栗木',5.76,y+(i-6)*.21,.64,1.28,.194,.051)
   for i in (-1,1):
    rod('乌木',(5.76+i*.6,y-1,.65),(5.76+i*1.44,y+1.1,.18),.039)
    for j in range(12):
     a=pi*j/12;b=pi*(j+1)/12
     geom('米' if j%3 else '竹',[(5.76+.78*cos(c),y+d,.8+.96*sin(c)) for c,d in [(a,0),(b,0),(b,1.35),(a,1.35)]],[(0,1,2,3)])
  if t in ('port','sustreet'):
   for o in meshes:
    if o.name.startswith('陶罐') and abs(o.location.y-8)>1:o.hide_render=True;o.hide_set(True)
   for y in [-16,-8,0,8,16]:
    lantern(-.81,y-.39,2.42,.14)
    if y==8:continue
    for z in (1.27,1.34):box('栗木',.24,y,z,2.4,.88,.06)
    for i in range(7):
     x=-.75+i*.318
     for j in (-1,1):
      v=y+j*.19
      if y==-16:
       rod('鱼',(x,v-.16,1.408),(x+.04,v+.09,1.42),.047,.081)
       rod('鱼',(x,v-.16,1.408),(x,v-.22,1.44),.014,.069)
       box('墨瓦',x+.046,v+.064,1.503,.018,.02,.01)
      elif y==-8:box('绛',x,v,1.45,.27,.29,.15);box('米',x,v,1.51,.275,.08,.052)
      elif y==0:
       for k in range(8):petal(choice(['叶','叶尖']),x,v,1.38,k*.83,.145,U(.09,.26),.06)
      else:rod('米',(x,v,1.37),(x,v,1.5),.118,.063,16)
   for x in [-1.02,1.48]:
    for j in range(4):box('栗木',x,-16,.48+j*.115,.055,1.38,.091)
   for i in range(6):box('乌木',.21,-16.58+i*.23,.41,2.58,.213,.07)
  flush('河市 · 驳岸船具与分行货品')
 if t in ('maze','mercy','lotus','island','baihe','han','canal'):
  for j in range(135):
   x=choice([-1,1])*U(2.55 if t!='island' else 17,21);y=U(-13,10)
   if t in ('baihe','han','canal') and (y>-3 or abs(x)<5):continue
   r=U(.15,.54)
   for i in range(14):petal(choice(['叶','竹']),x,y,.028,i*.42,r,U(.025,.105),r*.188)
   if j%3==0:
    rod('叶',(x,y,0),(x,y,.41),.012)
    for i in range(17):petal(choice(['花','米']),x,y,.36,i*2.4,.07+.008*i,.22-.008*i,.048)
  if t=='lotus':
   for i in [-1,1]:
    for j in range(8):
     y=(j-4)*2.75
     for k in range(8):box('汉白',i*1.69,y+.18+k*.34,.93,.085,.083,.47)
    for j in range(18):box('石青',i*5.35,11.4+j*.42,.71,6.5,.402,.076)
  if t in ('maze','mercy','lotus'):
   for o in meshes:
    if o.name.startswith('莲座'):
     x,y,z=o.location
     for j in range(36):
      a=j*pi/18;petal('汉白',x+.59*cos(a),y+.59*sin(a),z-.24,a,.35,.49,.12)
     for j in range(60):
      a=j*pi/30;rod('铜金',(x+1.12*cos(a),y+.34,z+2.15+1.12*sin(a)),(x+1.25*cos(a),y+.34,z+2.15+1.25*sin(a)),.047,.008)
  flush('水庭 · 莲脉莲瓣与石作')

 if t in ('mount','tower','jade','temple','lin','opera','yangzhou','black','suzhou','wildinn','crossing'):
  for o in meshes:
   if not o.name.startswith('脊瓦'):continue
   x,y,z=o.location;w=o.dimensions.x;d=4 if t in ('mount','tower','jade') else 2.5
   for i in (-1,1):
    for j in (-1,1):
     for k in range(13):
      def tip(h):return(x+i*(w*.32+w*.016*h),y+j*d,z-1.59+h*h*.0042)
      rod('墨瓦',tip(k),tip(k+1),.112,.094)
     a,b1,c=tip(13)
     rod('铜金',(a,b1,c),(a,b1,c+.29),.117,.008)
   if t in ('black','wildinn','suzhou','crossing','yangzhou') and x!=0:
    for j in range(4):pot('陶',x-2+j*.42,y-d-.42,0,.17,U(.36,.61))
   if t in ('opera','lin','jade','mount','tower'):
    for i in [-1,1]:lantern(x+i*w*.33,y-d-.33,z-2.28)
  if t in ('mount','jade','tower'):
   for j in range(-7,8):
    for i in range(12):
     if i<5 and abs(j)<5:continue
     box(choice(['细灰','石青','脊']),j*1.24,-.4-i*1.03,.006,1.225,1.013,.036)
   for i in (-1,1):
    for j in range(10):
     z=.17+j*.117;x=i*4.75;y=-4.1+.55*j
     rod('汉白',(x,y,z),(x,y,z+.84),.102)
     pot('汉白',x,y,z+.83,.126,.21)
    rod('汉白',(x,-4.24,.93),(x,.95,2.02),.092)
    for j in range(3):
     x=i*(7.9+j*.29)
     rod('栗木',(x,-5,0),(x,-5,6+j*.35),.065)
     box('绛' if t!='tower' else '靛',x,-5,4+j*.35,.254,.045,3.77)
   if t=='tower':
    for j in range(4):
     a=j*pi/2+.785
     for k in range(70):
      def link(q):return((2.4+.264*q)*cos(a),5+(2.4+.264*q)*sin(a),18.9*(1-q/70)**1.68+.38)
      rod('乌木',link(k),link(k+1),.097 if k%2 else .132)
    for i in range(9):rod('铜金',(0,5,21+i*.43),(0,5,21.43+i*.43),1-i*.11,.8-i*.094,12)
  if t=='opera':
   for i in [-1,1]:
    for j in range(9):box('绛' if j%2 else '陶',i*(2.06+j*.208),1.42,2.1,.22,.17,4.14)
   for j in range(6):box('栗木',0,-.41+j*.29,.055+j*.115,3.51,.31,.14)
  if t=='black':
   for j in range(56):
    x=choice([-1,1])*U(1.44,4.22);y=U(-8,4)
    box('乌木',x,y,.046,U(.28,1.98),.11,.06,R()*6.28)
  flush('街巷 · 翘角瓦脊与仪仗')
 if t in ('lane','well','dry','fruit','hill','tomb','cemetery','garden','wildinn','ding','suzhou','island','baihe','han','black','lin','crossing'):
  for i in [-1,1]:
   for j in range(48):
    x=i*U(2.2,7.6);y=U(-9,1)
    z=.345 if t=='island' else .02
    if t in ('han','baihe'):y=U(-2,2);z=.34
    for k in range(12):petal(choice(['苔','叶尖','竹']),x,y,z,k*.53,U(.08,.33),U(.11,.46),.028)
   if t in ('hill','tomb','cemetery','garden','island','wildinn'):
    for j in range(19):
     x=i*U(3.5,8.9);y=U(-4,12);h=U(3,8);a=U(-.16,.16)
     for k in range(10):
      z=h*k*.1;u=x+a*z
      rod('竹',(u,y,z),(u+a*h*.1,y,z+h*.1),.053,.048)
      rod('苔',(u,y,z),(u+.002,y,z+.029),.063)
      if k>4:
       for l in range(8):petal('叶',u,y,z,l*.84,U(.37,.92),U(-.24,.27),.061)
   if t in ('lane','dry','well','fruit','ding','wildinn','black','suzhou'):
    for j in range(30):
     y=j*.28-7;x=i*4.74
     rod('栗木',(x,y,0),(x+U(-.06,.06),y,U(.91,1.18)),.057,.042)
    for z in [.3,.78]:box('乌木',i*4.74,-2.9,z,.082,8.61,.073)
  if t=='well':
   for i in [-1,1]:box('栗木',2+i*.93,-2,1.14,.14,.19,2.28)
   rod('乌木',(.91,-2,1.97),(3.09,-2,1.97),.093)
   rod('砂金',(2,-2,1.97),(2,-2,.51),.018)
   for j in range(14):rod('砂金',(1.64+j*.04,-2,1.97),(1.675+j*.04,-2,1.97),.139)
   pot('栗木',2.83,-3.1,0,.26,.48)
  if t=='dry':
   for x in [-1.9,1.9]:box('栗木',x,.3,.69,.084,.085,1.38)
   for k in range(17):rod('砂金',(-1.73+k*.21,.23,1.27),(-1.7+k*.21,.19,U(.47,.93)),.018,.073)
  if t in ('fruit','lane','ding'):
   for j in range(3):
    x=-2.73+.63*j if t!='ding' else 1.66
    y=-.45 if t!='ding' else 2.45+j*.66
    pot('栗木',x,y,0,.29,.46)
    for k in range(30):
     a=k*2.4;r=.186*(k/30)**.5
     rod(['陶','砂金','叶尖'][j],(x+r*cos(a),y+r*sin(a),.47-r*.4),(x+r*cos(a),y+r*sin(a),.554-r*.4),.052,.04)
  if t in ('tomb','cemetery'):
   for o in meshes:
    if o.name.startswith('碑'):
     x,y,z=o.location;d=o.dimensions.y
     box('脊',x,y,.09,1.02,.61,.18)
     for i in [-1,1]:box('细灰',x+i*.217,y-d/2-.024,z,.047,.05,z*1.86)
     pot('陶',x,y-.46,0,.115,.237)
     for i in range(3):rod('砂金',(x,y-.46,.19),(x+.044*(i-1),y-.46,.53),.007)
  flush('乡野 · 竹林篱笆与生计')
 if t in ('dream','cavern','general','altar'):
  for j in range(200):
   x=choice([-1,1])*U(3.1,6.7);y=U(-10,10);h=U(.18,1.81)
   rod(choice(['墨瓦','石青','脊']),(x,y,0),(x+U(-.12,.12),y,h),h*.27,.021,7)
  if t in ('general','altar'):
   for s in [-1,1]:
    for k in range(4):
     x=s*2.7;y=k*4.1-7
     rod('铜金',(x,y,0),(x,y,1.28),.18,.072)
     rod('铜金',(x,y,1.24),(x,y,1.55),.064,.38,16)
     for j in range(7):rod('油',(x+.18*sin(j),y+.18*cos(j),1.54),(x+.1*sin(j),y+.1*cos(j),U(1.75,2.17)),.072,.003)
     l=bpy.data.lights.new('油焰','POINT');l.energy=83;l.color=(1,.23,.04);l.shadow_soft_size=.39
     ob=bpy.data.objects.new(l.name,l);col.objects.link(ob);ob.location=(x,y,1.97)
  if t in ('cavern','general'):
   for i in [-1,1]:
    for j in range(10):
     box('石青',i*3.92,8.08,.32+j*.62,4.66,.79,.59)
     for k in range(4):box('脊',i*(1.8+k*1.21),7.61,.32+j*.62,1.19,.18,.58)
   box('墨瓦',0,8.13,2.52,3.19,.71,5.12)
   for j in range(60):
    a=j*pi/30;b1=a+pi/30
    rod('铜金',(1.37*cos(a),7.72,2.4+1.37*sin(a)),(1.37*cos(b1),7.72,2.4+1.37*sin(b1)),.043)
  flush('地宫 · 断岩砌券与灯盘')


 if t=='shuiyue':
  for o in meshes:
   x,y,z=o.location;w,d,h=o.dimensions
   if o.name.startswith('织毯'):
    for i in [-1,1]:
     box('铜金',x+i*(w/2-.086),y,z+h/2+.004,.026,d,.005)
     for j in range(int(d/.22)):
      box('砂金',x+i*(w/2-.156),y-d/2+.13+j*.22,z+h/2+.004,.061,.061,.005,.785)
   if o.name.startswith('丹瓶'):
    rod('铜金',(x,y,z+h*.27),(x,y,z+h*.32),w*.321,N=20)
  for j in range(3):
   x=(j-1)*3.21
   for n in range(72):
    a=n*pi/36;b1=a+pi/36
    for r in (1.22,1.29):
     rod('铜金',(x+r*cos(a),5.17,3+r*sin(a)),(x+r*cos(b1),5.17,3+r*sin(b1)),.014)
    if n%2==0:rod('铜金',(x+1.31*cos(a),5.17,3+1.31*sin(a)),(x+1.53*cos(a),5.17,3+1.53*sin(a)),.04,.004)
  for i in [-1,1]:
   for j in range(10):
    x=i*2.42;y=-15.1+j*.98
    for k in range(5):box('石青',x,y,.37+k*.61,.085,.956,.59)
    box('铜金',x,y,2.63,.107,.814,.021)
    for k in [-1,1]:box('铜金',x,y+k*.38,1.58,.119,.022,2.11)
   for j in range(6):
    x=i*(2.98+j*1.43)
    box('石青',x,-15.48,1.96,1.425,.43,3.92)
    box('墨瓦',x,-15.74,.42,1.42,.091,.82)
    for k in range(5):box('细灰',x,-15.723,1.13+k*.606,1.402,.043,.024)
    for k in [-1,1]:box('汉白',x+.67*k,-15.76,2.22,.049,.061,2.64)
    for k in range(7):rod('石青',(x-.62+k*.206,-15.98,3.87),(x-.62+k*.206,-15.28,4.17),.117)
   for j in range(5):
    u=i*1.69
    box('石青',u,-15.58,.13+j*.126,.79-j*.057,.85-j*.079,.12)
   for j in range(17):
    q=j*pi/8.5
    petal('汉白',i*2.25,-16.18,.14,q,.59,.49,.145)
   for j in range(18):box('汉白',-9+i*1.79,-4.11+j*.16,.532,.29,.154,.055)
  for j in range(54):
   x=-9+U(-1.55,1.55);y=-2.75+U(-1.26,1.26)
   if abs(x+9)<.51:continue
   for k in range(9):petal('竹',x,y,.46,k*.69,.131,.025,.041)
  for x in (-10.8,-7.2):
   pot('石青',x,4.46,0,.27,.74)
   for j in range(9):petal('叶',x,4.46,.73,j*.7,.31,.61,.052)
  for i in range(15):
   box('靛',9+(i-7)*.286,-.225,1.69,.29,.087,2.53)
   for z in [.59,2.78]:box('铜金',9+(i-7)*.286,-.28,z,.28,.048,.021)
  flush('水月宫 · 石刻屏壁与织物')
 if t=='yuhang':
  for i in [-1,1]:
   for j in range(4):
    x=i*(1.31+j*2.26)
    lantern(x,-6.68,2.62)
    for k in range(14):box('栗木',x-.82+k*.126,-6.29,1.64,.042,.046,1.52)
   for j in range(5):
    pot('陶',i*4.36,-5.4+j*.46,0,.214,.54)
  for k in range(3):
   box('米',-2.72,-.29,.0+1.469+k*.038,.42,.33,.036,.12*k)
   box('靛',-2.72,-.29,1.491+k*.038,.45,.34,.012,.12*k)
  for i in range(8):
   x=-8.78+.245*i
   pot('陶' if i%2 else '汉白',x,5.38,0,.113,U(.27,.48))
  flush('大堂 · 账册门灯与酒坛')
  for x,y,z in [(-7.5,4,0),(7.5,4,0),(7.5,-4,0),(-7.5,-4,3.6),(-7.5,0,3.6),(7.5,4,3.6),(7.5,-4,3.6)]:
   a=x+(.84 if x<0 else -.84);b1=y+1.42
   box('乌木',a,b1,z+.29,1.16,.57,.54)
   box('栗木',a,b1,z+.62,1.19,.59,.12)
   for i in [-1,1]:
    box('铜金',a+i*.41,b1-.3,z+.384,.057,.032,.514)
    box('铜金',a+i*.41,b1,z+.693,.057,.615,.026)
   box('铜金',a,b1-.31,z+.53,.152,.042,.168)
   pot('石青',a+.26,b1,z+.696,.109,.242)
   for j in range(12):petal('叶',a+.26,b1,z+.931,j*.54,.18,U(.14,.46),.055)
   for j in range(3):rod('米',(a-.36,b1-.16+j*.134,z+.75),(a+.05,b1-.16+j*.134,z+.75),.056)
   if z: 
    for i in [-1,1]:
     box('绛',x+i*.61,b1+.43,z+1.91,.36,.036,1.32)
     for k in range(4):box('砂金',x+i*.61,b1+.406,z+1.34+k*.373,.114,.021,.114,.785)
   flush('二层细作' if z else '一层细作')
  for i in [-1,1]:
   for j in range(32):box('铜金',i*3.4,-5.2+j*.32,4.47,.117,.071,.122)
  flush('二层细作')
 if t in ('pharmacy','rice_store','salt','lin','suinn','smith','temple'):
  for i in [-1,1]:
   lantern(i*3.23,2.84,2.86)
   for j in range(7):
    box('栗木',i*4.88,-3.45+j,1.24,.108,.962,2.4)
    for k in range(3):box('铜金',i*4.77,-3.45+j,.26+k*.86,.056,.93,.027)
  if t=='smith':
   for i in range(8):
    x=-1.66+i*.42
    box('石青',x,3.12,1.38,.112,.066,1.76)
    box('铜金',x,3.12,.55,.46,.114,.094)
    rod('栗木',(x,3.12,.26),(x,3.12,.54),.073)
   for j in range(16):
    a=j*pi/8;box('墨瓦',3.28+.71*cos(a),-1.84+.71*sin(a),.39,.31,.26,.79,a+.5*pi)
   for j in range(31):rod('油',(3.28+.5*cos(j),-1.84+.5*sin(j),.56),(3.28+.5*cos(j),-1.84+.5*sin(j),U(.79,1.06)),.098,.014)
  if t in ('salt','pharmacy','rice_store','suinn'):
   for i in range(7):
    x=-4.53;y=-2.12+.6*i
    pot('陶',x,y,.067,.263,.63)
    rod('米',(x,y,.706),(x,y,.755),.149,.016)
   for i in range(4):
    box('靛',-3.29,-1.9,1.38+.054*i,.52,.32,.046,.055*i)
  if t in ('temple','lin'):
   for j in range(15):
    box('绛' if t=='lin' else '靛',(j-7)*.35,3.52,1.96,.34,.08,3.69)
    for k in range(4):box('铜金',(j-7)*.35,3.46,.49+k*.86,.218,.047,.042)
   for x in [-1.91,1.91]:pot('铜金',x,2.31,.932,.192,.51)
  flush('陈设 · 行当器用')


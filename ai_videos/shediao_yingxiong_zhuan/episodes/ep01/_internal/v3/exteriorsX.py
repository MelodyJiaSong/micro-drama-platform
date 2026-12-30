"""第一集 · 雪夜试枪与火场决别。短促的交手、牵引与扶抱以戏中道具和角色的真实位置为基准。"""
def set_cloth(o,m):
 if o.type in ('MESH','CURVE'):
  o.data.materials.clear();o.data.materials.append(m)

def causeway(s):
 # 原文第427行，江南春日。官道窄，水沿岸外；黄花只落在坡脚和长草间，留出两骑实地。
 rng=random.Random(427)
 mats=[stitchmat('堤叶'+str(i),v,.69,.108)for i,v in enumerate(((.115,.264,.041),(.245,.353,.047),(.061,.159,.036),(.239,.414,.093),(.853,.477,.016),(.945,.818,.119),(.85,.729,.554)))]
 vs=[];faces=[];mi=[]
 def tri(a,b,c,m):
  j=len(vs);vs.extend((a,b,c));faces.append((j,j+1,j+2));mi.append(m)
 for side in (-1,1):
  for n in range(2341):
   u=rng.uniform(-6.31,6.31);t=rng.uniform(1.529,2.298)
   intensity=.82+.18*math.sin(2.17*u)+.27*math.cos(3.417*u+t)
   h=rng.uniform(.063,.337)*intensity;d=Vec((u,side*t,-.012));r=rng.uniform(-math.pi,math.pi)
   g=Vec((math.cos(r),math.sin(r),0))
   v=Vec((g.y,-g.x,0))
   top=d+g*rng.uniform(.0,.13)+Vec((0.,0.,h))
   stem=g*.003
   tri(d-stem,d+stem,top,2)
   for j in range(3):
    size=rng.uniform(.012,.022)
    idx=rng.randint(0,3)
    p=d.lerp(top,rng.uniform(.08,.51));q=p+v*.037+Vec((0,0,.057))
    tip=q+v*.047+Vec((0,0,.014))
    tri(p,q-size*g,q+size*g,idx);tri(q-size*g,tip,q+size*g,idx)
    v,g=g,-v
   if n%4==0 and h>.156:
    for j in range(6):
     a=r+.491*j
     center=top+Vec((.033*math.cos(a),.033*math.sin(a),.012*j-.047))
     tri(top,center+g*.0023,center-g*.0023,1)
     colour=(6 if n%20==0 else 4+rng.randint(0,1))
     for k in range(4):
      b=a+1.571*k
      pet=Vec((math.cos(b),math.sin(b),0.))*.014
      wing=Vec((pet.y,-pet.x,.0022))*.645
      tri(center,center+pet+wing,center+pet-wing,colour)
 o=bpy.data.meshes.new('堤边新芽');o.from_pydata(vs,[],faces)
 for m in mats:o.materials.append(m)
 o.polygons.foreach_set('material_index',np.array(mi,'i'))
 o.update();add('江堤·春草和野花',o)
 # 沿水的帆船慢慢向东。镜内时长约26秒，水平航速与对话保持相对稳定。
 ship=s.objects.get('水上 · 船舷桅帆')
 if ship:
  for f in (1,s.frame_end):
   ship.delta_location.x=-4.315+3.821*(f-1)/(s.frame_end-1)
   ship.keyframe_insert('delta_location',frame=f)
 # 一树浅色桃花，落在堤道外侧，不进入马的前进线。
 bark=stitchmat('老桃',(.105,.048,.023),.77,.056)
 petals=[stitchmat('桃瓣'+str(j),t,.57,.13)for j,t in enumerate(((.538,.153,.119),(.727,.298,.241),(.976,.721,.59),(.998,.493,.474),(.199,.282,.064)))]
 vs=[];mi=[];faces=[]
 for x,y,sgn in ((3.56,1.89,-1),(-3.816,1.95,1)):
  trunk=Vec((x,y,-.111))
  arc1('岸桃主干',None,[trunk,trunk+Vec((.154*sgn,0,.671)),trunk+Vec((.531*sgn,.286,1.503)),trunk+Vec((.468*sgn,.194,2.412))],.109,bark,[1.28,1,.545,.177])
  for j in range(9):
   side=sgn*(-1 if j in (2,4,6,8)else 1);v0=trunk+Vec((.493*sgn,.224,1.484+.076*j))
   v1=v0+Vec((side*rng.uniform(.487,.957),rng.uniform(-.326,.485),rng.uniform(.311,.664)))
   v2=v1+Vec((side*rng.uniform(.221,.873),rng.uniform(-.286,.31),rng.uniform(.092,.571)))
   arc1('桃枝',None,[v0,v1,v2],.029,bark,[1,.574,.066])
   for k in range(4):
    a0=v1.lerp(v2,.229*k)
    a1=a0+Vec((rng.uniform(-.44,.44),rng.uniform(-.26,.32),rng.uniform(-.187,.584)))
    arc1('横斜',None,[a0,a1],.009,bark,[1,.133])
    for m in range(19):
     p=a0.lerp(a1,rng.random())+Vec([rng.uniform(-.049,.049)for q in range(3)])
     size=rng.uniform(.017,.039)
     phase=rng.uniform(-math.pi,math.pi)
     offset=rng.random()*1.91
     for leaf in range(5):
      a=leaf*math.tau/5+phase
      n=size*Vec((math.cos(a),math.sin(a)*math.cos(offset),math.sin(a)*math.sin(offset)))
      w=size*.57*Vec((-math.sin(a),math.cos(a)*math.cos(offset),math.cos(a)*math.sin(offset)))
      idx=rng.randint(0,4)
      tri(p,p+n+w,p+n-w,idx)
 m=bpy.data.meshes.new('桃花');m.from_pydata(vs,[],faces)
 for col in petals:m.materials.append(col)
 m.polygons.foreach_set('material_index',np.array(mi,'i'));m.update();add('垂岸花枝',m)

def brocade(s):
 # 嘉兴为丝米集散之地。绢匹、竹篓、米与酒旗构成长安到嘉兴的场景转换。
 rng=random.Random(445)
 silk=[stitchmat('丝匹'+str(j),rgb,.44,.285)for j,rgb in enumerate(((.344,.062,.023),(.044,.131,.153),(.151,.09,.118),(.365,.172,.054),(.583,.422,.316),(.237,.318,.227)))]
 reed=stitchmat('篓皮',(.336,.172,.072),.76,.029);cord=stitchmat('青篾',(.247,.131,.038),.71,.09)
 old=stitchmat('招幌柱',(.11,.039,.015),.6,.036)
 brass=metal_u('小铜钉',(.54,.26,.075),.27,.7)
 chalk=stitchmat('蚕丝布',(.798,.611,.372),.68,.12)
 for side in (1,-1):
  x=side*2.587
  for index in (0,1,2):
   p=add('竹篓',None,None,(x+side*(.58*(index%2)),.733-index*.472,.016))
   panel(p,'竹编',reed,[(0,.217),(.049,.239),(.316,.277),(.539,.26),(.54,.242),(.312,.252),(.042,.216)])
   for z in range(18):
    radius=.236+.034*math.sin(z*.144)
    ring1(p,cord if z%2 else reed,.045+.028*z,radius,.009 if z%5 else .017,33,'围篾')
   for k in range(11):
    a=k*math.tau/11
    arc1('立篾',p,[(r*math.cos(a),r*math.sin(a),z)for r,z in [(.232,.013),(.279,.311),(.251,.544)]],.01,cord)
   if (index+side)%2:
    for k in range(7):
     a=k*math.tau/7;r=.15
     o=add('整匹绫罗',None,p,(math.cos(a)*r,math.sin(a)*r,.182))
     o.rotation_euler=(rng.uniform(-.11,.086),rng.uniform(-.086,.088)+.14*side,0.)
     length=rng.uniform(.561,.944)
     col=silk[(k+index)%len(silk)]
     panel(o,'彩卷',col,[(.0,.053),(.017,.063),(length,.063),(length+.004,.057),(length,.029),(length-.084,.028)])
     for dh in (-.055,-.041,-.21,-.214):ring1(o,chalk,length+dh,.063,.0029)
   else:
    mound=oval3('米市',p,(0,0,.501),(.247,.247,.118),(.771,.64,.42,1),28)
    set_cloth(mound,chalk)
    for i in range(15):
     a=rng.random()*math.tau;r=rng.uniform(.053,.202)
     piece=oval3('稻米',p,(r*math.cos(a),r*math.sin(a),.499+.119*math.sqrt(1-(r/.247)**2)),(.009,.018,.005),(.816,.71,.45,1),8)
     piece.rotation_euler.z=a+2.681*i
  # 木竿和布幌
  root=add('望子·酒家'if side==1 else'市肆·米行',None,None,(x+.883*side,.791,0))
  arc1('横杆',root,[(0,0,0),(0,0,2.994)],.076,old)
  arc1('酒旗杆',root,[(.222*side,0.,2.809),(-.891*side,0.,2.833)],.041,old)
  for z in (1.712,2.342,2.791,2.855):ring1(root,brass,z,.076,.008)
  material=silk[0]if side==1 else silk[1]
  anchor=add('幌子',None,root,(-.467*side,-.042,2.827))
  for a in [-1,1]:
   arc1('悬幌绳',anchor,[(.237*a,0,0),(.237*a,0,-.119)],.008,reed)
   arc1('金缘',anchor,[(.258*a,-.018,-.144),(.258*a,-.018,-1.043)],.012,chalk)
  vb=[(-.296,0,-.111),(.296,0,-.111),(.304,0,-1.135),(0,0,-1.045),(-.304,0,-1.135)]
  mesh=bpy.data.meshes.new('幌面');mesh.from_pydata(vb,[],[(0,1,2,3,4)]);mesh.materials.append(material);add('幌布',mesh,anchor)
  for xx in range(-7,8):
   x0=xx*.041;z0=-1.047-.087*abs(xx)/7
   arc1('彩绳',anchor,[(x0,.0,z0),(x0,.0,z0-.116)],.0123,silk[3])
  name='酒'if side==1 else'米'
  font=bpy.data.fonts.load('C:/Windows/Fonts/simkai.ttf');cu=bpy.data.curves.new('题字','FONT');cu.body=name;cu.font=font;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=.002;cu.size=.427
  text=add('字样',cu);bpy.context.view_layer.update()
  ob=text.evaluated_get(bpy.context.evaluated_depsgraph_get())
  mesh=bpy.data.meshes.new_from_object(ob);mesh.materials.append(chalk)
  stamp=add('幌字·'+name,mesh,anchor,(0,-.027,-.558));stamp.rotation_euler.x=math.pi*.5
  bpy.data.objects.remove(text,do_unlink=True);bpy.data.curves.remove(cu);bpy.data.fonts.remove(font)
  for f in range(1,s.frame_end+1,5):
   anchor.rotation_euler=(.073*math.sin(f*.194),.03*math.cos(.141*f),.096*math.sin(f*.143))
   anchor.keyframe_insert('rotation_euler',frame=f)

def outside(s,pl):
 meta=json.loads((base/'sets'/pl/'scene.json').read_text(encoding='utf8'))
 def sub(o,tag):return next(x for x in o.children if x.name.startswith(tag))
 def insert(o,key,v,f):
  setattr(o,key,v);o.keyframe_insert(key,frame=f)
 def scale(o,x,f):insert(o,'scale',(x,)*3,f)
 def hideBetween(o,fr,to):
  for v in [fr-1,to+1]:
   s.frame_set(v);insert(o,'scale',o.scale.copy(),v)
  for v in range(fr,to+1):scale(o,.00001,v)
 def show(o,fr,to):
  for g,t in [(fr-1,1e-5),(fr,1),(to,1),(to+1,1e-5)]:scale(o,t,g)
 def rot(o,q):
  e=q.to_euler('XYZ',prev.get(o,o.rotation_euler))
  insert(o,'rotation_euler',e,f);prev[o]=e.copy()
 def place(o,pos,q):
  insert(o,'location',pos,f);rot(o,q)
 def sc(t,a=0,b=1):
  t=max(0,min(1,(t-a)/(b-a)));return t*t*(3-2*t)
 def pose(k,j):
  h=heads[k];b=h.parent
  a=sorted([o for o in b.children if o.type=='EMPTY'and o.name.startswith('肩')],key=lambda t:-t.location.x)[j]
  v=sub(a,'肘');w=sub(v,'掌根')
  return b,a,v,w
 def makeHand(k,j,r=0):
  rig=pose(k,j)
  hideBetween(sub(rig[-1],'指掌'),fr,to);hideBetween(sub(rig[-1],'握持位'),fr,to)
  shell=add('接触掌_%02d_%s_%d'%(k,sid,j));show(shell,fr,to)
  shell.empty_display_size=.023
  if r:wrap(shell,k,j,r)
  hands[k,j]=shell,rig
  return shell
 def ik(k,j,goal,q,rolled=0.):
  shell,(body,a,v,w)=hands[k,j]
  Z=Vec((0,0,-1));inv=body.matrix_world.inverted_safe()
  origin=a.location;d=inv@goal-origin
  mag=d.length;gap.append((max(0.,mag-.604),f,k,j))
  nose=d.normalized();length=min(.604,max(.063,mag))
  hint=Vec(((1-2*j)*(.82+rolled),.12,-.856));side=(hint-nose*hint.dot(nose)).normalized()
  u=(length**2+.305**2-.3**2)/(2*length)
  mid=origin+nose*u+side*math.sqrt(max(0,.305**2-u**2))
  ar=Z.rotation_difference(mid-origin);vr=Z.rotation_difference(origin+nose*length-mid)
  rot(a,ar);rot(v,ar.inverted()@vr);rot(w,vr.inverted()@inv.to_quaternion()@q)
 def grip(k,j,x,ax,r=.021,lift=0,away=None,extra=0,roll=0):
  shell,(body,a,el,w)=hands[k,j]
  z=ax.normalized()
  towards=a.matrix_world.translation-x if away is None else Vec(away)
  y=(towards-z*Bdot(towards,z)).normalized()
  xaxis=y.cross(z).normalized();q=Mat((xaxis,y,z)).transposed().to_quaternion()
  q=q@Quat((0,0,1),roll)
  place(shell,x,q)
  ik(k,j,x+q@Vec(((1-2*j)*.002,r+.065,.008+lift)),q,extra)
 def Bdot(u,v):return u.dot(v)
 def weapon(o,p,d,roll=0):
  q=Vec((0,0,1)).rotation_difference(d.normalized())@Quat((0,0,1),roll)
  place(o,p,q)
 def detach(o):
  o.animation_data_clear();o.parent=None;o.matrix_parent_inverse.identity();o.rotation_euler=(0,0,0);show(o,fr,to)
 def newcopy(src,name):
  o=add(name);copyStatic(src,o);show(o,fr,to);return o
 def forwardHand(k,j,pos,ang):
  # Return a relaxed unoccupied hand to the lap while the other object is passed.
  body,a,el,w=pose(k,j)
  wpt=body.matrix_world.inverted_safe()@Vec(pos)
  co=wpt-a.location;mag=min(co.length,.603);n=co.normalized();U=(mag**2+.305**2-.3**2)/(2*mag)
  hint=Vec(((1-2*j)*.8,.04,-.85));mid=n*U+(hint-n*hint.dot(n)).normalized()*math.sqrt(max(0,.305**2-U**2))
  z=Vec((0,0,-1));u=z.rotation_difference(mid);v=z.rotation_difference(n*mag-mid)
  rot(a,u);rot(el,u.inverted()@v);rot(w,v.inverted()@body.matrix_world.inverted_safe().to_quaternion()@z.rotation_difference(Vec(ang)))
 heads={int(o['portrait']):o.parent for o in list(s.objects)if o.get('portrait','')}
 def attach(k,j,x,q,r=0.,d=(0,0,0)):
  place(hands[k,j][0],x,q)
  ik(k,j,x+q@Vec(d),q,r)
 def lock(o,field,at=(0,0,0)):
  for f0 in (fr-1,to+1):insert(o,field,at,f0)
 def change(o,name,x):
  if (o,name)not in changed:
   lock(o,name);changed.add((o,name))
  insert(o,name,x,f)
 def aim(pos,at,lens):
  p=Vec(pos);a=Vec(at);insert(cam,'location',p,f);insert(cam,'rotation_euler',(a-p).to_track_quat('-Z','Y').to_euler(),f)
  insert(cam.data,'lens',lens,f);insert(cam.data.dof,'focus_distance',(a-p).length,f)
 def asset(n,kind='EMPTY'):
  return [x for x in s.objects if x.type==kind and x.name.startswith(n)and not x.hide_render and x.matrix_world.to_scale().x>.09]
 def sole(n,kind='EMPTY'):
  items=asset(n,kind);assert len(items)==1,(sid,n,items);return items[0]
 def hand(k,j,style='rest',r=None):
  who=k if k in (2,3,5,6,7) else (2 if k in (1,4) else 3)
  nick=makeHand(k,j)
  if r:wrap(nick,who,j,r)
  else:reach_hand(nick,who,style)
  return nick
 def palm(k,j,target,direction,tip=(.113,0.,0.),roll=.0):
  d=Vec(direction).normalized()
  v=Vec((0,0,1)) if abs(d.z)<.952 else Vec((0,-1,0))
  y=v.cross(d).normalized()
  q=Mat((d,y,d.cross(y))).transposed().to_quaternion()@Quat((1,0,0),roll)
  pt=Vec(target)-q@Vec(tip)
  attach(k,j,pt,q)
 def near(k,j,x,extent=.566):
  start=pose(k,j)[1].matrix_world.translation
  v=Vec(x)-start
  if v.length>extent:v*=extent/v.length
  return start+v
 def quarter(k,z):
  change(heads[k].parent.parent,'delta_rotation_euler',(0.,0.,z))
 def step(k,x,y,drop=0):change(heads[k].parent.parent,'delta_location',(x,y,drop))
 def nod(k,tilt=0,turn=0,roll=0):change(heads[k],'delta_rotation_euler',(tilt,roll,turn))
 def lean(k,tilt=0,turn=0,roll=0):change(heads[k].parent,'delta_rotation_euler',(tilt,roll,turn))
 def hide_tag(o,k):
  for x in o.children:
   if x.name.startswith(k):hideBetween(x,fr,to)
 def scatter(o,k):
  o.animation_data_clear();o.parent=None;o.matrix_parent_inverse.identity()
  o.scale=(1.,)*3;o.rotation_euler=(0,0,0);show(o,fr,to)

 def plant(k,distance,stride=.352):
  root=heads[k].parent.parent
  size=root.scale.x
  # Sole contact with the snow. During stance the sole moves in the local frame exactly as far back as the body travels.
  stepLen=stride*size;phase=distance/(2*stepLen)+.25
  hips=.054-.015*math.cos(phase*4*math.pi)
  height=.89-hips
  loc=root.location.copy();loc.z=-hips*size
  insert(root,'location',loc,f)
  for j,a in enumerate(sorted((o for o in root.children if o.name.startswith('膝上')),key=lambda o:-o.location.x)):
   p=(phase+.5*j)%1
   y=(-.5+2*p-2*sc(p,.5,1))*stride
   lift=0 if p<.5 else .092*(math.sin(2*math.pi*(p-.5))**2)
   z=.055+lift-height
   mag=min(math.hypot(y,z),.8149)
   angle=math.atan2(y,-z);u=(mag**2+.43**2-.385**2)/(2*.43*mag)
   hip=angle-math.acos(min(1.,max(-1.,u)))
   knee=math.atan2(y-.43*math.sin(hip),-z-.43*math.cos(hip))
   insert(a,'rotation_euler',(hip,0,0),f)
   leg=sub(a,'胫')
   insert(leg,'rotation_euler',(knee-hip,0,0),f)
   shoe=sub(leg,'鞋')
   insert(shoe,'location',(0,-.059*math.cos(knee),-.385+.059*math.sin(knee)),f)
   insert(shoe,'rotation_euler',(-knee+.821*lift,0,0),f)

 # 会面至诀别连续同向，脸和手都以演出位置为准
 last_key={}
 def change(o,key,val):
  if (o,key)not in changed:
   if last_key.get((o,key))!=fr-1:insert(o,key,(0,0,0),fr-1)
   insert(o,key,(0,0,0),to+1);changed.add((o,key));last_key[o,key]=to
  insert(o,key,val,f)
 def align(k,pt,yaw):
  x=heads[k].parent.parent
  insert(x,'location',pt,f)
  insert(x,'rotation_euler',(0.,0.,yaw),f)
 def turnBody(k,bend=0,yaw=0,side=0):
  insert(heads[k].parent,'rotation_euler',(bend,side,yaw),f)
 def look(k,bend=0,yaw=0,side=0):
  h=heads[k];old=h.rotation_euler.copy()
  insert(h,'rotation_euler',(bend+.36*old.x,side+.55*old.y,yaw+.44*old.z),f)
 def mix(a,b,x):return Vec(a).lerp(Vec(b),x)
 def pass_hand(k,j,target,dir,offset=.097,roll=0):
  v=Vec(dir).normalized();pt=near(k,j,Vec(target)-v*offset,.552 if k in (5,6)else .596)
  palm(k,j,pt,v,(0.,0.,0.),roll)
 def part(sid,fn):return next(d[fn]for d in meta['cuts']if d['sid']==sid)
 def riding_leg(k,h,yaw,pillion=False):
  # 脚底落在马镫内，腿解剖长度保留。后座双腿落在鞍后两侧。
  root=heads[k].parent.parent
  q=Quat((0.,0.,1.),yaw)
  size=root.scale.x
  down=Vec((0,0,-1))
  for j,th in enumerate(sorted([o for o in root.children if o.name.startswith('膝上')],key=lambda o:-o.location.x)):
   side=1-2*j
   sh=sub(th,'胫');shoe=sub(sh,'鞋')
   ankle=Vec((.431*side,.387 if pillion else -.196,.856 if pillion else .873))
   goal=(q.inverted()@(h.location-root.location)+ankle)/size
   v=goal-th.location;dist=min(v.length,.8149);a=v.normalized()
   hint=Vec((.711*side,-1,.19))
   u=(dist**2+.43**2-.385**2)/(2.*dist)
   mid=a*u+(hint-a*hint.dot(a)).normalized()*math.sqrt(max(0,.43**2-u*u))
   hip=down.rotation_difference(mid)
   shin=down.rotation_difference(dist*a-mid)
   turn=Quat((0,0,1),.116*side)
   q3=shin.inverted()@turn
   weight=sc(t,.29,.758) if sid=='e11a'and pillion else (1.-sc(t,.197,.441))if sid=='e16b'and pillion else 1.
   if weight<=0:continue
   for o,value in ((th,hip),(sh,hip.inverted()@shin),(shoe,q3)):
    rot(o,o.rotation_euler.to_quaternion().slerp(value,weight))
   insert(shoe,'location',mix(shoe.location,Vec((0.,0.,-.385))+q3@Vec((0.,-.059,0)),weight),f)
 def new_tack(h):
  iron=metal_u('马镫铁',(.19,.115,.065),.34,.76)
  hide=stitchmat('镫革',(.107,.039,.015),.61,.035)
  for side in [-1,1]:
   arc1('马镫',h,[(side*.419,-.292,.981),(side*.511,-.292,.929),(side*.522,-.292,.831),(side*.432,-.292,.815),(side*.327,-.292,.823),(side*.327,-.292,.937),(side*.419,-.292,.981)],.012,iron)
   arc1('鞍下吊带',h,[(side*.312,-.201,1.402),(side*.387,-.241,1.294),(side*.419,-.292,.981)],.016,hide)
   arc1('脚踏',h,[(side*.332,-.29,.812),(side*.422,-.288,.81),(side*.508,-.293,.823)],.022,iron)

 horse_rig={}
 def mount_horse(h):
  if h in horse_rig:return
  k=[]
  for a in h.children:
   if not a.name.startswith('马肩'):continue
   b=sub(a,'马膝');toe=sub(b,'马蹄')
   hoof=Vec((0,-.094,-.567))
   assert toe.type=='MESH' and toe.location.length<.001
   toe.data=toe.data.copy()
   for v in toe.data.vertices:v.co-=hoof
   toe.location=hoof
   # 对角的步行序、冲刺时四拍变三拍。远近侧不一起起落。
   k.append((a.location.x>0,a.location.y>0,a,b,toe))
  assert len(k)==4
  horse_rig[h]=k;new_tack(h)
 def ride(h,keys,origin,yaw,d,canter,weight,phase=0,slip=None,track=0):
  # 以沿路已走路程确定步相，蹄落地时抵消同段位移；入镜与停步不循环平移。
  mount_horse(h)
  stride=2.372 if canter else 1.046
  cycle=d/stride+phase
  stance=.293 if canter else .571
  lift=.244 if canter else .116
  drop=(-.129+.030*math.cos(2*math.pi*(cycle-.1)))if canter else (-.071+.014*math.cos(4*math.pi*cycle))
  z=-.027+weight*(drop+.027)+.005*math.sin(2.497*sec+phase)
  course=Vec((math.sin(yaw),-math.cos(yaw),0.))
  new=Vec(origin)+d*course+Vec((0.,0.,z))
  delta=new-h.location
  insert(h,'location',new,f);insert(h,'rotation_euler',(0.,0.,yaw),f)
  for right,back,a,b,toe in horse_rig[h]:
   offset=(.49 if back else 0.)+((.115 if canter else .489) if right else 0.)
   if not canter:offset=(.268 if back else 0)+(.5 if right else 0)
   u=(cycle+offset)%1.
   r=max(0.,(u-stance)/(1.-stance))
   # 对步行、疾驰分别保留前肢伸展、后肢蹬地。
   dy=weight*stride*(u-.5*stance-sc(r)) 
   y=(-.025 if back else -.067)+dy
   # 连续的脚尖落地高度，趾端着地时蹄面朝下，踢起时才随胫转动
   up=weight*lift*(math.sin(math.pi*r)**2)
   down=1.125+z-up-.001
   m1=math.hypot(b.location.y,.548);m2=math.hypot(.094,.567)
   length=min(math.hypot(y,down),m1+m2-.0005)
   mid=(length*length+m1*m1-m2*m2)/(2*m1*length)
   phi=math.atan2(y,down)+(1 if back else -1)*math.acos(min(1.,max(-1.,mid)))
   delta1=phi-math.atan2(b.location.y,.548)
   delta2=math.atan2(y-math.sin(phi)*m1,down-math.cos(phi)*m1)+math.atan2(.094,.567)
   insert(a,'rotation_euler',(delta1,0.,0.),f)
   insert(b,'rotation_euler',(delta2-delta1,0.,0.),f)
   insert(toe,'rotation_euler',(-delta2+up*.94*math.cos(r*math.pi),0,0),f)
  for k in keys:
   rider=heads[k].parent.parent
   move=delta
   if k==slip:move=move*(sc(t,.15,.75)if sid=='e11a'else 1-sc(t,.2,.71))
   insert(rider,'location',rider.location+move,f)
   insert(rider,'rotation_euler',(0,0,yaw),f)
   riding_leg(k,h,yaw,keys[0]!=k)
   change(heads[k].parent,'delta_rotation_euler',(weight*.035*math.sin(2*math.pi*cycle+1),weight*.022*math.cos(2*math.pi*cycle),0.))
  if track:
   insert(cam,'location',cam.location+Vec((delta.x*track,delta.y*track,-.071*weight)),f)
  return new
 tackplate={}
 def reins(h,k,j):
  goal=h.matrix_world@Vec(((1-2*j)*.118,-.476,1.75))
  d=h.matrix_world.to_quaternion()@Vec(((1-2*j)*-.13,-.9,.155))
  # 拨转上身时，缰绳末端跟着手收回，保持腕关节在上臂可达范围
  start=pose(k,j)[1].matrix_world.translation
  pos=near(k,j,goal+Vec((0,.009,.061)),.519)-Vec((0,.009,.061))
  if (k,j,sid)not in tackplate:
   tether=add('缰尾');show(tether,fr,to)
   arc1('革索',tether,[(0,0,0),(.0,.0,.5),(0,0,1)],.0087,stitchmat('原色牛皮',(.081,.028,.012),.641,.03))
   tackplate[k,j,sid]=tether
  grip(k,j,pos,d,.009,away=(0,.484,1),extra=.085)
  link(tackplate[k,j,sid],goal,pos)


 def tailor():
  # 骑行衣摆覆盖靴口，不把膝部缝成圆球。腰部放量，膝下收口。
  for k in (3,5,6,8,10,11,12,13):
   if k not in heads:continue
   for thigh in [o for o in heads[k].parent.parent.children if o.name.startswith('膝上')]:
    skirts=[o for o in thigh.children if o.name.startswith('下摆') and o.type=='MESH']
    for skirt in skirts:
     skirt.data=skirt.data.copy()
     for v in skirt.data.vertices:
      pt=v.co
      x=max(0,min(1,-pt.z/.394))
      a=math.atan2(pt.y,pt.x)
      fold=.041*math.sin(7*a+3.1*pt.z)+.019*math.sin(13*a+2.2*pt.z)
      pt.x*=1.04-x*.209+fold
      pt.y*=1.072-x*.249+fold
      if k in (5,6):pt.z*=.904
     skirt.data.update()
 tailor()
 def disguise(k,beg,end):
  # 黑衣武士与宋军必须一眼可分。换去红缨和护面，换青黑布缠头、窄衣。
  who=heads[k].parent.parent
  fr0=part(beg,'start');to0=part(end,'end')
  navy=stitchmat('暗衣'+str(k),(.022,.027,.039)if k%2 else (.014,.017,.026),.61,.078)
  black=stitchmat('裹头'+str(k),(.008,.009,.013),.64,.071)
  def toggle(o,x):
   w=o.scale.copy()
   for t0,a in ((fr0-1,1-x),(fr0,x),(to0,x),(to0+1,1-x)):
    insert(o,'scale',w*max(a,1.e-5),t0)
  for o in list(who.children_recursive):
   name=o.name.split('.')[0]
   if o.type not in ('MESH','CURVE')or o.animation_data:continue
   if name in ('盔','盔顶','盔缨','护颊','铜钉','护心镜'):
    toggle(o,0)
   if name in ('交领袍','袖','下摆','合襟','腰封','小袖','甲片','肩线','圆包','内襟','袍领','衣摆','衣身','护腕'):
    p=o.copy();p.data=o.data.copy();s.collection.objects.link(p)
    p.name='黑衣·'+str(k)+name;set_cloth(p,navy if name not in ('腰封','甲片','护腕')else black)
    toggle(o,0);toggle(p,1)
  mask=add('武士风帽'+str(k),None,heads[k],(0,.022,.0));show(mask,fr0,to0)
  hood=panel(mask,'黑巾',black,[(.142,.122),(.151,.134),(.194,.128),(.246,.097),(.274,.021),(.275,0.)])
  hood.scale.y=1.143
  for i in range(4):
   r=.132-i*.0034
   arc1('黑巾褶',mask,[(r*math.cos(a),r*1.161*math.sin(a),.149+i*.017+.009*math.sin(a*2+i*.3))for a in np.linspace(0,6.31,47)],.009,navy)
  for j in (-1,1):
   arc1('巾角',mask,[(0,.134,.197),(.04*j,.198,.138),(-.016+.07*j,.24,.042),(.085*j,.311,-.056*j-.023)],.023,black,[1,1.,.768,.227])
 if pl=='road':
  for k in [10,11,12]:disguise(k,'e14','e17')
 if pl=='turn':
  for k in [12,13]:disguise(k,'e19','e19')

 def follow_fill(obj,power):
  if (obj,sid) not in fillLamps:
   fillLamps[obj,sid]=lamp('云隙月光',(0,-3,4),.1,(.59,.719,1),3.05,Vector((0.,0.,0.)))
  light=fillLamps[obj,sid]
  if f==fr:
   insert(light.data,'energy',0.,fr-1)
   insert(light.data,'energy',0.,to+1)
  pt=Vec(obj.location)+Vec((0.,0.,1.715))
  position=pt+Vec((.601,-2.795,1.59))
  insert(light,'location',position,f)
  insert(light,'rotation_euler',(pt-position).to_track_quat('-Z','Y').to_euler(),f)
  insert(light.data,'energy',power,f)
 fillLamps={}

 def link(o,a,b):
  delta=b-a
  place(o,a,delta.to_track_quat('Z','Y'))
  insert(o,'scale',(1.,1.,max(.0001,delta.length)),f)
 def h_arrow(o):
  wood=stitchmat('短羽桦杆',(.213,.118,.053),.549,.089)
  white=stitchmat('雁翎',(.79,.72,.55),.64,.078)
  arc1('轻矢',o,[(0,0,-.629),(0,0,0)],.0074,wood,[1.,.81])
  for i in range(3):
   q=i*2.094
   arc1('飞羽',o,[(.01*math.sin(q),.01*math.cos(q),-.628),(.016*math.sin(q),.016*math.cos(q),-.572),(.01*math.sin(q),.01*math.cos(q),-.474)],.0114,white,[1,.75,.019])
 def lens_track(x,who,mm):
  aim(x+who,x,mm)

 cam=s.camera
 for cp in meta['cuts']:
  sid=cp['sid'];fr=cp['start'];to=cp['end'];hands={};prev={};gap=[];changed=set()
  if os.environ.get('QCT') and sid not in os.environ['QCT'].split():continue
  if sid not in set("e18 e19 e20 e21 e22 f08 f09 f10 f11 f12 f13 f14".split()):continue
  s.frame_set((fr+to)//2)
  if sid=='e18':
   strap=sole('绳带');hideBetween(strap,fr,to)
   for name in (10,11):
    for j in (0,1):hand(name,j,'take')
   for j in (0,1):hand(6,j,'rest')
  if sid=='e22':
   for j in (0,1):hand(8,j,'take')
  if sid in ('e19','e20','e21','e22'):
   h=s.objects['坐骑'];g=s.objects['坐骑.001']
   bolt=add('惊马之箭')
   h_arrow(bolt);show(bolt,fr+round(.477*(to-fr))if sid=='e19'else fr,to)
   if sid=='e21':
    lines=[o for o in s.objects if o.name.startswith('套绳')and o.type=='MESH'];assert len(lines)==2
    loop=s.objects['索圈轨迹']
   if sid in ('e20','e21','e19'):
    for j in (0,1):hand(6,j,'take')
   if sid in ('e20','e21'):
    hand(8,0,r=.009)
    hand(8,1,'take')
   if sid=='e20':
    loop=add('抛掷前绕绳');show(loop,fr,to)
    rope=stitchmat('套索麻绳',(.488,.241,.107),.53,.086)
    arc1('绳圈',loop,[(.195*math.cos(a),.184*math.sin(a),.017*math.sin(a*3))for a in np.linspace(0,6.3,33)],.0125,rope)
    lead=add('引绳');show(lead,fr,to)
    arc1('牵索',lead,[(0,0,0),(.035,.026,.431),(0,0,1.)],.011,rope)
  if pl in ('journey','market'):
   h=s.objects['坐骑'];g=s.objects['坐骑.001']
   if sid=='f14':
    leads={}
    for k,j in [(6,0),(8,1)]:
     hand(k,j,r=.009)
     hand(k,1-j)
     leader=stitchmat('旧辔',(.142,.046,.017),.54,.069)
     leads[k]=[]
     for n0 in range(2):
      o=add('牵马革带');show(o,fr,to)
      arc1('缰',o,[(0,0,0),(.004,.004,.5),(0,0,1)],.0114,leader)
      leads[k].append(o)
   else:
    for k in (6,8):
     hand(k,0,r=.009)
     if k==8 and sid in ('f10','f11') or k==6 and sid=='f12':hand(k,1,'rest')
     else:hand(k,1,r=.009)
  for f in range(fr,to+1):
   s.frame_set(f);t=(f-fr)/(to-fr);sec=(f-fr)/24
   if sid=='e18':
    bpy.context.view_layer.update()
    for j,k in ((0,11),(1,10)):
     side=1-2*j
     target=pose(6,j)[1].matrix_world.translation+Vec((side*.483,-.203,-.117+.114*math.sin(11.8*t)))
     pass_hand(6,j,target,(side*.84,-.19,.22*math.cos(7.32*t)),.067,1.122*side)
    bpy.context.view_layer.update()
    for j,k in ((0,11),(1,10)):
     side=1-2*j;arm=pose(6,j)
     p=arm[1].matrix_world.translation;e=arm[2].matrix_world.translation;w=hands[6,j][0].location.copy()
     for jj in (1-j,j):
      pt=mix(p,e,.51) if jj!=j else w
      pass_hand(k,jj,pt+Vec((side*.034,-.053,.016)),(-side*.841,.398,-.107),.076,3.06 if jj==j else .112)
    aim((-.253+.516*t,-3.011-.133*t,1.462),(.103,-.056,1.244-.087*sc(t,.2,.521)),46)
   if sid in ('e19','e20','e21','e22'):
    if sid=='e19':
     a=sc(t,.428,.617)
     runout=max(0,t-.558)/.442
     distance=runout*runout*3.60+.201*t
     pos=ride(h,[6],(-.13,-.14,0.),math.radians(65),distance,True,.12+.88*sc(t,.554,.701),.104)
     look(6,-.091+.176*a,.439*math.sin(4.4*t)-.724*sc(t,.468,.604))
     turnBody(6,.173+.604*sc(t,.542,.742),-.313+.276*a)
     # 护送队在左，假义士从右扑入，包惜弱夹在中间。
     cross=sc(t,.068,.594);melee=sc(t,.574,.921)
     for k,n in [(10,1),(11,-1),(12,1),(13,-1)]:
      dx=(1.04*cross+.291*melee)*(1 if k in (10,11)else -1)
      y=(.578*cross+.248*math.sin(t*6.21))*n
      step(k,dx,y,.0);plant(k,abs(dx))
      lean(k,.121*cross,.422*math.sin(t*11.13+k)*a)
     look(12,-.036,-.249);look(11,.075,.378)
     aim((-.314+1.488*a,-5.152-.349*t,1.684),Vec((.142,-.084,1.392)).lerp(pos+Vec((-.124,0,1.349)),.957*a),31.+3*a)
     follow_fill(h,62+319*sc(abs(h.location.x),.517,2.421))
    if sid=='e20':
     # 急奔两秒，黑马从斜后追到，一前一后错开半个马身。
     angle=math.radians(78)
     ds=4.316*sec-4.815
     pos=ride(h,[6],(.144,-.644,0.),angle,ds,True,1.,.21)
     side=Vec((math.cos(angle),math.sin(angle),0.))
     other=ride(g,[8],Vec((.144,-.644,0.))+side*1.482,angle,ds-3.143+1.643*t,True,1.,.531)
     aim(pos+Vec((-1.511-.248*t,-5.863+.462*t,1.324+.429*t)),(pos+other)*.5+Vec((.349,-.16,1.416)),29)
     tilt=.808-.059*sc(t,.114,.526)
     turnBody(6,tilt+.045*math.sin(sec*10.328),-.044)
     turnBody(8,.295+.034*math.cos(sec*11.56),-.142)
     look(8,-.06,-.23)
    if sid=='e21':
     angle=math.radians(78);time=(to-fr)/24
     # 收紧前保持正常奔速，随后以匀减速收缰，末尾并辔停下。
     a=.416
     now=t if t<a else t-.5*(t-a)**2/(1.-a)
     ds=4.316*(now-.378)*time;pressure=sc(t,.52,.975)
     pos=ride(h,[6],(.144,-.644,0.),angle,ds,True,1.-pressure,.47)
     side=Vec((math.cos(angle),math.sin(angle),0.))
     other=ride(g,[8],Vec((.144,-.644,0.))+side*(1.482-.4*pressure),angle,ds-1.50+1.337*sc(t,.0,.591)-.132*pressure,True,1.-pressure,.23)
     turnBody(6,.762-.094*pressure+.023*math.sin(sec*10.2),-.034)
     turnBody(8,.249-.31*pressure,-.38-.196*pressure)
     look(8,.08+.15*pressure,-.22)
     aim(pos+Vec((-2.021-1.411*t,-4.688+.766*t,1.931+.216*t)),(pos+other)*.5+Vec((.596,.018,1.773-.042*pressure)),36.+4.9*pressure)
    if sid=='e22':
     # 接住时镜头里尚有鞍。青年双手承重，惜弱失手滑下。
     pos=h.location;aim((-.618+1.228*t,-2.884+.17*t,1.587),(.003,-.011,1.522-.298*sc(t,.22,.665)),44.+3*t)
     bpy.context.view_layer.update()
     for j in [1,0]:
      arm=pose(6,1)
      shoulder=arm[1].matrix_world.translation
      elbow=arm[2].matrix_world.translation
      short=pose(8,j)[1].matrix_world.translation+Vec((.245,-.245,-.192))
      tgt=mix(shoulder,elbow,.453)+Vec((-.084,-.054,-.039))if j else arm[0].matrix_world@Vec((.069,.127,.254))
      pass_hand(8,j,mix(short,tgt,sc(t,.081,.422)),(1,.16,.452),.117,-.483)
    bpy.context.view_layer.update()
    # 第377行的流矢只打在马臀，不暗示是白帽人放箭。
    tail=h.matrix_world@Vec((-.223,.706,1.263))
    d=Vec((.928,.362,-.296)).normalized()
    c=sc(t,.477,.548)if sid=='e19'else 1.
    weapon(bolt,tail-d*2.51*(1-c),d,.072*math.sin(sec*15.492)*(1.-sc(t,.583,.907)))
    if sid!='e22':
     lockneck=sc(t,.47,.734) if sid=='e19'else 1.
     for j in (0,1):
      side=1-2*j
      loc=mix((.139*side,-.424,1.722),(.171*side,-.828,1.639+.082*j),lockneck)
      tip=h.matrix_world@loc
      pass_hand(6,j,tip,(.722,.459*side,.094),.115,-side*.49)
    if sid in ('e20','e21'):
     follow_fill(h,102+248*sc(abs(h.location.x),.66,3.48));follow_fill(g,126+272*sc(abs(g.location.x),.55,3.43))
     reins(g,8,0)
     aux=pose(8,1)[1].matrix_world.translation
     if sid=='e20':
      phi=1.223+11.272*t;r=sc(t,.096,.54)
      pop=aux+Vec((.259+.162*math.sin(phi)*r,-.344,.278*r+.096*math.cos(phi)))
      pass_hand(8,1,pop,(.832,-.193,.261),.084,.681)
      handpos=hands[8,1][0].location+Vec((.073,-.019,.028))
      end=handpos+Vec((.389*math.sin(phi),-.192-.175*math.cos(phi),.318*math.cos(phi)+.062))
      link(lead,handpos,end)
      place(loop,end,Quat((0,1,0),phi-.23)@Quat((1,0,0),.424))
     else:
      release=sc(t,.067,.531)
      settle=sc(t,.534,.91)
      pop=aux+Vec((.25+.234*math.sin(3.14159*release)-.192*settle,-.272+.141*settle,.265+.154*math.sin(3.14159*release)-.346*release))
      pass_hand(8,1,pop,(.84,-.322,.076),.101,.447)
      handpos=hands[8,1][0].location+Vec((.065,-.024,.027))
      target=h.matrix_world@Vec((0.,-1.267,1.692))
      center=mix(handpos+Vec((-.384,-.145,.189)),target,release)+Vec((0,0,.554*math.sin(release*math.pi)))
      q=h.matrix_world.to_quaternion()@Quat((1.,0,0),1.671+.511*settle)
      place(loop,center,q);scale(loop,1.33-.395*settle,f)
      end=center+q@Vec(((1.33-.395*settle)*.166,0,.028))
      middle=mix(handpos,end,.534)-Vec((0.,0.,.199-.157*settle))
      link(lines[0],handpos,middle);link(lines[1],middle,end)
   if pl=='journey':
    # 堤道仅十三米。f08结束时两马沿同一方向停步，不在问话中间突然互换朝向。
    a=sc(t,.011,.764) if sid=='f08'else 1.
    out=sc(t,.75,1.0) if sid=='f13'else 0.
    approach=-3.187*(1.-t)**1.617 if sid=='f08'else 0.
    up=1-sc(t,.56,.975) if sid=='f08'else out*.659
    east=math.radians(82);east2=math.radians(76)
    place6=ride(h,[6],(-.704,-.506,0),east,approach+.196*out,False,up,.45)
    place8=ride(g,[8],(1.017,.816,0),east2,.61*approach+.373*out,False,up*.84,.29)
    mind={'f08':.15*a,'f09':sc(t,.19,.633),'f10':1.,'f11':1.,'f12':.87-.44*sc(t,.0,.413),'f13':.66+.34*sc(t,.027,.352)-out*.718}[sid]
    reverse=sc(t,.068,.337) if sid=='f09'else 0.
    sorrow=sc(t,.042,.409)*(1.-.42*sc(t,.78,.97)) if sid=='f12'else .536*(1.-sc(t,.021,.409))if sid=='f13'else 0.
    listen=sc(t,.365,.652)if sid=='f08'else max(0.,1.-out)
    promise=sc(t,.161,.351)*(1.-sc(t,.717,.928))
    accent=1. if sid=='f11'else .39 if sid=='f10'else .0
    turnBody(6,.126+.151*sorrow+.041*up*math.sin(sec*9.11),.284*mind-.314*(1.-reverse)*float(sid=='f09'),.022*math.sin(sec*2))
    look(6,-.067+.427*sorrow+.056*promise,.66*mind-.919*(1-reverse)*float(sid=='f09'))
    turnBody(8,.079+.045*up*math.sin(sec*8.166),-.832*listen+.238*promise*accent,.022*math.cos(sec*2.4))
    look(8,.028+.118*promise-.054*accent,-1.132*listen+.44*promise*accent,.045*promise)
    bpy.context.view_layer.update()
    reins(h,6,0);reins(g,8,0)
    if sid!='f12':reins(h,6,1)
    else:
     x=hands[6,0][0].location
     dest=x+Vec((-.092,-.02,.027))
     pass_hand(6,1,dest,(.621,.544,-.193),.083,2.61)
    if sid not in ('f10','f11'):reins(g,8,1)
    else:
     p=pose(8,1)[1].matrix_world.translation
     low=g.matrix_world@Vec((-.15,-.467,1.79))
     high=p+Vec((.58 if sid=='f11'else -.28,-.371,.18 if sid=='f11'else -.094))
     pass_hand(8,1,mix(low,high,promise),(1 if sid=='f11'else -.873,-.523,.109),.102,-.653)
    if sid=='f08':
     follow_fill(h,94+128*sc(abs(h.location.x),.67,3.21));aim((-2.114+1.89*t,-6.794+.331*t,1.434+.284*t),(.609*approach-.093,.169,1.322),32.8)
    if sid=='f09':
     # 拧缰回望，先交代村子所在方向，再沿她的视线反打。
     aim((.943+.231*t,-2.474+.214*t,2.048),(-.623,-.468,1.962),51.+3*t)
    if sid=='f10':aim((.341+.258*t,-1.421-.145*t,2.147),(1.007,.826,2.011),56.)
    if sid=='f11':aim((.569,-4.923+.321*t,1.483),(.113+.177*t,.089,1.679),37.)
    if sid=='f12':
     a=sc(t,.054,.605)
     aim((.595-.156*t,-2.662+.167*t,2.019-.172*a),(-.458,-.539,1.986-.104*a),55.)
    if sid=='f13':aim((.064+.542*t,-4.158-.506*out,1.965),(.113+.246*out,.087,1.771),40.)
   if sid=='f14':
    # 街口已下马。牵缰手、马口嚼环和垂绳由同一套位置决定。
    pace=1.-(1.-t)**1.53
    step1=2.465*pace;step2=2.169*pace
    left=ride(g,[],(-1.636,.158,0.),.0,step1,False,1.-sc(t,.702,.98),.05)
    right=ride(h,[],(1.636,.306,0.),.0,step2,False,1.-sc(t,.688,.92),.493)
    for k,j,dist,sign,animal in ((6,0,step2,1,h),(8,1,step1,-1,g)):
     root=heads[k].parent.parent
     chair=animal.location
     align(k,(.911*sign,chair.y-1.234,0),-.041*sign)
     plant(k,dist,.356)
     glance=sc(t,.402,.751)
     look(k,.114*(1.-glance),(-.964 if k==6 else .827)*glance+(.197 if k==6 else -.173))
     turnBody(k,.031+.029*math.sin(sec*7.5),.062*math.cos(dist*8)-.205*sign*glance)
    bpy.context.view_layer.update()
    for k,j,dist,sign,animal in ((6,0,step2,1,h),(8,1,step1,-1,g)):
     wrist=pose(k,j)[1].matrix_world.translation+Vec((.13*sign,-.162,-.211+.06*math.sin(dist*6.83)))
     ring=animal.matrix_world@Vec((-.112*sign,-1.356,1.598))
     middle=mix(wrist,ring,.46)-Vec((0,.044,.182))
     grip(k,j,wrist,(middle-wrist).normalized(),.009,away=(-.076*sign,-.936,.07))
     link(leads[k][0],wrist,middle);link(leads[k][1],middle,ring)
     free=pose(k,1-j)[1].matrix_world.translation
     swing=.147*math.sin(dist*8.07)
     pass_hand(k,1-j,free+Vec((-.044*sign,swing,-.62)),(.0,swing,-1.),.111,.428)
    follow_fill(h,83+164*pace);follow_fill(g,110+208*pace)
    aim((-.776+1.144*t,-6.237-1.814*pace,1.263+.25*t),(.01,-.583-2.249*pace,1.056),33.+4.1*t)
  if gap:print('腕部伸长',sid,max(gap),flush=True)
 s.frame_set(1)
 landscape(s,pl)
def refine_particles(s,pl):
 for o in s.objects:
  if o.type!='MESH':continue
  if o.name.startswith(('风雪','余烬')):
   me=o.data;ember=o.name.startswith('余烬')
   if len(me.vertices)%5:continue
   a=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',a)
   b=a.reshape(-1,5,3);c=(b[:,0]+b[:,2])*.5
   for j,v in enumerate((.61,.682,.534,.745,.61)):
    d=b[:,j]-c
    b[:,j]=c+d*v
    b[:,j,0]+=d[:,2]*(-.31 if not ember else .137)
    b[:,j,1]+=d[:,2]*.13
   me.vertices.foreach_set('co',a);me.update()
  if o.name.startswith('近岭')or o.name.startswith('中岭')or o.name.startswith('远山'):
   if len(o.data.polygons)<4:continue
   # Split and erode the ridgeline. Distant haze stays on the surfaces; no background card.
   mod=o.modifiers.new('山脊软化','SUBSURF');mod.levels=2;mod.render_levels=2
   mod=o.modifiers.new('山形起伏','DISPLACE');mod.strength=.092*min(34,max(1,o.dimensions.z));mod.mid_level=.531
   mod.texture=bpy.data.textures.new('山形','CLOUDS');mod.texture.noise_scale=.714;mod.texture.noise_depth=3
   o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
def ambience(s,pl,meta):
 weather(s,pl,meta)
 for o in s.objects:
  if o.type=='LIGHT' and o.name.startswith('反光板')and pl in ('raid','grove','pine'):
   o.data.shape='DISK'
def landscape(s,pl):
 refine_particles(s,pl)
 textured_ground(s,pl)
 if pl in ('journey','market'):
  before=set(s.objects)
  if pl=='journey':causeway(s)
  if pl=='market':brocade(s)
  for item in s.objects:
   if item not in before and item.type in ('MESH','CURVE'):item['location_asset']=True
def weather(s,pl,meta):
 # A cool moon rim and moving warm practical are kept separate from the front bounce.
 if pl=='raid':
  for j,o in enumerate([x for x in s.objects if x.type=='LIGHT'and x.name.startswith('火场')]):
   o.data.color=(1,.206,.029)
   for f in range(1,s.frame_end+1,4):
    t=f*.041666667
    strength=(374+54*math.sin(13.912*t+j)+67*math.sin(6.51*t+1.57*j)+30*math.cos(27.6*t+j))
    o.data.energy=31+max(0,min(1,(f-99)/48))*strength
    o.data.keyframe_insert('energy',frame=f)
  for loc in ((-3.1,-.4,3.38),(3.1,-.4,3.38)):
   o=lamp('夜色与烟尘',loc,114,(.272,.626,1),2.791,Vec((0,-2,1.01)))
  s.view_settings.exposure=-.563
  p=lamp('巷口火把',Vec((4.631,-4.673,2.853)),142,(1.,.549,.278),1.865,Vec((2.05,-2.771,1.637)))
  first=next(x['start']for x in meta['cuts']if x['sid']=='d38')
  for frame,level in [(1,0),(first-1,0),(first,80),(s.frame_end,242)]:
   p.data.energy=level;p.data.keyframe_insert('energy',frame=frame)
 if pl not in ('raid','snow','grove','yard','bank','road','pine','journey','turn','shut'):return
 w=s.world;nt=w.node_tree
 bg=nt.nodes.get('Background')
 if not bg or not bg.inputs[0].is_linked:return
 sky=bg.inputs[0].links[0].from_socket
 N=nt.nodes.new;L=nt.links.new;co=N('ShaderNodeTexCoord')
 nx=N('ShaderNodeTexNoise');nx.inputs['Scale'].default_value=4.7;nx.inputs['Detail'].default_value=6;nx.inputs['Roughness'].default_value=.65
 L(co.outputs['Normal'],nx.inputs['Vector'])
 d=N('ShaderNodeValToRGB');d.color_ramp.elements[0].position=.339;d.color_ramp.elements[0].color=(.073,.098,.156,1)
 d.color_ramp.elements[1].position=.687;d.color_ramp.elements[1].color=(1.,.983,.913,1)
 L(nx.outputs['Fac'],d.inputs[0])
 mix=N('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.67 if pl=='raid'else .564
 L(sky,mix.inputs[1]);L(d.outputs[0],mix.inputs[2]);L(mix.outputs[0],bg.inputs[0])
def textured_ground(s,pl):
 snow=pl in ('snow','shut','pine');wet=pl in ('raid','turn','road','grove')
 for o in list(s.objects):
  if o.type!='MESH'or not o.material_slots or not o.name.startswith(('地形 · 前岸','堤岸','钱塘水波')):continue
  river=o.name.startswith('钱塘')
  # World-space frequencies in metres. The aggregate stays still when the camera changes.
  hue=(.589,.689,.755)if snow else(.049,.127,.143)if river else(.119,.087,.072) if wet else (.138,.101,.072)
  m=stitchmat('积雪' if snow else '钱塘江水' if river else '泥泞的盐碱地'if wet else '近岸砂土'+o.name,hue,.75,.065)
  o.data.materials[0]=m
  nt=m.node_tree;N=nt.nodes.new;L=nt.links.new
  b=nt.nodes.get('Principled BSDF');coords=N('ShaderNodeNewGeometry');p=coords.outputs['Position']
  def noise(n,scale,detail,r=.663):
   q=N('ShaderNodeTexNoise');L(n,q.inputs['Vector']);q.inputs['Scale'].default_value=scale
   q.inputs['Detail'].default_value=detail;q.inputs['Roughness'].default_value=r
   return q
  def curve(x,anchors):
   r=N('ShaderNodeValToRGB');L(x,r.inputs[0]);e=r.color_ramp.elements
   for j,(t,v)in enumerate(anchors):
    p=e[j]if j<2 else e.new(t);p.position=t
    p.color=(*((v,)*3 if isinstance(v,float) else v),1.)
   return r.outputs['Color']
  def bump(x,d,w,n=None):
   b=N('ShaderNodeBump');b.inputs['Strength'].default_value=w;b.inputs['Distance'].default_value=d
   L(x,b.inputs['Height'])
   if n:L(n,b.inputs['Normal'])
   return b.outputs['Normal']
  if river:
   mul=N('ShaderNodeVectorMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=(.81,3.96,1)
   L(p,mul.inputs[0]);r=noise(mul.outputs[0],2.31,3)
   s1=noise(p,.67,3)
   for n,v in [(r,.342),(s1,.151)]:
    n.noise_dimensions='4D'
    for f in [1,s.frame_end]:
     n.inputs['W'].default_value=f*v/24;n.inputs['W'].keyframe_insert('default_value',frame=f)
   normals=bump(r.outputs[0],.038,.271,bump(s1.outputs[0],.134,.316))
   col=curve(s1.outputs[0],[(.286,(.026,.059,.063)),(.715,(.104,.167,.151))])
   b.inputs['Metallic'].default_value=.251;b.inputs['Roughness'].default_value=.219
   b.inputs['IOR'].default_value=1.334
  else:
   large=noise(p,1.178,4);small=noise(p,13.57,4);fine=noise(p,132.81,2)
   xc=N('ShaderNodeMixRGB');xc.inputs[0].default_value=.367
   L(large.outputs[0],xc.inputs[1]);L(small.outputs[0],xc.inputs[2])
   x=xc.outputs[0]
   if snow:
    col=curve(x,[(.283,(.229,.297,.324)),(.703,(.82,.874,.918)),(.49,(.584,.675,.716))])
    rough=curve(x,[(.32,.48),(.64,.835)])
   elif wet:
    col=curve(x,[(.279,(.037,.029,.023)),(.673,(.169,.124,.096)),(.397,(.061,.046,.039)),(.522,(.112,.086,.067))])
    rough=curve(x,[(.355,.147),(.624,.67),(.42,.28),(.481,.52)])
    b.inputs['Coat Weight'].default_value=.367;b.inputs['Coat Roughness'].default_value=.22
   else:
    col=curve(x,[(.28,(.052,.042,.031)),(.691,(.245,.187,.121)),(.478,(.116,.094,.06))])
    rough=curve(x,[(.27,.468),(.745,.92)])
   L(rough,b.inputs['Roughness'])
   normals=bump(small.outputs[0],.009 if snow else .018,.364,bump(fine.outputs[0],.00107,.337 if snow else .521))
  L(col,b.inputs['Base Color']);L(normals,b.inputs['Normal'])

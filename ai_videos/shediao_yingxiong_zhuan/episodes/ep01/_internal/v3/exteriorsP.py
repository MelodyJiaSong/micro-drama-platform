"""第一集 · 雪夜试枪与火场决别。短促的交手、牵引与扶抱以戏中道具和角色的真实位置为基准。"""
def set_cloth(o,m):
 if o.type in ('MESH','CURVE'):
  o.data.materials.clear();o.data.materials.append(m)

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

 cam=s.camera
 for cp in meta['cuts']:
  sid=cp['sid'];fr=cp['start'];to=cp['end'];hands={};prev={};gap=[];changed=set()
  if os.environ.get('QCT') and sid not in os.environ['QCT'].split():continue
  if sid not in set("b01 b02 c27 c28 c29 c30 c31 c32 c33 c40".split()):continue
  s.frame_set((fr+to)//2)
  if sid=='b01':
   hand(3,1,r=.016)
  if sid=='b02':
   hand(3,1,'pulse')
   brass=metal_u('古铜锁',(.278,.122,.041),.327,.654)
   bronze=metal_u('暗色锁眼',(.048,.021,.008),.393,.71)
   lock_body=s.objects['铜锁'];set_cloth(lock_body,brass)
   gripEdge=lock_body.modifiers.new('锁缘','BEVEL');gripEdge.width=.008;gripEdge.segments=4
   for i in range(4):
    v=oval3('平铆',lock_body,(.071*(1 if i%2 else -1),-.035,.023*(1 if i>1 else -1)),(.0051,.0026,.0051),(.391,.147,.019,1),18)
    set_cloth(v,bronze)
   for j in range(2):
    lip=arc1('锁壳錾线',lock_body,[(.087*(2*j-1),-.033,.026),(.081*(2*j-1),-.034,.034),(.016*(2*j-1),-.034,.034),(.004*(2*j-1),-.034,.025)],.0016,bronze)
   # Loose snow on the lock comes away in the direction the fingers brush.
   flakes=[o for o in s.objects if o.name.startswith('积雪')and o.type=='CURVE']
   ice=stitchmat('残雪',(.564,.641,.733),.63,.29);dust=[]
   for j in range(33):
    x=oval3('落下的雪粒',None,(0,0,0),(.0054,.0031,.00371),(.748,.81,.88,1),8)
    set_cloth(x,ice);show(x,fr,to);dust.append(x)
  if pl=='pine'and not s.get('寻人'):
   s['寻人']=1
   # Remove footprints baked into the borrowed geography. The later footsteps have their own timeline.
   old=s.objects.get('雪地足迹')
   if old:old.location.z-=.262
   for o in list(s.objects):
    if o.name.startswith('痕迹'):
     o.scale.x*=.644;o.scale.y*=.695
     o.location.z=-.0055
     o.data=o.data.copy()
     for p in o.data.vertices:
      p.co.x*=.817+.241*math.sin(p.co.y*1117.74+.076*p.index)
    if o.name.startswith(('拖痕','雪印')):
     a=next(row['start']for row in meta['cuts']if row['sid']==('c40'if o.name.startswith('雪印')else 'c33'))
     b=s.frame_end
     for index,z in [(1,-.216),(a-1,-.216),(a,.008),(b,.008)]:insert(o,'delta_location',(0.,0.,z),index)
     if o.name.startswith('拖痕'):o.data.bevel_depth=.0141
    if o.name.startswith('灯笼纸'):
     ms=o.data.materials[0].copy();o.data.materials[0]=ms
     bs=ms.node_tree.nodes.get('Principled BSDF')
     bs.inputs['Emission Color'].default_value=(1,.476,.098,1)
     bs.inputs['Emission Strength'].default_value=2.467
    if o.name.startswith('灯芯反光'):o.data.color=(1,.367,.131);o.data.shadow_soft_size=.18
   # Paper lantern rests beside the man's left cheek and away from the actor's hand.
   for o in s.objects:
    if o.name.startswith('手提灯')and not o.parent:
     o.location=(.385,-.731,.018);o.rotation_euler.z=.246
  if sid in ('c27','c28'):
   lantern=sole('手提灯')
   detach(lantern)
   hand(6,0,r=.013)
  if sid=='c29':hand(6,0,'rest');hand(6,1,'rest')
  if sid=='c30':
   hand(6,1,'pulse');hand(6,0,'rest')
  if sid=='c32':
   for j in (0,1):hand(6,j,r=.012)
   ribbon=[]
   muslin=stitchmat('裂帛 · 本色',(.732,.648,.538),.793,.156)
   for j in (0,1):
    x=add('活布头');show(x,fr,to);ribbon.append(x)
    for i in range(4):
     y=arc1('布缘',x,[(-.012+i*.008,0,0),(-.011+i*.007,.004,.079),(-.012+i*.008,.002,.151)],.0048,muslin)
  if sid=='c40':
   wash=stitchmat('脚边积雪',(.413,.512,.613),.771,.239)
   boot=stitchmat('被踩紧的雪',(.104,.148,.171),.591,.041)
   footprint=add('向村西去');show(footprint,fr,to)
   for j in range(9):
    yaw=.497+.093*math.sin(2.7*j)
    xy=Vec((-1.936-.319*j,-.212-.161*j+.081*math.cos(3.12*j),.01))
    o=add('一脚',None,footprint,xy);o.rotation_euler.z=yaw
    for x,rad in ((-.059,.076),(.073,.046)):
     part=oval3('前后掌',o,(x,0,.003),(rad,.045,.003),(.138,.156,.183,1),15);set_cloth(part,boot)
    for side in (-1,1):
     arc1('踏痕',o,[(-.126,.022*side,.0),(-.056,.056*side,.002),(.017,.033*side,.001),(.089,.042*side,.001),(.11,.017*side,.0)],.011,wash,[.632,1.04,.61,1.129,.857])
  for f in range(fr,to+1):
   s.frame_set(f);t=(f-fr)/(to-fr);sec=(f-fr)/24
   if sid=='b01':
    # Three short knocks, a still pause, then he notices the horizontal bolt.
    pulse=sum(math.exp(-((t-h)/.041)**2)for h in [.119,.278,.447])
    pull=sc(t,.645,.946)
    center=Vec((-3.503+.035*pull,-1.616+.148*pulse-.046*pull,1.378-.212*pull))
    grip(3,1,center,Vec((.32,.04,.93)),.016,away=(.814,-.564,-.015))
    nod(3,.21*pull,.043*math.sin(t*6.3))
    aim((-4.833+.203*t,-2.482-.106*t,1.416),(-3.389,-1.694,1.344-.147*pull),43)
   if sid=='b02':
    press=sc(t,.052,.251);sweep=sc(t,.236,.692);retreat=sc(t,.693,.973)
    touch=Vec((-3.512-.106*sweep,-1.639+.137*press-.175*retreat,1.091+.039*press-.092*retreat))
    palm(3,1,touch,(-.756,.581,-.077),(.157,.023,-.026),-.168)
    for j,x in enumerate(flakes):
     slip=sc(t,.197+.04*j,.463+.084*j)
     insert(x,'delta_location',(-.061*slip,-.049*slip,-.357*slip**2),f)
     if slip>.7:scale(x,.0001,f)
    for j,x in enumerate(dust):
     v=sc(t,.187+.008*j,.616+.008*j)
     p=Vec((-3.511-.0045*j-.049*v,-1.48-.047*v*(1.6+math.sin(3.141*j+.14*j)),1.129+.011*math.sin(j)-.525*v*v))
     insert(x,'location',p,f)
     if v>.88:scale(x,.00001,f)
    aim((-4.115+.083*t,-1.967-.093*t,1.27),(-3.556,-1.471,1.123),61.91+2.9*t)
   if sid in ('c27','c28'):
    if sid=='c28':
     plant(6,2.19*t,.38)
     bpy.context.view_layer.update()
    held=pose(6,0)[1].matrix_world.translation
    close=sid=='c28'
    spread=Vec((.209,-.099,-.304-.077*sc(t,.157,.853))) if not close else Vec((.293,-.143,-.314-.107*sc(t,.061,.516)))
    pt=held+spread
    q0=Quat((0,0,1),.236+math.sin(3.91*sec)*.117)@Quat((0,1,0),.187*math.sin(sec*5.644))
    place(lantern,pt-q0@Vec((0,0,.406)),q0)
    grip(6,0,pt,q0@Vec((1,0,0)),.013)
    if not close:
     forwardHand(6,1,(1.881,.47,.693+.145*sc(t,.17,.846)),(.837,.326,-.264))
     nod(6,.043,-.443*sc(t,.415,.808))
     aim((3.226-.114*t,-2.569,1.486),(1.847,.16,.827),44.7)
    else:aim((-.472+.716*t,-2.291-.349*t,.442),(-.594+.806*t,-1.053,.376-.195*sc(t,.14,.846)),39.1)
   if sid in ('c29','c30'):
    brush=sc(t,.039,.583);flinch=sc(t,.645,.868)
    if sid=='c29':
     palm(6,1,near(6,1,(-.268+.139*brush-.117*flinch,-.202-.129*brush,.568-.186*brush+.145*flinch),.662),(.398,-.901,-.139),(.128,.0,.012),3.126)
     palm(6,0,(-.021,-.206,.476+.086*flinch),(-.167,-.844,-.356),(.093,0,0),1.963)
     nod(6,.067-.183*flinch,-.149*flinch)
     aim((-.953+.216*t,-1.419,.945),(-.175,-.294,.481+.067*flinch),49.2)
    else:
     pulse=sc(t,.119,.393)
     breath=sc(t,.669,.873);back=sc(t,.821,.978)
     face=heads[8].matrix_world@Vec((0,-.121,.032))
     pt=face+Vec((-.015,-.018,.023+.163*(1-pulse)+.066*back))
     palm(6,1,pt,(.009,-.947,-.315),(.153,-.023,-.026),.031)
     palm(6,0,(.084,-.213,.37-.033*pulse+.012*breath),(-.085,-.769,-.486),(.107,.017,.019),-.407)
     nod(8,.018+.023*breath,.081*breath)
     aim((-.941+.133*t,-1.466+.084*t,.631+.033*t),(-.214,-.267,.404),56)
   if sid=='c31':
    aim((-1.007+.119*t,-1.36,1.046),(-.216,.006,.925),55.7)
   if sid=='c32':
    step(6,.047,-.116);lean(6,.125)
    bpy.context.view_layer.update()
    knot=heads[8].parent.matrix_world@Vec((-.159,-.181,.42))
    pull=sc(t,.084,.478);loose=sc(t,.638,.918)
    for j in (0,1):
     handPos=knot+Vec(((1-2*j)*(.049+.107*pull-.097*loose),.023+.082*math.sin(math.pi*pull),.084+.068*pull-.109*loose))
     handPos=near(6,j,handPos,.52)
     ax=handPos-knot
     grip(6,j,handPos,ax,.012,away=(-.111,.77,.073))
     weapon(ribbon[j],knot,ax)
     scale(ribbon[j],1,f);insert(ribbon[j],'scale',(1,1,ax.length/.151),f)
    aim((-.684+.121*t,-1.719,.97),(-.081,-.432,.325),49.2)
   if sid=='c33':
    # H rig solves the rope tips from the body. Keep that transform intact.
    nod(6,-.075,.088*math.sin(sec*2.86))
    aim((-.686-.779*sc(t),-5.346,1.079),(-.317-1.022*sc(t),-.346,.719),37.3)
   if sid=='c40':
    v=sc(t,.027,.959)
    aim((-1.447-1.546*t,-3.983+.914*t,1.041+.291*t),(-2.321-.43*t,-.048-.6*t,.754-.643*v),41.+7*v)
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

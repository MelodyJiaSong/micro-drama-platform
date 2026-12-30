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
 def hunting():
  o=add('携弓',None,heads[3].parent,(0,.219,.181));show(o,fr,to)
  wood=stitchmat('柘木弓',(.173,.058,.017),.50,.098);thread=stitchmat('弓筋',(.31,.173,.074),.54,.096)
  o.rotation_euler.y=.807
  arc1('角弓',o,[(0,-.076,-.679),(.024,.093,-.483),(.008,.14,-.247),(0,.129,0),(.008,.139,.219),(-.011,.081,.475),(0,-.075,.678)],.023,wood,[.28,.756,1,1.1,1,.755,.29])
  arc1('弦',o,[(0,-.074,-.678),(0,-.075,.678)],.00321,thread)
  for z in range(-8,9):
   h=add('弓弣',None,o,(0,.131,.011*z))
   ring1(h,thread,0,.0258,.0036)
  arc1('携弓带',o,[(0,.138,.609),(-.099,-.142,.489),(-.188,-.422,.169),(-.203,-.366,-.117),(-.132,-.178,-.358),(-.051,.125,-.486)],.0134,thread)
 def treasure(o,lid=True):
  gold=metal_u('御库 · 鎏金',(.954,.515,.112),.224,.85)
  inset=metal_u('御库 · 阴刻纹',(.512,.163,.019),.345,.88)
  if lid:
   panel(o,'金壶',gold,[(0.,.0),(.001,.052),(.006,.054),(.011,.047),(.012,.038),(.017,.044),(.026,.059),(.056,.071),(.077,.071),(.109,.06),(.138,.034),(.15,.031),(.16,.038),(.164,.038),(.17,.032),(.179,.019),(.18,.003),(.185,.011),(.191,.012),(.199,.002)])
   arc1('壶嘴',o,[(.051,0,.054),(.087,0,.089),(.095,0,.146),(.127,0,.17)],.014,gold,[1.6,1.09,.719,.756])
   arc1('壶提手',o,[(-.048,0,.058),(-.099,0,.054),(-.118,0,.098),(-.092,0,.136),(-.037,0,.121)],.0082,gold)
   for z,r in ((.024,.057),(.031,.064),(.11,.06),(.125,.046),(.164,.038)):ring1(o,inset,z,r,.00168)
   for i in range(16):
    a=i*math.pi/8
    arc1('金壶菊瓣纹',o,[(r*math.cos(a+alpha),r*math.sin(a+alpha),h)for h,r,alpha in [(.032,.0625,0),(.056,.071,.085),(.077,.071,.108),(.107,.062,0),(.077,.071,-.101),(.056,.071,-.071),(.032,.063,0)]],.00146,gold)
  else:
   panel(o,'金杯',gold,[(0.,0),(.002,.039),(.006,.039),(.016,.019),(.023,.022),(.027,.035),(.046,.054),(.067,.061),(.09,.064),(.092,.063),(.092,.06),(.067,.057),(.048,.049),(.036,.036),(.029,.017),(.027,0)])
   for z,r in ((.038,.046),(.058,.059),(.082,.064)):ring1(o,inset,z,r,.00114)
   for i in range(16):
    a=i*math.tau/16
    arc1('口沿',o,[(.064*math.cos(a+.37*j/5),.064*math.sin(a+.37*j/5),.07-.004*math.cos(math.pi*j/2.5))for j in range(6)],.0019,gold)
 cam=s.camera
 for cp in meta['cuts']:
  sid=cp['sid'];fr=cp['start'];to=cp['end'];hands={};prev={};gap=[];changed=set()
  if os.environ.get('QCT') and sid not in os.environ['QCT'].split():continue
  if sid not in set("a27 a28 a29 a30 a31 a32 a33 a34 a35 a36 a37 a38 a39 a40".split()):continue
  s.frame_set((fr+to)//2)
  if pl=='grove':
   if not s.get('林间处理'):
    s['林间处理']=1
    # Hunters carry one fork at most each. The proprietor keeps two crutches even in the exchange.
    for x in s.objects:
     if x.name.startswith(('木拐','拐柄','金壶','壶嘴')):x.hide_render=True;x.hide_viewport=True
    for x in pose(2,0)[-1].children:
     if x.name.startswith('猎叉'):
      for z in x.children_recursive:z.hide_render=True;z.hide_viewport=True
    traveller=heads[4].parent
    cotton=stitchmat('旧包裹 · 青灰',(.041,.059,.078),.729,.298)
    sack=add('行囊',None,traveller,(-.008,.201,.248));sack.rotation_euler.y=-.316
    m=oval3('包袱',sack,(0.,.043,.023),(.223,.145,.243),(.061,.07,.102,1),19);set_cloth(m,cotton)
    for j in range(14):
     a=j*math.pi/7
     arc1('包袱褶',sack,[(.212*math.cos(a),.042+.134*math.sin(a),-.079),(.218*math.cos(a),.04+.143*math.sin(a),.034),(.163*math.cos(a),.054+.106*math.sin(a),.19),(.046*math.cos(a),.062+.038*math.sin(a),.265)],.0073,cotton,[.35,1,.96,.48])
    for i in (-1,1):
     arc1('包袱结',sack,[(.026*i,.053,.242),(.051*i,.061,.311),(.096*i,.064,.333),(.073*i,.062,.266),(.026*i,.054,.242)],.0217,cotton)
    arc1('褡裢',traveller,[(-.148,.197,.268),(-.15,.024,.467),(-.114,-.11,.461),(.074,-.172,.302),(.178,-.083,.178),(.148,.204,.145)],.0293,cotton)
    # A bow hangs on Yang's back throughout. Keep it across cuts and let it turn with the torso.
    hunting()
    for x in heads[3].parent.children:
     if x.name.startswith('携弓'):
      x.animation_data_clear()
      stop=next(z['end']for z in meta['cuts']if z['sid']=='a34')
      show(x,1,stop);x.scale=(1.,1.,1.)
      # He has put his hunting tackle down before accepting the vessel with both hands.
      ground=add('放低的弓',None,None,(-1.061,-1.134,.171));show(ground,stop+1,s.frame_end)
      ground.rotation_euler=(1.511,0,1.106);copyStatic(x,ground)
    if any(x.name.startswith('铁八卦')for x in s.objects):
     for x in s.objects:
      if x.name.startswith('铁八卦'):x.hide_render=True;x.hide_viewport=True
    sedge=stitchmat('蒲草 · 边缘',(.094,.102,.026),.816,.142)
    rng=np.random.default_rng(231)
    # A shallow mound, not an opaque cut-out, for the brothers to crouch behind.
    for row in range(3):
     seed=add('林缘藏处',None,None,(-1.238-.122*row,-1.066+.147*row,.01))
     initial=meta['cuts'][0]['start'];endrow=next(z['end']for z in meta['cuts']if z['sid']=='a34')
     show(seed,initial,endrow)
     for j in range(117):
      dx=rng.uniform(-.43,.44);dy=rng.uniform(-.72,.814);z=rng.uniform(.26,.59)
      ox=rng.uniform(-.23,.243);oy=rng.uniform(-.31,.311)
      arc1('草叶',seed,[(dx,dy,0),(dx+.46*ox,dy+.45*oy,z*.71),(dx+ox,dy+oy,z)],.0109,sedge,[1,.764,.082])
   fighting=sid in ('a29','a30','a31','a32')
   hiding=sid<='a34';trade=sid in ('a36','a37','a38','a39')
   if sid>='a29':
    sticks={}
    for j in (0,1):
     rod0=add('曲三 · 木拐');sticks[j]=rod0;show(rod0,fr,to)
     elm=stitchmat('铁木',(.059,.022,.011),.422,.18)
     ferrule=metal_u('拐头 · 铜',(.361,.174,.07),.458,.771)
     gripMat=stitchmat('布缠',(.091,.072,.049),.672,.209)
     panel(rod0,'拐身',elm,[(-.867,0),(-.864,.021),(-.758,.021),(-.416,.024),(-.134,.029),(.081,.031),(.084,.023),(.14,.027),(.207,.021)])
     ring1(rod0,ferrule,-.846,.022,.0049)
     arc1('横把',rod0,[(0,-.136,.216),(.024,-.052,.187),(.017,.067,.188),(-.003,.143,.211)],.031,elm,[.81,1.046,1.074,.92])
     for m in range(-5,5):ring1(rod0,gripMat,-.118+.008*m,.028,.0061)
     for z in (-.826,.157):ring1(rod0,ferrule,z,.024,.003)
     if (fighting and sid!='a32')or(sid=='a32'and j==1):hand(4,j,r=.029)
   if sid=='a32':
    disc=add('飞盘 · 八卦');show(disc,fr,to)
    iron=metal_u('冷铁',(.117,.15,.198),.316,.845)
    redcopper=metal_u('嵌铜',(.297,.142,.047),.361,.67)
    vv=[];ff0=[]
    for r,z in [(0.,-.017),(.125,-.016),(.151,-.005),(.158,.0),(.151,.006),(.125,.017),(.0,.017)]:
     for a in range(8):vv.append((math.cos(a*.785398)*r,math.sin(a*.785398)*r,z))
    for j in range(48):m=j+1 if j%8!=7 else j-7;ff0.append((j,m,m+8,j+8))
    me=bpy.data.meshes.new('铁八卦形');me.from_pydata(vv,[],ff0);me.materials.append(iron);add('铁八卦',me,disc)
    for a in (-1,1):
     for d0 in (.025,.058,.125):ring1(disc,redcopper,a*.017,d0,.00262)
    hand(4,0,'take')
   if trade:
    pot=add('盗来的金壶');goblet=add('盗来的金杯')
    for o,flag in ((pot,True),(goblet,False)):
     show(o,fr,to);treasure(o,flag)
    for j in [0,1]:hand(4,j,'take')
    if sid=='a39':
     for j in [0,1]:hand(3,j,'take')
     hand(2,1,'take')
  for f in range(fr,to+1):
   s.frame_set(f);t=(f-fr)/(to-fr);sec=(f-fr)/24
   if pl=='grove':
    if hiding:
     for k in (2,3):
      root=heads[k].parent.parent
      duck=(.63+.37*sc(t,.164,.481))if sid=='a28' else .625 if sid=='a27'else 1-sc(t,.59,.98)if sid=='a34'else 1.
      step(k,-.174*duck-(.639 if fighting else .0),-.042*duck-(1.035 if fighting else .0),-.423*duck)
      lean(k,(.293 if sid!='a27'or k==2 else -.166)*duck,-.137*duck)
      nod(k,-.177*duck+.056*math.sin(sec*2.44+k),(-.448 if k==3 else .209)*sc(t,.26,.57)if sid in ('a27','a33')else .052*math.sin(2.143*sec+k))
      for j,thigh in enumerate(sorted([o for o in root.children if o.name.startswith('膝上')],key=lambda x:-x.location.x)):
       insert(thigh,'rotation_euler',(-1.476*duck if j else -.094,.225*(2*j-1)*duck,0),f)
       insert(sub(thigh,'胫'),'rotation_euler',(1.471*duck if j else 1.646*duck,0,.018),f)
     if sid=='a27':
      pat=math.sin(math.pi*sc(t,.258,.712))
      forwardHand(3,0,(-1.551-.21*pat,-1.064+.176*pat,.813+.069*pat),(-.091,.978,-.23))
      forwardHand(3,1,(-1.348,-1.11,.688),(.89,-.17,-.43))
      aim((-1.137+.237*t,-3.49+.285*t,.854),(-1.997,-.644,.857),42)
     if sid=='a28':
      v=sc(t,.07,.437)
      aim((.372-.176*t,-2.242,.976-.19*v),(-2.006,-.53,1.059-.169*v),43)
     if sid=='a33':
      aim((-.333-.143*t,-2.392,.932),(-2.112,-.584,.985),45)
    if fighting:
     bast=heads[4].parent.parent
     if sid=='a29':
      v=sc(t,.038,.719);arrive=sc(t,.482,.927)
      posQ=Vec((.04+.883*(1-v),.31+.755*(1-v),.046*math.sin(t*math.pi*4)**2*(1-arrive)))
      yaw=-.771+2.218*arrive
      insert(bast,'location',posQ,f);insert(bast,'rotation_euler',(0,0,yaw),f)
      lean(4,.084+.053*math.sin(t*4*math.pi),.153*arrive);nod(4,.061,-.254*arrive)
      for j,th in enumerate(sorted([o for o in bast.children if o.name.startswith('膝上')],key=lambda x:-x.location.x)):
       insert(th,'rotation_euler',(.102+.074*(1-v),.048*(2*j-1),0),f)
       insert(sub(th,'胫'),'rotation_euler',(.106+.039*j,0,0),f)
      aim((.05+.504*t,-5.084+.271*t,1.679),(.697,.787,1.053),32.4+2.4*t)
     elif sid=='a30':
      pop=sc(t,.049,.263);strike=sc(t,.188,.44);fall=sc(t,.441,.867);pull=sc(t,.581,.914)
      yaw=1.448+.326*strike+.688*pull
      posQ=Vec((.04+.384*pop-.164*pull,.31+.017*strike,.169*math.sin(pop*math.pi)))
      insert(bast,'location',posQ,f);insert(bast,'rotation_euler',(0.,0.,yaw),f)
      lean(4,-.058+.182*strike-.094*pull,-.047-.196*pull);nod(4,.118*pull,-.258*pull)
      target=heads[10].parent.parent
      insert(target,'location',(1.723-.473*pop+.479*fall,.34,.183*fall),f)
      insert(target,'rotation_euler',(-1.553*fall,0,-1.309),f)
      change(heads[10].parent,'delta_rotation_euler',(.183*math.sin(math.pi*pop),-.218*math.sin(math.pi*fall),0))
      aim((.573+.631*strike,-3.179-.139*pop,1.224),(.852+.337*strike,.301,1.017-.164*fall),36)
     elif sid=='a31':
      shift=sc(t,.046,.363);strike=sc(t,.22,.55);pull=sc(t,.526,.987)
      posQ=Vec((.259-.069*shift-.146*pull,.326+.286*shift-.269*pull,.024*math.sin(math.pi*shift)))
      yaw=2.418+.946*strike-1.37*pull
      insert(bast,'location',posQ,f);insert(bast,'rotation_euler',(0,0,yaw),f)
      lean(4,.198*shift-.233*strike,.206-.512*shift)
      target=heads[11].parent.parent
      insert(target,'location',(.601+.154*math.sin(math.pi*pull),1.97-.512*shift+.512*pull,.18*pull),f)
      insert(target,'rotation_euler',(-1.553*pull,0,.087+.189*math.sin(math.pi*shift)),f)
      aim((3.193+.12*t,.113-.411*t,1.524),(.346,1.015,1.09-.214*pull),35)
     else:
      aimTurn=sc(t,.015,.287);release=sc(t,.264,.475)
      posQ=Vec((.04,.31,0))
      yaw=2.006+.342*aimTurn-.47*release
      insert(bast,'rotation_euler',(0,0,yaw),f)
      lean(4,.092*release,.271*aimTurn-.519*release)
      dist=sc(t,.076,.642);impact=sc(t,.55,.896);slump=sc(t,.599,.943)
      course=Vec((.833,.554,0));victim=Vec((2.173,1.501,.0))+course*(.605*dist+.143*slump)+Vec((0,0,.177*slump+.033*math.sin(14*sec)**2*(1-impact)))
      victimRig=heads[12].parent.parent
      insert(victimRig,'location',victim,f);insert(victimRig,'rotation_euler',(1.538*slump,0,2.17+.146*impact),f)
      for j,leg in enumerate([x for x in victimRig.children if x.name.startswith('膝上')]):
       v=math.sin(sec*15+j*math.pi)*(1-slump)
       insert(leg,'rotation_euler',(.449*v,.088*(1-2*j),.06),f)
       insert(sub(leg,'胫'),'rotation_euler',(.088+.671*max(0,v),0,0),f)
      fly=sc(t,.342,.557)
      dst=victim-course*.157+Vec((0,0,1.272))
      initial=Vec((.622-.126*(1-aimTurn),.454+.192*aimTurn,1.214+.144*math.sin(math.pi*aimTurn)))
      hit=initial.lerp(dst,fly)
      hit.z+=.098*math.sin(math.pi*fly)
      hit=hit.lerp(Vec((2.641,1.843,.024)),impact)
      qSpin=Quat((1,0,0),(.263+.816*math.sin(math.pi*fly))*(1-impact))@Quat((0,0,1),32.335*fly+12.5*impact)
      place(disc,hit,qSpin)
      track=sc(t,.248,.73)
      aim((3.793+.814*track,-2.757+.856*track,1.384),(.902+1.816*track,.831+.911*track,1.116-.364*impact),35.1)
     bpy.context.view_layer.update()
     for j,x in sticks.items():
      h=pose(4,j)[1].matrix_world.translation
      side=1-2*j
      lift=.109*max(0,math.sin(t*math.pi*4+j*math.pi))*(1-arrive) if sid=='a29'else 0
      ax=Vec((.034*side,.137,1.)).normalized()
      anchor=h+Quat((0,0,1),yaw)@Vec((.117*side,-.204,.0));anchor.z=.872+lift
      if sid=='a30'and j==0:
       punch=strike-pull
       v0=Vec((.082,.355,-1.));v0=v0.lerp(Vec((1.141,.241,.027)),punch)
       ax=-v0.normalized()
       anchor=anchor.lerp(near(4,0,(.675,.255,1.212),.53),punch)
      if sid=='a31'and j==1:
       hit=sc(t,.127,.461)-sc(t,.548,.896)
       ax=Vec((.147+.11*hit,-.871*hit,1-hit*1.163)).normalized()
       anchor=anchor.lerp(near(4,1,(.493,.977,1.113),.487),hit)
      if sid=='a32'and j==0:
       anchor=h+Vec((.03,-.116,-.451));anchor.z=.843
       weapon(x,anchor,Vec((.211,-.056,1.)))
       wrist=initial-Vec((.041,-.037,.014))
       palm(4,0,near(4,0,wrist,.636),(.727,.527,.065),(.078,0,.02))
      else:
       anchor=near(4,j,anchor,.572)
       weapon(x,anchor,ax)
       grip(4,j,anchor,ax,.029)
    if sid>='a33':
     for j,x in sticks.items():
      k=4;sh=pose(k,j)[1].matrix_world.translation
      axis=Vec((-.136,.163*(1-2*j),1.)).normalized()
      foothold=Vec((sh.x+.047,sh.y+.042*(1-2*j),.844))
      weapon(x,foothold,axis)
    if trade:
     # The cup travels to Guo, the flagon to Yang. Keep them in the same hands across the next cut.
     approach=sc(t,.031,.656)if sid=='a36'else 1.
     threat=sc(t,.43,.762)if sid=='a38'else (1. if sid=='a39'else 0.)
     receipt=sc(t,.426,.81)if sid=='a39'else 0.
     retract=sc(t,.368,.707)if sid=='a39'else 0.
     low=.013*math.sin(2.63*sec)
     vp=Vec((.105,-.259,.948)).lerp(Vec((-.122,-.408,1.082+low)),approach)
     vc=Vec((-.059,.014,.973)).lerp(Vec((-.356,-.045,1.134+.011*math.cos(2.73*sec))),approach)
     vp+=Vec((-.031,-.067,.044))*threat;vc+=Vec((-.143,.026,.021))*threat
     vp=vp.lerp(Vec((-.297,-.729,1.045)),receipt)
     vc=vc.lerp(Vec((-.741,-.117,.993)),receipt)
     place(pot,vp,Quat((0,0,1),-2.589+.114*receipt))
     place(goblet,vc,Quat((0,0,1),-.172+.131*receipt))
     p1=vp+Vec((.013,.016,-.019));c1=vc+Vec((.014,.004,-.021))
     p1=p1.lerp(Vec((.294,-.297,.86)),retract);c1=c1.lerp(Vec((.077,.168,.866)),retract)
     palm(4,0,near(4,0,p1,.665),(-.841,-.51,-.121),(.083,0,0.))
     palm(4,1,near(4,1,c1,.673),(-.99,-.079,-.127),(.093,.0,.0))
     if sid=='a36':aim((-.764,.905,1.676),(-.179,-.247,1.148),45.5)
     if sid=='a38':aim((-.755,1.761,1.544),(-.067,-.175,1.383),46.1)
     if sid=='a39':
      grasp=sc(t,.064,.368)
      for j in (0,1):
       vr=Vec((-.454+.113*j,-.717-.15*j,.883+.063*j))
       target=vr.lerp(vp+Vec((-.055+.077*j,-.024-.044*j,.039+.03*j)),grasp)
       palm(3,j,near(3,j,target,.688),(.683,.687,.026)if j==0 else(.097,.84,.158),(.11,0,.042),.667 if not j else -.815)
      vr=Vec((-.751,-.219,.964))
      palm(2,1,near(2,1,vr.lerp(vc+Vec((-.052,-.015,.024)),grasp),.664),(.922,.189,.123),(.092,0.,.023),.766)
      aim((-.617+.465*t,1.267+.109*t,1.967-.196*t),(-.334-.163*receipt,-.381,1.139+.143*retract),42.)
     if sid=='a37':nod(2,.116,.122*math.sin(sec*4.113))
    if sid=='a40':
     v=sc(t,.043,.496)
     nod(4,-.346*v,-.191*v)
     aim((-.898-.083*t,-.917+.116*t,1.465+.068*t),(.179,-.073,1.524),56.5)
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

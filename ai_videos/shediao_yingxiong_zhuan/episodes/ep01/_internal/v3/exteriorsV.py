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
  if sid not in set("a01 a02 a03 a04 a05 a06 a07 a08 a09 a22 a24 a25 a26 a41".split()):continue
  s.frame_set((fr+to)//2)
  if sid in ('a01','a02','a03','a04'):
   wrist=pose(1,1)[-1]
   for q in wrist.children:
    if q.name.startswith('梨花板'):hideBetween(q,fr,to)
   hand(1,1,r=.027)
   clack=add('梨花板 · 说书');show(clack,fr,to)
   wood=stitchmat('梨花木',(.192,.064,.017),.476,.258);cord=stitchmat('梨花板 · 布绳',(.262,.035,.015),.671,.121)
   for j in range(2):
    ob=add('两片响板',None,clack)
    panel(ob,'梨木板',wood,[(-.135,.019),(-.129,.022),(.133,.022),(.141,.017)])
    ob.scale=(.517,1.47,1);ob.location.x=.013*(1-2*j)
    ring1(ob,cord,-.092,.0223,.0017)
   arc1('系绳',clack,[(-.023,.01,-.083),(.012,.058,-.146),(.025,-.054,-.147),(.016,-.024,-.091)],.00245,cord)
   top=next(x for x in clack.children if x.name.startswith('两片'))
  if sid=='a01':
   for j in pose(1,0)[-1].children:
    if j.name.startswith('鼓槌'):j.hide_render=True;j.hide_viewport=True
   craft=s.objects['水上 · 船舷桅帆']
   lastStand=next(x['end']for x in meta['cuts']if x['sid']=='a04')
   # Wood blocks made as physical supports from the base poses. The two hunters listen standing.
   bench=stitchmat('江边 · 榆木',(.124,.053,.027),.574,.296)
   for k,drop in ((14,.389),(15,.257),(16,.37)):
    root=heads[k].parent.parent
    s.frame_set(fr)
    stool=add('码头歇脚凳',None,None,tuple(root.location));stool.rotation_euler.z=root.rotation_euler.z;show(stool,fr,lastStand)
    size=(.68 if k==15 else .95 if k==16 else 1)
    h=(.89*size-drop)-.093*size
    panel(stool,'木凳',bench,[(h-.052,.167*size),(h-.046,.185*size),(h,.185*size),(h+.006,.183*size),(h+.007,0)])
    for j in range(3):
     a=j*math.tau/3
     arc1('凳腿',stool,[(.154*size*math.cos(a),.154*size*math.sin(a),.001),(.108*size*math.cos(a),.108*size*math.sin(a),h-.03)],.024,bench)
  if sid=='a05':
   bag=s.objects['钱袋'];cash=s.objects['赏钱']
  if sid in ('a06','a07','a08','a09'):
   oldBag=s.objects['钱袋']
   money=newcopy(oldBag,'收进来的赏钱')
   hand(1,0,'take')
   # Rest the boards parallel and keep the knot separate from the fingers.
   for o in pose(1,1)[-1].children:
    if o.name.startswith('梨花板'):
     ob=o.data.copy();o.data=ob
     wood=stitchmat('梨木响板',(.192,.064,.017),.476,.258);set_cloth(o,wood)
     m=o.modifiers.new('圆边','BEVEL');m.width=.0071;m.segments=3
  if sid=='a22':
   basket=add('竹篮');show(basket,fr,to)
   wood=stitchmat('篾片',(.271,.127,.046),.654,.201)
   for j in range(18):
    ring1(basket,wood,.008*j,.126+.042*j/18,.00466)
   for v in range(22):
    a=v*math.tau/22
    arc1('篮经',basket,[((.129+.042*j/9)*math.cos(a),(.129+.042*j/9)*math.sin(a),.0153*j)for j in range(10)],.00469,wood)
   for j in range(6):
    arc1('菜篮提手',basket,[(.172*math.cos(i*math.pi/12),.005*(j-2),.119+.187*math.sin(i*math.pi/12))for i in range(13)],.0056,wood)
   panel(basket,'竹篮底',wood,[(0,0),(.001,.126),(.007,.127),(.007,0)])
   for j in range(12):
    oval3('鸡蛋',basket,(.036*(j//4-1),.042*(j%4-1.5),.044+.022*math.cos(j*2)),(.026,.027,.034),(.74,.548,.312,1),15)
   hand(2,1,r=.016)
   hand(5,0,'rest');hand(5,1,'rest')
  if sid in ('a24','a25'):
   hen=sole('受伤的小鸡')
   hand(6,0,'take');hand(6,1,'take')
   if sid=='a25':hand(3,1,'pulse')
   headC=add('小鸡 · 仰头',None,hen,(-.077,0,.087))
   white=stitchmat('护翼的旧棉布',(.622,.539,.417),.868,.113)
   for o in list(hen.children):
    if o.name.startswith(('鸡冠','鸡头','鸡眼','鸡喙')):
     o.parent=headC;o.location-=headC.location
   for i in range(3):
    arc1('布结收口',hen,[(-.056+i*.009,-.068,.016),(-.019+i*.011,-.095,-.007),(.008+i*.009,-.099,-.034),(.031+i*.008,-.098,-.062),(.031,-.037,-.092)],.00746,white)
   for j in range(2):
    arc1('布结',hen,[(-.046,-.082,.003),(-.048+.035*(2*j-1),-.091,.013+.019*j),(-.063+.025*(2*j-1),-.097,.034),(-.046,-.083,.003)],.0063,white)
  if sid=='a26':hunting()
  if sid=='a41':
   handle=sole('金器')
   for o in handle.children_recursive:o.hide_render=True;o.hide_viewport=True
   for j in range(2):
    container=add('封存',None,handle,(.18*j,0,0))
    treasure(container,j==0)
   sand=stitchmat('后院土 · 新翻',(.061,.026,.013),.89,.21)
   nt=sand.node_tree;b=nt.nodes.get('Principled BSDF')
   xyz=nt.nodes.new('ShaderNodeTexCoord');T=nt.nodes.new('ShaderNodeTexNoise');T.inputs['Scale'].default_value=108.;T.inputs['Detail'].default_value=6;T.inputs['Roughness'].default_value=.694
   nt.links.new(xyz.outputs['Object'],T.inputs[0]);C=nt.nodes.new('ShaderNodeValToRGB')
   C.color_ramp.elements[0].position=.278;C.color_ramp.elements[0].color=(.006,.002,.001,1)
   C.color_ramp.elements[1].position=.703;C.color_ramp.elements[1].color=(.169,.09,.041,1)
   nt.links.new(T.outputs[0],C.inputs[0]);nt.links.new(C.outputs[0],b.inputs[0])
   rough=nt.nodes.new('ShaderNodeBump');rough.inputs['Strength'].default_value=.757;rough.inputs['Distance'].default_value=.021
   nt.links.new(T.outputs[0],rough.inputs['Height']);nt.links.new(rough.outputs[0],b.inputs['Normal'])
   def crag(node):
    node.data=node.data.copy()
    for u in node.data.vertices:
     p=u.co
     p.x*=rng.uniform(.803,1.16)
     p.y*=rng.uniform(.74,1.18)
     p.z*=rng.uniform(.643,1.094)
    node.data.update();set_cloth(node,sand)
   dirt=[]
   rng=np.random.default_rng(52)
   for node in asset('浮土','MESH'):
    crag(node);node.delta_scale=(.623,.63,.48);node.delta_location.z=-.028
   # Loose ochre accumulates into a continuous bank with irregular ledges, never smooth clay balls.
   darksand=stitchmat('黑土',(.049,.026,.012),.873,.384)
   var=stitchmat('碎石',(.21,.124,.073),.73,.072)
   pile=add('翻出的细沙');show(pile,fr,to);pile.location=(-.042,-2.329,-.017)
   verts=[];fac=[];choice=[];sideN=83
   for i in range(sideN):
    for j in range(sideN):
     x=(i/(sideN-1)-.5)*.884;y=(j/(sideN-1)-.5)*.636
     x+=rng.uniform(-.004,.004);y+=rng.uniform(-.004,.004)
     r=(x/.351)**2+(y/.267)**2
     z=.257*max(0,1-r*.66)**2+.023*math.sin(x*51.8+3.01*math.sin(y*59.77))*math.sin(y*52.624)+rng.uniform(-.014,.014)
     if r>1.33:z-=.085*(r-1.33)
     verts.append((x,y,z))
     if i and j:
      h=i*sideN+j
      fac+=[(h-sideN-1,h-1,h),(h-sideN-1,h,h-sideN)]
      choice+=rng.choice([0,1,2],size=2,p=[.91,.072,.018]).tolist()
   m=bpy.data.meshes.new('粗砂覆盖层');m.from_pydata(verts,[],fac)
   for material in (sand,darksand,var):m.materials.append(material)
   m.polygons.foreach_set('material_index',choice)
   add('壤土',m,pile)
   for j in range(116):
    shift=rng.uniform(-.123,.111);side=-1 if j%2==0 else 1
    dust=add('泥团');show(dust,fr,to)
    rk=rng.uniform(.011,.036)
    start=Vec((side*rng.uniform(.213,.296),-2.321+shift,.028))
    dest=Vec((-.059+rng.uniform(-.177,.167),-2.307+shift,.063+.143*math.exp(-j*.029)*(1-abs(shift)*2.75)))
    for m in range(2):
     node=oval3('浮土细块',dust,(.025*m,.031*math.cos(m+j),.011*m),(1.29*rk,rk,.82*rk),(.09,.04,.013,1),8)
     crag(node)
    dirt.append((dust,start,dest,rng.uniform(.39,.839)))
  for f in range(fr,to+1):
   s.frame_set(f);t=(f-fr)/(to-fr);sec=(f-fr)/24
   if sid.startswith('a0'):
    craft=s.objects['水上 · 船舷桅帆'];change(craft,'delta_location',(-5.6+f*.00847,0,.051*math.sin(f*.083)))
    for j in pose(1,0)[-1].children:
     if j.name.startswith('鼓槌'):j.hide_render=True;j.hide_viewport=True
   if sid in ('a01','a02','a03','a04'):
    for k,drop in ((14,.389),(15,.257),(16,.37)):
     r=heads[k].parent.parent
     step(k,0,0,-drop)
     lean(k,.089+.031*math.sin(sec*1.48+k),0.,.011*k/16)
     nod(k,-.139,.099*math.sin(2.41*sec+k))
     for j,l in enumerate(sorted([x for x in r.children if x.name.startswith('膝上')],key=lambda q:-q.location.x)):
      insert(l,'rotation_euler',(-1.543+.021*j,.095*(2*j-1),0),f)
      insert(sub(l,'胫'),'rotation_euler',(1.539-.116*j,0,0),f)
      b,a,e,w=pose(k,j)
      insert(a,'rotation_euler',(-.426+.04*math.sin(k+sec*2.7),.22*(2*j-1),0),f)
      insert(e,'rotation_euler',(-.755,0,0),f)
    if sid=='a01':
     v=sc(t)
     aim((1.677-2.52*t,-7.29+.738*t,2.889-.409*v),(.127-t*.106,.522,1.223-.14*t),31.4+.431*t)
     hold=sc(t,.51,.728)
    elif sid=='a02':
     hold=1-sc(t,.58,.728)
     nod(1,-.061+.146*sc(t,.575,.736)-.141*sc(t,.782,.976),-.36+.57*sc(t,.035,.477)-.213*sc(t,.7,.964))
     aim((.31-.162*t,-1.52+.111*t,1.462),(-.055,.32,1.368),54)
    elif sid=='a03':
     hold=0
     v=sc(t,.067,.421)-sc(t,.717,.962);reply=sc(t,.167,.518)-sc(t,.64,.944)
     nod(3,.048,.072+.533*v)
     lean(3,0,.388*v)
     nod(2,.171,-.328*reply-.066)
     lean(2,.018,-.123*reply)
     aim((.054-.21*t,.017-.101*t,1.559),(-.705,-1.036,1.506),29.4)
    else:
     hold=0
     nod(1,.11*sc(t,.67,.958),.323-.736*sc(t,.074,.791))
     aim((.889-.15*t,-1.825+.118*t,1.585),(-.038,.464,1.393),64.4)
    hover=.013*math.sin(sec*2.097)
    pos=Vec((-.284+.031*hold,.029+.049*hold,.958+.437*hold+hover))
    ax=Vec((-.237+.198*hold,.105,1)).normalized()
    grip(1,1,pos,ax,.027,roll=.076)
    weapon(clack,pos,ax,.56)
    insert(top,'rotation_euler',(0,.49*hold if sid=='a02'else .121*hold,0),f)
    if sid=='a02':
     forwardHand(1,0,(.097,.129,1.167+.08*hold),(-.789,-.329,.064))
   if sid=='a05':
    g=bag.matrix_world.translation
    p=g+Vec((.004,.0,.106))
    v=sc(t,.028,.592)
    aim((.159-.214*v,-1.487+.086*v,1.684+.124*v),p+(Vec((.042,-.017,.011))*(1-v)),56.5+3*v)
   if sid in ('a06','a07','a08','a09'):
    v=sc(t,.037,.541)-.77*sc(t,.583,.946) if sid=='a08'else sc(t,.554,.973)*.33 if sid=='a07'else .114
    x=Vec((.18-.097*v,-.204-.058*v,1.013+.177*v))
    place(money,x,Quat((0,0,1),-.237)@Quat((1,0,0),.095+.076*v))
    palm(1,0,x,(.018,-.91,.236),(.104,0,.023),-.03)
    if sid=='a08':
     nod(1,.321*sc(t,0,.266)-.332*sc(t,.397,.724),.153*math.sin(t*6.7))
     aim((-.26+.125*t,-1.897,1.535),(.223,.024,1.346),51.)
    if sid=='a06':
     step(3,-.11,-.367*sc(t,.427,.896))
     nod(1,-.098*sc(t,.138,.459),-.169)
    if sid=='a09':
     forwardHand(2,1,(-.827,-.291,1.137+.124*math.sin(3.265*t)),(-.89,.34,.071))
     nod(1,.142*math.sin(4.329*t),-.273*sc(t,.496,.952))
   if sid=='a22':
    lift=sc(t,.078,.476);take=sc(t,.462,.826)
    v=Vec((-1.202-.181*take,-2.455+.017*take,.962-.086*lift+.118*take))
    place(basket,v+Vec((0,0,-.306)),Quat((0,0,1),.067-.323*take))
    grip(2,1,v+Vec((.022,.0,0)),Vec((1,.067-.323*take,.021)),.016)
    for j in range(2):
     direction=Vec((-.843,-.164,-.415));pos=Vec((-1.051+.183*take,-2.471-.131*j,.883+.218*take))
     palm(5,j,near(5,j,pos,.573),direction,roll=-.58+.82*j)
    nod(2,.24-.369*sc(t,.339,.581),-.338*sc(t,.44,.531))
    aim((-.864-.47*t,-4.625-.153*t,1.506),(-1.216,-2.212,1.038+.123*t),37.5+2*t)
   if sid in ('a24','a25'):
    first=sid=='a24';present=sc(t,.017,.429)if first else 1-sc(t,.429,.654)
    nest=.057*present
    bob=.012*math.sin(4.39*sec)
    change(hen,'delta_location',(0,-.017*present,nest+bob))
    change(hen,'delta_rotation_euler',(-.071,.078-.121*present,.053*math.sin(sec*4.37)))
    change(headC,'delta_rotation_euler',(.1*math.cos(2.4*sec),-.072+.158*math.sin(sec*3.717),.39*math.cos(sec*4.74)))
    nod(6,.084+.248*(1-present),-.252*present)
    if not first:
     stretch=sc(t,.054,.374)-sc(t,.495,.747)
     step(3,-.172-.143*stretch,-.06-.109*stretch)
     lean(3,.112+.114*stretch,-.233*stretch)
     nod(3,.146+.077*stretch,-.254)
    bpy.context.view_layer.update()
    p=hen.matrix_world
    for j in range(2):
     pt=p@Vec(((.061 if j==0 else -.065),.024,-.079))
     dv=p.to_quaternion()@Vec((-.22+.44*j,-.89,.052))
     palm(6,j,pt,dv,(.103,0.,.021),.226*(1-2*j))
    if first:aim((-.483+.149*t,-3.493+.153*t,1.469-.044*t),(.239,-2.007,1.219+.034*t),54.5+.766*t)
    else:
     forwardHand(3,0,(1.226-.167*stretch,-2.186,.872),(.217,-.383,-.83))
     pt=headC.matrix_world@Vec((.026,-.024,.069))
     wrist=pose(3,1)[1].matrix_world.translation
     target=Vec((.563,-1.973,1.134)).lerp(pt,stretch)
     raw=Vec((-.911,-.227,-.142))
     qx=Quat((1,0,0),0)
     palm(3,1,near(3,1,target,.719),raw,(.16,.022,-.022),.01)
     aim((.072+.097*t,-4.346,1.496),(.605,-1.993,1.272),50)
   if sid=='a26':
    forwardHand(2,0,(-1.591,-2.244,.876+.159*sc(t,.142,.64)),(.261,-.11,-.873))
    nod(3,-.037,.74*sc(t,.042,.73))
   if sid=='a41':
    fill=sc(t,.305,.861)
    insert(pile,'scale',(1,1,.023+fill),f)
    insert(handle,'delta_location',(0,0,-.035*fill),f)
    for j,(dust,start,dest,tau)in enumerate(dirt):
     rise=sc(t,tau-.174,tau+.089)
     x=start.lerp(dest,rise);x.z+=.104*math.sin(math.pi*rise)
     insert(dust,'location',x,f)
     insert(dust,'rotation_euler',(.272*rise,.16*j*rise,1.47*j),f)
    v=sc(t,.63,.974)
    aim((.078+.314*t,-3.327-.809*v,.485+.68*v),(-.075,-2.297,.163+.359*v),43.76-6*v)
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

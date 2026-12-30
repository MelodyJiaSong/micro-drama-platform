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
 if pl=='road':
  for o in heads[3].parent.children:
   if o.name.startswith('貂领'):
    o.location.z-=.027;o.scale.z*=.786;o.scale.y*=.867
  # 水柳仅修剪挡在夫妻脸之间的三条前垂，保留两人身后枝条与树干。
  for a in range(156,159):
   o=s.objects['柳丝.%03d'%a]
   if o.type=='MESH':
    # 末端收回至本枝。按世界坐标提高最低点，每个对象各自保留顶端。
    w=o.matrix_world.copy();inv=w.inverted_safe()
    z=max((w@v.co).z for v in o.data.vertices)
    o.data=o.data.copy()
    for vertex in o.data.vertices:
     pt=w@vertex.co;pt.z=z-.29*(z-pt.z);vertex.co=inv@pt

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
   riding_leg(k,h,yaw,keys[0]!=k)
   change(heads[k].parent,'delta_rotation_euler',(weight*.035*math.sin(2*math.pi*cycle+1),weight*.022*math.cos(2*math.pi*cycle),0.))
  if track:
   insert(cam,'location',cam.location+Vec((delta.x*track,delta.y*track,-.071*weight)),f)
  return new
 def reins(h,k,j):
  goal=h.matrix_world@Vec(((1-2*j)*.118,-.476,1.75))
  d=h.matrix_world.to_quaternion()@Vec(((1-2*j)*-.13,-.9,.155))
  grip(k,j,goal,d,.009,away=(0,.484,1),extra=.085)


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

 cam=s.camera
 for cp in meta['cuts']:
  sid=cp['sid'];fr=cp['start'];to=cp['end'];hands={};prev={};gap=[];changed=set()
  if os.environ.get('QCT') and sid not in os.environ['QCT'].split():continue
  if sid not in set("e01 e02 e03 e04 e05 e06 e07 e08 e09 e10 e11 e11a e11b e12 e13 e14 e14a e15 e16 e16a e16b e17".split()):continue
  s.frame_set((fr+to)//2)
  if sid in ('e02','e03','e04','e05','e06','e07','e08'):
   for k in (3,6):
    for j in (0,1):hand(k,j,'rest')
  if sid in ('e11a','e11b','e12','e13','e14','e14a','e15','e16','e16a','e16b','e17'):
   h=sole('坐骑')
   if sid in ('e14','e14a','e16a'):
    spear=next(o for o in pose(3,1)[-1].children if o.name.startswith('矛')and o.scale.x>.05)
    scatter(spear,3);hand(3,1,r=.016)
   if sid=='e14a':s.frame_set((fr+to)//2);dropclub=sole('狼牙棒')
   if sid=='e14':
    s.frame_set((fr+to)//2);hammer=sole('狼牙棒');scatter(hammer,10);hand(10,1,r=.021)
   if sid in ('e11b','e14','e14a','e15','e16','e16a'):
    for j in (0,1):hand(5,j,'take')
   if sid in ('e11a','e11b','e14','e14a','e15','e16','e16a'):hand(3,0,r=.009)
   if sid in ('e12','e13'):hand(5,0,r=.009)
   if sid in ('e16','e16a','e16b','e17'):
    s.frame_set((fr+to)//2);struck=next(o for o in heads[3].parent.children if o.name.startswith('羽箭')and o.scale.x>.05)
    shaft=Vec((.486,-.596,.142)).normalized()
    struck.location=Vec((-.163,.114,.362))-.772*shaft
    struck.rotation_euler=shaft.to_track_quat('Z','Y').to_euler()
   if sid=='e15':
    s.frame_set((fr+to)//2);arrow=next(o for o in s.objects if o.name=='羽箭');bow=s.objects['角弓']
    other=sub(bow,'羽箭');strings=[x for x in bow.children if x.name.startswith('弓弦')]
    scatter(arrow,12);scatter(bow,12);hideBetween(other,fr,to)
    for j in (0,1):hand(12,j,'take',.017 if j else None)
   if sid=='e17':
    hand(5,1,'rest')
    hand(10,0,'take');hand(10,1,'take')
  if sid in ('e01','e11'):
   spear=next(o for o in pose(3,1)[-1].children if o.name.startswith('矛')and o.scale.x>.05)
   scatter(spear,3)
   for j in (0,1):hand(3,j,r=.0165)
   # 画内有攻击来源，接兵器先挑开、再坠地。
   knife=add('军士腰刀');show(knife,fr,to)
   steel=stitchmat('官刀',(.401,.421,.413),.22,.88);wood=stitchmat('刀缠',(.093,.04,.016),.48,.066)
   arc1('刀柄',knife,[(0,0,-.089),(0,0,.119)],.022,wood)
   arc1('刀格',knife,[(0,-.083,.128),(0,.082,.128)],.014,steel)
   arc1('刀身',knife,[(0,0,.128),(0,0,.511),(0,.054,.74),(0,.098,.814)],.034,steel,[.845,1,.82,.001])
   hand(10,1,r=.021)
  if sid=='e09':
   hand(6,0,'rest');hand(6,1,'take')
  if sid=='e10':
   for j in (0,1):hand(5,j,'take')
   hemp=stitchmat('麻绳',(.43,.223,.09),.76,.017)
   ties=[]
   for j in (0,1):
    rope=add('缚腕拖绳');show(rope,fr,to)
    arc1('断头',rope,[(0,0,0),(.006,0,.13),(-.007,-.015,.254),(.012,.027,.422)],.0098,hemp,[1,1.,.886,.71])
    ties.append(rope)
  for f in range(fr,to+1):
   s.frame_set(f);t=(f-fr)/(to-fr);sec=(f-fr)/24
   if sid in ('e02','e03','e04','e05','e06','e07','e08'):
    bridge=sc(t,.04,.41)if sid=='e02'else 1.
    approach=.13*(1.-bridge)
    depth=sc(t,.23,.62) if sid=='e04'else float(sid in ('e05','e06'))
    intimacy=sc(t,.02,.51) if sid=='e07' else sc(t,.5,.96)*.17 if sid=='e06'else 0.
    back=sc(t,.04,.85)if sid=='e08'else 0.
    point=sc(t,.07,.31)*(1-sc(t,.53,.89))if sid=='e03'else 0.
    hesitate=sc(t,.13,.44)*(1-sc(t,.66,.91))if sid=='e05'else 0.
    parting=sc(t,.15,.48)*(1-sc(t,.77,1.))if sid=='e08'else 0.
    rue=sc(t,.15,.46) if sid=='e07'else 0.
    mother=sc(t,.54,.85)if sid=='e07'else 0.
    breath=math.sin(sec*3.52)
    # 左侧为惜弱，右侧为铁心。第一声铁哥先见拥抱，问大嫂时转头。
    hug=1-sc(t,.42,.77) if sid=='e02'else 0.
    searching=sc(t,.42,.79) if sid=='e02'else (1.-sc(t,.37,.75))if sid=='e03'else .86*hesitate
    man=Vec((.275+approach-.11*intimacy-.112*hug+.746*back,-.345+.111*back,0.))
    wife=Vec((-.415-approach+.084*intimacy+.161*hug,-.38+.021*back,0.))
    align(3,man,-1.255+.387*searching+.19*back)
    align(6,wife,1.256-.56*point)
    if sid=="e08":plant(3,-.724*back)
    turnBody(3,.072+.091*depth+.051*intimacy+.008*breath,-.129+.314*searching+.132*point-.21*parting)
    turnBody(6,.034+.100*hug+.114*intimacy+.009*breath,-.54*point-.192*hug+.101)
    look(3,.074+.214*depth+.366*rue-.263*mother+.059*hug,-.13-.38*point+.876*searching-.65*parting,.09*depth)
    look(6,-.104-.12*(1-hug)+.086*hug+.087*point+.183*rue+.118*sc(t,.41,.54)*(1-sc(t,.62,.82))*parting,.25+.73*point-.712*hug,-.064*depth)
    bpy.context.view_layer.update()
    # 远手由环肩滑回衣袖。他指树后，她的手停在原处。
    shoulder=pose(6,0)[1].matrix_world.translation
    grasp=man+Vec((-.202,-.14,1.25-.04*depth))
    low=wife+Vec((.201,-.142,.966))
    chest=wife+Vec((.219,-.161,1.281))
    l=man+Vec((-.16,.153,.736))
    r=wife+Vec((.162,.132,.787))
    hold=mix(l,shoulder+Vec((-.016,.042,.017)),hug)
    hold=hold.lerp(man+Vec((-.586,.36,1.42)),parting)
    pass_hand(3,1,hold,(-.144-.85*max(hug,parting),-.023+.51*parting,-1.+.91*hug+1.32*parting),.111,-.76)
    pass_hand(6,0,mix(mix(r,man+Vec((-.166,.13,1.119)),hug),wife+Vec((-.62,-.057,1.415)),point),(.15+.78*hug-1.02*point,.184*point,-.94+.972*hug+1.24*point),.142,.83)
    hand_w=chest+Vec((.067,-.035,-.052))
    contact=sc(t,.1,.43)if sid=='e06'else float(sid=='e07')
    gather=sc(t,.06,.51)if sid=='e07'else 0.
    rest=man+Vec((-.206,-.209,.711))
    touch=mix(hand_w,low,gather)
    here=mix(rest,touch,contact)
    pass_hand(3,0,here,(-.234-.71*contact,.26,-.865+contact-.311*gather),.087,-.89)
    hold=mix(grasp,touch+Vec((.017,-.057,.037)),contact)
    hold=hold.lerp(wife+Vec((.66,-.16,1.109)),max(hesitate,sc(t,.0,.27)*float(sid=='e08')))
    pass_hand(6,1,hold,(1,.167,.344-.188*gather),.105,-.663)
    # 三个人的信息依次落在怀抱、指路、失兄、求同行、胎前握手上。
    if sid=='e02':aim((.355-.366*t,-2.845+.192*t,1.46),(-.05,-.39,1.338),46)
    if sid=='e03':aim((.589,-2.592+.14*t,1.566),(-.313-.105*point,-.41,1.398),47)
    if sid=='e04':aim((-.623,-2.171+.19*t,1.545),(.127,-.396,1.489-.052*depth),57)
    if sid=='e05':aim((.465+.083*t,-2.052+.082*t,1.538),(-.283,-.41,1.438),54)
    if sid=='e06':aim((-.658,-2.226+.146*t,1.489),(.078-.035*contact,-.413,1.454),51)
    if sid=='e07':
     # 先交待四指被她托住，再缓移至两人的眉眼，末句看着彼此。
     a=sc(t,.39,.86)
     aim((.253-.213*a,-2.329+.372*a,1.214+.26*a),(-.121+.06*a,-.443,1.205+.275*a),44+14*a)
    if sid=='e08':aim((-.922,-3.081-.62*t,1.373),(.106+.178*back,.142,1.131),36)
   if sid in ('e11a','e11b','e12','e13','e14','e14a','e15','e16','e16a','e16b','e17'):
    rate=math.radians(71)
    c0=(-.49,-.18,0.)
    if sid=='e11a':
     old=h.location.copy()
     cs=ride(h,[3,5],c0,rate,.08*(t-.5),False,.09,.64)
     aim((-2.594+.526*t,-2.833+.111*t,1.674+.36*t),cs+Vec((-.385,-.038,1.466+.374*sc(t,.05,.82))),40.)
    if sid=='e11b':
     st=sec*sec*.65
     cs=ride(h,[3,5],c0,rate,st,True,sc(t,0,.334),.67)
     aim(cs+Vec((-1.51+1.928*t,-3.154-.77*t,1.55)),cs+Vec((.068,-.1,1.702-.20*t)),39.-3*t)
    if sid in ('e12','e13'):
     cs=ride(h,[5],(-.79,.07,0),math.radians(69),.106*(t-.5),False,.065)
     insert(heads[5].parent,'rotation_euler',(.097+.12*sc(t,.1,.7),0,-.287 if sid=='e13'else .091),f)
     if sid=='e12':
      look(3,-.282,-.501*math.sin(8.8*t))
      aim((2.396-.347*t,-3.389+.315*t,1.467),(-.123,-.282,1.32),33.9)
     else:
      bend=sc(t,.46,.88)
      look(3,.273,.422)
      a=Vec((-.479,-3.916,1.557)).lerp(Vec((.513,-2.699,1.34)),bend)
      at=Vec((-.201,-.364,1.422)).lerp(Vec((1.341,-.514,.08)),bend)
      aim(a,at,36.+7*bend)
    if sid=='e14':
     st=-1.756*(1.-sc(t,-.147,.535))+.143*sc(t,.716,1.)
     cs=ride(h,[3,5],c0,rate,st,True,1.-sc(t,.18,.44)+.19*sc(t,.71,1),.59)
     dodge=sc(t,.187,.352)*(1-sc(t,.472,.674))
     turnBody(3,.147+.502*dodge,-.133-.329*dodge,-.24*dodge)
     turnBody(5,.21+.246*dodge,.02,-.056*dodge)
     swing=sc(t,.073,.478)
     align(10,(1.53-.543*swing+.489*sc(t,.679,1.),-1.17+.065*swing,0),-1.23)
     turnBody(10,-.074+.16*swing,-.613+.873*swing)
     aim((.564+.161*t,-4.265,1.376),(.061+st*.37,-.283,1.443),33)
    if sid=='e14a':
     st=.143+.56*sec+1.238*sec**2;cs=ride(h,[3,5],c0,rate,st,True,.2+.8*sc(t,.05,.56),.59)
     step(10,.01,-.411-.574*sc(t,.21,.488),-.039*sc(t,.41,.71))
     land=sc(t,.0,.362)
     # 先承上镜的落棒，再转出狼牙刺的侧轮廓。铁刺停在地面，柄反弹一次。
     pt=mix((.777,-.986,1.071),(1.326,-1.726,.128),land)
     pt.z+=.092*math.sin(sc(t,.351,.57)*math.pi)
     weapon(dropclub,pt,Vec((-.894,.072,.85*(1-land)+.052)),.817*land)
     step(11,.68*sc(t,.0,.611),.617*sc(t,.17,.927));plant(11,.913*sc(t,.057,.835))
     # 让马从落棒者的远侧越过，棒与刀落在镜头近侧。
     drift=Vec((.028,.49*sc(t,.08,.61),0))
     for ob in (h,heads[3].parent.parent,heads[5].parent.parent):
      insert(ob,'location',ob.location+drift,f)
     aim((1.619,-4.327,.527),(1.282,-1.196,.373),38.)
    if sid=='e15':
     cs=ride(h,[3,5],(-.72,-.064,0.),rate,3.078*(t-.36),True,1.,.2)
     look(3,-.05,-.73*sc(t,.06,.412));turnBody(3,.148,-.387*sc(t,.16,.41))
     turnBody(5,.236,0,.107)
     aim((-3.626+.28*t,-3.551-.258*t,1.797),Vec((-1.611,-.71,1.618)).lerp(cs+Vec((-.112,-.14,1.748)),.42+.46*sc(t,.32,.9)),36.-3.*sc(t,.412,.96))
    if sid=='e16':
     st=sec*2.86-sec**2*.546
     cs=ride(h,[3,5],c0,rate,st,True,1.-.612*sc(t,.41,.993),.27)
     drunk=sc(t,.03,.311)
     turnBody(3,.327+.723*drunk-.228*sc(t,.65,.92),-.221*(1-drunk),-.076)
     turnBody(5,.183+.333*sc(t,.14,.532),-.13)
     aim(cs+Vec((-1.885+2.301*t,-2.431-.621*math.sin(t*math.pi),2.031)),cs+Vec((-.282+.256*drunk,-.211,1.974-.16*drunk)),50)
    if sid=='e16a':
     st=-.693+.758*sc(t,-.21,.681)+.192*sc(t,.664,1.)
     cs=ride(h,[3,5],c0,rate,st,False,.52+.141*math.sin(sec*3))
     turnBody(3,.971-.708*sc(t,.014,.387)+.54*sc(t,.71,.98),-.435+.447*sc(t,.31,.656))
     aim((-.125,-4.505,1.219),(.16,-.295,1.347),36)
    if sid=='e16b':
     slip=sc(t,.314,.89)
     cs=ride(h,[3,5],c0,rate,1.19*(t-.5),False,.746,.17,5)
     turnBody(3,.893+.114*slip,-.054)
     aim((-.161+1.686*t,-3.818,1.786),(-1.039+.158*t,-.314-.396*t,1.628-.785*slip),43)
    if sid=='e17':
     st=1.017*sec+.913*sec**2
     cs=ride(h,[3],(.716,.087,0),math.radians(81),st,True,.39+.61*sc(t,.0,.34),.27)
     turnBody(3,1.02,-.06)
     look(5,-.244,.21);step(10,.21,-.063)
     # 跪地追望，脚背折在身后，右手从捆缚处尽力够向远去的马
     root=heads[5].parent.parent
     for j,a in enumerate(sorted((ob for ob in root.children if ob.name.startswith('膝上')),key=lambda j:-j.location.x)):
      shin=sub(a,'胫');shoe=sub(shin,'鞋')
      insert(a,'rotation_euler',(-.211 if not j else -1.558,.09*(2*j-1),0),f)
      insert(shin,'rotation_euler',(1.638 if not j else 1.584,0,0),f)
      insert(shoe,'rotation_euler',(-.033 if not j else -.026,0,0),f)
     pan=sc(t,.073,.525)*(1-sc(t,.513,.96))
     aim((-.619+1.253*pan,-4.546+.66*t,1.245),(.623+1.094*pan-.957*sc(t,.718,1.),-.053,1.104-.201*sc(t,.686,.931)),33.+16*sc(t,.681,.961))
    bpy.context.view_layer.update()
    if sid in ('e11b','e14a','e15','e16','e17'):follow_fill(h,49+197*sc(abs(h.location.x),.85,2.96))
    if sid=='e11a':look(3,.119,-.819+.646*sc(t,.661,.937))
    if (3,0)in hands:reins(h,3,0)
    if (5,0)in hands and sid in ('e12','e13'):reins(h,5,0)
    if sid=='e17':
     for j in (0,1):
      catch=pose(5,j)[1].matrix_world.translation
      pass_hand(10,j,catch+Vec((-.086,-.016,-.004)),(.971,.24,-.41),.096,.75*(1-2*j))
     s1=pose(5,1)[1].matrix_world.translation
     pass_hand(5,1,s1+Vec((.701,-.027,.14+.258*math.sin(t*3.27)-.416*sc(t,.69,1.))),(1,-.123,.31-.613*sc(t,.63,1)),.122)
    if sid in ('e11b','e14','e14a','e15','e16','e16a'):
     dest=heads[3].parent.matrix_world
     for j in (0,1):
      side=1-2*j
      o=pose(5,j)[1].matrix_world.translation
      arm=sc(t,.087,.439)if sid=='e16'else float(sid=='e16a')
      p=dest@Vec((.183*side,.049,.104+.167*arm))
      pass_hand(5,j,p,p-o,.118,-.79*side)
    if sid in ('e14','e14a','e16a'):
     pulse=sc(t,.458,.703)*(1-sc(t,.747,.97))if sid=='e14'else .19*sc(t,0,.3) if sid=='e14a'else sc(t,.223,.422)*(1-sc(t,.627,.95))
     post=pose(3,1)[1].matrix_world.translation
     x=post+Vec((.115+.356*pulse,-.138,-.408+.134*pulse))
     ax=Vec((1.,-.123-.44*(1-pulse)if sid=='e16a'else -.307,-.287+.193*pulse))
     weapon(spear,x,ax);grip(3,1,x,ax,.016)
    if sid=='e14':
     theta=-1.376+2.173*swing
     px=pose(10,1)[1].matrix_world.translation
     x=px+Vec((-.331,-.107+.316*swing,.295-.489*sc(t,.5,.78)))
     ax=Vec((-.82,-.176,-theta))
     weapon(hammer,x,ax);grip(10,1,x,ax,.021)
    if sid=='e15':
     draw=sc(t,-.12,.313)*(1-sc(t,.389,.437))
     corner=Vec((-1.949,-.983,1.283+draw*.174))
     # 斜向后肩，弓弦交点由扣弦指实际位置给出，紧接松弦后四帧箭到。
     target=cs+Vec((-.189,-.133,1.824))
     axis=(target-corner).normalized()
     z=Vec((0,0,1));xaxis=z.cross(axis).normalized();orient=Mat((xaxis,-axis,xaxis.cross(-axis))).transposed().to_quaternion()
     place(bow,corner,orient);grip(12,1,corner,orient@z,.017)
     nock=Vec((.023,.136+.406*draw,-.014))
     for limb in strings:
      tip=limb.location;end=nock-tip
      insert(limb,'rotation_euler',end.to_track_quat('Z','Y').to_euler(),f)
      insert(limb,'scale',(1.,1.,end.length),f)
     wrist=corner+orient@nock
     pass_hand(12,0,wrist,axis,.08,.57)
     release=sc(t,.391,.509)
     weapon(arrow,mix(wrist,target-.676*axis,release),axis)
     if t>.51:scale(arrow,.00001,f)
   if sid in ('e01','e11'):
    here=sid=='e01'
    guard=sc(t,.0,.236);strike=sc(t,.097,.304)*(1-sc(t,.36,.667))
    away=sc(t,.264,.602)
    x=Vec((1.52,.14,1.08)if here else(.84,-.25,1.056))
    # 两镜起枪姿态有别。柳树下从低处向上挑，路口由外向内扫开。
    hub=Vec((.067,-.736,1.03)if here else(-.671,-.232,1.112))
    axis=(x-hub).normalized()
    front=hub+axis*(.082+.264*strike)+Vec((-.039,.053,.198*strike))
    ax=(x-front+Vec((0.,(-.344 if here else .618)*(1-guard)+.291*away,.425*strike-.706*away))).normalized()
    weapon(spear,front,ax)
    if here:look(6,-.06,.619-.267*sc(t,.376,.672))
    else:
     look(5,-.087,-.54*sc(t,.09,.356))
     step(11,.95*sc(t,.187,.957),.4*sc(t,.34,.862))
    turnBody(3,.092+.119*strike,.21-.388*guard+.09*away)
    bpy.context.view_layer.update()
    grip(3,1,front,ax,.017,away=(0,-1,-.196))
    # 从实测肩点反推后手在枪杆上的可握区间。
    dst=pose(3,0)[1].matrix_world.translation
    base4=front+.082*(Vec((0.,1.,-.131))-ax*ax.dot(Vec((0.,1.,-.131)))).normalized()
    length=max(.132,min((.59**2-max(0.,(dst-base4).length_squared-(dst-base4).dot(ax)**2))**.5 if (dst-base4).length_squared-(dst-base4).dot(ax)**2<.59**2 else .128,.437))
    shift=max(.106,min(.347,length-(dst-base4).dot(ax)))
    grip(3,0,front-shift*ax,ax,.017,away=(0,1,-.131))
    impact=sc(t,.201,.445)
    p=pose(10,1)[1].matrix_world.translation
    catch=near(10,1,x+Vec((-.387,-.232, .134+.351*impact)))
    grip(10,1,catch,Vec((-.828+.531*impact,-.323,-.212+.952*impact)),.021)
    fly=sc(t,.29,.72)
    axk=Vec((-.828+.531*impact,-.323,-.212+.952*impact))
    weapon(knife,mix(catch,x+Vec((-.3,-.74,-.998)),fly)+Vec((0,0,.151*math.sin(fly*math.pi))),mix(axk,(.86,.01,-.027),fly))
    if here:aim((1.484-.492*t,-4.446+.277*t,1.386),(.434,-.201,1.017),36)
    else:aim((.557-.256*t,-3.641+.16*t,1.36),(.133,-.073,1.124),36)
   if sid=='e09':
    # 惜弱潜入树后。镜头在两人之间略停，铁心从容不下坐骑的岔口奔出去，只有一次回头。
    drift=sc(t,.01,.625)
    align(6,(-.415-.109*drift,-.38+1.935*drift,0.),2.976-1.758*sc(t,.43,.731))
    plant(6,1.94*drift)
    crouch=sc(t,.588,.898)
    root=heads[6].parent.parent
    if crouch:
     turnBody(6,.128+.502*crouch,.12*crouch)
     change(root,'delta_location',(0.,0.,-.389*crouch))
     for j,a in enumerate(sorted((ob for ob in root.children if ob.name.startswith('膝上')),key=lambda j:-j.location.x)):
      b=sub(a,'胫');sole1=sub(b,'鞋')
      insert(a,'rotation_euler',(-1.12*crouch,0,0),f)
      insert(b,'rotation_euler',(2.021*crouch,0,0),f)
      insert(sole1,'rotation_euler',(-.9*crouch,0,0),f)
    look(6,-.221*crouch,-1.03*crouch)
    ds=4.218*t*t+.52*t
    align(3,(1.011+.846*ds,-.235+.44*ds,0.),2.06)
    plant(3,ds,.401);turnBody(3,.137,-.599*sc(t,.12,.442)*(1-sc(t,.584,.79)))
    look(3,-.16,-1.114*sc(t,.09,.352)*(1-sc(t,.602,.814)))
    bpy.context.view_layer.update()
    for j in (0,1):
     p=pose(6,j)[1].matrix_world.translation
     pass_hand(6,j,p+Vec((.286-.22*j,.162,.026-.513*(1-crouch))),(.573,-.18,-.73),.082)
    pan=sc(t,.15,.718)
    aim((-.988+2.122*pan,-4.583+.604*t,1.513),(.26+1.518*pan,.378+.369*t,1.011),31)
   if sid=='e10':
    jerk=sc(t,.204,.508);settle=sc(t,.561,.885)
    turnBody(5,.093+.11*(jerk-settle),-.419+.863*jerk-.284*settle,-.144*jerk)
    look(5,-.017,.866-.201*jerk)
    step(10,.441*sc(t,.361,.802),0.)
    bpy.context.view_layer.update()
    for j in (0,1):
     p=pose(5,j)[1].matrix_world.translation
     a=1-2*j
     release=Vec((a*.37,-.282,.341 if not j else -.251))
     pt=p+mix((-.13,-.455,-.131),release,jerk)+Vec((0,.153*settle,-.439*settle if not j else -.063*settle))
     pass_hand(5,j,pt,(a*.322,-.412,.083+.711*(jerk-settle)),.068)
     x=hands[5,j][0].location.copy()
     drop=sc(t,.534,.929)
     turn=-.8+4.13*jerk+1.459*settle
     ax=Vec((a*math.sin(turn),-.367,-math.cos(turn)))
     weapon(ties[j],mix(x,(-.16-j*.536,-.034,.066),drop),mix(ax,(a,.12,.02),drop))
    aim((-.366+.382*t,-2.482,1.349),(.198+.18*jerk,.199,1.241),41)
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

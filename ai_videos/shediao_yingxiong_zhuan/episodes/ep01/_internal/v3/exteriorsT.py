"""第一集 · 雪夜试枪与火场决别。短促的交手、牵引与扶抱以戏中道具和角色的真实位置为基准。"""
def stop_point(o,k):
 # Local X leads the four extended fingers. The pads and heel of hand bear on the flat of the blade.
 ell,draw=gloss(o,k)
 ell('掌中',(.067,.021,.0),(.067,.023,.049),(.0,-.052,0))
 draw('腕骨',[(-.024,.043,-.004),(.006,.024,-.002),(.031,.024,0),(.069,.021,.001)],.03,[1.07,1.17,1.23,1.04])
 for i in range(4):
  z=(i-1.5)*.021;x=[.161,.187,.196,.181][i];d=[.009,.0101,.0102,.00986][i]
  draw('并指',[(.085,.022,z),(.119,.016,z),(x-.033,.012,z+.002),(x-.017,.008,z+.003),(x,.009,z+.004)],d,[1.35,1.136,1,.937,.862])
  ell('指甲',(x-.005,.0161,z+.004),(.0076,.00113,.0055),(0,-.096,.013),True)
 draw('张拇',[(.017,.021,.026),(.043,.024,.057),(.076,.012,.076),(.11,.003,.074)],.013,[1.61,1.28,.994,.824])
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
 def stab(x,ax,g1,g2):
  d=ax.normalized()
  # Find the admissible interval of the shaft under each palm. The rear hand never crosses the leading hand.
  def reach_window(j,roll,away):
   z=d;ay=Vec(away);y=(ay-z*ay.dot(z)).normalized();q=Mat((y.cross(z),y,z)).transposed().to_quaternion()@Quat((0,0,1),roll)
   center=hands[3,j][1][1].matrix_world.translation
   sp=x+q@Vec(((1-2*j)*.002,.082,.008));v=center-sp;mu=v.dot(z)
   radius=math.sqrt(max(.0001,.594**2-(v-mu*z).length_squared))
   return max(-.544,mu-radius),min(.533,mu+radius)
  l0,h0=reach_window(0,.24,(.18,.857,-.494))
  l1,h1=reach_window(1,-.097,(-.7,-.803,-.49))
  s0=min(h0,max(l0,l1+.177,g1));s1=max(l1,min(h1,s0-.177,g2))
  if s0-s1<.122:print('枪把间距',sid,f,round(s0-s1,3),flush=True)
  weapon(spear,x,d)
  grip(3,0,x+s0*d,d,.017,away=(.18,.857,-.494),roll=.24)
  grip(3,1,x+s1*d,d,.017,away=(-.7,-.803,-.49),roll=-.097)
 def upright(k,j,tag):
  shell=makeHand(k,j);reach_hand(shell,k,tag)
 def uncurl(o):
  keys=[];nails=[]
  for j,x in enumerate([a for a in o.children if a.name.startswith('合手')and a.type=='CURVE']):
   basis=x.shape_key_add(name='握住',from_mix=False)
   key=x.shape_key_add(name='手中空了',from_mix=False)
   pts=list(x.data.splines[0].bezier_points)
   if len(pts)!=6 or len(key.data)!=6:continue
   for i,pt in enumerate(key.data):
    if i<2:continue
    p=pts[i].co.copy();q=Vec((.115+(i-1)*.018,p.y*(1+.032*(i-1)),-.008+.005*(i-1)**1.4))
    pt.co=q
    pt.handle_left=q+Vec((-.005,0,-.002));pt.handle_right=q+Vec((.005,0,.002))
   keys.append(key)
  for a in o.children:
   if a.name.startswith('甲')and a.location.x>.097:nails.append((a,a.location.copy()))
  return keys,nails
 def film_sample(actor):
  o=heads[actor]
  return tuple(round(x,4)for x in o.matrix_world.translation)
 cam=s.camera
 if pl=='raid':white_charger(s,meta)
 for cp in meta['cuts']:
  sid=cp['sid'];fr=cp['start'];to=cp['end'];hands={};prev={};gap=[];changed=set()
  if sid not in ('b12','b20','b22','b23','b24','d35','d36','d37','d34','d20','d21','d22','d38','d14','d29','d30','d11','d13'):continue
  if os.environ.get('QCT'): 
   only=set(os.environ['QCT'].split())
   if sid not in only:continue
  s.frame_set((fr+to)//2)
  if sid=='b12':
   for rope in asset('绳缚','MESH'):rope.hide_render=True;rope.hide_viewport=True
   upright(3,1,'rest');makeHand(7,0,.031)
  if sid in ('b20','b22','b23','b24','d14','d20'):
   spear=sole('枪')
   detach(spear)
   makeHand(3,1,.017);makeHand(3,0,.017)
   # Separate hand-polished head; tang and ferrules close around a 34 mm shaft.
   for o in spear.children:
    if o.name.startswith(('刃尖','红缨')):o.hide_render=True;o.hide_viewport=True
   gunmetal=metal_u('杨家枪 · 淬钢',(.53,.597,.663),.289,.873)
   bronze=metal_u('枪箍 · 乌铜',(.164,.071,.026),.34,.79)
   red=stitchmat('朱缨',(.314,.014,.011),.65,.057)
   red_b=stitchmat('褪红',(.469,.025,.019),.59,.094)
   panel(spear,'锥台',gunmetal,[(1.248,.018),(1.253,.022),(1.303,.022),(1.316,.019),(1.331,.0185)])
   for j in (1.264,1.269,1.289,1.299,1.311):ring1(spear,bronze,j,.022,.00171)
   # spear local X projects onto -Z in world, local Y along world Y
   coords=[];tris=[]
   for z,w,b in [(1.311,.013,.013),(1.337,.035,.014),(1.384,.031,.011),(1.453,.012,.005),(1.489,.0002,.00012)]:
    for x,y in [(0,b),(w,0),(0,-b),(-w,0)]:coords.append((x,y,z))
   for j in range(4):
    for i in range(4):
     a=j*4+i;b=j*4+(i+1)%4;tris.append((a,a+4,b+4,b))
   me=bpy.data.meshes.new('枪锋');me.from_pydata(coords,[],tris);me.materials.append(gunmetal)
   add('枪锋',me,spear)
   for j in range(67):
    a=math.tau*j/67
    co=math.cos(a);si=math.sin(a);le=.163+.079*(.5+.5*math.sin(95*j))
    arc1('红缨线',spear,[(.019*co,.019*si,1.257),(.039*co+.008,.037*si,1.226),(.051*co+.024,.044*si,1.141),(.039*co+.089+.025*math.sin(10.31*j),.057*si+.019*math.cos(6.92*j),1.257-le+.026*math.sin(7.83*j))],.00314,red_b if j%4==1 else red,[1.33,1.09,.96,.233])
   if sid=='b24':
    for j in (0,1):stop_point(makeHand(7,j),7)
  if sid in ('d35','d36','d37'):
   upright(2,0,'rest');upright(3,1,'take')
   if sid=='d37':openKeys,tips=uncurl(hands[3,1][0])
   # In L337 it is his right arm. The shot stays above the injury with cloth covering it.
   body,right,el,old=pose(2,1)
   if sid=='d35':
    hideBetween(right,fr,next(x['end']for x in meta['cuts']if x['sid']=='d37'))
    shell=add('受伤右肩的撕裂衣料',None,body,tuple(right.location))
    show(shell,fr,next(x['end']for x in meta['cuts']if x['sid']=='d37'))
    for j in range(5):
     oval3('浸暗布料',shell,(-.013*j,.013-.011*j,-.027*j),(.09-.006*j,.104-.004*j,.093-.003*j),(.171-.016*j,.013+.003*j,.009,1),22)
   drift=asset('断绳')
   for rope in drift:hideBetween(rope,fr,to)
  if sid in ('d21','d22'):
   # Keep the same white rig and saddle from d20. d21 is seen from down the lane, looking back.
   mount=s.objects['坐骑.001']
   if sid=='d21':
    tip=next(cp0['end']for cp0 in meta['cuts']if cp0['sid']=='d22')
    s.frame_set(fr-1);scale(mount,1,fr-1);scale(mount,.00001,tip+1)
    fly=add('去路冷箭')
    show(fly,fr,tip)
    cedar=stitchmat('削竹箭身',(.305,.139,.063),.67,.12)
    ivory=stitchmat('白翎',(.741,.654,.489),.71,.12)
    panel(fly,'竹箭',cedar,[(-.089,.0046),(.631,.005),(.637,.0014)])
    for r in (0,2.095,4.19):
     for z in range(5):
      x,y=math.cos(r),math.sin(r);off=.002*z
      arc1('羽翎',fly,[(x*.004,y*.004,.531+.009*z),(x*(.014+off),y*(.014+off),.571+.009*z),(x*(.011+off),y*(.011+off),.593+.009*z)],.00263,ivory,[.4,1,.37])
   else:fly=s.objects['去路冷箭']
  if sid in ('d20','d38'):
   mount=s.objects['坐骑.001' if sid=='d20'else '坐骑']
  if sid=='d30':
   saber=sole('刀')
   # A serrated edge, not a second weapon.
   pewter=metal_u('锯齿刃 · 钢',(.39,.452,.475),.328,.83)
   coords=[];faces=[]
   for i in range(24):
    z=.165+i*.0236;r=.029-.015*(z/.75)**3
    for x,y in ((-r,.0),(.014,-.008),(.038+(.007 if i%2 else -.003),.002),(.013,.011)):coords.append((x,y,z))
    if i:
     for a in range(4):
      j=(i-1)*4+a;d=(i-1)*4+(a+1)%4;faces.append((j,d,d+4,j+4))
   me=bpy.data.meshes.new('锯齿腰刀');me.from_pydata(coords,[],faces);me.materials.append(pewter);add('锯齿腰刀',me,saber)
  if sid in ('d11','d13'):
   torches={}
   wood=stitchmat('引火棒 · 松枝褐',(.091,.035,.016),.83,.31)
   wire=metal_u('箍 · 烟黑',(.094,.076,.048),.495,.69)
   wick=stitchmat('松脂与麻',(.26,.087,.015),.727,.33)
   for k,j in ((13,1),(12,0)):
    wrap(makeHand(k,j),2 if k==13 else 3,j,.021)
    handle=add('松明 %02d · '%k+sid)
    show(handle,fr,to)
    torches[k]=handle
    panel(handle,'引火棒',wood,[(-.308,.017),(-.298,.021),(.416,.021),(.548,.032),(.674,.042),(.759,.041),(.774,.037)])
    panel(handle,'麻炬',wick,[(.476,.027),(.592,.052),(.691,.059),(.738,.071),(.813,.061),(.819,.047)])
    for h in [.455,.513,.582,.656]:
     ring1(handle,wire,h,.0011+h*.092-.0185,.009)
    for a in range(10):
     x,y=math.cos(a*.62832),math.sin(a*.62832)
     arc1('麻线',handle,[(.031*x,.031*y,.52),(.053*x,.053*y,.591),(.061*x,.061*y,.692),(.069*x,.069*y,.791+.018*math.cos(a))],.009,wick,[1,1.12,1.16,.83])
    for i in range(6):
     tuft=add('火把焰',None,handle)
     tuft.location=(.039*math.sin(i*5),.049*math.cos(i*5),.782)
     wis=panel(tuft,'麻炬明焰',wick,[(0,.033),(.063,.053),(.103,.041),(.19,.026),(.3+.08*math.cos(i*1.9),.002)])
     for f0 in range(fr-1,to+4,3):
      seed=f0*1.265+i*8.3574
      insert(tuft,'rotation_euler',(.147*math.cos(seed),.318*math.sin(seed),0),f0)
      insert(tuft,'scale',(1.,1.,.83+.287*math.sin(seed*1.537)),f0)
  for f in range(fr,to+1):
   s.frame_set(f);t=(f-fr)/(to-fr);sec=(f-fr)/24
   if sid=='b12':
    thrust=sc(t,.026,.324);snap=sc(t,.251,.411);loose=sc(t,.748,.929)
    x=Vec((-.491+.182*thrust-.149*loose,-2.071+.014*thrust,1.13+.014*thrust+.045*snap-.083*loose))
    q=Quat((1,0,0),-.63+.98*snap-.51*loose)@Quat((0,1,0),.267-.512*snap)
    attach(3,1,x,q)
    target=x+q@Vec((-.022,0,0))
    y=Vec((.012,-2.065,1.096)).lerp(target,snap*(1-loose))
    grip(7,0,y,q@Vec((1,0,0)),.031,away=(0,.51,.731),roll=.051)
    forwardHand(3,0,(-.528,-1.601,1.027),(.56,.081,-.777))
    aim((-.706+.185*t,-2.799+.047*t,2.268-.073*t),(-.338,-2.041,1.222),53)
   if sid in ('b20','b22','b23','b24'):
    change(heads[2].parent.parent,'delta_location',(-.52,.154,0))
   if sid=='b20':
    attack=sc(t,.151,.47);back=sc(t,.646,.916);v=attack-back
    x=Vec((-.895+.413*v,-2.045+.125*v,1.097+.131*v))
    d=Vec((1,.057-.006*v,.101-.073*v))
    stab(x,d,.022-.024*v,-.342-.123*v)
   if sid=='b22':
    run=sc(t,.058,.548);end=sc(t,.482,1)
    a=hands[3,0][1][1].matrix_world.translation;b=hands[3,1][1][1].matrix_world.translation
    x=(a+b)*.5+Vec((.207-.102*run,-.238+.109*run,.0))
    x.z=1.016-.034*end
    d=Vec((1,-.422+.576*run,-.07-.261*run));stab(x,d,.023-.019*run,-.364+.115*run)
   if sid=='b23':
    wind=sc(t,.044,.311);flick=sc(t,.266,.51);freeze=sc(t,.526,.892)
    a=hands[3,0][1][1].matrix_world.translation;b=hands[3,1][1][1].matrix_world.translation
    x=(a+b)*.5+Vec((.058,-.164,0));x.z=1.006+.119*wind
    x=x.lerp(Vec((-.661,-1.943,1.261)),flick)
    x.x-=.059*freeze
    d=Vec((1,-.376*math.sin(math.pi*wind)+.073*(1-flick),-.311+.371*wind-.046*flick))
    stab(x,d,.013-.012*wind,-.184-.284*wind)
   if sid=='b24':
    thrust=sc(t,.01,.266);stop=sc(t,.073,.247)
    trem=math.sin((sec-.574)*56.1)*math.exp(-max(0,sec-.57)*6.4)*stop
    x=Vec((-.72+.117*thrust,-1.942+.008*thrust+.007*trem,1.261+.054*thrust+.005*trem))
    ax=Vec((1,0,.014-.014*thrust))
    stab(x,ax,.009,-.458)
    for j in (0,1):
     side=2*j-1
     pt=x+Vec((1.462+.023*j-.041*(1-stop),side*(.01115+.207*(1-stop)),.0))
     q=Quat((0,0,1),math.pi+.152*side*(1-stop))@Quat((1,0,0),math.pi*j)
     attach(7,j,pt,q,.057,(-.018,.033,0))
    aim((.486+.089*t,-3.061+.111*t,1.755-.05*t),(.894,-1.926,1.378),49)
   if sid=='d34':
    u=sc(t,.066,.982)
    for k,guard,a in [(5,10,-1),(6,11,1)]:
     actor=heads[k].parent.parent;g=heads[guard].parent.parent
     advance=sc(t,.019,.916) if k==5 else sc(t,.111,1)
     x=a*(.69+1.58*advance);y=-2.215+.377*advance
     w=math.sin(8*math.pi*advance+(0 if a<0 else 1))
     insert(actor,'location',Vec((x,y,-.031+.023*abs(w))),f);insert(g,'location',Vec((x+.479*a,y+.17,-.032+.024*abs(w))),f)
     for walker,offset in [(actor,.0),(g,.12)]:
      # Foot phase is driven by distance travelled rather than number of frames.
      for m,th in enumerate(sorted([o for o in walker.children if o.name.startswith('膝上')],key=lambda z:z.location.x)):
       step=(advance*1.624/.812+offset+.5*m)%1
       lift=0.0 if step<.5 else math.sin((step-.5)*2*math.pi)
       if step<.5:dist=.812*(step-.25)
       else:dist=.203*math.cos((step-.5)*math.tau)
       knee=.093+.615*lift
       insert(th,'rotation_euler',(math.asin(dist/.832)-.44*knee,(1-2*m)*.066,.0),f)
       insert(sub(th,'胫'),'rotation_euler',(knee,0,0),f)
     insert(actor,'rotation_euler',(0,0,math.radians(a*(90+15*advance))),f)
     insert(g,'rotation_euler',(0,0,math.radians(a*63)),f)
     change(heads[k],'delta_rotation_euler',(0,0,-a*(.4+.54*sc(t,.217,.486))))
     bpy.context.view_layer.update()
     j=int(a<0)
     shoulder=pose(k,j)[1].matrix_world.translation
     forwardHand(guard,j,shoulder+Vec((a*.082,.051,-.083)),(-.73*a,-.277,-.622))
    aim((-.357,-6.655-.279*t,1.424),(.03,-1.995,1.153),36-6*t)
   if sid in ('d35','d36','d37'):
    offer=sc(t,.023,.34)if sid=='d35' else 1.
    drop=sc(t,.389,.844)if sid=='d37'else 0.
    bend=sc(t,.482,.86)if sid=='d37'else 0.
    air=math.sin(math.tau*sec/2.17)
    body=heads[2].parent
    change(body,'delta_rotation_euler',(.257+.033*air,.046+.11*drop,.102))
    change(body,'delta_location',(-.084-.044*drop,.064,-.017*offer-.084*bend))
    change(heads[2],'delta_rotation_euler',(.181*drop-.036*air,.118*drop,-.133))
    change(heads[3],'delta_rotation_euler',(.052+.085*drop,-.059,.361*offer))
    bpy.context.view_layer.update()
    # Two rigid palms meet, then the whole left arm drops before Yang reaches again.
    q=Quat((0,0,1),-2.765+.13*drop)@Quat((0,1,0),.161*drop-.047+.034*air)
    x=Vec((-.302-.044*offer+.031*drop,-2.428+.064*offer-.084*drop,.768+.021*air-.235*drop))
    attach(2,0,x,q,-.206)
    y=x+q@Vec((.148,0,-.038))
    y=Vec((-.585,-2.328,.566)).lerp(y,offer)
    y.z+=.158*sc(t,.49,.721)if sid=='d37'else .0
    y.x-=.116*drop
    attach(3,1,y,q@Quat((0,0,1),math.pi),-.139)
    if sid=='d37':
     letgo=sc(t,.416,.764)
     for u in openKeys:insert(u,'value',letgo,f)
     for a,p in tips:insert(a,'location',p.lerp(Vec((.181,1.122*p.y,.034)),letgo),f)
    cap=pose(2,1)[0].matrix_world@pose(2,1)[1].location
    forwardHand(3,0,cap+Vec((-.086,.023,-.039)),(.59,-.724,-.05))
    if sid=='d35':
     aim((-.841+.153*t,-3.992+.088*t,1.169),(-.382,-2.114,.861),41)
    if sid=='d36':
     aim((-.521+.066*t,-3.311+.08*t,1.185),(-.308,-2.066,1.037),48)
    if sid=='d37':
     aim((-.662+.074*t,-3.298-.038*t,.941-.13*drop),(-.395,-2.392,.752-.131*drop),46)
   if sid=='d14':
    sweep=sc(t,.082,.51);ready=sc(t,.663,.984)
    x=Vec((-.504+.242*sweep-.088*ready,-1.818+.097*math.sin(math.pi*sweep),1.103+.059*sweep-.153*ready))
    d=Vec((.836-.572*ready,-1.28+1.465*sweep-.246*ready,.123-.249*math.sin(math.pi*sweep)+.92*ready))
    stab(x,d,.04,-.29)
   if sid=='d20':
    v=sc(t,.083,.363)-sc(t,.585,.988)
    change(heads[2].parent.parent,'delta_location',(.0,.096,0))
    x=Vec((-.423-.277*v,-2.043+.046*v,1.045+.093*v))
    d=Vec((-1.,-.156-.027*v,.099-.024*v))
    stab(x,d,.029,-.31)
    aim((1.363+.47*t,-7.445-.126*t,1.938),(.083+.915*t,-2.352,1.228),33)
   if sid in ('d20','d38'):
    path=1.17*sc(t,.023,1.) if sid=='d20' else 3.6*sc(t,0,1)
    v=Vec((path,-.31*path,0))
    for o in [mount]+[heads[k].parent.parent for k in ([5,6]if sid=='d20'else [3])]:
     change(o,'delta_location',v)
    if sid=='d38':
     aim((2.801+path*.682,-5.602,1.679),(.025+path*1.12,-2.1-path*.31,1.896),36)
   if sid in ('d21','d22'):
    coll=sid=='d21';span=sec if coll else 2.+sec
    fall=sc(span,.208,.868);buck=sc(span,.074,.306);heel=sc(span,.571,1.078)
    go=sc(span,-.221,.684);dip=sc(span,.242,.521);slide=sc(span,.913,1.44)
    dust=.049*math.sin((span-.659)*15)*math.exp(-max(0.,span-.659)*5)*fall
    a=Vec((-1.531+1.548*go+.281*heel,-.933+.029*go+.305*slide,.011+.089*buck-.235*dip-.369*heel+dust))
    rotH=Quat((0,0,1),1.517+.269*fall)@Quat((1,0,0),-.083*buck+.383*dip-.169*heel)@Quat((0,1,0),.104*heel)
    scale(mount,1,f);place(mount,a,rotH)
    for th in [o for o in mount.children if o.name.startswith('马肩')]:
     front=th.location.y<0;stride=math.sin(10.6*span+.24*th.location.x+(0 if front else 2.07))
     z=-.45*stride*(1-dip)
     insert(th,'rotation_euler',(z+(-1.006*dip if front else .923*heel),.043*heel,0),f)
     insert(sub(th,'马膝'),'rotation_euler',(-z+(1.792*dip if front else -1.79*heel),0,0),f)
    hit=a+rotH@Vec((-.247,-.541,1.388))
    toward=Vec((1,-.61,.16)).normalized()
    off=1-sc(span,-.015,.226)
    weapon(fly,hit+toward*3.9*off,toward)
    for k,n in ((11,(-.655,1.263,0)),(3,(-.682,.058,0)),(2,(-.877,.179,0)),(10,(.887,.092,0)),(9,(.967,.196,0))):
     change(heads[k].parent.parent,'delta_location',n)
    for k in [5,6]:
     b=heads[k].parent;r=b.parent;back=k==5
     y=.581 if back else .01
     lift=span-.049*back
     h=sc(lift,.291,.914);twist=sc(lift,.309,1.108)
     z1=.61+.029*back+.058*buck
     p=a+rotH@Vec((-.011,y,z1));dest=Vec((-.78 if back else -.13,-1.38 if back else -1.56,-.404))
     air=math.sin(h*math.pi)
     x=p.lerp(dest,h);x.z+=.321*air-.047*math.sin(math.pi*sc(lift,.89,1.09))
     x.y-=.245*air
     insert(r,'location',x,f);insert(r,'rotation_euler',(.072*air,.127*air*(1-2*back),1.517*(1-twist)+(.419 if back else -.489)*twist),f)
     if coll:
      change(b,'delta_rotation_euler',(.524*air+.288*math.sin(math.pi*sc(lift,.71,1.23)),.31*air,(-.297 if back else .347)*air))
      change(heads[k],'delta_rotation_euler',(-.39*air+.321*math.sin(math.pi*sc(lift,.706,1.26)),0,0))
      for j,th in enumerate(sorted([o for o in r.children if o.name.startswith('膝上')],key=lambda o:-o.location.x)):
       insert(th,'rotation_euler',(-1.202*(1-h)-(.106 if not j else 1.5)*h,(2*j-1)*(.514-.44*h+.288*air),0),f)
       insert(sub(th,'胫'),'rotation_euler',(1.274+.256*h,.0,0),f)
       sh=pose(k,j)[1];angle=-1.132-1.021*air+.746*h;change(sh,'delta_rotation_euler',((1-h)*angle,(2*j-1)*.74*air,0))
    if span>.78:
     # Li shields Bao as the horse falls. The hand moves only once the shoulder is within reach.
     bpy.context.view_layer.update()
     b0=pose(5,0);rise=sc(span,.79,1.315)
     shoulder=pose(6,1)[1].matrix_world.translation
     forwardHand(5,0,b0[-1].matrix_world.translation.lerp(shoulder+Vec((-.033,.045,-.014)),rise),(.473,-.693,-.489))
     forwardHand(5,1,(-.684,-1.807,.314+.103*rise),(.759,-.214,-.334))
     forwardHand(6,1,(-.261,-1.871,.32+.128*rise),(-.72,-.326,-.396))
     forwardHand(6,0,(.124,-1.733,.351),(.526,-.382,-.68))
    if coll:
     aim((-.21+.137*go,-5.053+.177*heel,1.601-.427*heel),(-.724+.466*go,-1.252,1.39-.502*fall),31+5*heel)
   if sid=='d29':
    # First foot feints at face height, second hooks the waist before both knees tuck back in.
    for j in (0,1):
     thigh=sorted([x for x in heads[2].parent.parent.children if x.name.startswith('膝上')],key=lambda q:-q.location.x)[j]
     v=math.sin(sc(t,.074+.236*j,.593+.269*j)*math.pi)
     rise=math.sin(math.pi*sc(t,.059,.864))
     insert(thigh,'rotation_euler',(-.486*rise-(1.289-.548*j)*v,(2*j-1)*.096,0),f)
     insert(sub(thigh,'胫'),'rotation_euler',(.131+.968*rise*(1-v),0,0),f)
    change(heads[9].parent,'delta_rotation_euler',(.398*math.sin(math.pi*sc(t,.457,.913)),0,.233*sc(t,.517,.795)))
    aim((-.093,-4.249+.176*t,1.517),(.044,-1.884,1.232),32)
   if sid in ('d11','d13'):
    for k,j in ((13,1),(12,0)):
     side=1 if k==12 else -1
     lift=0 if sid=='d11'else sc(t,-.072+.023*j,.143+.022*j)-sc(t,.325+.068*j,.804)
     sway=.029*math.sin(3.519*sec+k)+.019*math.sin(6.07*sec)
     origin=pose(k,j)[1].matrix_world.translation
     v0=origin+Vec((.114*side,-.261+sway,.092))
     v1=Vec((2.59*side,-1.547-.169*j,1.706+.018*sway))
     tmp=(v1-origin);v1=origin+tmp.normalized()*min(tmp.length,.493)
     v=v0.lerp(v1,lift)
     d=Vec((side*.252+.042*math.sin(sec*4),-.071+sway,1.)).lerp((Vec((side*2.581,-1.374,2.607))-v).normalized(),lift)
     weapon(torches[k],v,d)
     grip(k,j,v,d,.021,extra=-.07)
     change(heads[k],'delta_rotation_euler',(-.371*lift,.017*side,.59*side*lift))
     change(heads[k].parent,'delta_rotation_euler',(-.107*lift,0,.342*side*lift))
   if sid=='d14':
    gone=sc(t,.312,.581);bounce=sc(t,.581,.784)
    change(heads[11].parent.parent,'delta_location',(.059+.516*gone-.045*bounce,.042-.105*gone,0))
    change(heads[11].parent,'delta_rotation_euler',(-.322*gone+.132*bounce,.021,.128*gone))
    aim((.163+.578*gone,-5.803+.185*t,1.412),(.276+.29*gone,-1.817,1.063),36)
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
 if pl=='raid':night_flame(s)
def white_charger(s,meta):
 # L315–321: the officer loses a WHITE mount. The horse acquired by Yang later in d38 must remain bay.
 prev=s.objects['坐骑'];target=s.objects['坐骑.001']
 cast=next(q for q in meta['cuts']if q['sid']=='d18')
 a=cast['start'];b=cast['end']
 def legs(o):return sorted([x for x in o.children if x.name.startswith('马肩')],key=lambda x:tuple(round(k,3)for k in x.location))
 def cpy(o,q,f):
  for k in ('location','rotation_euler','scale'):
   setattr(q,k,getattr(o,k));q.keyframe_insert(k,frame=f)
 def knee(o):return next(q for q in o.children if q.name.startswith('马膝'))
 pairs=list(zip(legs(prev),legs(target),strict=True))
 assert len(pairs)==4
 s.frame_set(a-1);cpy(target,target,a-1);cpy(prev,prev,a-1)
 s.frame_set(b+1);cpy(target,target,b+1);cpy(prev,prev,b+1)
 for f in range(a,b+1):
  s.frame_set(f);cpy(prev,target,f)
  for p,q in pairs:cpy(p,q,f);cpy(knee(p),knee(q),f)
  # Save all source poses first. Consecutive scale keys may alter interpolated values of prev.
  target.scale=(1,)*3;target.keyframe_insert('scale',frame=f)
 for f in (a,b):
  prev.scale=(.00001,)*3;prev.keyframe_insert('scale',frame=f)
 for f in range(a+1,b):
  prev.scale=(.00001,)*3;prev.keyframe_insert('scale',frame=f)
 rng=np.random.default_rng(18)
 pale=stitchmat('夜奔 · 青白马',(.685,.64,.559),.47,.36)
 grey=stitchmat('夜奔 · 白马褐鬃',(.363,.333,.296),.55,.285)
 frost=stitchmat('夜奔 · 白马银鬃',(.732,.663,.552),.56,.33)
 warm=stitchmat('夜奔 · 深色鼻梁',(.297,.228,.193),.47,.11)
 count=0
 for ob in target.children_recursive:
  if not getattr(ob,'data',None)or not ob.material_slots:continue
  ms=ob.material_slots[0].material
  if not ms:continue
  if ob.name.startswith(('马颈','马头','颊肌','马身','马腿','竖耳'))or '673A24'in ms.name:color=pale
  elif ob.name.startswith(('鬃毛','马尾')):color=grey if rng.random()<.44 else frost
  elif ob.name.startswith('鼻梁'):color=warm
  else:continue
  if ob.data.users>1:ob.data=ob.data.copy()
  ob.data.materials.clear();ob.data.materials.append(color);count+=1
 print('白马',count,flush=True)
 assert count>10
 target['原著']='第一回第315行，白马。d18 至 d22。'
 prev['用途']='火巷抢马后追兵，接下一场柳树道上的栗马。'
 s.frame_set(1)
def night_flame(s):
 # Fast animated colour falloff within every 3D flame. Geometry follows the ignition already marked in the rig.
 m=bpy.data.materials.new('屋檐 · 松烟与灯心');m.diffuse_color=(.96,.209,.016,1);m.use_nodes=True
 nt=m.node_tree;nt.nodes.clear();N=nt.nodes.new;L=nt.links.new
 def math_op(op,x,y):
  ob=N('ShaderNodeMath');ob.operation=op
  for idx,val in enumerate([x,y]):
   if isinstance(val,(int,float)):ob.inputs[idx].default_value=val
   else:L(val,ob.inputs[idx])
  return ob.outputs[0]
 c=N('ShaderNodeTexCoord')
 z=N('ShaderNodeSeparateXYZ');L(c.outputs['Generated'],z.inputs[0])
 jitter=N('ShaderNodeTexNoise');jitter.noise_dimensions='4D';jitter.inputs['Scale'].default_value=6.3;jitter.inputs['Detail'].default_value=3.0
 L(c.outputs['Object'],jitter.inputs[0])
 # In the absence of a simulator advect the surface field in fourth dimension, with no scripts on file load.
 for f,val in [(1,0.),(s.frame_end,s.frame_end*.121)]:
  jitter.inputs['W'].default_value=val;jitter.inputs['W'].keyframe_insert('default_value',frame=f)
 r=N('ShaderNodeValToRGB');r.color_ramp.interpolation='EASE'
 for j,(t,col)in enumerate([(0,(1,.837,.342)),(1,(.152,.013,.003)),(.23,(1,.585,.088)),(.44,(1,.247,.027)),(.692,(.993,.082,.008)),(.886,(.512,.011,.002))]):
  item=r.color_ramp.elements[j]if j<2 else r.color_ramp.elements.new(t)
  item.color=(*col,1)
 masked=math_op('ADD',math_op('MULTIPLY',z.outputs[2],.756),math_op('MULTIPLY',math_op('SUBTRACT',jitter.outputs[0],.411),1.14))
 L(masked,r.inputs[0]);rad=N('ShaderNodeEmission')
 L(r.outputs[0],rad.inputs[0]);L(math_op('MULTIPLY',math_op('MAXIMUM',.12,math_op('SUBTRACT',1,masked)),3.39),rad.inputs[1])
 clear=N('ShaderNodeBsdfTransparent');mix=N('ShaderNodeMixShader')
 alpha=math_op('MULTIPLY',math_op('SUBTRACT',masked,.501),2.47)
 L(alpha,mix.inputs[0]);L(rad.outputs[0],mix.inputs[1]);L(clear.outputs[0],mix.inputs[2]);out=N('ShaderNodeOutputMaterial');L(mix.outputs[0],out.inputs[0])
 for j,o in enumerate([x for x in s.objects if x.name.startswith('火舌')]):
  o.data.materials.clear();o.data.materials.append(m)
  # Bring licks into contact with the blackened eaves. A few small tips peel off into the current.
  o.parent.location.y=-1.324;o.parent.location.z=2.61
  o.location.z=.023+.028*math.cos(j*121.801)+(.078 if j%5==0 else 0)
  o.location.y*=.641
  o.delta_scale=(.641+.194*math.sin(j*5.428),.733,1.258+.364*math.cos(j*4.61))
  mod=o.modifiers.new('液面','SUBSURF');mod.levels=1;mod.render_levels=1
  for v in o.data.vertices:
   h=v.co.z
   v.co.x+=.044*math.sin(j+.6+9*h)*h
   if h>.37:v.co.x+=.084*h
 for o in s.objects:
  if o.name.startswith('麻炬明焰'):
   o.data.materials.clear();o.data.materials.append(m)
 if hasattr(s.cycles,'transparent_max_bounces'):s.cycles.transparent_max_bounces=6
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

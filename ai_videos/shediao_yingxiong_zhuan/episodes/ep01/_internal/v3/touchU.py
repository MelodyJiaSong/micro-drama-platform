"""把刀鞘、赠剑与片尾翻碗的手指做成可以拆开的局部动画。原走位层保持不变。"""
from mathutils import Matrix as Mat,Vector as Vec,Quaternion as Quat
def arc1(title,parent,pts,d,material,rr=None):
 cu=bpy.data.curves.new(title,'CURVE');cu.dimensions='3D';cu.resolution_u=3;cu.bevel_depth=d;cu.bevel_resolution=2;cu.use_fill_caps=True
 v=cu.splines.new('BEZIER');v.bezier_points.add(len(pts)-1)
 for i,(p,c)in enumerate(zip(v.bezier_points,pts)):
  p.co=c;p.radius=rr[i]if rr else 1;p.handle_left_type='AUTO';p.handle_right_type='AUTO'
 cu.materials.append(material);return add(title,cu,parent)
def ring1(o,mat,z,r,depth=.0015,m=32,prefix='金扣'):
 v=[];f=[]
 for i in range(m):
  a=math.tau*i/m
  for j in range(7):
   b=math.tau*j/7;u=r+depth*math.cos(b)
   v.append((u*math.cos(a),u*math.sin(a),z+depth*math.sin(b)))
   e=(i+1)%m;q=(j+1)%7;f.append((i*7+j,e*7+j,e*7+q,i*7+q))
 me=bpy.data.meshes.new(prefix);me.from_pydata(v,[],f);me.materials.append(mat);me.polygons.foreach_set('use_smooth',[True]*len(f));return add(prefix,me,o)
def panel(o,name,mat,pts):
 n=48;v=[];f=[]
 for i,(z,r) in enumerate(pts):
  for j in range(n):
   a=j*math.tau/n;v.append((r*math.cos(a),r*math.sin(a),z))
   if i:
    a=(i-1)*n+j;b=(i-1)*n+(j+1)%n
    f.append((a,b,b+n,a+n))
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],f);mesh.materials.append(mat);mesh.polygons.foreach_set('use_smooth',[True]*len(f))
 return add(name,mesh,o)
def metal_u(label,rgba,rough=.39,m=.71):
 mat=stitchmat(label,rgba,rough,0)
 mat.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=m
 return mat
def copyStatic(o,target):
 for child in list(o.children):
  ob=child.copy();ob.animation_data_clear();ob.parent=target;s.collection.objects.link(ob)
def lettering(s):
 # Use local type outlines only; the deliverable contains two tiny curved inlay meshes, no font file.
 src=Path('C:/Windows/Fonts/simkai.ttf');assert src.is_file()
 font=bpy.data.fonts.load(str(src))
 letters={}
 for name in ('郭靖','杨康'):
  cu=bpy.data.curves.new('笔画底稿','FONT');cu.font=font;cu.body=name;cu.size=1.;cu.resolution_u=4;cu.extrude=.006
  text=add('试字',cu,None);bpy.context.view_layer.update()
  obj=text.evaluated_get(bpy.context.evaluated_depsgraph_get());m=bpy.data.meshes.new_from_object(obj)
  bpy.data.objects.remove(text,do_unlink=True);bpy.data.curves.remove(cu)
  assert len(m.vertices)>50
  xyz=np.asarray([p.co[:]for p in m.vertices]);mid=(xyz.max(axis=0)+xyz.min(axis=0))*.5
  xy0=(xyz-mid)*.0633/np.ptp(xyz[:,0])
  letters[name]=(m,xy0)
 bpy.data.fonts.remove(font)
 return letters
def inscribe(ob,word,letters,engrave=False):
 gold=metal_u('暗金花丝',(.673,.348,.085),.34,.8);bronze=metal_u('鎏金旧铜',(.339,.126,.031),.46,.67)
 dark=metal_u('青钢',(.037,.086,.077),.44,.48)
 ebony=metal_u('乌木',(.029,.013,.008),.36,.073)
 # The blade names are cut into the ebony grips. Do not cover the centre of the grip with cord.
 leather=stitchmat('柄上绦线',(.097,.035,.009),.634,.04)
 for child in list(ob.children):
  if child.name.startswith('金错纹'):child.hide_render=True
  if child.name.split('.')[0]in ('短剑吞口','护手','鞘','剑柄'):
   me=child.data
   if me.users>1:child.data=me.copy()
   me=child.data
   me.materials.clear();me.materials.append(dark if child.name.startswith('鞘')else ebony if child.name.startswith('剑柄')else bronze)
   me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
   bv=child.modifiers.new('磨边','BEVEL');bv.segments=3;bv.width=.0012
 for z in [.19,.193,.195,.299,.302,.305,.308]:ring1(ob,leather,z,.0213,.0016)
 for z in [.198,.294]:ring1(ob,gold,z,.0211,.00085)
 panel(ob,'乌木握把',ebony,[(.176,.0212),(.201,.022),(.248,.022),(.303,.022),(.314,.0213)])
 for z,r in [(-.122,.0375),(-.109,.0376),(-.102,.0269),(-.098,.0269),(.137,.0338),(.144,.034),(.159,.038),(.18,.0376),(.19,.038),(.316,.038),(.324,.038)]:ring1(ob,gold,z,r,.00086)
 for h in [-.077,.121]:
  pts=[]
  for i in range(65):
   a=i*math.tau/64;z=h+.005*math.cos(8*a);r=.026+.008*(z+.116)/.277+.0009
   pts.append((r*math.cos(a),r*math.sin(a),z))
  arc1('回纹',ob,pts,.0009,gold)
 m,p=letters[word]
 m=m.copy();m.name=word+' · 细金线';m.materials.append(gold)
 for pt,(a,b,w)in zip(m.vertices,p):
  u=a+.2468
  angle=(.814 if engrave else .38)+b/.022
  r=.02222+w
  pt.co=(-r*math.sin(angle),-r*math.cos(angle),u)
 m.update();glyph=add('剑柄铭文 · '+word,m,ob)
 glyph['名字']=word
 if engrave and word=='杨康':
  for axis in range(6):
   lo=-.03+axis*.0102;hi=lo+.0102
   verts=[v.co[:] for v in m.vertices]
   faces=[poly.vertices[:]for poly in m.polygons if (lo if axis>0 else -.1)<=poly.center.z-.2468<(hi if axis<5 else .1)]
   sub=bpy.data.meshes.new('杨康 · 细刻');sub.from_pydata(verts,[],faces);sub.materials.append(gold)
   item=add('落刀 · '+str(axis+1),sub,ob)
   for fr,scale in ((1964+axis*10,.00001),(1965+axis*10,1)):
    item.scale=(scale,)*3;item.keyframe_insert('scale',frame=fr)
  glyph.hide_render=True
 return glyph
def gloss(o,k):
 rgb={2:(.358,.164,.083),3:(.451,.225,.122),5:(.475,.237,.138),6:(.584,.32,.198),7:(.341,.136,.071)}
 col=rgb[k]
 skin=stitchmat('掌色'+str(k),col,.52,.016)
 nail=stitchmat('甲色'+str(k),tuple(c*1.04+.092 for c in col),.39,.012)
 def ell(n,c,r,rotation=(0,0,0),isNail=False):
  q=oval3(n+str(k),o,c,r,(*col,1),20)
  q.data.materials.clear();q.data.materials.append(nail if isNail else skin);q.rotation_euler=rotation
  return q
 def draw(n,pts,d,wr):
  ob=arc1(n,o,pts,d,skin,wr)
  ell(n+'掌指',pts[0],(d*wr[0],)*3)
  ell(n+'末端',pts[-1],(d*wr[-1],)*3)
  return ob
 return ell,draw
def wrap(o,k,j,r,spare=False):
 ell,draw=gloss(o,k);a=1-2*j
 # Local +Y faces the wrist and forearm. The four pads lie on the opposite side of the shaft.
 ell('手背',(a*.018,r+.023,.001),(.030,.035,.047),(0,.026,-a*.41))
 draw('腕侧',[(a*.002,r+.065,.008),(a*.012,r+.047,.005),(a*.027,r+.023,.0)],.024,[1.23,1.38,1.08])
 for i in range(4):
  radius=.0108-.00054*i;z=.029-i*.0192;x=r+.009
  p=[(a*(x-.002),r+.032,z),(a*(x+.004),r*.68,z-.001),(a*x,-r*.54,z-.0025),(a*r*.21,-r-.009,z-.0038),(-a*min(.020,r*.8),-r-.003,z-.0044),(-a*(r+.004),-r*.56,z-.0032)]
  draw('环握',p,radius,[1.23,1.15,.98,1,.92,.797]);ell('弯指甲',(-a*(r+.008),-.684*r,z-.0025),(.0026,.006,.0058),(0,0,-a*.39),True)
 draw('扣指',[(-a*.006,r+.038,.015),(-a*(r+.003),r+.012,.037),(-a*(r+.011),.004,.041),(-a*r*.84,-r*.98,.032),(-a*.006,-r-.021,.012)],.012,[1.52,1.29,1.16,.939,.849])
 ell('拇甲',(-a*.009,-r-.031,.017),(.0077,.0017,.0075),(0,.14,0),True)
def reach_hand(o,k,pose):
 # +X is the direction of fingers. Both points of the forearm join at x=0.
 ell,draw=gloss(o,k);is_woman=(k==6)
 if pose=='pulse':
  # index and middle finger pads touch the inner side of the wrist at the radial artery
  ell('把脉掌',( .052,.002,.018),(.060,.049,.024),(0,-.078,.062))
  draw('手腕',[(-.034,.009,-.012),(-.002,0,0),(.043,.003,.016)],.029,[1.12,1.21,1.14])
  for i in range(4):
   y=(i-1.5)*.021
   if i<2:
    p=[(.074,y,.023),(.109,y,.021),(.142,y,.014),(.16-.003*i,y,-.007),(.163-.005*i,y,-.035)]
   else:
    p=[(.071,y,.015),(.101,y,.016),(.116,y,-.003),(.103,y,-.017),(.087,y,-.024)]
   d=.0104-.00051*i;draw('搭脉',p,d,[1.16,1.116,1,.89,.89])
   if i<2:ell('甲',(.172-.005*i,y,-.028),(.00148,.0064,.0071),(0,.04,0),True)
  draw('拇指',[(.012,-.027,-.002),(.052,-.052,-.004),(.082,-.068,.002),(.106,-.074,-.015)],.012,[1.51,1.29,1.07,.884])
 elif pose=='take':
  ell('手掌',(.054,0,-.007),(.06,.048,.023),(0,-.04,0))
  draw('伸臂',[(-.022,.004,.014),(.014,.001,-.001),(.048,0,-.008)],.027,[1.26,1.29,1.13])
  for i in range(4):
   y=(i-1.5)*.0196
   x=[.163,.17,.16,.146][i]
   p=[(.073,y,-.009),(.113,y,-.008),(x-.006,y,.011),(x,y,.044),(x-.014,y,.063),(x-.03,y,.069)]
   d=.0097-.00046*i;draw('合手',p,d,[1.29,1.065,1,1,.948,.91]);ell('甲',(x-.023,y,.077),(.007,.005,.0014),(0,.29,0),True)
  draw('拇指',[(.022,.032,.002),(.041,.048,.024),(.074,.045,.057),(.106,.023,.063)],.014,[1.65,1.22,.951,.846])
 else:
  ell('掌内',(.052,0,.0),(.055,.039,.019),(0,-.016,0))
  draw('细腕',[(-.041,.002,-.001),(-.019,0,.0),(.006,.0,.0),(.036,.002,0)],.0237,[1.16,1.20,1.155,1.14])
  for i in range(4):
   y=(i-1.5)*.0177;x=[.157,.17,.159,.141][i]
   p=[(.071,y,-.001),(.101,y,.0),(x-.025,y*1.08,.007),(x-.011,y*1.106,.016),(x,y*1.102,.025)]
   d=.0091-.00057*i;draw('伸指',p,d,[1.25,1.16,.96,.899,.833]);ell('甲',(x-.002,y*1.102,.016),(.0066,.005,.00141),(0,-.57,0),True)
  draw('纤拇',[(.017,.017,.0),(.038,.036,.005),(.072,.054,.022),(.096,.048,.042)],.0116,[1.62,1.36,1.005,.872])
def manual(s,pl):
 if pl not in ('home','guo','last'):return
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
 if pl!='last':letters=lettering(s)
 for cp in meta['cuts']:
  sid=cp['sid'];fr=cp['start'];to=cp['end'];hands={};prev={};gap=[]
  if sid not in ('c13','c14','d12','c19','c20','c24','c25','c26','f20'):continue
  s.frame_set((fr+to)//2)
  slots=sorted([o for o in s.objects if o.name.startswith('绿鞘短剑')and o.type=='EMPTY'and o.matrix_world.to_scale().x>.10],key=lambda o:o.name)
  if sid in ('c13','c14','d12'):
   if sid=='d12':
    makeHand(3,1);makeHand(6,0)
    reach_hand(hands[3,1][0],3,'take');reach_hand(hands[6,0][0],6,'rest')
    for h in (heads[3],heads[6],heads[3].parent,heads[6].parent):
     for key in (fr-1,to+1):insert(h,'delta_rotation_euler',(0,0,0),key)
   else:
    makeHand(7,0);makeHand(6,1)
    reach_hand(hands[7,0][0],7,'pulse');reach_hand(hands[6,1][0],6,'rest')
  if sid=='c19':
   assert len(slots)==2
   for j,w in enumerate(slots):
    w.location.x=-2.341;w.location.y=1.612+.134*j
    inscribe(w,['郭靖','杨康'][j],letters,True)
   knife=next(o for o in s.objects if o.name.startswith('匕首')and o.type=='EMPTY'and o.matrix_world.to_scale().x>.1)
   detach(knife);makeHand(7,0,.027);makeHand(7,1,.02)
  if sid=='c20':
   assert len(slots)==2
   for j,o in enumerate(slots):
    detach(o);inscribe(o,['杨康','郭靖'][j],letters)
    makeHand(7,j,.028)
  if sid=='c24':
   assert len(slots)==2
   for j,o in enumerate(slots):
    detach(o);inscribe(o,['郭靖','杨康'][j],letters)
    k=2+j
    for frf in (fr-1,to+1):
     insert(heads[k].parent,'delta_location',(0,0,0),frf)
     insert(heads[k].parent,'delta_rotation_euler',(0,0,0),frf)
    makeHand(k,1,.021);makeHand(5-k,0,.029)
  if sid in ('c25','c26'):
   if sid=='c25':sword=newcopy(next(o for o in s.objects if o.name.startswith('绿鞘短剑')),'带回家的短剑')
   else:
    assert len(slots)==1;sword=slots[0];detach(sword)
   inscribe(sword,'杨康',letters)
   makeHand(2,0,.032);makeHand(5,1,.028)
  if sid=='f20':
   s.frame_set(fr)
   dish=next(o for o in s.objects if not o.parent and o.name.startswith('陶碗')and o.scale.x>.1 and (o.location-Vec((-.1,.043,.729))).length<.003)
   detach(dish);pal=makeHand(6,0)
   flip_palm(pal)
   for o in s.objects[:]:
    if o.name.startswith('陶碗')and o.type=='EMPTY'and not o.parent:
     ring1(o,metal_u('陶边',(.147,.070,.038),.46,.11),.083,.109,.00192)
     ring1(o,metal_u('碗底圈',(.207,.109,.048),.47,.13),.005,.040,.003)
  for f in range(fr,to+1):
   s.frame_set(f);t=(f-fr)/(to-fr);sec=(f-fr)/24
   if sid in ('c13','c14'):
    c=sid=='c13';u=sc(t,.11,.543)if c else 1;end=0 if c else sc(t,.034,.574);low=0 if c else sc(t,.38,.923)
    x=Vec((-1.978+.051*(1-u)+.097*low,1.958+.075*(1-u)+.014*low,.886+.017*u-.064*low))
    z=Quat((0,0,1),-2.592-.12*(1-u)+.119*low)
    # relaxed dorsal wrist lifted off the board
    ws=hands[6,1][0];place(ws,x,z)
    ik(6,1,x,z,-.053)
    y=x+Vec((-.148-.049*(1-u)-.136*end,.073+.046*end,.068+.072*(1-u)+.084*math.sin(end*math.pi)-.064*end))
    r=Quat((0,0,1),-.395-.13*end)@Quat((0,1,0),-.084*(1-u)+.03*end)
    ps=hands[7,0][0];place(ps,y,r);ik(7,0,y,r,-1.335)
    forwardHand(6,0,(-1.554,1.876,.858),(-.357,-.96,-.044))
    forwardHand(7,1,(-2.452,1.914,.859),(.692,-.704,-.046))
   if sid=='d12':
    look=sc(t,.17,.534);come=sc(t,.278,.578);duck=sc(t,.732,.967);a=look-.456*duck
    insert(heads[3].parent,'delta_rotation_euler',(.045*look,0,-1.006*a),f)
    insert(heads[3],'delta_rotation_euler',(.042*come-.041*duck,0,-0.914*sc(t,.112,.45)+.624*duck),f)
    insert(heads[6],'delta_rotation_euler',(.209-.394*sc(t,.339,.641),0,.593*sc(t,.385,.644)),f)
    insert(heads[6].parent,'delta_rotation_euler',(.038,-.031,.136*come),f)
    bpy.context.view_layer.update()
    meet=Vec((-.954+.043*duck,-.044+.057*duck,1.084+.044*look-.054*duck))
    u=Vec((-1.061,-.047,.967)).lerp(meet,sc(t,.035,.455))
    q=Quat((0,0,1),-.153+.167*duck)@Quat((0,1,0),-.067)
    place(hands[6,0][0],u,q);ik(6,0,u,q,-.173)
    aim=u+q@Vec((.15,.0,-.034))
    y=Vec((-.457,-.063,.841)).lerp(aim,come)
    y.z-=.082*math.sin(come*math.pi)
    z=q@Quat((0,0,1),math.pi-.45*(1-come))
    place(hands[3,1][0],y,z);ik(3,1,y,z,-.062)
    forwardHand(3,0,(-.163+.021*come,.173-.184*duck,.979-.258*look+.184*duck),(.888,-.448,-.224))
    forwardHand(6,1,(-1.338+.103*come,-.061,1.027+.118*come),(.71,.612,.33))
   if sid=='c19':
    # The tip tracks the upper arc of the ebony handle, away from the supporting hand, 13–22 mm below the gold.
    u=sc(t,.03,.78)
    hit=sc(t,.026,.112)-sc(t,.738,.925)
    sweep=(.73*math.sin(t*51.37)+.26*math.cos(t*103.9))*hit
    p=Vec((-2.124+.0613*u+.003*math.sin(t*68)*hit,1.746-.013+.008*sweep,.847+.0211+.071*(1-hit)-.0046*(1.-sweep)))
    ax=Vec((.265, -.142, -.938)).normalized()
    g=p-.235*ax
    weapon(knife,g,ax)
    grip(7,1,g,-ax,.020,roll=-.29)
    grip(7,0,Vec((-2.017,1.752,.862)),Vec((1,0,0)),.027,away=(0,.71,.32),roll=-.58)
   if sid=='c20':
    offer=sc(t,.13,.672);pause=sc(t,.81,1)
    for j,o in enumerate(slots):
     sign=1-2*j
     x=Vec((-2.01+sign*(.159+.024*offer),1.941-.182*offer+.016*pause,.939+.031*math.sin(t*math.pi)))
     axis=Vec((sign*.686,-.686,.261-.181*offer)).normalized()
     weapon(o,x-.019*axis,axis,1.68)
     grip(7,j,x,axis,.028,away=(.582*sign,.532,-.665),roll=sign*.135)
   if sid=='c24':
    lie=sc(t,.07,.463)-sc(t,.67,.954)
    for role in (2,3):
     body=heads[role].parent
     delta=Vec((.085 if role==2 else -.085,.015,-.007))*lie
     step=body.parent.matrix_world.inverted_safe().to_quaternion()@delta
     insert(body,'delta_rotation_euler',(math.radians(13.4*lie),0,0),f)
     insert(body,'delta_location',step,f)
    bpy.context.view_layer.update()
    send=sc(t,.125,.481);take=sc(t,.675,.969);release=sc(t,.613,.882);accept=sc(t,.252,.538)
    for j,o in enumerate(slots):
     k=2+j;other=5-k;sign=1-2*j
     start=Vec((-2.026-sign*.246,.734+.239*j,.966))
     meet=Vec((-2.046-sign*.008,.729+.235*j,.98-.014*j))
     end=Vec((-2.011+sign*.252,.697+.252*j,.959))
     x=start.lerp(meet,send).lerp(end,take)
     x.z+=.036*math.sin(math.pi*send)+.017*math.sin(math.pi*take)
     axis=Vec((-.33*sign-.13*sign*lie+.11*sign*take,-.29+.08*j,.965)).normalized()
     weapon(o,x,axis,sign*.17)
     p=x+axis*.249;u=x+axis*.027
     p=p.lerp(Vec((-2.358 if not j else -1.657,.604+.21*j,.913)),release)
     u=Vec((-1.683 if not j else -2.304,.697+.173*j,.921)).lerp(u,accept)
     grip(k,1,p,axis,.021,roll=.06*sign)
     grip(other,0,u,axis,.029,roll=-.17*sign)
   if sid in ('c25','c26'):
    p=sc(t,.046,.67);v=sc(t,.72,.96);later=sid=='c26'
    if not later:
     x=Vec((-.4,.109,.844)).lerp(Vec((-.439,.194,.879)),p);x.z+=.035*math.sin(math.pi*p)
     d=Vec((.957,-.091,.125+.017*p)).normalized()
    else:
     x=Vec((-.439,.194,.879)).lerp(Vec((-.463,.217,.918)),p)
     d=Vec((.957,-.091+.051*p,.142+.055*p)).normalized()
    weapon(sword,x,d,.14)
    grip(2,0,x+d*.121,d,.032,away=(0,-.792,-.42),roll=-.27)
    grip(5,1,x-d*.026,d,.028,away=(0,-.43,-.95),roll=.17)
    forwardHand(5,0,(-.477,.3,.747+.042*p),(.31,-.758,-.41))
    forwardHand(2,1,(-.161,.272,.651+.03*v),(-.68,-.58,-.57))
   if sid=='f20':
    u=sc(sec,.21,1.455);lift=math.sin(math.pi*u)
    center=Vec((-.10+.030*u,.043-.193*u,.729+.089*u+.112*lift))
    turn=Quat((0,1,0),math.pi*u);place(dish,center,turn)
    hold=sc(sec,.0,.15);draw=sc(sec,1.752,3.088)
    retreat=Vec((-.546,-.131,.602))
    # Back rim follows the ceramic, then the thumb trails off the high lip and the hand returns to the actress.
    bridge=center+turn@Vec((-.022,.097,.078))
    safe=Vec((-.178,.137,.882)).lerp(bridge,hold)
    safe.z+=.126*math.sin(draw*math.pi)
    pos=safe.lerp(retreat,draw)
    pos.x-=.113*math.sin(draw*math.pi)
    pos.z+=.186*math.sin(draw*math.pi)**1.33
    pos.y+=.112*math.sin(draw*math.pi)
    roll=turn.slerp(Quat((1,0,0),-.6),0.)@Quat((0,0,1),-.14)
    roll=roll.slerp(Quat((0,1,0),1.57),draw)
    place(pal,pos,roll)
    ik(6,0,pos+roll@Vec((-.004,.099,.000)),roll,-.08)
    forwardHand(6,1,(-.631,-.236,.617+.086*draw),(.47,-.233,-.85))
  print('腕部伸长',sid,max(gap),flush=True)
 s.frame_set(1)
def flip_palm(o):
 ell,draw=gloss(o,6)
 # Pinch the back lip from above with four slightly staggered fingers. The thumb stays on the outside.
 ell('掌心',(.0,.046,.021),(.043,.046,.021),(.23,.06,-.1))
 draw('掌缘',[(.002,.101,0),(-.002,.06,.014),(-.002,.036,.017)],.0218,[1.38,1.34,1.44])
 for i in range(4):
  x=(i-1.5)*.019;d=.0087-.00031*i;y=-.003-((x-.022)/.105)**2*.051;z=-.015+.007*abs(i-1)
  pts=[(x,.048,.023),(x*.98,.016,.025),(x,y-.008,.025),(x*.93,y-.019,.013),(x*.86,y-.021,z)]
  draw('压沿',pts,d,[1.36,1.09,1.06,.96,.889])
  ell('指甲',(x*.86,y-.028,z+.005),(.0054,.00175,.0074),(-.099,0,0),True)
 draw('拇指',[(-.019,.06,.015),(-.044,.039,.007),(-.047,.013,-.012),(-.027,-.003,-.027)],.01256,[1.46,1.21,.97,.83])
 ell('拇甲',(-.028,-.002,-.035),(.0062,.0079,.002),(-.37,.19,0),True)
def art(s,pl):
 if pl=='home':
  meta=json.loads((base/'sets'/pl/'scene.json').read_text(encoding='utf8'))
  cam=s.camera
  for cp in meta['cuts']:
   sid=cp['sid'];fr=cp['start'];to=cp['end']
   if sid not in ('c24','c20','c19','c13'):continue
   for f in range(fr,to+1):
    t=(f-fr)/(to-fr)
    if sid=='c13':pos=Vec((-2.321+.097*t,1.015+.031*t,1.329+.016*t));dest=Vec((-1.984,2.073,.977));lens=34+4*t
    if sid=='c19':pos=Vec((-1.924-.035*t,1.115+.056*t,1.413-.022*t));dest=Vec((-2.113,1.671+.031*t,.851));lens=67
    if sid=='c24':pos=Vec((-2.397+.074*t,1.908-.08*t,1.578+.036*t));dest=Vec((-2.029,.818,1.048));lens=32
    if sid=='c20':pos=Vec((-2.027+.115*t,.57+.084*t,1.291-.021*t));dest=Vec((-2.01,2.028,1.02));lens=40
    cam.location=pos;cam.rotation_euler=(dest-pos).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens;cam.data.dof.focus_distance=(dest-pos).length
    cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
    cam.data.keyframe_insert('lens',frame=f);cam.data.dof.keyframe_insert('focus_distance',frame=f)
 s.frame_set(1)

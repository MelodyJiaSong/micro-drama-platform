"""碗在两人之间的接力。碗心和两组腕部从同一坐标系出发，重算肩、肘；不把无关两组手指叠在同一侧。
用于本集布景，2026年12月。只对三次递食与病榻近景做二次调度。"""
def transfers(s,pl):
 from mathutils import Vector as V,Quaternion as Q
 if pl not in ('home','bed','shed'):return
 import math
 meta=json.loads((base/'sets'/pl/'scene.json').read_text('utf8'))
 if pl=='shed':
  # Displace the back light away from the bowl's line of sight across the whole room.
  for ob in list(s.objects):
   if ob.name.split('.')[0]in ('灯脚','油盘','灯芯','夜灯'):ob.location+=V((.243,.022,.195))
  # A cast iron candlestick extension below the existing lamp. Clear of both the transfer and the eyeline.
  xs=[];faces=[]
  for z,r in [(0.,.085),(.009,.085),(.014,.079),(.028,.047),(.039,.033),(.05,.03),(.055,.034),(.066,.034),(.07,.027),(.145,.023),(.159,.041),(.167,.041),(.171,.047),(.181,.048),(.19,.061),(.203,.064),(.206,.001)]:
   ns=len(xs)
   for j in range(36):
    a=j*math.tau/36;xs.append((r*math.cos(a),r*math.sin(a),z))
    if ns:
     k=(j+1)%36;faces.append((ns-36+j,ns-36+k,ns+k,ns+j))
  me=bpy.data.meshes.new('高足灯座');me.from_pydata(xs,[],faces);me.materials.append(stitchmat('铁锈金',(.123,.061,.021),.38,.021))
  add('高足灯座',me,None,(.12,.517,.728))
 heads={int(o['portrait']):o.parent for o in list(s.objects)if o.get('portrait','')}
 def sub(o,q):return next(x for x in o.children if x.name.startswith(q))
 def setval(o,key,v,f):setattr(o,key,v);o.keyframe_insert(key,frame=f)
 def zero(o,key):
  for f in [fr-1,to+1]:setval(o,key,(0,0,0),f)
 def turn(o,q,f):
  a=q.to_euler('XYZ',prev.get(o,o.rotation_euler));prev[o]=a.copy();setval(o,'rotation_euler',a,f)
 def rig(k):
  bod=heads[k].parent
  arms=[]
  for a in sorted([x for x in bod.children if x.name.startswith('肩')and x.type=='EMPTY'],key=lambda t:-t.location.x):
   v=sub(a,'肘');wr=sub(v,'掌根');arms.append((a,v,wr))
   for key in ('指掌','握持位'):
    o=sub(wr,key)
    for f in [fr-1,fr,to,to+1]:
     s.frame_set(f)
     setval(o,'scale',(1e-5,)*3 if f in (fr,to) else o.scale.copy(),f)
  return bod,arms
 def cl(t,a=0,b=1):
  w=max(0,min(1,(t-a)/(b-a)));return w*w*(3-2*w)
 def rad(a):return math.radians(a)
 def pose(g,k,f,pitch=0,delta=0,push=0,gaze=0):
  body=g[keys.index(k)][0]
  # Head and shoulders turn more moderately than the hips.
  setval(body,'delta_rotation_euler',(rad(pitch),0,rad(delta)),f)
  setval(body,'delta_location',(0,-push,0),f)
  h=heads[k]
  setval(h,'delta_rotation_euler',(rad(gaze-pitch*.67),0,rad(-delta*.14)),f)
 def align(body,arms,yaw,center,role,f,l):
  Z=V((0,0,-1))
  inv=body.matrix_world.inverted_safe();r=inv.to_quaternion()@yaw
  for j,(a,v,wr) in enumerate(arms):
   side=1-2*j
   goal=inv@(center+yaw@V((side*.094,.095,.055)))
   origin=a.location;d=goal-origin;dist=float(d.length)
   reach.append((dist,sid,f,role,side))
   direction=d.normalized();hint=V((side*(.84+.19*l),.14,-.93));axis=(hint-direction*hint.dot(direction)).normalized()
   dist=min(.604,dist);goal=origin+direction*dist
   d1=(dist*dist+.305**2-.30**2)/(2*dist)
   mid=origin+direction*d1+axis*math.sqrt(max(0,.305**2-d1**2))
   ar=Z.rotation_difference(mid-origin);vr=Z.rotation_difference(goal-mid)
   turn(a,ar,f);turn(v,ar.inverted()@vr,f);turn(wr,vr.inverted()@r,f)
 def carry(title,b):
  palm=bpy.data.objects.new(title,None);b.users_collection[0].objects.link(palm)
  palm.parent=b;palm.empty_display_size=.045
  return palm
 for cut in meta['cuts']:
  sid=cut['sid'];fr=cut['start'];to=cut['end'];prev={};reach=[]
  if sid not in ('c35','c37','e36','c41','e33','e35'):continue
  s.frame_set((fr+to)//2)
  dono={'c35':6,'c41':3}.get(sid,8);take=8 if dono==6 else 6
  both=sid in ('c35','c41','e36')
  keys=[dono,take]if both else[dono]
  if sid=='c37':s.frame_set(fr-1)
  cup=next(o for o in s.objects if o.type=='EMPTY' and o.parent==heads[dono].parent and o.name.startswith('陶碗') and o.scale.x>.1)
  if sid=='c37':
   src=cup;cup=src.copy();cup.animation_data_clear();s.collection.objects.link(cup)
   for ob in list(src.children):
    clone=ob.copy();clone.parent=cup;s.collection.objects.link(clone)
   for t2,val in [(fr-1,1e-5),(fr,1),(to,1),(to+1,1e-5)]:setval(cup,'scale',(val,)*3,t2)
   h=heads[6];b6=h.parent
   arm=sorted([o for o in b6.children if o.type=='EMPTY'and o.name.startswith('肩')],key=lambda x:x.location.x)[0]
   low=sub(arm,'肘');wr=sub(low,'掌根')
   for key in ('指掌','握持位'):
    ob=sub(wr,key)
    for ff in [fr-1,fr,to,to+1]:
     s.frame_set(ff);setval(ob,'scale',(1e-5,)*3 if ff in (fr,to)else ob.scale.copy(),ff)
   shh=add('示意噤声',None,wr)
   for ff,val in [(fr-1,1e-5),(fr,1),(to,1),(to+1,1e-5)]:setval(shh,'scale',(val,)*3,ff)
   name='食指轻点';shade=(.57,.302,.182,1)
   oval3(name,shh,(0.,.002,.039),(.033,.03,.055),shade)
   for j in range(3):
    bent=oval3(name,shh,(-.019+j*.019,.019,.063),(.011,.026,.022),shade);bent.rotation_euler.x=-.71
   oval3(name,shh,(.006,.033,.042),(.029,.012,.015),shade)
   oval3(name,shh,(.029,.002,.10),(.0097,.0093,.045),shade)
   oval3(name,shh,(.029,.002,.141),(.0081,.0079,.016),shade)
   oval3('食指甲',shh,(.029,-.005,.145),(.005,.0018,.0078),(.716,.411,.326,1))
  g=[rig(k)for k in keys]
  for k in keys: 
   for path in ('delta_rotation_euler','delta_location'):zero(heads[k].parent,path)
  cup.parent=None;cup.matrix_parent_inverse.identity()
  if both:
   a=carry('递碗指位',cup);b=carry('接碗指位',cup)
   for ob in list(cup.children):
    if ob.name.startswith(('托碗指掌','甲弧')):ob.parent=a
   b.rotation_euler.z=math.pi
   holdtea(b,heads[take],take)
   # The two opposed grips meet at a shallow offset: the donor keeps both thumbs on the rim,
   # the receiver's palms form a cradle under the bowl until the transfer is secure.
   for ob in list(b.children):
    if ob.type=='CURVE':
     for sp in ob.data.splines:
      for pt in sp.bezier_points:
       if pt.co.y<.04:pt.co.y=.04+(pt.co.y-.04)*.565
    elif ob.type=='MESH' and ob.location.y<.04:ob.location.y=.04+(ob.location.y-.04)*.565
  for f in [*range(fr,to,2),to]:
   t=(f-fr)/(to-fr);l=math.sin(math.pi*t)**2
   s.frame_set(f)
   if sid=='c35':
    approach=cl(t,.105,.503);send=cl(t,.202,.571);letgo=cl(t,.724,.985)
    angle=104+5*(1-approach)
    center=V((-.307,-.304,.914)).lerp(V((-.034,-.115,.873)),approach).lerp(V((.026,-.109,.866)),letgo)
    center.z+=.035*math.sin(math.pi*approach)
    pose(g,6,f,4+6*approach-3*letgo,8+10*approach,.016*approach,8+7*(1-approach))
    pose(g,8,f,7+4*send,-17-.6*send,.012*approach,13-6*send)
    reach_from=.26;draw=.091
   elif sid=='c37':
    angle=-59-6*l
    center=V((.161-.042*l,-.171+.039*l,.889-.061*l))
    pose(g,8,f,6-g[0][0].rotation_euler.x*180/math.pi+2*l,-12,.008,12-9*l)
    a1=cl(t,.31,.61)-.26*cl(t,.84,1)
    setval(h,'delta_rotation_euler',(rad(2+6*a1),rad(-3*l),rad(15-21*l)),f)
    bpy.context.view_layer.update()
    rot=Q((0,0,1),rad(26-7*l))@Q((1,0,0),rad(27-19*a1))
    point=h.matrix_world@V((-.019,-.153,.001))
    s0=V((-.384,-.56,.689)).lerp(point,a1)
    inv=b6.matrix_world.inverted_safe()
    goal=inv@(s0-rot@V((.029,.002,.151))*b6.matrix_world.to_scale().x)
    d=goal-arm.location;p=d.normalized();hint=V((-.9,.023,-.45));axis=(hint-p*hint.dot(p)).normalized()
    length=d.length;u=(length**2+.305**2-.30**2)/(2*length);mid=arm.location+p*u+axis*math.sqrt(max(0,.305**2-u**2))
    Z=V((0,0,-1));ar=Z.rotation_difference(mid-arm.location);vr=Z.rotation_difference(goal-mid)
    turn(arm,ar,f);turn(low,ar.inverted()@vr,f);turn(wr,vr.inverted()@inv.to_quaternion()@rot,f)
   elif sid=='c41':
    approach=cl(t,.054,.517);send=cl(t,.392,.721);letgo=cl(t,.79,1)
    angle=-82+4*approach
    center=V((-1.904,.799,.944)).lerp(V((-2.041,.784,.89)),approach).lerp(V((-2.092,.778,.88)),letgo)
    center.z+=.017*math.sin(math.pi*approach)
    pose(g,3,f,2+5*approach-3*letgo,-3-4*approach,0,7-6*send)
    pose(g,6,f,4+3*send,-2,.007*approach,8+7*send)
    reach_from=.123;draw=.096
   elif both:
    approach=cl(t,.065,.489);send=cl(t,.154,.539)*.73+.27*cl(t,.64,.753);letgo=cl(t,.88,1)
    angle=-73-2*approach
    center=V((.084,.221,1.114)).lerp(V((-.033,.157,.949)),approach).lerp(V((-.054,.159,.944)),letgo)
    center.z+=.021*math.sin(math.pi*approach)
    pose(g,8,f,15+9*approach,-16-3*approach,.027+.027*approach,19+6*approach)
    pose(g,6,f,2+4*send,15+6*send,.017*send,-14+18*send)
    reach_from=.226;draw=.052
   else:
    hold=.5-.5*math.cos(2*math.pi*t)
    angle=-70
    if sid=='e33':
     center=V((.091-.047*hold,.206,1.143-.051*hold))
     pose(g,8,f,14+6*hold,-14,.04,22)
    else:
     center=V((.132-.049*cl(t,.54,1),.228,1.157-.04*cl(t,.54,1)))
     pose(g,8,f,12+3*cl(t,.54,1),-16,.03,15)
   yaw=Q((0,0,1),rad(angle))
   setval(cup,'location',center,f);turn(cup,yaw,f)
   if both:
    aa=V((0,draw*letgo,-.012*letgo))
    bb=V((0,-.049-reach_from*(1-send),-.022-.062*(1-send)+.009*letgo))
    # Hands start at rest. The hesitation before she accepts the porridge is the second, shorter reach.
    if sid=='e36':
     bb.z-=.275*(1-cl(t,.11,.56));bb.x-=.034*(1-send)
    if sid=='c35':bb.z-=.083*(1-cl(t,0,.46))
    if sid=='c41':bb.z-=.057*(1-cl(t,.06,.57))
    setval(a,'location',aa,f);setval(b,'location',bb,f)
   else:aa=V()
   bpy.context.view_layer.update()
   align(*g[0],yaw,center+yaw@aa,dono,f,l)
   if both:align(*g[1],yaw@Q((0,0,1),math.pi),center+yaw@bb,take,f,l)
  print('伸臂上界',sid,*[max(v for v in reach if v[3]==k) for k in keys],flush=True)
 s.frame_set(1)

def emotion(s,pl):
 # Inner brow lift, lid tension and trembling lower lip are independent from phonemes.
 topo=np.load(base/'source/GEO-head_animation_realistic.npy',allow_pickle=False)
 x,y,z=topo.T;q=abs(x);cut=np.clip((-.087-y)*41,0,1)
 mesh={int(o['portrait']):o for o in list(s.objects)if o.get('portrait','')}
 meta=json.loads((base/'sets'/pl/'scene.json').read_text('utf8'))
 actors={}
 for k,o in mesh.items():
  key=o.shape_key_add(name='悲恸',from_mix=False)
  vals=np.empty(len(x)*3,'f');key.data.foreach_get('co',vals);co=vals.reshape(-1,3)
  inn=np.exp(-((q-.0205)/.0175)**2-((z-.333)/.014)**2)*cut
  top=np.exp(-((q-.038)/.0165)**2-((z-.317)/.007)**2)*cut
  out=np.exp(-((q-.054)/.013)**2-((z-.327)/.018)**2)*cut
  low=np.exp(-((q-.041)/.020)**2-((z-.299)/.012)**2)*cut
  corners=np.exp(-((q-.0195)/.014)**2-((z-.228)/.014)**2)*cut
  lip=np.exp(-(x/.022)**2-((z-.217)/.008)**2)*cut
  co[:,2]+=.00745*inn-.00285*out-.00210*top+.0016*low-.0044*corners+.0015*lip
  co[:,0]-=np.sign(x)*(.0021*inn+.0009*corners)
  co[:,1]-=.0012*low+.0019*lip+.0006*inn
  key.data.foreach_set('co',vals)
  key2=o.shape_key_add(name='展颜',from_mix=False)
  key2.data.foreach_get('co',vals)
  lift=np.exp(-((q-.042)/.019)**2-((z-.282)/.023)**2)*cut
  co[:,2]+=.00162*lift+.00335*corners+.00112*low-.00062*top
  co[:,0]+=np.sign(x)*.00191*corners
  co[:,1]-=.00116*lift
  key2.data.foreach_set('co',vals)
  key3=o.shape_key_add(name='警觉',from_mix=False)
  key3.data.foreach_get('co',vals)
  co[:,2]+=.0033*inn+.0010*out+.00152*top-.00039*low
  co[:,1]-=.00072*inn
  key3.data.foreach_set('co',vals)
  actors[k]=key,key2,key3
  o.data.update()
 def s_curve(t,a=0,b=1):
  t=max(0,min(1,(t-a)/(b-a)));return t*t*(3-2*t)
 def mark(o,attr,x,f):
  setattr(o,attr,x);o.keyframe_insert(attr,frame=f)
 # Explicit beats; keys are role numbers. Rising or decaying states are sampled on the edit timeline.
 pain=dict(a04={1:(.13,.47)},a40={4:(.22,.54)},c18={7:(.19,.38)},c31={6:(.21,.46)},c34={8:(.56,.35)},c35={8:(.54,.32),6:(.26,.25)},c36={8:(.28,.19)},c37={8:(.22,.31)},d03={6:(.21,.15)},d12={6:(.43,.28),3:(.24,.19)},d18={6:(.27,.56)},d19={5:(.36,.49)},d22={2:(.11,.43)},d24={3:(.43,.28)},d26={5:(.38,.84)},d30={2:(.32,.91)},d31={2:(.65,.76)},d32={3:(.35,.78)},d34={6:(.56,.89),5:(.7,.96)},d35={3:(.46,.81),2:(.57,.81)},d36={3:(.57,.89),2:(.74,.94)},d37={3:(.68,.97)},d38={3:(.86,.68)},e02={3:(.44,.36),6:(.4,.62)},e03={6:(.38,.63)},e04={3:(.47,.9),6:(.4,.84)},e05={6:(.8,.74)},e06={3:(.74,.48),6:(.57,.45)},e07={6:(.74,.61)},e08={3:(.4,.28),6:(.51,.6)},e11={5:(.57,.62),3:(.44,.49)},e12={3:(.43,.89)},e16={5:(.27,.76)},e16a={3:(.64,.89)},e17={5:(.74,.98)},e18={6:(.49,.88)},e23={6:(.66,.72)},e25={6:(.21,.46)},e26={6:(.52,.74)},e27={6:(.42,.88),8:(.14,.38)},e28={6:(.84,.53)},e29={6:(.51,.87),8:(.27,.18)},e30={6:(.66,1)},e31={6:(.76,.44)},e32={6:(.36,.59)},e33={6:(.73,.97)},e34={6:(.77,.48)},e35={6:(.91,.64)},e36={6:(.54,.69)},f01={6:(.79,.55)},f02={6:(.53,.44)},f04={6:(.22,.47)},f07={6:(.47,.57)},f09={6:(.49,.59)},f12={6:(.51,.87)},f13={6:(.7,.41)},f15={6:(.46,.35)},f17={6:(.44,.69)},f20={6:(.33,.69)})
 smile=dict(a05={2:.6},a06={1:.39,2:.62},a07={2:.64,3:.48},a08={1:.57},a09={2:.94,1:.84},a21={3:.87},a22={2:.95,3:.67},a23={5:.92},a24={6:.45},a25={5:.92,6:.58},a26={2:.86,5:.89,3:.76},a27={3:.65},a34={4:.57},a36={4:.68},a38={4:.43},b03={6:.71,5:.74},b04={5:.88},b05={5:.58,6:.75},b08={3:.8},b09={2:.65},b11={3:.52},b14={2:.56},b15={7:.36},b24={7:.71},b26={3:.47},b31={3:.91},c14={7:.84,3:.91},c15={6:.81},c16={2:.93,3:.75},c17={7:.62},c20={7:.47},c22={2:.87,3:.76},c23={2:.77,6:.87,3:.8},c24={2:.92,3:.95},c25={5:.46},c26={2:.9,5:.72},c41={3:.69},c42={3:.42,6:.27},d01={3:.49},d02={3:.92,6:.81},d03={3:.68,6:.42},d06={8:.26},d08={9:.34},e32={8:.22},f03={8:.71},f05={8:.39},f07={14:.78},f16={8:.36},f18={8:.31})
 surprise=dict(a28=[2,3],a30=[2,3],a33=[3],a34=[2,3],b02=[2],b07=[2,3],b17=[6],b18=[3],b24=[3],b28=[2,3],b32=[7],c02=[8],c11=[2],c12=[3],c13=[3],c14=[3],c28=[6],c30=[6],c39=[6],d09=[6],d11=[2],d13=[3],d26=[5],d27=[3],d28=[2],d32=[3],d34=[6,5],e03=[6],e10=[5],e14=[3],e16=[5],e18=[6],e25=[6],e28=[6],e31=[6],e34=[6],f04=[6])
 for cp in meta['cuts']:
  sid=cp['sid'];fr=cp['start'];to=cp['end']
  for k,(sad,happy,wary)in actors.items():
   a,b=pain.get(sid,{}).get(k,(0,0));joy=smile.get(sid,{}).get(k,0);alert=int(k in surprise.get(sid,[]))
   if not a+b+joy+alert:continue
   for key in [sad,happy,wary]:
    mark(key,'value',0.,fr-1);mark(key,'value',0.,to+1)
   for f in [*range(fr,to,4),to]:
    t=(f-fr)/(to-fr);weight=s_curve(t,.17,.89)
    strength=(1-weight)*a+weight*b
    mark(sad,'value',max(0,min(1,strength*(1+.055*math.sin(3*t*math.pi)**2))),f)
    mark(happy,'value',joy*(.24+.76*s_curve(t,.25,.68)-.22*s_curve(t,.81,1)),f)
    mark(wary,'value',alert*(.14+.8*s_curve(t,.06,.23)-.69*s_curve(t,.47,.97)),f)
 if pl=='bed':
  # High angle away from the food. Look up on "替他报仇", fix on the eyes, then drop to the rim.
  h=mesh[6].parent;eyes=[o for o in h.children if o.name.startswith('目光')]
  for cp in meta['cuts']:
   sid=cp['sid'];fr=cp['start'];to=cp['end']
   if sid not in ('e33','e34','e35','e36','e30','e31'):continue
   for f in [*range(fr,to,3),to]:
    t=(f-fr)/(to-fr);SC=s_curve
    if sid=='e33':
     pitch=16+7*SC(t,.28,.69);yaw=-13-13*SC(t,.12,.58);roll=4.5*SC(t,.22,.88);down=12;side=-7
    elif sid=='e34':
     look=SC(t,.17,.46);pitch=20-31*look;yaw=-20+36*look;roll=2-4*look;down=11-22*look;side=-2+9*look
    elif sid=='e35':
     pitch=-12+3*SC(t,.19,.38)-4.4*SC(t,.61,.94);yaw=16+3*SC(t,.13,.57);roll=-4+4*SC(t,.27,.8);down=-9.5;side=7
    elif sid=='e36':
     look=SC(t,.24,.57);pitch=-12+14*look;yaw=4;roll=-1.6;down=-8+16*look;side=1
    elif sid=='e30':
     look=SC(t,.1,.87);pitch=9+9*look;yaw=-17*look;roll=6*look;down=11;side=-5
    else:
     look=SC(t,.01,.32);pitch=15-24*look;yaw=-13+29*look;roll=3-5*look;down=11-21*look;side=8
    mark(h,'delta_rotation_euler',tuple(map(math.radians,[pitch,roll,yaw])),f)
    for eye in eyes:mark(eye,'delta_rotation_euler',(math.radians(down),0,math.radians(side)),f)
 s.frame_set(1)

def reshoot(s,pl):
 if pl!='home':return
 meta=json.loads((base/'sets'/pl/'scene.json').read_text('utf8'))
 lens={
  'c14':((-1.73,-.292,1.58),(-1.729,1.958,1.18),37,(-.063,.096,-.047)),
  'c15':((-2.217,-.665,1.482),(-2.117,1.799,1.205),29,(.105,.118,.011)),
  'c16':((-2.383,2.416,1.431),(-2.064,.727,1.015),39,(.076,-.114,-.046)),
  'c24':((-2.117,1.872,1.335),(-2.032,.814,.977),34,(.074,-.049,-.014)),
  'd12':((-.742,-1.926,1.344),(-.839,.281,1.313),43,(-.135,.131,-.026)),
 }
 camera=s.camera
 for cp in meta['cuts']:
  if cp['sid']not in lens:continue
  sid=cp['sid'];fr=cp['start'];to=cp['end']
  start,target,l,shift=lens[sid]
  for f in range(fr,to+1):
   t=(f-fr)/(to-fr);ease=t*(.4+.6*t*(3-2*t))
   pos=Vector(start)+Vector(shift)*ease;dest=Vector(target)
   camera.location=pos;camera.rotation_euler=(dest-pos).to_track_quat('-Z','Y').to_euler()
   camera.data.lens=l;camera.data.dof.focus_distance=(dest-pos).length
   camera.keyframe_insert('location',frame=f);camera.keyframe_insert('rotation_euler',frame=f)
   camera.data.keyframe_insert('lens',frame=f);camera.data.dof.keyframe_insert('focus_distance',frame=f)
 s.frame_set(1)

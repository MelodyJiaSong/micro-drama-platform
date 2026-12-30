def climate(pl):
 rng=random.Random(52014)
 if pl=='journey':
  # use the sloping river bank as a background. The path sits on the dry shoulder, not in the boat.
  for o in list(s.objects):
   if o.name.startswith('水上 ·'):o.location.x+=8.44;o.location.y+=8.71
   if o.name.startswith('崖体'):o.location.y+=8.41
   if o.name.startswith('实景校订'):o.location.x-=6.9
  block('堤岸',None,(0,0,-.127),(13,4.63,.249),'594E37')
  for i in range(9):rod('堤桩',None,(-5+i*1.2,2.091,0),(-5+i*1.2,2.091,.884),.078,'6C4631')
  rod('木栏',None,(-5,2.091,.691),(4.63,2.091,.691),.041,'513728')
 if pl in ('road','turn'):
  for o in s.objects:
   if o.name.startswith('近景 · 林木'):
    for slot in o.material_slots:
     if slot.material and slot.material.name[:6].lower() in ('a53f29','e27638','b75022'):slot.material=textile('394331','linen')
 if pl in ('bed','stop'):
  for o in list(s.objects):
   if o.name.startswith('木柱')and o.location.y<0:bpy.data.objects.remove(o,do_unlink=True)
 if pl in ('home','bed','deal','stop','guo','shed','last'):
  # solid backing for modeled interiors
  block('木墙',None,(0,4.49,1.9),(10.4,.17,3.8),'513421')
  for j in range(15):
   block('板条',None,(-4.963+.701*j,4.39,1.74),(.048,.052,3.58),'472F1C')
  if pl=='home':
   for i in range(4):
    x=-3.36+i*.488
    o=oval('挂篮',None,(x,3.014,1.74+.068*i),(.161,.083,.128),'98733F')
    cable('竹篮提梁',o,[(-.161,0,.021),(-.014,.01,.282),(.16,0,.023)],.013,'876637')
  if pl=='last':block('椅背',None,(.852,.405,.722),(.061,.423,.369),'6A442B')
 if pl in ('yard','snow','raid'):
  for a in (-1,1):
   x=a*3.611
   # tile courses and peg ends on each threshold
   for i in range(38):
    px=x-2.09+.114*i
    rod('瓦口',None,(px,-1.39,2.856),(px,-.421,3.286),.079,'84817C'if pl=='snow'else '403732',.074,10)
    if i%3==0:rod('椽头',None,(px,-1.36,2.714),(px,-1.12,2.745),.063,'5C3C22',.056,10)
   block('檐板',None,(x,-1.2,2.728),(4.418,.17,.164),'58351F')
   for j in range(2):
    block('门槛石',None,(x,-1.439-.185*j,.072-.042*j),(1.87+.084*j,.279,.145-.048*j),'897968'if pl!='snow'else 'CAD0D7')
  if pl=='yard':
   for a in (-1,1):
    d=loft('竹篮',None,(a*1.068,-2.171,.036),[(0,.21,.21),(.256,.324,.324),(.313,.32,.32),(.303,.301,.301),(.035,.213,.213)],'866339',32)
    for j in range(9):
     radius=.227+.011*j
     loft('篾条',d,(0,0,.043+j*.027),[(0,radius,radius),(.012,radius+.005,radius+.005)],'B08353',36)
    for j in range(22):oval('菜叶',d,(rng.uniform(-.234,.234),rng.uniform(-.168,.136),rng.uniform(.206,.325)),(.097,.053,.097),'4C6838'if j%2 else'809244')
 if pl=='pine':
  block('柴房外壁',None,(-3.176,.841,1.272),(2.669,.13,2.6),'5B4931')
  block('屋顶',None,(-3.176,1.005,2.701),(3.123,1.026,.239),'B9C2C6')
  for j in range(17):block('板条',None,(-4.477+.167*j,.748,1.271),(.124,.052,2.57),'503826'if j%2 else'755744')
  lattice(-3.081,.643,1.417,.974,1.246)
  lamp('窗烛',(-3.104,.41,1.628),65,(1,.422,.124),.282,None,'POINT')
 if pl in ('grove','pine','turn','road','bank','snow','raid','yard','market','journey'):
  # narrow irregular twigs, scattered leaves, gravel and grass clumps
  cold=pl in ('pine','snow');v=[];f=[];idx=[]
  for j in range(7200 if pl not in ('bank','market','journey')else 3600):
   x=rng.uniform(-9.1,8.88);y=rng.uniform(-7,5.6)
   if pl=='bank'and y>1.11:continue
   if pl=='journey'and abs(y)>2.1:continue
   if pl in ('snow','raid','yard')and y>-.51:continue
   if abs(y+1.6)<1 and rng.random()<.7:continue
   a=rng.random()*6.283;w=rng.uniform(.009,.066);side=Vector((w*cos(a),w*sin(a),0));fw=Vector((-w*sin(a)*.64,w*cos(a)*.64,0))
   center=Vector((x,y,-.0052));h=Vector((0,0,rng.uniform(.003,.023)))
   offset=len(v)
   v.extend((center+side,center+fw,center-side,center-fw,center+h))
   f.extend([(offset+i,offset+(i+1)%4,offset+4)for i in range(4)])
   key_=rng.randrange(4);idx.extend([key_]*4)
   if key_!=0 or abs(y+1.8)<.84:continue
   for d in range(3):
    offset=len(v);base=center+side*(d-1)
    v.extend([base-side*.23,base+side*.23,base+fw*d*.7+h*9])
    f.append((offset,offset+1,offset+2));idx.append(4)
  m=bpy.data.meshes.new('地表碎石');m.from_pydata(v,[],f)
  for shade in (['A4ADB8','CACFD7','DDDDE0','A6B0B9','74623E']if cold else ['6C5141','92755E','533F34','77573D','6A7142']):m.materials.append(mat(shade))
  m.polygons.foreach_set('material_index',idx);add('地表细部',m)
 if pl in ('raid','snow','pine','shut'):
  for o in list(s.objects):
   if o.name.startswith('火光'):bpy.data.objects.remove(o,do_unlink=True)
  if pl=='raid':
   light_frame=1+sum(r['frames']for r in allshots if r['place']=='raid'and r['sid']<'d13')+7
   for n in range(4):
    for a in (-1,1):
     anchor=bone('屋檐火',None,(a*(2.53+.57*n),-1.52,2.266))
     key(anchor,1,sc=.0001);key(anchor,light_frame+n,sc=.0001);key(anchor,light_frame+13+4*n,sc=.42);key(anchor,light_frame+48+4*n,sc=1)
     for j in range(11):
      col=rng.choice(['F07616','BA280D','FFB13E'])
      m=mat(col);bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=rgba(col);bs.inputs['Emission Strength'].default_value=2.61 if col!='FFB13E'else 5.98
      start=rng.uniform(-.22,.21);end=rng.uniform(.27,.96)
      q=loft('火舌',anchor,(start,rng.uniform(-.12,.12),rng.uniform(-.28,.28)),[(0,.113,.074),(.15,.148,.104,.025),(.219,.107,.069,-.041),(.345,.07,.053,.008),(end,.002,.003,.06)],col,8)
      for idx1 in range(5):
       q.scale=(1,.97,.37+.75*rng.random());q.keyframe_insert('scale',frame=1+idx1*4)
       q.rotation_euler.y=rng.uniform(-.28,.31);q.keyframe_insert('rotation_euler',frame=1+idx1*4)
      for cb in q.animation_data.action.layers[0].strips[0].channelbags:
       for fc in cb.fcurves:fc.modifiers.new('CYCLES')
  # world-space swirls and flakes with independent velocities. Their initial and wrap positions sit outside the camera volume.
  for layer in range(4):
   emb=pl=='raid';vs=[];fs=[]
   for j in range(670 if emb else 3200):
    a=rng.random()*6.28;u=Vector((rng.uniform(-7,7),rng.uniform(-5,6),rng.uniform(-5,12)))
    r=rng.uniform(.004,.013);v=Vector((r*cos(a),r*sin(a),0));h=Vector((.002,0,r*(4 if emb else 1.2)))
    j0=len(vs);vs.extend((u-v,u+h,u+v,u-h,u+Vector((0,-r,0))))
    fs.extend([(j0,j0+1,j0+2,j0+3),(j0+4,j0+1,j0+2,j0+3)])
   m=bpy.data.meshes.new('余烬' if emb else '风雪');m.from_pydata(vs,[],fs);m.materials.append(mat('FFB13E'if emb else 'F8FBFF'))
   ob=add('风雪' if not emb else '余烬',m)
   if emb:
    key(ob,1,sc=.0001);key(ob,light_frame+3,sc=.0001);key(ob,light_frame+26,sc=1)
   for j in range(10):
    z=(j*.661-3.1)*(1 if emb else -1)
    key(ob,1+j*(9+layer*2),(.651*sin(.354*j+layer)+.18*j,.33*sin(1.633*j),z))
   for cb in ob.animation_data.action.layers[0].strips[0].channelbags:
    for fc in cb.fcurves:
     if fc.data_path!='scale':fc.modifiers.new('CYCLES')
"""按原始 CC0 拓扑调整唇缘、眼睑及口腔。只作用于彩色表演的副本，保留所有原骨架与动作键。"""
import numpy as np
def oval3(name,parent,centre,sizes,shade,n=24):
 verts=[];polys=[]
 for i in range(11):
  a=math.pi*i/10
  for j in range(n):
   t=math.tau*j/n
   verts.append((math.cos(t)*math.sin(a)*sizes[0],math.sin(t)*math.sin(a)*sizes[1],math.cos(a)*sizes[2]))
   if i:
    idx=n*i+j;nxt=n*i+(j+1)%n;polys.append((idx-n,idx,nxt,nxt-n))
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],polys)
 m=bpy.data.materials.get(name)or bpy.data.materials.new(name);m.diffuse_color=shade;m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs[0].default_value=shade;bs.inputs['Roughness'].default_value=.59
 me.materials.append(m);me.polygons.foreach_set('use_smooth',[True]*len(polys));return add(name,me,parent,centre)
def mouth_j(o,w):
 k=int(o['portrait']);p=o.parent
 x,y,z=w.T
 M=o.data
 N=len(M.vertices)
 assert N==len(x)
 def coords(v):
  c=np.empty(N*3,dtype='f');v.foreach_get('co',c)
  return c.reshape(-1,3)
 old=coords(M.vertices);basic=coords(M.shape_keys.key_blocks[0].data)
 assert abs(old-basic).max()<.0001
 q=abs(x);cut=np.clip((-.08-y)*50,0,1)
 ez=(z-.310);lz=z-.2282
 # Remove a doubled seal at midline and excessive lowering at commissures.
 lipdef=np.where(z<.2282,.0049,-.00292)*np.exp(-((z-.227)/.013)**2-(x/.022)**2)*np.clip((-.073-y)*30,0,1)
 curve=(.0066 if k in(6,5)else .0072)*np.exp(-((z-.228)/.014)**2-((q-.016)/.009)**2)*cut
 liddef=np.sign(z-.309)*.00194*np.exp(-((q-.0358)/.016)**2-(ez/.012)**2)*np.clip((-.073-y)*40,0,1)
 new=old.copy()
 lipweight=np.exp(-(lz/.0092)**2-(x/.0168)**2)*cut
 seal=np.where(lz<0,.00164,-.00113)*lipweight
 new[:,2]+=curve-lipdef+seal
 new[:,2]+=(.0005 if k not in (6,8)else .0010)*np.exp(-((q-.024)/.008)**2-(lz/.017)**2)*cut
 new[:,0]+=x*.052*np.exp(-((lz)/.022)**2-(x/.029)**2)*cut
 new[:,1]+=.0028*np.exp(-(lz/.018)**2-(x/.016)**2)*np.clip((-.135-y)*65,0,1)
 # set the resting upper lid across the top of the iris. Preserve gaze rotation.
 outer=np.exp(-((q-.0354)/.0162)**2-(ez/.012)**2)*np.clip((-.084-y)*37,0,1)
 new[:,2]+=-1.11*liddef-.00063*outer
 new[:,1]+=-.00108*outer
 # less fixed frown
 new[:,2]+=.0015*np.exp(-((q-.016)/.017)**2-((z-.336)/.013)**2)*np.clip((-y-.09)*40,0,1)
 new[:,1]+=.00125*np.exp(-((q-.012)/.018)**2-((z-.337)/.016)**2)*np.clip((-y-.09)*40,0,1)
 for pose in M.shape_keys.key_blocks:
  d=coords(pose.data)-basic
  if pose.name=='闭眼':
   d[:,2]*=.84;d[:,1]*=.71
  if pose.name=='发声':
   jaw=np.exp(-(x/.038)**2)*np.clip((-y-.085)*32,0,1)*np.clip((z-.155)/.034,0,1)
   lower=jaw*np.clip((.2293-z)/.0025,0,1)
   d[:,2]=-.0112*lower+.0006*lipweight*(lz>0)
   d[:,1]=.00094*lower
   d[:,0]-=x*.022*jaw
  if pose.name=='嘴角':
   d[:,0]+=x*.054*np.exp(-((q-.022)/.012)**2-((z-.229)/.016)**2)*cut
  if pose.name=='蹙眉':d*=.78
  pose.data.foreach_set('co',(new+d).astype('f').ravel())
 M.vertices.foreach_set('co',new.astype('f').ravel());M.update()
 # mouth cavity and upper teeth move with skull.
 mid=new[(q<.001)&(abs(z-.2296)<.0005)&(y<-.14),2].mean()
 oval3('口腔暗部',p,(0,-.104,mid-.003),(.016,.0035,.010),(.017,.0033,.0031,1))
 oval3('上切齿',p,(0,-.1083,mid+.00061),(.0147,.00428,.00246),(.45,.344,.282,1))
 for ob in p.children:
  if ob.name.startswith(('巩膜','目光')):
   ob.location.y+=.00116;ob.location.z-=.00035
   if ob.name.startswith('目光'):
    for child in ob.children:
     if child.name.startswith(('瞳仁','虹膜')):
      child.scale.x*=1.078;child.scale.z*=1.142
  if ob.name.startswith('顶发'):
   ob.scale.y*=1.026;ob.scale.z*=1.018
 o['妆造复调']='J1_分离唇缘/下颌/眼睑/目光'
def refine(s,pl):
 src=base/'source/GEO-head_animation_realistic.npy'
 assert hashlib.sha256(src.read_bytes()).hexdigest()=='983de6a8353c02362a074b3553bd1a1f56d2a08dd8b84b4adbc45efdabaae721'
 w=np.load(src,allow_pickle=False)
 for o in list(s.objects):
  if o.get('portrait',''):mouth_j(o,w)
 sightlines(s,pl)
 teacups(s,pl)
 finish_j(s,pl)
 bpy.context.view_layer.update()
import random
def stitchmat(name,col,rough=.61,velvet=.06):
 m=bpy.data.materials.get(name)
 if m:return m
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*col,1)
 node=m.node_tree.nodes.get('Principled BSDF');node.inputs[0].default_value=(*col,1);node.inputs['Roughness'].default_value=rough;node.inputs['Sheen Weight'].default_value=velvet
 return m
def escutcheon(obs,label,head,shades,hair):
 # sweep tapered filaments with triangular cross sections. local dimensions in metres.
 V=[];F=[];cols=[]
 for pts,radius,idx in obs:
  q=len(pts)
  for j,u in enumerate(pts):
   v=len(V);t=j/(q-1);a=Vector(pts[min(q-1,j+1)])-Vector(pts[max(0,j-1)])
   a.normalize();ex=a.orthogonal().normalized();ey=a.cross(ex)
   x=radius*(.17+math.sin(t*math.pi)**.38)
   if not hair:x=radius
   V.extend((Vector(u)+(math.cos(tn)*ex+math.sin(tn)*ey)*x for tn in (0,2.0944,4.18879)))
   if j:
    for e in range(3):
     g=(e+1)%3;F.append((v-3+e,v-3+g,v+g,v+e));cols.append(idx)
 if not F:return
 m=bpy.data.meshes.new(label);m.from_pydata(V,[],F);m.update()
 for mat in shades:m.materials.append(mat)
 m.polygons.foreach_set('material_index',np.asarray(cols,dtype='i'));m.polygons.foreach_set('use_smooth',[True]*len(F))
 return add(label,m,head)
def comb(o,pl):
 h=o.parent;k=int(o['portrait']);b=h.parent
 rng=random.Random(1602+int(k));u=rng.uniform;rho=math.pi
 colours=[(.009,.005,.004),(.016,.011,.009),(.029,.018,.012),(.049,.039,.027),(.091,.069,.052),(.174,.136,.095)]
 mats=[stitchmat('靛棕缕'+str(i),cc,.575,.037)for i,cc in enumerate(colours)]
 def shade():return rng.choices([0,1,2,3,4,5],weights=[36,32,22,7,2,1] if k!=1 else [5,13,19,28,27,8])[0]
 hair=[]
 occluded=any(t.name.startswith(('布巾','盔.','雪貂帽','护颊'))or t.name=='盔'for t in h.children)
 if not occluded:
  for i in range(265):
   a=(i-132)/136;dx=a*.086;dy=(1-a*a)**.5
   z0=.172+u(-.009,.005)-.028*a*a+.004*math.cos(6.28*a+.56)
   pts=[];phase=u(-.4,.33);drift=u(.0001,.0028)
   for j in range(14):
    t=j/13;theta=-.24+t*2.51
    x=dx*(1-.63*t**2)+.0058*math.sin(6*t+phase)+.0093*math.sin(2.4*t)
    y=.013-(.094*dy+drift)*math.cos(theta)-.035*a*a*(1-t)
    z=.182+.04*(1-.52*a*a)*math.sin(theta)+(z0-.17)*(1-t)**3+.0022*math.sin(5*t+phase)
    pts.append((x,y,z))
   hair.append((pts,u(.00029,.00077),shade()))
  has_top=any(q.name.startswith("髻") for q in h.children)
  for i in range(98):
   t0=u(-rho,rho);rad=u(.055,.06)
   if not has_top:break
   pts=[]
   for j in range(11):
    v=-1+j*.266;t=t0+.38*v;pts.append((math.sin(t)*math.cos(v)*rad,.061+math.cos(t)*rad*math.cos(v),.239+.061*math.sin(v)))
   hair.append((pts,u(.00033,.00086),shade()))
 for side in [-1,1]:
  for i in range(45):
   ar=u(.075,.086);z0=u(.127,.162);ext=u(.023,.065)
   if i<5:ext-=.025
   pts=[(side*(ar+.0059*math.sin(t*rho)),u(-.058,-.046)+.012*t,z0+(ext-z0)*t)for t in np.linspace(0,1,8)]
   hair.append((pts,u(.00019,.00053),shade()))
 if k in [1,4,7,9,12]:
  for i in range(417 if k<10 else 146):
   r=u(-1,1);amplitude=u(.9,1.22)
   front=u(-.122,-.097)+.027*r*r
   z0=-.011+.009*abs(r)+u(-.009,.013);ext=(-.138 if k in [1,7]else -.092)*amplitude+.031*r*r
   sv=u(0,7)
   pts=[]
   for t in np.linspace(0,1,10):
    px=.047*r*(1-.32*t*t)+math.sin(sv+t*9)*(.0008+.001*t)
    py=front+.008*(2*t-1)**2-.008*math.sin(t*2.976)+math.sin(sv+4*t)*.003
    pts.append((px,py,z0+(ext-z0)*t))
   hair.append((pts,u(.00024,.00069),shade()))
 if k in [1,2,4,7,9]:
  for side in (-1,1):
   for _ in range(29):
    x0=u(.002,.022);y0=-.121+.008*x0/.022;z0=u(.0079,.0123);ext=u(.001,.0083)+(x0/.02)**2*.008
    pts=[(side*(x0+.0098*t),y0-.001*math.sin(t*rho)+.0029*t,z0-ext*t)for t in (0,.25,.5,.75,1)]
    hair.append((pts,u(.00017,.00036),shade()))
 escutcheon(hair,'束发散丝',h,mats,True)
 # Color-matched nape and a softer flare of the upright neck band.
 for ob in b.children:
  if ob.name.split('.')[0]=='颈':
   ob.scale.x*=.88;ob.scale.y*=.88
   col=o.data.materials[0].diffuse_color
   m=stitchmat('颈侧'+str(k),tuple(a*(.48 if k not in (5,6,8) else .53)for a in col[:3]),.53,0)
   ob.data.materials.clear();ob.data.materials.append(m)
  if ob.name.split('.')[0]=='围脖':
   ob.scale.z*=.76;ob.scale.x*=.93;ob.scale.y*=.901
  if ob.name.split('.')[0]=='巾尾':
   ob.scale.x*=.78;ob.scale.y*=.74
 for ob in h.children:
  if ob.name.split('.')[0]in ['颔须','髻纹','发纹','束发纹'] and ob.type=='CURVE':
   ob.data.bevel_depth*=.51 if ob.name.startswith('颔须')else .63
def finish_j(s,pl):
 for o in list(s.objects):
  if o.get('portrait',''):comb(o,pl)
  if o.type!='MESH':continue
  k=o.name.split('.')[0]
  if k in ('交领袍','合襟','腰封','下摆','袖','小袖','鞋','靴筒','围脖','肩线','布巾','袍领','肩','抹额','滚边','领缘','袍缘','内襟'):
   if k=='肩线':o.scale.z*=.842;o.scale.x*=.95
   if k in ('袖','小袖','围脖','交领袍','下摆','布巾','肩线'):
    m=o.data
    if m.users>1:m=m.copy();o.data=m
    v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);v=v.reshape(-1,3)
    x,y,z=v.T;angle=np.arctan2(x,y)
    # finer folds across sleeves, diagonals at elbow / shoulders
    period=161 if k in ('袖','小袖')else 74
    a=np.sin(z*period+1.85*np.cos(2*angle+z*39)+.97*np.sin(5*angle-z*17))
    ups=.8+.39*np.sin(angle*3.16-z*49)
    amp=.034 if k in ('袖','小袖','围脖')else .015
    v[:,:2]*=(1+ups*(a*amp-.48*amp*np.abs(a)**4))[:,None]
    m.vertices.foreach_set('co',v.ravel());m.update()
   if k not in ('腰封','内襟','袍缘'):
    mod=o.modifiers.new('布面圆角','SUBSURF');mod.levels=1;mod.render_levels=1
   o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
 for m in bpy.data.materials:
  if not m.name.startswith('面料.'):continue
  nt=m.node_tree
  if not nt:continue
  bs=nt.nodes.get('Principled BSDF')
  if not bs:continue
  if m.name.startswith(('面料.linen','面料.silk')):
   bs.inputs['Sheen Weight'].default_value=.149
   for no in nt.nodes:
    if no.bl_idname=='ShaderNodeTexNoise':no.inputs['Scale'].default_value*=1.62
    elif no.bl_idname=='ShaderNodeBump':
     no.inputs['Strength'].default_value=.285
 bpy.context.view_layer.update()
def sightlines(s,pl):
 # Partner gaze changes rest offset only. Keep eye dart and blink tracks. Use actual heads for stacked dialogue, not world origin.
 heads={int(o['portrait']):o.parent for o in list(s.objects)if o.get('portrait','')}
 eyes={k:[x for x in a.children if x.name.startswith('目光')] for k,a in heads.items()}
 disabled='a01 a02 a04 a10 a20 b07 b16 b17 b18 b19 b32 c13 c19 c24 c26 c35 c38 c39 d02 d05 d08 d09 d10 e23 e30 f01 f06 f19 f20'.split()
 indoors=pl in ('inn','home','shed','stop','last','deal','bed','guo')
 def where(key):
  a=key['sid']
  pairs=dict(a03=[2,3],a05=[1,2],a06=[2,1],a07=[2,1],a08=[1,2],a09=[2,1],a11=[1,2],a12=[3,1],a13=[2,1],a14=[3,1],a15=[1,3],a16=[2,4],a17=[4,2],a18=[2,4],a19=[1,2],
   b05=[5,6],b06=[2,3],b08=[3,2],b13=[7,3],b14=[2,7],b15=[3,7],b29=[7,3],b30=[2,7],b31=[3,7],
   c14=[7,3],c15=[6,3],c16=[3,7],c17=[7,2],c18=[2,7],c20=[7,3],c22=[3,2],c23=[2,6],
   d12=[6,3],e24=[8,10],f03=[8,14],f07=[6,14])
  if a in disabled:return {}
  cast=key['actors'];actors=[int(i)for i in cast if int(i)in heads]
  if a in pairs:A,B=pairs[a]
  elif len(actors)==2 and indoors:A,B=actors
  else:return {}
  if A not in actors or B not in actors:return {}
  g={A:B,B:A}
  for k in actors:
   if k in [1,2,3,5,6,7,8]and k not in g:g[k]=A
  if a=='e24':g.pop(6,None)
  return g
 meta=json.loads((base/'sets'/pl/'scene.json').read_text('utf8'))
 for cut in meta['cuts']:
  r=tl[cut['n']-1];aa=where(r)
  fr=cut['start'];to=cut['end']
  shifts={k:(0.,0.,0.,0.)for k in heads}
  if aa:
   s.frame_set(round(.43*fr+.57*to))
   for k,j in aa.items():
    own=heads[k].matrix_world;oth=heads[j].matrix_world
    ray=own.inverted_safe()@(oth@Vector((0,-.097,.08)))-Vector((0,-.09,.08))
    swing=math.degrees(math.atan2(ray.x,-ray.y));tip=-math.degrees(math.atan2(ray.z,math.hypot(ray.x,ray.y)))
    clip=lambda x,ma: max(-ma,min(ma,x))
    # Never rotate through the partner behind one's back. Redirect head slightly more than eyes.
    if abs(swing)>98 or abs(tip)>62:continue
    turn=clip(.52*swing,18)
    bow=clip(tip*.569,9)
    shifts[k]=(bow,turn,clip((tip-bow)*.62,6)-.65,clip((swing-turn)*.71,9))
  for k,(bow,ang,down,side)in shifts.items():
   for f in [fr,to]:
    head=heads[k]
    head.delta_rotation_euler=(math.radians(bow),0,math.radians(ang));head.keyframe_insert('delta_rotation_euler',frame=f)
    for eye in eyes[k]:
     eye.delta_rotation_euler=(math.radians(down),0,math.radians(side));eye.keyframe_insert('delta_rotation_euler',frame=f)
 s.frame_set(s.frame_start)

def holdtea(b,h,k):
 # A repeatable thumb-on-lip four-finger support for each side. Metres in the cup coordinate system.
 bases=[(.31,.158,.087),(.416,.216,.123),(.331,.15,.076),(.511,.249,.148),(.313,.146,.083),(.49,.259,.153),(.633,.365,.248),(.385,.169,.089),(.51,.29,.164),(.34,.15,.087)]
 col=bases[min(k,9)];shade=(*col,1)
 sheen=(col[0]*1.18,col[1]*1.22,col[2]*1.41,1)
 title='托碗指掌'+str(k);nail='甲弧'+str(k)
 def finger(pts,d):
  cu=bpy.data.curves.new(title,'CURVE');cu.dimensions='3D';cu.resolution_u=4;cu.bevel_depth=d;cu.bevel_resolution=2;cu.use_fill_caps=True
  pts3=cu.splines.new('BEZIER');pts3.bezier_points.add(len(pts)-1)
  for i,(x,y,z,w) in enumerate(pts):
   p=pts3.bezier_points[i];p.co=(x*side,y,z);p.radius=w;p.handle_left_type='AUTO';p.handle_right_type='AUTO'
  cu.materials.append(bpy.data.materials[title]);add(title,cu,b)
  x,y,z,w=pts[-1];oval3(title,b,(side*x,y,z),(d*w,)*3,shade,13)
 for side in (-1,1):
  q=oval3(title,b,(side*.099,.043,.046),(.027,.041,.037),shade);q.rotation_euler.z=side*.37
  finger([(.094,.097,.055,1),(.099,.068,.05,1.17),(.103,.031,.046,1)],.0246)
  finger([(.095,.064,.059,1.36),(.093,.055,.087,1),(.083,.056,.094,.94),(.071,.054,.09,.85)],.0115)
  q=oval3(nail,b,(side*.077,.056,.0998),(.007,.0053,.0013),sheen,14);q.rotation_euler.z=-.22*side
  for i,(z,r) in enumerate([(.066,.105),(.048,.091),(.029,.07),(.014,.053)]):
   length=[.051,.064,.059,.037][i]
   f=[(.106,.044,z+.002,1.15),(r+.008,.004,z,1.12),(r+.001,-.027,z-.002,.99),((r*r-length*length)**.5+.003,-length,z-.004,.864)]
   finger(f,.0096-.00037*i)
   t=f[-1];na=oval3(nail,b,((t[0]+.0056)*side,t[1]+.001,t[2]-.001),(.00151,.0052,.0043),sheen,13);na.rotation_euler.z=-side*math.atan2(length,t[0])
def teacups(s,pl):
 from mathutils import Quaternion
 def sub(o,q):return next(x for x in o.children if x.name.startswith(q))
 def hide(o,a,b):
  for f in (a,b):
   o.scale=(.00001,)*3;o.keyframe_insert('scale',frame=f)
 if pl=='inn':
  for o in list(s.objects):
   if o.name.split('.')[0]in ('梨花板','鼓槌'):o.hide_render=True
 meta=json.loads((base/'sets'/pl/'scene.json').read_text('utf8'))
 heads={int(o['portrait']):o.parent for o in list(s.objects)if o.get('portrait','')}
 cups=[o for o in s.objects if o.type=='EMPTY' and o.name.startswith('陶碗')and o.parent and o.parent.name.startswith('掌根')]
 ready=[]
 for cut in meta['cuts']:
  r=tl[cut['n']-1];fr=cut['start'];to=cut['end'];sid=r['sid']
  for role,mv in r['moves'].items():
   if mv not in ('bowl','drink'):continue
   s.frame_set((fr+to)//2)
   k=int(role);h=heads[k];body=h.parent
   w=sorted([x for x in body.children if x.name.startswith('肩')and x.type=='EMPTY'],key=lambda t:-t.location.x)
   wrists=[]
   for u in w:
    v=sub(u,'肘');a=sub(v,'掌根');wrists.append((u,v,a))
   avail=[b for b in cups if b.parent in [q[2]for q in wrists]and b.scale.x>.1]
   if not avail:print('NO BOWL',pl,sid);continue
   assert len(avail)==1
   ready.append((fr,to,sid,k,body,h,wrists,avail[0],mv))
 for fr,to,sid,k,body,h,wrists,b,mv in ready:
  # The original stage props stay linked to the editable version. No forcing of live transforms.
  b.animation_data_clear();b.parent=body;b.matrix_parent_inverse.identity();b.rotation_euler=(0,0,0)
  for t,sc in [(fr-1,.00001),(fr,1),(to,1),(to+1,.00001)]:
   b.scale=(sc,)*3;b.keyframe_insert('scale',frame=t)
  for u,v,w in wrists:
   hide(sub(w,'指掌'),fr,to);hide(sub(w,'握持位'),fr,to)
  for ob in b.children:
   if ob.name.startswith('汤面')and mv=='drink':ob.hide_render=True
   if ob.name.startswith('釉陶'):
    ob.data.materials.clear();ob.data.materials.append(stitchmat('柴烧粗陶 '+str(k),(.146,.113,.076)if k in (1,2,3,7)else(.080,.123,.128),.282,0))
   if ob.name.startswith('汤面')and mv!='drink':
    ob.data.materials.clear();ob.data.materials.append(stitchmat('汤色',(.204,.134,.05),.143,0))
  holdtea(b,h,k)
  prev={}
  def rotate(o,q):
   e=q.to_euler('XYZ',prev.get(o,o.rotation_euler));o.rotation_euler=e;prev[o]=e.copy();o.keyframe_insert('rotation_euler',frame=f)
  s.frame_set(fr)
  for f in [*range(fr,to,2),to]:
   t=(f-fr)/(to-fr);l=math.sin(t*math.pi)**2
   sec=(f-fr)/24;x=max(0,min(1,(sec-.15)/.68));x=x*x*(3-2*x)
   if mv=='drink':
    s.frame_set(f)
    # Rotate about the real point on the upper rim, not the bottom of the bowl.
    reach=min(1,l*1.14);lift=reach*reach*(3-2*reach)
    sip=max(0,(l-.59)/.41)
    rot=Quaternion((1,0,0),math.radians(-5*lift-24*sip))
    mouth=(body.matrix_world.inverted_safe()@h.matrix_world)@Vector((0,-.122,.001))
    dest=mouth-rot@Vector((0,.106,.085))
    center=Vector((0,-.384,.324)).lerp(dest,lift)
   else:
    rot=Quaternion((1,0,0),math.radians(-1.33))
    zold=.435+.03*x
    if sid in ['c35','c36','c38','b06','e36']:zold-=.053
    center=Vector((0,-.39-.059*l,zold))
   b.location=center;b.keyframe_insert('location',frame=f);rotate(b,rot)
   for j,(u,v,wr)in enumerate(wrists):
    side=1-2*j;goal=center+rot@Vector((.094*side,.095,.055))
    a=u.location;d=goal-a;dist=float(d.length);assert dist<.604,(dist,sid)
    direction=d.normalized();hint=Vector((side*(.68+.09*l),.21,-1.003));axis=(hint-direction*hint.dot(direction)).normalized()
    d1=(dist*dist+.305**2-.30**2)/(2*dist)
    mid=a+direction*d1+axis*math.sqrt(max(0,.305**2-d1**2))
    Z=Vector((0,0,-1));ar=Z.rotation_difference(mid-a);vr=Z.rotation_difference(goal-mid)
    rotate(u,ar);rotate(v,ar.inverted()@vr);rotate(wr,vr.inverted()@rot)
  print('握碗',sid,k,flush=True)
 s.frame_set(1)

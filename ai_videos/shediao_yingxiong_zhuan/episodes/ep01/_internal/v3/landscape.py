def landscape(pl):
 if pl not in ('bank','yard','grove','snow','shut','pine','raid','road','turn','journey','market'):return
 rng=random.Random(1281)
 def sculpt(n,vs,fs,cols,idx=None,soft=True):
  me=bpy.data.meshes.new(n)
  me.from_pydata(vs,[],fs)
  for c in cols:me.materials.append(mat(c))
  if idx is not None:me.polygons.foreach_set('material_index',idx)
  if soft:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
  me.update()
  return add(n,me)
 # Film-only terrain in the episode scene, never alter the source environment.
 for o in list(s.objects):
  if o.name.startswith(('山系 ·','崖体与山径','近地 · 草石')) or pl=='bank'and o.name.startswith(('近景 ·','标志树')):bpy.data.objects.remove(o,do_unlink=True)
 cold=pl in ('snow','shut','pine')
 water=pl in ('bank','journey')
 night=pl in ('grove','pine','raid')
 if water:
  for o in list(s.objects):
   if o.name.startswith('水域 ·'):
    bpy.data.objects.remove(o,do_unlink=True)
  # Dense, gently corrugated river, reflection normals broken by short ripples.
  vs=[];fs=[];ny=104;nx=224
  for j in range(ny+1):
   for i in range(nx+1):
    x=(i/nx-.5)*126
    y=(3 if pl=='bank'else -6)+69*(j/ny)**1.5
    z=-.172+.018*sin(7.31*y+sin(x))+.009*sin(x*2.28-6.2*y)+.023*sin(.78*x-1.855*y)
    vs.append((x,y,z))
    if i*j:
     p=i+j*(nx+1);fs.append((p-nx-2,p-nx-1,p,p-1))
  o=sculpt('钱塘水波'if pl=='bank'else'柳堤水波',vs,fs,['3B5A59'])
  m=mat('3B5A59');nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.183;bs.inputs['Metallic'].default_value=.303
  tex=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeVectorMath');mp.operation='MULTIPLY';mp.inputs[1].default_value=(1.2,5,1)
  nt.links.new(tex.outputs['Object'],mp.inputs[0])
  noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1.21;noise.inputs['Detail'].default_value=3.3
  nt.links.new(mp.outputs[0],noise.inputs[0])
  bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.43;bump.inputs['Distance'].default_value=.023
  nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
  ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=rgba('162F31');ramp.color_ramp.elements[1].color=rgba('688D88' if pl=='bank'else '617F84')
  nt.links.new(noise.outputs[0],ramp.inputs[0]);nt.links.new(ramp.outputs[0],bs.inputs[0])
  # Trees along the far bank, individual trunk reflections and reed tips.
  # The far bank breaks into tiny irregular leaf sprays, with layers of atmospheric attenuation.
  vs=[];fs=[];ids=[]
  for n in range(236):
   x=-39+.34*n+rng.uniform(-.2,.2);y=21.423+2.77*sin(x*.182)+rng.uniform(-1,2.411);h=rng.uniform(.31,2.83)+.71*sin(x*.413)
   h=max(.49,h)
   for i in range(39):
    a=rng.random()*6.283;rj=rng.uniform(.019,.764)
    z=h*rng.uniform(.17,1.19)*(.51+.61*cos(rj*1.84))
    base_=Vector((x+.99*rj*cos(a),y+rj*sin(a),z-.317));w=Vector((.069+rng.random()*.081,.042*sin(a),.021));v=Vector((.041*cos(a),.051*sin(a),.103+.351*rng.random()))
    k=len(vs);vs.extend([(base_-w),(base_+w),base_+v+w*.71,base_+v,base_+v-w*.69]);fs.append((k,k+1,k+2,k+3,k+4));ids.append(rng.randint(0,4))
  sculpt('隔岸丛林',vs,fs,['465747','434F45','414D43','5D634E','484F40'],ids,False)
  # Small moored working boat below the bank
  if pl=='bank':
   b=bone('渡舟',None,(-3.47,6.59,-.152));b.rotation_euler.z=.125
   mesh=[];faces=[]
   for i in range(17):
    a=i/8-1.0;w=.63*(1-.82*a*a)
    for j in range(9):
     l=(j-4)/4
     mesh.append((2.71*a,l*w,.314*l*l+.221*a*a-.045))
     if i*j:q=i*9+j;faces.append((q-10,q-1,q,q-9))
   hull=sculpt('船板',mesh,faces,['5D4030']);hull.parent=b
   for j in [-1,1]:
    cable('船沿',b,[(2.71*a,.63*(1-.82*a*a)*j,.301+.221*a*a)for a in [-1,-.75,-.42,0,.42,.75,1]],.035,'8B6848')
   for j in range(6):block('船板',b,(-1.65+j*.619,0,.212+.029*abs(j-3)),(.158,.871-.091*abs(j-3),.034),'805A38')
   cable('缆绳',None,[(-.862,6.868,.361),(-.276,5.6,.024),(.174,4.36,.004),(.776,2.81,.225)],.012,'B09063')
   rod('岸桩',None,(.776,2.81,-.07),(.776,2.81,.335),.047,'6D4226')
 # Layered interleaving peaks. Physical coverage from -90 to 90m. Camera never sees single triangular cones.
 levels=3 if water else 2
 for b in range(levels):
  pts=[];faces=[];nx=294;ny=22
  col=['374840','5B6863','808B85'][b] if not cold else ['465362','647284','88979C'][b]
  if pl in ('journey','turn','road','grove'):col=['354749','4F6266','6F858B'][b]
  for i in range(nx+1):
   x=-96+192*i/nx
   phase=1.731*b+4
   crest=(3.4+4.671*b)+(1.38+.96*b)*sin(.239*x+phase)+1.14*sin(.461*x+phase*.522)+.392*sin(1.285*x-.331*phase)+.242*sin(2.47*x+.52)
   near=20.71+3.79*sin(x*.16+phase)+b*16
   for j in range(ny+1):
    u=j/ny
    lift=(sin(pi*u)**(1.23 if b==1 else 1.68))
    pts.append((x+rng.uniform(-.19,.19),near+u*32+sin(.277*x+phase)*3.11,(-.432+lift*(crest+.141*cos(2*j+x)*sin(x*3)+rng.uniform(-.26,.26)))))
    if i*j:
     q=i*(ny+1)+j;faces.append((q-ny-2,q-1,q,q-ny-1))
  hill=sculpt('近岭 中岭 远山'.split()[b],pts,faces,[col]);m=mat(col);bs=m.node_tree.nodes.get('Principled BSDF')
  bs.inputs['Emission Color'].default_value=rgba(col);bs.inputs['Emission Strength'].default_value=(.037 if night else .329 if cold else .47)+b*(.061 if night else .35)
  bs.inputs['Roughness'].default_value=.94
 # Reed clusters and foreground ground cover use true 3D blades and stems.
 if pl in ('turn','road','bank','journey','grove','pine','snow','yard','raid'):
  vs=[];fs=[];cols=[]
  amount=430 if water else 270
  for j in range(amount):
   x=rng.uniform(-8,8)
   y=(rng.uniform(1.946,2.971)if pl=='bank'else rng.uniform(1.39,2.193))if water else rng.uniform(-5.5,8.447)
   if abs(x)<2.7 and -4.8<y<1.48:continue
   if pl in ('yard','snow','raid') and y>-1.6:continue
   z=0
   h=rng.uniform(.058,.451 if water else .31)
   for i in range(14):
    a=rng.random()*6.283
    r=rng.uniform(.006,.146);l=rng.uniform(.51,1.24)*h
    c=cos(a);ss=sin(a);v=Vector((x+r*c,y+r*ss,z-.024));w=Vector((ss*.011,-c*.011,0));point=Vector((c*.196,ss*.196,l))
    mid=v+Vector((.049*c,.049*ss,.81*l))
    ix=len(vs)
    vs.extend([v-w,v+w,mid+w*.57,mid-w*.57,v+point]);fs.extend([(ix,ix+1,ix+2,ix+3),(ix+3,ix+2,ix+4)])
    cols.extend([i%4,i%4])
  sculpt('荻草',vs,fs,['78734A','686643','426043','8C793D']if not cold else['847055','A59789','D3CFBD','C7BFAC'],cols,False)
 if pl=='bank':
  branch(-4.414,3.023,1.992,11,35,False);branch(4.286,2.83,1.858,11,25,False)
 if pl in ('pine','yard','snow','turn','road','grove'):
  for j in range(6):
   x=(-1 if j%2 else 1)*(4.295+j*.442)
   y=3.741+1.274*sin(1.74*j)
   if pl in ('yard','snow'):y=6.71+1.674*sin(2.26*j)
   branch(x,y,1.97+j*.181,6,111+j,False)
 if pl=='pine':
  for j in range(7):
   z=.176+j*.302;rod('柴房角柱',None,(-1.768,.709,.02),(-1.767,.701,2.659),.093,'49301E')if j==0 else None
   rod('柴房横闩',None,(-3.241,.601,z),(-1.765,.601,z+.005),.013,'62513D')
  for j in range(19):
   x=-4.467+j*.159
   rod('雪瓦',None,(x,.275,2.611),(x,1.63,2.94),.088,'CAD3DC',.091,N=12)
  for j in range(8):
   v=Vector((-.64+.121*j,-.83+.021*cos(j),.012))
   oval('粘雪',None,v,(.06,.051,.018),'CAD1DA')

 if pl=='shut':
  # Brass staple spans both shutters. The walking actor approaches on its right.
  for i in [-1,1]:
   x=-3.591+.158*i
   block('门插',None,(x,-1.395,1.187),(.28,.042,.103),'634734')
   rod('锁环',None,(x,-1.426,1.189),(x,-1.45,1.189),.021,'AA7943',N=22)
  cable('锁环',None,[(-3.631,-1.451,1.106),(-3.641,-1.45,1.203),(-3.585,-1.45,1.232),(-3.535,-1.451,1.209),(-3.536,-1.45,1.106)],.016,'B8945A')
  block('铜锁',None,(-3.587,-1.453,1.086),(.192,.067,.079),'896334')
  block('锁眼',None,(-3.592,-1.488,1.086),(.016,.006,.031),'29231B')
  for i in range(3):
   cable('积雪',None,[(-3.679,-1.487+i*.018,1.127),(-3.624,-1.483+i*.018,1.126),(-3.577,-1.486+i*.018,1.127),(-3.51,-1.487+i*.018,1.126)],.0086,'D3DDEF')
 if pl=='pine':
  for j in (-1,1):
   cable('拖痕',None,[(-2.041,-.371+j*.302,.0011),(-1.013,-.354+j*.301,.0021),(-.151,-.335+j*.305,.0019),(.597,-.297+j*.309,.0012)],.0098,'79889B')
  for j in range(9):
   p=oval('雪印',None,(-1.936-.319*j,-.212-.161*j+.081*cos(3.12*j),.001),(.149,.051,.0015),'78869A');p.rotation_euler.z=.497+.093*sin(2.7*j)

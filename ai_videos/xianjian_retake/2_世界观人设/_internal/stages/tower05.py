from pathlib import Path
exec(compile(Path(__file__).with_name('detail.py').read_text('utf-8-sig'),'detail','exec'))
tag='tower';folder=P/tag
bpy.ops.wm.open_mainfile(filepath=str(folder/'tower.blend'))
P=D/'edition05';folder=P/tag;folder.mkdir(exist_ok=True,parents=True)
sc=bpy.context.scene
for o in list(sc.objects):
 if o.type=='MESH' and not o.name.startswith(('地面','层峦风雪')):bpy.data.objects.remove(o,do_unlink=True)
for o in list(sc.objects):
 if o.name.startswith('层峦风雪'):
  if o.name.endswith('雪'):
   bpy.data.objects.remove(o,do_unlink=True);continue
  if len(o.data.vertices)>2000:
   for pt in o.data.vertices:
    if pt.co.y < -17:pt.co.z=min(pt.co.z,.38)
   m=o.modifiers.new('融雪坡','SUBSURF');m.levels=1;m.render_levels=2
   noise=bpy.data.textures.new('山岩节理','CLOUDS');noise.noise_scale=.79
   m=o.modifiers.new('岩面','DISPLACE');m.strength=.76;m.texture=noise
   mat=o.data.materials[0].copy();o.data.materials[0]=mat
   tree=mat.node_tree;n=tree.nodes;conn=tree.links.new
   g=n.new('ShaderNodeNewGeometry');sep=n.new('ShaderNodeSeparateXYZ');conn(g.outputs['Normal'],sep.inputs[0])
   noise=n.new('ShaderNodeTexNoise');conn(g.outputs['Position'],noise.inputs[0]);noise.inputs['Scale'].default_value=1.13
   add=n.new('ShaderNodeMath');add.operation='ADD';conn(sep.outputs['Z'],add.inputs[0]);conn(noise.outputs[0],add.inputs[1])
   ramp=n.new('ShaderNodeValToRGB');conn(add.outputs[0],ramp.inputs[0])
   ramp.color_ramp.elements[0].position=.67;ramp.color_ramp.elements[0].color=(.035,.072,.082,1)
   ramp.color_ramp.elements[1].position=.97;ramp.color_ramp.elements[1].color=(.69,.75,.81,1)
   conn(ramp.outputs[0],n.get('Principled BSDF').inputs[0])
col=bpy.data.collections.new('雪岭 · 封印台');sc.collection.children.link(col)
buf=collections.defaultdict(lambda:([],[]))
rng=random.Random(271);U=rng.uniform;choice=rng.choice
colors.update(琉璃='135958',翠='258179',檐='163d42',石壁='b5aa90',铁='384745',霜='f4f7ff',灰砖='827969')
for key,h in colors.items():
 if not bpy.data.materials.get(key):
  m=bpy.data.materials.new(key);m.diffuse_color=tuple((i/255)**2.2 for i in bytes.fromhex(h))+(1,);texture(m)
def slab(m,y,z,r,h,top=None):
 a=pi/8
 v=[(cos(a+j*pi/4)*d,y+sin(a+j*pi/4)*d,k) for k,d in [(z,r),(z+h,r if top==None else top)] for j in range(8)]
 geom(m,v,[tuple(reversed(range(8))),tuple(range(8,16))]+[(i,(i+1)%8,8+(i+1)%8,8+i) for i in range(8)])
def band(m,x,y,z,r,s,h):
 for i in range(120):
  a=i*pi/60;b=(i+1)*pi/60
  geom(m,[(x+q*cos(t),y+q*sin(t),z) for q,t in [(r,a),(s,a),(s,b),(r,b)]],[(0,1,2,3)])
slab('石壁',0,-.21,13.34,1.51)
slab('灰砖',0,1.3,13.47,.15)
for i in range(-19,20):
 for j in range(-19,20):
  x,y=i*.63,j*.63
  if abs(x)+abs(y)>16.66:continue
  box(choice(['灰砖','灰砖','脊']),x,y,1.46,.621,.621,.058)
for j in range(8):
 a=j*pi/4
 for k in range(23):
  l=k*.449-4.939
  if j==6 and abs(l)<2.8:continue
  x=12.17*cos(a)-l*sin(a);y=12.17*sin(a)+l*cos(a)
  for z in (1.62,2.34):box('石壁',x,y,z,.17,.46,.14,a)
  if k%5==0 or k==22:
   box('石壁',x,y,2.07,.31,.31,1.33,a);box('霜',x,y,2.76,.35,.35,.064,a)
  else:
   for dl in (-.12,.12):box('灰砖',x-dl*sin(a),y+dl*cos(a),1.98,.092,.048,.73,a)
  if U(0,1)<.3:
   for z in range(8):
    xx=x+.42*cos(a)-z*.049*sin(a);yy=y+.42*sin(a)+z*.049*cos(a)
    rod('霜',(xx,yy,1.46),(xx,yy,1.44-U(.19,.82)),.067,.004)
for k in range(9):box('脊',0,-15.35+k*.386,.086+k*.162,5.22,.403,.174)
for j in range(240):
 a=j*pi/120;b=(j+1)*pi/120
 geom('墨瓦' if j<120 else '石壁',[(0,-6,1.501),(2.56*cos(a),-6+2.56*sin(a),1.501),(2.56*cos(b),-6+2.56*sin(b),1.501)],[(0,1,2)])
for i in [-1,1]:
 for m,z,r in [('墨瓦' if i==1 else '石壁',1.51,1.28),('石壁' if i==1 else '墨瓦',1.52,.237)]:
  rod(m,(i*1.28,-6,z-.008),(i*1.28,-6,z),r,N=80)
band('铜金',0,-6,1.51,2.58,2.66,0)
band('墨瓦',0,-6,1.51,2.72,2.81,0)
for j in range(72):
 a=j*pi/36;box('铜金',3.01*cos(a),-6+3.01*sin(a),1.498,.26,.045,.012,a)
flush('封印台 · 太极与冰挂')
for level in range(6):
 z=1.49+level*4.1;r=6.32-.623*level;w=r*sin(pi/8);h=r*cos(pi/8)
 slab('石壁',5,z,r,4.12)
 for i in range(4):slab('灰砖' if i%2 else '石壁',5,z+.16*i,r+.19-i*.04,.145)
 for j in range(8):
  a=pi*j/4
  def xy(l,d):return ((h+d)*cos(a)-l*sin(a),5+(h+d)*sin(a)+l*cos(a))
  def wall(m,l,d,e,W,D,H):box(m,*xy(l,d),z+e,D,W,H,a)
  gate=level==0 and j==6
  for side in [-1,1]:
   wall('石壁',side*(w-.12),.12,1.91,.23,.28,3.76)
   for u in (.38,.54,2.91,3.22):wall('灰砖',side*(w-.12),.14,u,.34,.39,.071)
   for l in [.435,.88]:
    wall('灰砖',side*w*l,.041,1.84,.064,.128,2.31)
   for e in [.74,1.94,2.98]:wall('灰砖',side*w*.657,.05,e,.44*w,.092,.054)
   for k in range(3):
    for t in (-1,1):
     wall('石壁',side*w*(.65+.135*t),.091,1.07+k*.63,.041,.079,.38)
  wall('琉璃',0,.082,1.73,.76*w,.22,2.79 if not gate else 3.43)
  for k in range(-4,5):wall('檐',w*k*.087,.203,1.73,.045,.076,2.79 if not gate else 3.43)
  for k in range(7):
   wall('檐',0,.203,.52+.385*k,.76*w,.083,.045)
   for l in (-.254,0,.254):wall('铜金',l*w,.251,.54+.385*k,.073,.058,.073)
  for k in range(13):
   l=w*(k-6)/6.55
   for b in range(3):wall('灰砖' if b!=1 else '铜金',l,.14+b*.137,3.17+b*.129,.086+b*.049,.34+b*.18,.119)
  for k in range(-23,24):
   f=k/23;v=f*w;dz=.34*f**6
   p=(*xy(v*.87,-.69),z+4.54);q=(*xy(v*1.203,1.15),z+3.51+dz)
   rod('翠' if k%5==0 else '琉璃',p,q,.067,.083,9)
   rod('铜金',q,(q[0],q[1],q[2]-.085),.067,.042)
 slab('檐',5,z+3.44,r+1.16,.92,r-.59)
 for k in range(4):slab('琉璃',5,z+3.34+k*.055,r+.25*k,.066)
 flush('青瓦石楼 · '+str(level+1))
for k in range(10):rod('铜金',(0,5,26.44+k*.38),(0,5,26.82+k*.38),1.59-k*.147,1.29-k*.138,16)
for i in range(440):
 a=i*2.4;q=U(10,24);x=q*cos(a);y=q*sin(a)
 if abs(x)<3.1 and y<0:continue
 z=1.49 if max(abs(x),abs(y))<11.54 and abs(x)+abs(y)<16.2 else -.015
 rod('雪',(x,y,z),(x+.03,y+.05,z+U(.03,.245)),U(.4,1.77),.13,12)
flush('塔刹风雪')
data=json.loads((D/'edition04/tower/map.json').read_bytes());home=next(iter(data.values()))
anchors={}
for name,p in [('太极中心',(0,-6,1.5)),('石门',(0,-.84,1.49)),('塔心',(0,5,1.49)),('上台阶',(0,-12.27,1.47)),('塔刹',(0,5,30.24))]:
 o=bpy.data.objects.new(name,None);col.objects.link(o);o.location=p;anchors[name]=[name,*p]
home['anchors']=anchors
for role,v in home['views'].items():
 cam=sc.objects[v['camera']]
 if role=='plan':continue
 eye,tar,lens={'wide':((-13,-36,15.6),(0,3,14.42),23),'front':((-.8,-16,7),(0,-2.6,2.08),28),'reverse':((2.2,-1.47,4.2),(0,-8.55,1.88),24),'side':((11,-11,6.42),(0,-1.86,2.8),29)}[role]
 v.update(eye=eye,target=tar,lens=lens);cam.location=eye;cam.data.lens=lens;cam.rotation_euler=(Vector(tar)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
sc.camera=sc.objects[home['views']['wide']['camera']]
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(folder/'tower.blend'),compress=True)
(folder/'map.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
for role,v in home['views'].items():
 sc.camera=sc.objects[v['camera']];sc.render.resolution_x=1280;sc.render.resolution_y=720
 sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.max_bounces=3
 prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX';prefs.get_devices()
 for dev in prefs.devices:dev.use=dev.type=='OPTIX'
 sc.cycles.device='GPU';sc.cycles.denoiser='OPTIX'
 sc.render.filepath=str(folder/(v['camera']+'.png'));bpy.ops.render.render(write_still=True)


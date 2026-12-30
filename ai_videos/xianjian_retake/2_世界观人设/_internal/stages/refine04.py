from pathlib import Path
exec(compile(Path(__file__).with_name("detail.py").read_text("utf-8-sig"),'detail.py','exec'))
for tag in sys.argv[sys.argv.index('--')+1:]:
 folder=P/tag;base=reg['buildings'][tag]['site']
 bpy.ops.wm.open_mainfile(filepath=str(folder/(tag+'.blend')))
 sc=bpy.context.scene;col=bpy.data.collections.new('远景与实景修订');sc.collection.children.link(col)
 buf=collections.defaultdict(lambda:([],[]));rng=random.Random(base);R=rng.random;U=rng.uniform;choice=rng.choice
 report=json.loads((folder/'map.json').read_bytes())
 for key,h in colors.items():
  if not bpy.data.materials.get(key):
   m=bpy.data.materials.new(key);m.diffuse_color=tuple((i/255)**2.2 for i in bytes.fromhex(h))+(1,);texture(m)
 def aim(name,tar,lens,offset=None):
  data=report[name]['views']['wide'];cam=sc.objects[data['camera']];tar=Vector(tar)
  if offset:cam.location=tar+Vector(offset)
  cam.data.lens=lens;cam.rotation_euler=(tar-cam.location).to_track_quat('-Z','Y').to_euler()
  data.update(eye=list(cam.location),target=list(tar),lens=lens)
 if base=='yuhang':
  aim('loft',(3.67,1.44,4.48),27,(-5.85,-3.54,2.27))
  if 'annex' in report:aim('annex',(7.56,-3.95,1.21),28,(-1.38,-2.84,1.21))
 if base=='shuiyue':
  if 'stonegate' in report:
   aim('stonegate',(0,-14.89,1.95),29,(-3.21,-10.69,3.54))
   aim('hallway',(0,-9.24,1.42),24,(-.24,-5.84,1.34))
  aim('palace',(0,1.62,2.01),26,(-3,-10.6,6.3))
  if 'palacereverse' in report:aim('palacereverse',(0,2,2.21),26,(5.4,-8.5,4.72))
 if base in ('tower','mount','jade','wildinn','hill','garden','tomb','cemetery'):
  from mathutils.noise import fractal
  snow=base in ('tower','mount')
  if snow:
   sc.objects['地面'].data.materials[0]=bpy.data.materials['雪']
   for i in range(4):
    a=i*pi/2+.785;x=20.88*cos(a);y=5+20.88*sin(a)
    for j in range(4):box('石青',x,y,.33+j*.58,2.26-j*.32,2.26-j*.32,.59,.785)
    rod('铜金',(x,y,2.04),(x,y,3.85),.37,.17)
    for j in range(7):
     z=.66+j*.23;rod('乌木',(x,y,z),(x,y,z+.143),.79)
   for j in range(8):box('雪',0,-5.85-j*1.14,.048,7.55,1.12,.044)
   for i in (-1,1):
    for j in range(8):
     x=i*4.21;y=-6-j*1.17
     box('石青',x,y,.61,.36,.34,1.22)
     rod('雪',(x,y,1.22),(x,y,1.5),.29,.01)
    for z in (.43,.91):box('石青',i*4.21,-10,z,.27,8.51,.15)
  for ring in range(2):
   N=220;K=28;v=[];f=[]
   for j in range(K):
    for k in range(N):
     a=k*2*pi/N;r=(27+ring*28 if snow else 15+ring*16)+j*.86
     x,y=r*cos(a),r*sin(a)
     q=fractal(Vector((x*.067,y*.067,.41*ring)),.9,2.15,6)
     z=-.6+(j/27)**.68*(1.2+q*.91)*(16+ring*21 if snow else 9+ring*7)
     v.append((x,y,z))
     if j:
      idx=j*N+k;nx=j*N+(k+1)%N
      f.append((idx-N,idx,nx,nx-N))
   geom('石青' if not ring else '脊',v,f)
   if snow:
    geom('雪',[(x,y,z+.08) for x,y,z in v],[face for face in f if min(v[i][2] for i in face)>9 and max(v[i][2] for i in face)-min(v[i][2] for i in face)<1.98])
  flush('层峦风雪' if snow else '远山')
  if base=='tower':aim(next(iter(report)),(0,4,10.6),24,(-22,-39,20))
  if base=='mount':aim(next(iter(report)),(0,3,3.8),25,(-8,-20,10))
  if base in ('garden','tomb','cemetery','hill','wildinn'):
   for name in report:aim(name,(0,2,1.26),31,(-.18,-15,13))
   for o in sc.objects:
    if o.name.startswith('乡野 ·') or o.name.startswith('构件与植被·叶') or o.name.startswith('构件与植被·苔'):o.hide_render=True;o.hide_set(True)
   for j in range(80):
    x=choice([-1,1])*U(3.3,7.3);y=U(-5,12)
    rod('竹',(x,y,0),(x+.31,y,5.2),.057,.031)
    for k in range(22):petal('叶',x+.24,y,U(3.8,5.19),k*.59,.62,.19,.076)
   flush('竹林')
 if base in ('mount','tower','jade','opera'):
  for o in sc.objects:
   if o.name.startswith('椽木') and o.location.z<6.6 and base in ('mount','jade'):
    o.hide_render=True;o.hide_set(True)
 if base in ('general','cavern'):
  for name in report:
   y=report[name]['views']['wide']['target'][1]
   aim(name,(0,y+1,1.67),26,(.31,-9,5.7))
  if base=='cavern':
   aim('map142',(0,6.5,2.11),29,(.72,-7,2.81))
   aim('map125',(0,-6,.72),29,(-1.2,-9,4.3))
   for i in (-1,1):
    box('栗木',i*2.78,-5,1.26,.135,.135,2.52)
    for j in range(8):box('乌木',i*2.78,-4.76+j*.31,1.42,.14,.297,2.8)
    box('栗木',i*2.78,-4,2.91,1.09,3.38,.16)
    lantern(i*2.78,-5.44,2.29)
   flush('洞口木作')
 if base in ('well','fruit','lane','dry','black','crossing','yangzhou','suzhou'):
  if base=='well':aim('well',(1.6,-1.46,1.29),34,(3.5,-9,5.8))
  if base=='fruit':aim('fruit',(-1.76,0,1.15),38,(4,-8,4))
  if base=='yangzhou':
   aim(next(iter(report)),(0,1,2.34),33,(-9,-17,14))
   for j in range(14):
    x=j*1.51-9.61
    for k in range(9):rod('墨瓦',(x+.171*k,9,3.81),(x+.171*k,13,5.65),.127)
    box('细灰',x+.66,11,1.89,1.51,4,3.76)
   flush('水城屋顶')
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(folder/(tag+'.blend')),compress=True)
 (folder/'map.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
 print('REFRAMED',tag,flush=True)


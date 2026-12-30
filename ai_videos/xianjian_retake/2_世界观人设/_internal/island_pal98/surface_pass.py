"""Packed CC0 scans. World coordinates in metres; 3-D projections for nonplanar objects."""
from habitat import *
POOL=D/'surfaces'
sizes=dict(forest_ground_04=3.2,sparse_grass=2.,bark_brown_02=1.,mossy_rock=3.,rocky_terrain=90.,coast_sand_rocks_02=15.,aerial_grass_rock=15.)
def image_for(scan,channel):
 path=POOL/scan/(channel+'_2k'+('.hdr' if channel=='sky' else '.jpg'))
 ref=json.loads(path.with_suffix('.json').read_bytes())
 name=scan+' / '+channel
 got=bpy.data.images.get(name)
 if not got:
  assert digest(path)==ref['sha256']
  got=bpy.data.images.load(str(path));got.name=name
  if channel not in ('diff','sky'):got.colorspace_settings.name='Non-Color'
  got['CC0']=ref['site'];got['SHA256']=ref['sha256'];got.pack()
 return got
def attach(m,scan,gain=1.,power=.665,tone=None,vertical=False,roughness=.47,depth=.012,worldscale=1):
 if not m.use_nodes or m.get('扫描'):return
 t=m.node_tree;n=t.nodes;l=t.links
 bs=n.get('Principled BSDF')
 if not bs:return
 m['扫描']=scan;m['单幅米']=sizes[scan]*worldscale
 def node(ty,x,y):
  a=n.new('ShaderNode'+ty);a.location=(x,y);return a
 geo=node('NewGeometry',-1646,1353)
 v=node('VectorMath',-1412,1326);v.operation='MULTIPLY'
 ss=1/(sizes[scan]*worldscale)
 v.inputs[1].default_value=(ss,ss,.789*ss if vertical else ss)
 l.new(geo.outputs['Position'],v.inputs[0])
 # Keep the relief in register with the albedo, independently of object scale.
 def tex(q,y):
  im=node('TexImage',-1030,y);im.image=image_for(scan,q)
  im.projection='BOX';im.projection_blend=.197;im.interpolation='Linear';l.new(v.outputs[0],im.inputs['Vector'])
  return im.outputs[0]
 diff=tex('diff',1747);rough=tex('rough',1415);height=tex('disp',1081)
 color=bs.inputs['Base Color'];mix=node('MixRGB',-266,1624);mix.inputs[0].default_value=power
 if color.links:l.new(color.links[0].from_socket,mix.inputs[1])
 else:mix.inputs[1].default_value=tuple(color.default_value)
 shading=node('MixRGB',-661,1633);shading.blend_type='MULTIPLY';shading.inputs[0].default_value=1.
 shading.inputs[2].default_value=(*(gain*s for s in (tone or (1.,1.,1.))),1)
 l.new(diff,shading.inputs[1]);l.new(shading.outputs[0],mix.inputs[2])
 if scan in ('rocky_terrain','aerial_grass_rock'):
  # Aerial perspective is only applied to the actual distant relief.
  mist=node('MixRGB',-56,1842);mist.inputs[0].default_value=.184
  mist.inputs[2].default_value=(.274,.383,.391,1);l.new(mix.outputs[0],mist.inputs[1]);l.new(mist.outputs[0],color)
 else:l.new(mix.outputs[0],color)
 old=bs.inputs['Roughness'];fac=node('MixRGB',-321,1312);fac.inputs[0].default_value=roughness
 if old.links:l.new(old.links[0].from_socket,fac.inputs[1])
 else:fac.inputs[1].default_value=(old.default_value,)*3+(1.,)
 l.new(rough,fac.inputs[2]);l.new(fac.outputs[0],old)
 bump=node('Bump',-143,1093);bump.inputs['Strength'].default_value=.472;bump.inputs['Distance'].default_value=depth
 if bs.inputs['Normal'].links:l.new(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
 l.new(height,bump.inputs['Height']);l.new(bump.outputs[0],bs.inputs['Normal'])
def art(R):
 s=R.scene
 # Broken-up mineral weathering on otherwise intact carved stone. No decal walls.
 for m in list(bpy.data.materials):
  k=m.name.split(' · ')[-1].split('.')[0]
  if k.startswith(('树干','老皮','深褐树皮','水浸朽木','苍皮')):attach(m,'bark_brown_02',.737,.846,(1.,.876,.76),True,.62,.027)
  elif k.startswith(('石青大板','砌口','台基','水磨板','水室','石藻','带阴青石')):
   attach(m,'mossy_rock',.49,.253,(.72,.938,1.08),False,.38,.0036)
  elif k.startswith(('器身铜绿','铜胎','旧铜深棕','铁青岩')):attach(m,'mossy_rock',.55,.318,(.8,.84,.86),False,.23,.0054)
  elif k.startswith(('湖岸','散石','石隙','瓣石')):attach(m,'mossy_rock',.828,.903,(.852,.938,.912),False,.42,.031)
  elif k.startswith(('湿苔','春草','草甸青灰')):attach(m,'sparse_grass',1.237,.772,(.714,1.893,.867),False,.72,.036)
  elif k.startswith(('褐土','松土','山道','砾土')):attach(m,'forest_ground_04',.748,.836,None,False,.412,.037)
  elif k.startswith(('卵砾','碎石','池缘')):attach(m,'coast_sand_rocks_02',.629,.273,None,False,.242,.006)
  elif k.startswith('岫'):attach(m,'rocky_terrain'if int(k[1:])%3==0 else'aerial_grass_rock',.65,.916,(.72,1.,.937),False,.55,.43)
 sky='kloofendal_48d_partly_cloudy_puresky'
 world=R.scene.world;nt=world.node_tree;nodes=nt.nodes
 bg=nodes.get('Background')
 tex=nodes.new('ShaderNodeTexEnvironment');tex.image=image_for(sky,'sky');tex.location=(-625,126)
 mapping=nodes.new('ShaderNodeMapping');mapping.location=(-854,126)
 mapping.inputs['Rotation'].default_value=(0,0,-1.084)
 co=nodes.new('ShaderNodeTexCoord');co.location=(-1086,126)
 nt.links.new(co.outputs['Generated'],mapping.inputs[0]);nt.links.new(mapping.outputs[0],tex.inputs[0]);nt.links.new(tex.outputs['Color'],bg.inputs[0])
 bg.inputs['Strength'].default_value=.418 if R.state.endswith('after') else .574
 for ob in s.objects:
  if ob.type=='LIGHT'and ob.data.type=='SUN':
   ob.data.energy=1.046 if R.state.endswith('after')else 2.13;ob.data.angle=.152
   ob.rotation_euler=Vec((-.641,.687,-.682)).to_track_quat('-Z','Y').to_euler()
 s.view_settings.exposure=.096 if R.state.endswith('after') else -.071
 s['实拍材质与照明']='Poly Haven CC0；按每幅实景宽度映射。所有图像随文件打包。'
def graft(R,items=('fern_02','rock_moss_set_01','root_cluster_01')):
 data={};s=R.scene
 for name in items:
  folder=POOL/name;info=json.loads((folder/'origin.json').read_bytes())
  for p in info['files']:assert digest(POOL/p['name'])==p['sha256']
  file=next(folder.glob('*.gltf'))
  now=set(bpy.data.objects);imgs=set(bpy.data.images)
  result=bpy.ops.import_scene.gltf(filepath=str(file),import_pack_images=True)
  assert result=={'FINISHED'}
  added=set(bpy.data.objects)-now;parts=[]
  for m in sorted(added,key=lambda v:v.name):
   if m.type!='MESH':continue
   geo=m.data.copy();geo.transform(m.matrix_world);geo.update()
   xyz=np.empty((len(geo.vertices),3),dtype='f');geo.vertices.foreach_get('co',xyz.ravel())
   mn=xyz.min(0);mx=xyz.max(0);dim=mx-mn
   centre=(mx+mn)*.5;centre[2]=mn[2]
   for vert in geo.vertices:vert.co-=Vec(centre)
   geo['CC0']=info['site'];parts.append((geo,dim.tolist()))
  for im in set(bpy.data.images)-imgs:
   if im.source=='FILE'and not im.packed_file:im.pack()
   im['CC0']=info['site']
  print(name,[(i.name,tuple(round(t,3) for t in r))for i,r in parts],flush=True)
  if name=='fern_02':
   alpha=bpy.data.images.load(str(folder/'textures/fern_02_alpha_1k.jpg'));alpha.colorspace_settings.name='Non-Color';alpha.pack()
   for g,size in parts:
    for m in g.materials:
     if m.get('叶片'):continue
     m['叶片']=True
     nt=m.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
     im=nt.nodes.new('ShaderNodeTexImage');im.image=alpha;im.location=(-518,-747);nt.links.new(im.outputs[0],bs.inputs['Alpha'])
  data[name]=parts
  bpy.data.batch_remove(ids=list(added))
 return data
def species(R,bank):
 R.zone('outside','14 · 海天、宫后林岸与远山')
 R.group('ferns','蕨类与根茎 · 林下细节')
 random.seed(97812)
 def place_scan(n,x,y,z,dim,turn=0):
  geo,wh=random.choice(bank[n]);r=dim/max(wh)
  obj=R.new('蕨叶'if n=='fern_02'else'林根'if n=='root_cluster_01'else'苔岸石',geo)
  obj.location=(x,y,z);obj.rotation_euler=(U(-.036,.04),U(-.046,.053),turn)
  obj.scale=(r*U(.941,1.067),r*U(.945,1.035),r*U(.798,1.159))
 def fern(x,y,z,small=False):
  for _ in range(random.randint(2,4)):
   place_scan('fern_02',x+U(-.177,.177),y+U(-.171,.173),z-.054,U(.377,.759)if small else U(.598,1.407),U(0,T))
 for i in range(260):
  side=random.choice([-1,1]);x=side*U(15.3,16.771);y=U(-12.35,42.71)
  fern(x,y,-.01)
  if i%3==0:place_scan('rock_moss_set_01',x+side*.984,y,-.463,U(1.051,2.487),U(0,T))
 for i in range(110):
  x=U(-16,15.4);y=U(-13.67,-.27)
  if abs(x-2.83)<1.96 or abs(x)<2.232 or -7.1<y<-4.9:continue
  fern(x,y,.003,abs(x)<9)
 for side in [-1,1]:
  for a,b in [(6.86,.356),(8.263,-4.662),(11.65,-10.651),(8.19,-12.615),(8.14,-8.49)]:
   place_scan('root_cluster_01',a*side,b,-.23,U(1.15,2.14),U(0,T))
   fern(a*side,b+.611,-.021)
 for i in range(162):
  x,y,_=place(16,random.choice([111.5,122.9]),U(5,90));fern(x,y,-.02)
 for i in range(130):
  u=random.choice([U(54,68),U(80,116)])
  x,y,_=place(15,u,U(-14,10));fern(x,y,0)
 for i in range(87):
  x,y,_=place(15,random.choice([U(56,67),U(77,85),U(104,121)]),U(9,21))
  fern(x,y,-.01,True)
 print('林下扫描细节',flush=True)

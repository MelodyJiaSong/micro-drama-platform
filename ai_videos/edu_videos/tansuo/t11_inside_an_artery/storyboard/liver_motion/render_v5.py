import bpy, math, random, json, sys, hashlib
from pathlib import Path
from mathutils import Vector

HERE=Path(__file__).resolve().parent
SPEC=json.loads((HERE/'sequence_v5.json').read_text(encoding='utf-8'))
args=sys.argv[sys.argv.index('--')+1:];SID=args[0];MODE=args[1] if len(args)>1 else 'still'
SHOT=next(s for s in SPEC['shots'] if s['id']==SID)
OUT=HERE/'v5';OUT.mkdir(exist_ok=True)
FPS=SPEC['fps'];END=SHOT['seconds']*FPS;random.seed(int(SID[1:])+65)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.engine='BLENDER_EEVEE';sc.eevee.taa_render_samples=16
sc.render.resolution_x=SPEC['width'];sc.render.resolution_y=SPEC['height'];sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.fps=FPS;sc.frame_start=1;sc.frame_end=END
sc.world=bpy.data.worlds.new('deep blue ambient');sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.018,.035,.052,1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value=.35
sc.view_settings.view_transform='AgX'
def material(name,c,metal=.2,rough=.3,glow=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=glow
 return m
GOLD=material('cholesterol / amber',(.85,.41,.06),.35,.24)
TG=material('triglyceride / warm orange',(.7,.14,.025),.2,.3)
CYAN=material('HDL / cyan',(.025,.58,.65),.35,.2)
TEAL=material('membranes / deep teal',(.02,.18,.21),.22,.34)
HEAD=material('membrane lipid heads',(.07,.43,.43),.25,.35)
PEARL=material('apoB100 / pearl',(.82,.85,.72),.15,.27)
RECEPTOR=material('LDLR / sea green',(.2,.62,.43),.23,.28)
VIOLET=material('PCSK9 / purple marker',(.48,.17,.64),.2,.32)
LYSO=material('lysosome / rose',(.32,.065,.13),.25,.35)
TRACE=material('functional transport trace',(.13,.53,.62),.25,.25,.6)
cache={}
def empty(name,loc=(0,0,0)):
 o=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(o);o.location=loc;return o
def ball(name,loc,r,mat,scale=(1,1,1),segments=16):
 k=(r,mat.name,segments)
 if k not in cache:
  bpy.ops.mesh.primitive_uv_sphere_add(segments=segments,ring_count=10,radius=r)
  o=bpy.context.object;o.data.materials.append(mat)
  for p in o.data.polygons:p.use_smooth=True
  cache[k]=o.data
 else:o=bpy.data.objects.new(name,cache[k]);bpy.context.collection.objects.link(o)
 o.name=name;o.location=loc;o.scale=scale;return o
def tube(name,pts,r,mat,cyclic=False):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=2;c.resolution_u=8
 sp=c.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
 for b,p in zip(sp.bezier_points,pts):b.co=p;b.handle_left_type='AUTO';b.handle_right_type='AUTO'
 sp.use_cyclic_u=cyclic;o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.data.materials.append(mat);return o
def key(o,t,loc=None,scale=None,rot=None):
 f=1+round(t*(END-1))
 for prop,v in [('location',loc),('scale',scale),('rotation_euler',rot)]:
  if v is not None:setattr(o,prop,v);o.keyframe_insert(data_path=prop,frame=f)
def appear(o,a,b=.08):key(o,0,scale=(.001,)*3);key(o,a,scale=(.001,)*3);key(o,min(1,a+b),scale=(1,)*3)
def path(o,points):
 for t,loc in points:key(o,t,loc=loc)
def ring(name,loc,r,mat,axis=0,parent=None):
 pts=[]
 for i in range(40):
  a=i*math.tau/40;v=[r*math.cos(a),r*math.sin(a),0]
  if axis==1:v=[v[0],0,v[1]]
  if axis==2:v=[0,v[0],v[1]]
  pts.append(v)
 o=tube(name,pts,.035,mat,True);o.location=loc;o.parent=parent;return o
def cage(name,loc,r,mat):
 e=empty(name,loc)
 for axis in range(3):ring(name+' section',(0,0,0),r,mat,axis,e)
 return e
def particle(name,loc,r=.55,hdl=False,cut=False,cargo=True):
 root=empty(name,loc);col=CYAN if hdl else GOLD
 if not cut:
  core=ball(name+' lipid core',(0,0,0),r*.93,col);core.parent=root
 else:
  for i in range(32):
   a=i*2.39996;z=1-2*(i+.5)/32;rr=math.sqrt(1-z*z)
   colcargo=(TG if i%4==0 else GOLD) if hdl else (TG if i%3 else GOLD)
   o=ball(name+' neutral lipid cargo',(.65*r*rr*math.cos(a),.65*r*rr*math.sin(a),.65*r*z),r*.17,colcargo,segments=10);o.parent=root
 for i in range(88):
  z=1-2*(i+.5)/88;a=i*2.39996;q=math.sqrt(1-z*z);co=(r*q*math.cos(a),r*q*math.sin(a),r*z)
  if cut and co[1]<-.12*r:continue
  o=ball(name+' surface monolayer head',co,r*.085,col,segments=8);o.parent=root
  if cut:
   o=tube(name+' inward hydrophobic tails',[co,tuple(v*.84 for v in co)],r*.025,TEAL);o.parent=root
 pts=[(r*1.07*math.cos(a),r*1.07*math.sin(a),r*.13*math.sin(3*a)) for a in [i*math.tau/40 for i in range(41)]]
 o=tube(name+(' apoA-I concept' if hdl else ' one continuous apoB100'),pts,r*.045,CYAN if hdl else PEARL);o.parent=root
 return root
def receptor(loc,name='LDLR',mat=RECEPTOR):
 e=empty(name,loc)
 o=tube(name+' folded functional domain',[(0,0,-.1),(.04,0,.2),(-.08,.03,.48),(.12,.04,.69),(.25,.02,.6),(.17,0,.46)],.055,mat);o.parent=e;return e
def membrane(z=0,half=False,pit=False):
 n=43;verts=[];faces=[]
 for iy in range(n):
  for ix in range(n):
   x=-6+12*ix/(n-1);y=(0 if half else -3)+6*iy/(n-1);verts.append((x,y,z+.012*math.sin(x*2+y)))
 for iy in range(n-1):
  for ix in range(n-1):i=iy*n+ix;faces.append((i,i+1,i+1+n,i+n))
 me=bpy.data.meshes.new('cell membrane cutaway surface');me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new('continuous membrane',me);bpy.context.collection.objects.link(o);o.data.materials.append(TEAL)
 for p in me.polygons:p.use_smooth=True
 if pit:
  o.shape_key_add(name='basis');s=o.shape_key_add(name='invagination')
  for v in s.data:v.co.z-=2*math.exp(-(v.co.x**2+v.co.y**2)/.95)
  for t,value in [(0,0),(.24,0),(.64,1),(.75,1),(.95,0)]:s.value=value;s.keyframe_insert(data_path='value',frame=1+int((END-1)*t))
 for ix in range(-15,16):
  for iy in range(0 if half else -7,8):
   x=ix*.38;y=iy*.38
   if pit and x*x+y*y<3:continue
   for zz in [z+.04,z-.18]:ball('bilayer phospholipid head',(x,y,zz),.09,HEAD,segments=8)
 return o
def er(loc=(0,0,0)):
 for i in range(7):
  x=loc[0]+(i-3)*.65;tube('ER folded cisterna',[(x,loc[1]-2,loc[2]),(x+.35,loc[1]-.6,loc[2]+.4),(x-.2,loc[1]+.6,loc[2]-.15),(x+.1,loc[1]+2,loc[2]+.2)],.12,TEAL)
def golgi(loc):
 for i in range(5):tube('Golgi flattened cisterna',[(loc[0]-1,loc[1],loc[2]+i*.23),(loc[0],loc[1]+.4,loc[2]+i*.23+.2),(loc[0]+1,loc[1],loc[2]+i*.23)],.11,HEAD)
def glow_dots(name,start,end,count=12,mat=GOLD,a=.1,b=.9):
 for i in range(count):
  t=a+(b-a)*i/max(1,count);o=ball(name,start,.075,mat,segments=10);appear(o,t,.035)
  key(o,min(1,t+.25),loc=(end[0],end[1]+.15*math.sin(i),end[2]+.15*math.cos(i)))
 return None
def lighting():
 for name,loc,power,c,size in [('warm key',(-4,-6,8),1100,(1,.75,.46),7),('cyan rim',(5,4,6),1500,(.2,.7,1),6),('soft fill',(-5,2,3),650,(.4,.7,.8),5)]:
  bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name;o.data.energy=power;o.data.color=c;o.data.shape='DISK';o.data.size=size;o.rotation_euler=(Vector((0,0,0))-o.location).to_track_quat('-Z','Y').to_euler()
def camera(loc=(7,-11,6),target=(0,0,.4),end=None):
 bpy.ops.object.camera_add(location=loc);c=bpy.context.object;sc.camera=c;c.data.lens=46
 aim=empty('camera focus',target);con=c.constraints.new(type='TRACK_TO');con.target=aim;con.track_axis='TRACK_NEGATIVE_Z';con.up_axis='UP_Y'
 c.data.dof.use_dof=True;c.data.dof.focus_object=aim;c.data.dof.aperture_fstop=7
 key(c,0,loc=loc);key(c,1,loc=end or (loc[0]-.8,loc[1]+.6,loc[2]-.2));return c,aim
lighting();kind=SHOT['kind']
if kind=='assembly':
 er((0,0,-.6));p=particle('assembling apoB particle',(0,0,.8),.85,cut=True)
 key(p,0,scale=(.22,.22,.22));key(p,.8,scale=(1,1,1));key(p,1,rot=(.1,.2,.25))
 mtp=ball('MTP functional marker',(-1.3,.2,.8),.24,RECEPTOR)
 for i in range(14):
  o=ball('lipid added during apoB assembly',(-3,.1,.7),.14,TG if i%2 else GOLD);a=i*.045;appear(o,a,.03);key(o,min(.9,a+.25),loc=(-.45,.1,.8));key(o,min(.98,a+.27),scale=(.001,)*3)
 camera((5,-8,5),(0,0,.5),(3.5,-6.5,3.8))
elif kind=='cutaway':
 p=particle('VLDL monolayer cutaway',(0,0,0),1.8,cut=True);key(p,0,rot=(0,0,-.15));key(p,1,rot=(.12,0,.15));camera((4,-10,4),(0,0,0),(3.5,-9,3.7))
elif kind=='secretion':
 er((-3,1,-1));golgi((.1,1,-1));membrane(z=1.2,half=True)
 p=particle('same VLDL cargo',(-3,-.4,-.6),.45);v=cage('transport vesicle',(-3,-.4,-.6),.73,TRACE)
 pts=[(0,(-3,-.4,-.6)),(.3,(-.2,-.4,-.55)),(.5,(2,-.1,.2)),(.65,(2,0,1.15)),(1,(3.7,-.6,2.6))];path(p,pts);path(v,pts[:4]);key(v,.65,scale=(1.35,1.35,.45));key(v,.78,scale=(.001,)*3)
 camera((8,-12,6),(0,0,.3))
elif kind=='lipolysis':
 membrane();enzyme=receptor((0,0,0),'LPL fixed at capillary surface');p=particle('TG-rich VLDL',(-3.5,0,1.4),.85,cut=True)
 path(p,[(0,(-3.5,0,1.4)),(.3,(-.3,0,1.35)),(.65,(.6,0,1.25)),(1,(3.5,0,1.25))]);key(p,0,scale=(1,)*3);key(p,1,scale=(.63,)*3)
 glow_dots('released fatty acids',(.2,0,.8),(1,-2.1,-.8),14,TG,.25,.65);camera((6,-10,4.8),(0,0,.6))
elif kind=='remnant':
 membrane(half=True);receptor((-2,0,0),'remnant uptake site');p=particle('IDL particle A',(-4,0,1.3),.57);p2=particle('IDL particle B',(-4,-1.7,1.3),.57)
 path(p,[(0,(-4,0,1.3)),(.4,(-2,0,1.15)),(.8,(-2,0,-1.2)),(1,(-2,0,-1.5))])
 path(p2,[(0,(-4,-1.7,1.3)),(.4,(-2,-1.7,1.3)),(1,(4,-1.7,1.4))]);key(p2,.3,scale=(1,)*3);key(p2,1,scale=(.66,)*3)
 cage('uptake route cutaway',(-2,0,-1.1),.82,TRACE);camera((7,-11,5),(0,0,.5))
elif kind=='subtypes':
 for i in range(7):
  x=(i-3)*1.18;r=.35+i*.055;p=particle('LDL continuum '+str(i),(x,0,0),r,cut=i==3);key(p,0,rot=(0,0,0));key(p,1,rot=(.1,.15,.3))
 camera((5,-10,3),(0,0,0),(2,-8,2.5))
elif kind=='recognition':
 membrane();sites=[(-2,0,0),(1.2,0,0)]
 for i,loc in enumerate(sites):
  receptor(loc);p=particle('LDL apoB' if i==0 else 'remnant apoE',(loc[0]-1,loc[1],2),.44 if i==0 else .63)
  path(p,[(0,(loc[0]-1,0,2)),(.65,(loc[0]+.17,0,1.1)),(1,(loc[0]+.17,0,1.1))])
  if i:mark=ball('apoE recognition marker',(.3,-.4,.25),.13,VIOLET);mark.parent=p
 h=particle('HDL passing separate route',(-4,-1.6,2),.35,True);path(h,[(0,(-4,-1.6,2)),(1,(4,-1.6,2))]);camera((5,-9,4),(0,0,.7))
elif kind=='endocytosis':
 membrane(half=True,pit=True);p=particle('tracked LDL',(.15,0,2),.45);r=receptor((0,0,0));v=cage('sealed cutaway vesicle',(.12,0,-1),.8,TRACE)
 path(p,[(0,(.15,0,2)),(.24,(.15,0,1.1)),(.64,(.15,0,-1)),(.75,(.15,0,-1)),(1,(.15,0,-2.2))]);path(r,[(0,(0,0,0)),(.24,(0,0,0)),(.64,(0,0,-1.9)),(.75,(0,0,-1.9)),(1,(0,0,-3.1))]);appear(v,.68,.06);key(v,1,loc=(.12,0,-2.2))
 c,aim=camera((7,-10,4),(0,0,.4),(6,-10,1.8));key(aim,1,loc=(0,0,-.9))
elif kind=='sorting':
 membrane(z=2,half=True);cage('acidic endosome',(0,0,-.3),1.3,TRACE);p=particle('LDL retained in endosome',(-.2,0,-.4),.44)
 r=receptor((1,0,-.8),'same LDLR in recycling membrane');ves=cage('recycling membrane bud',(1.05,0,-.35),.5,TRACE);appear(ves,.25,.1)
 path(r,[(0,(1,0,-.8)),(.3,(1,0,-.8)),(.75,(2.5,0,1.55)),(1,(2.5,0,2))]);path(ves,[(0,(1.05,0,-.35)),(.3,(1.05,0,-.35)),(.75,(2.5,0,2)),(1,(2.5,0,2))]);key(ves,.9,scale=(1.4,1.4,.25));key(ves,1,scale=(.001,)*3)
 key(p,1,loc=(-.4,0,-.65));camera((6,-10,4),(0,0,.3))
elif kind=='lysosome':
 cage('lysosome cutaway',(0,0,0),1.7,LYSO);p=particle('LDL entering lysosome',(-3,0,.5),.57,cut=True);path(p,[(0,(-3,0,.5)),(.32,(-.4,0,0)),(.65,(-.2,0,0))]);key(p,.4,scale=(1,)*3);key(p,.85,scale=(.001,)*3)
 for i in range(30):
  o=ball('freed cholesterol' if i%2 else 'protein degradation products',(-.2,0,0),.1,GOLD if i%2 else PEARL);appear(o,.45+(i%5)*.04,.06);a=i*2.399;key(o,1,loc=(math.cos(a)*1.1,math.sin(a)*.8,.7*math.sin(a*1.7)))
 camera((4,-7,3),(0,0,0),(3,-6,2.5))
elif kind=='fates':
 for i in range(15):ball('intracellular cholesterol pool',(-3+(i%3)*.2,(i//3-2)*.15,0),.12,GOLD)
 tube('cell membrane use',[(1,-.5,1.3),(2,.1,1.5),(3,-.4,1.3)],.12,HEAD);ball('esterified lipid storage droplet',(2,.8,0),.65,TG)
 tube('biliary direction',[(1,-.7,-1.4),(2,0,-1.5),(3,.8,-1.4)],.18,TEAL)
 for i,end in enumerate([(2,0,1.4),(2,.8,0),(3,.8,-1.4)]):glow_dots('cholesterol fate',(-2.5,0,0),end,6,GOLD,.05+i*.16,.4+i*.16)
 camera((5,-9,4),(0,0,0))
elif kind=='hdl_birth':
 membrane();receptor((-1,0,0),'ABCA1 functional site',CYAN);h=particle('nascent HDL',(0,0,1.2),.65,True,cut=True)
 key(h,0,scale=(.4,.4,.08));key(h,.5,scale=(1,1,.2));key(h,1,scale=(.8,.8,.8));key(h,1,loc=(2,0,1.7));glow_dots('cell lipids to apoA-I',(-1,0,.45),(0,0,1.2),12,GOLD,.05,.45);camera((5,-8,4),(0,0,.7))
elif kind=='selective':
 membrane(half=True);r=receptor((0,0,0),'SR-BI selective uptake site',CYAN);h=particle('HDL retained outside',(0,0,1.45),.65,True,cut=True)
 path(h,[(0,(-2.8,0,1.8)),(.25,(.1,0,1.45)),(.7,(.1,0,1.45)),(1,(3.2,0,1.9))]);glow_dots('selective CE cargo transfer',(.1,0,1.2),(.1,0,-.9),12,GOLD,.28,.68);camera((5,-9,3.7),(0,0,.55))
elif kind=='cetp':
 h=particle('HDL',( -2,0,0),.65,True,cut=True);v=particle('apoB lipoprotein',(2,0,0),1,cut=True);ball('CETP transfer function',(0,.4,0),.22,RECEPTOR,(1.7,.6,.6))
 glow_dots('CE from HDL',(-1.5,-.1,.2),(1.3,-.1,.2),9,GOLD,.1,.65);glow_dots('TG to HDL',(1.3,.2,-.3),(-1.5,.2,-.3),9,TG,.1,.65)
 key(v,.75,loc=(2,0,0));key(v,1,loc=(3.8,.7,.4));camera((4,-9,3),(0,0,0))
elif kind=='statin':
 er((0,0,-.5));enzyme=ball('HMGCR function',(0,0,.5),.55,RECEPTOR,(1,.7,1));drug=ball('statin function marker',(-2,-.1,1.6),.22,PEARL)
 path(drug,[(0,(-2,-.1,1.6)),(.4,(-.42,-.1,.85)),(1,(-.42,-.1,.85))])
 for i,t in enumerate([.02,.065,.11,.155,.2,.245,.29,.335,.38,.56,.75,.94]):
  o=ball('ongoing cholesterol synthesis output',(.5,0,.5),.1,GOLD);appear(o,t,.01);key(o,min(1,t+.28),loc=(3,.4*math.sin(i),.6));key(o,min(1,t+.3),scale=(.001,)*3)
 camera((5,-8,4),(.4,0,.5))
elif kind=='feedback':
 er((-3,1,-1));golgi((0,1,-.4));nuc=cage('nucleus cutaway',(3,1,0),1.15,VIOLET)
 for i in range(2):tube('DNA not edited',[(2.5+j*.12,1+.18*math.sin(j*.8+i*math.pi),-.6+j*.08) for j in range(14)],.025,PEARL)
 sig=ball('SREBP2 activation signal',(-3,-.3,-.5),.2,CYAN);path(sig,[(0,(-3,-.3,-.5)),(.3,(0,-.3,.3)),(.55,(3,1,0)),(1,(3,1,0))])
 membrane(z=1.8,half=True)
 for i in range(4):
  r=receptor((-2+i*1.15,0,-1.2),'new LDLR trafficked');appear(r,.55+i*.05,.03);key(r,1,loc=(-2+i*1.15,0,1.8));v=cage('receptor transport membrane',(-2+i*1.15,0,-.8),.48,TRACE);appear(v,.55+i*.05,.03);key(v,.95,loc=(-2+i*1.15,0,2.2));key(v,1,scale=(.001,)*3)
 camera((8,-12,5),(0,0,.3))
elif kind=='pcsk9':
 cage('endosomal route',(0,0,.3),1,TRACE);cage('lysosome destination',(3,0,-1),1.2,LYSO)
 r=receptor((.7,0,.1),'LDLR diverted to degradation');p=ball('PCSK9 bound marker',(.15,0,.65),.18,VIOLET);p.parent=r
 path(r,[(0,(.7,0,.1)),(.3,(.7,0,.1)),(.75,(3,0,-1.3)),(1,(3,0,-1.3))]);key(r,.8,scale=(1,)*3);key(r,1,scale=(.01,)*3)
 normal=receptor((-1,0,.1),'normal LDLR recycling');path(normal,[(0,(-1,0,.1)),(.5,(-2,0,1.2)),(1,(-3,0,2))]);v=cage('normal receptor recycling membrane',(-1,0,.5),.5,TRACE);path(v,[(0,(-1,0,.5)),(.5,(-2,0,1.6)),(1,(-3,0,2.4))]);camera((6,-10,4),(0,0,.2))
else:
 membrane(half=True)
 for i in range(9):receptor((-4+(i%5)*1.7,.6+(i//5)*1.7,0))
 for i in range(9):
  x=-5+(i%5)*1.9;y=(i//5)*1.5;p=particle('LDL ongoing circulation '+str(i),(x,y,2.1),.28)
  key(p,0,loc=(x,y,2.1));key(p,1,loc=(x+1.5,y,1.1 if i%3==0 else 2.2))
 p=particle('ongoing hepatic production',(-4,-1,1),.48);path(p,[(0,(-4,-1,1)),(1,(-1,-2,2))]);camera((5,-9,4),(0,0,1),(9,-14,7))

# Curves use linear keys where exposed by the Blender action API.
for ob in bpy.data.objects:
 if ob.animation_data and ob.animation_data.action:
  try:
   for fc in ob.animation_data.action.fcurves:
    for k in fc.keyframe_points:k.interpolation='LINEAR'
  except AttributeError:pass
folder=OUT/'frames'/SID;folder.mkdir(parents=True,exist_ok=True)
fingerprint=hashlib.sha256(Path(__file__).read_bytes()+(HERE/'sequence_v5.json').read_bytes()).hexdigest()
stamp=folder/'source.sha256'
if stamp.exists() and stamp.read_text()!=fingerprint and any(folder.glob('*.png')):raise RuntimeError('源已变化：先将本镜frames目录移到v5/history内，再重渲；禁止混帧')
stamp.write_text(fingerprint)
if MODE=='still':
 for t in [.18,.53,.88]:
  sc.frame_set(1+round((END-1)*t));sc.render.filepath=str(OUT/f'{SID}_{int(t*100):02d}.png');bpy.ops.render.render(write_still=True)
else:
 bpy.ops.wm.save_as_mainfile(filepath=str(OUT/f'{SID}.blend'))
 for frame in range(1,END+1):
  dest=folder/f'{frame:04d}.png'
  if dest.exists():continue
  sc.frame_set(frame);sc.render.filepath=str(dest);bpy.ops.render.render(write_still=True)
 (OUT/f'{SID}_render.json').write_text(json.dumps({'id':SID,'frames':END,'fps':FPS,'duration':SHOT['seconds'],'resolution':[SPEC['width'],SPEC['height']],'source_sha256':fingerprint,'status':'silent functional previz; not independent QC approved'},indent=2),encoding='utf-8')

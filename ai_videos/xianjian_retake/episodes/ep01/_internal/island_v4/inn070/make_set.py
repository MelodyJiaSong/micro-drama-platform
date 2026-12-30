"""EP1 070 | 同一实景三机位。Blender --factory-startup -b -P make_set.py"""
import bpy,sys,math,json,hashlib,random
from pathlib import Path
from mathutils import Vector as V, Matrix
from bpy_extras.object_utils import world_to_camera_view
root=Path(__file__).resolve().parent
out=root/'views';out.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,j):p.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf8')
random.seed(31)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.world=bpy.data.worlds.new('晨光');s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.55,.65,.87,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.16
s.render.engine='CYCLES'
s.cycles.samples=12;s.cycles.max_bounces=3;s.cycles.use_denoising=True
try:
 prefs=bpy.context.preferences.addons['cycles'].preferences
 prefs.compute_device_type='OPTIX';prefs.refresh_devices()
 for dev in prefs.devices:dev.use=dev.type=='OPTIX'
 if any(dev.use for dev in prefs.devices):s.cycles.device='GPU'
except Exception as err:print(err)
s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.38
def coll(name):
 col=bpy.data.collections.new(name);s.collection.children.link(col);return col
c=coll('01 · 门柱与柱础')
def add(ob):
 if not c.objects.get(ob.name):c.objects.link(ob)
 for col in list(ob.users_collection):
  if col!=c:col.objects.unlink(ob)
 return ob
def uv(ob,fun):
 m=ob.data;t=m.uv_layers.active or m.uv_layers.new()
 for face in m.polygons:
  for n in face.loop_indices:
   xyz=m.vertices[m.loops[n].vertex_index].co
   t.data[n].uv=fun(*xyz,face.normal)
def finish(ob,name,mat,g=158,bevel=.007):
 add(ob);ob.name=name;ob.data.materials.append(mat);ob.color=((g/255)**2.2,)*3+(1,)
 if bevel:
  b=ob.modifiers.new('圆边','BEVEL');b.width=bevel;b.segments=3;b.harden_normals=True
  ob.modifiers.new('法线','WEIGHTED_NORMAL')
 return ob
def surface(name,col,rough=.62,metal=0,texture=None,boost=1,bump=.002,glow=0):
 m=bpy.data.materials.new(name);m.use_nodes=True
 nodes=m.node_tree.nodes;link=m.node_tree.links.new
 bs=nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 if texture:
  t=nodes.new('ShaderNodeTexImage');t.image=texture;t.extension='EXTEND'
  gain=nodes.new('ShaderNodeVectorMath');gain.operation='SCALE';gain.inputs['Scale'].default_value=boost
  link(t.outputs[0],gain.inputs[0])
  if glow:
   sh=nodes.new('ShaderNodeEmission');link(gain.outputs[0],sh.inputs[0]);sh.inputs[1].default_value=glow
   link(sh.outputs[0],nodes['Material Output'].inputs['Surface'])
  else:
   link(gain.outputs[0],bs.inputs[0])
   tex=nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=89;tex.inputs['Detail'].default_value=3.8
   mix=nodes.new('ShaderNodeMath');mix.operation='MULTIPLY_ADD';mix.inputs[1].default_value=.26
   link(tex.outputs[0],mix.inputs[0]);link(t.outputs[0],mix.inputs[2])
   b=nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.5;b.inputs['Distance'].default_value=bump
   link(mix.outputs[0],b.inputs['Height']);link(b.outputs[0],bs.inputs['Normal'])
 return m
timber=bpy.data.images.load(str(root.parent/'inn067/master.png'))
yard=bpy.data.images.load(str(root/'yard.png'))
wood=surface('老榆木',(.13,.06,.028),.58,texture=timber,boost=2.5,bump=.007)
plank=surface('木板',(.16,.07,.028),.69,texture=timber,boost=1.4,bump=.009)
granite=surface('青石柱础',(.16,.15,.12),.78,texture=timber,boost=1.11,bump=.011)
iron=surface('熟铁',(.078,.067,.058),.41,.73)
grout=surface('灰泥',(.038,.031,.029))
slabs=[surface('石板'+str(i),(.23,.21,.18),.74,texture=timber,boost=i,bump=.0035) for i in [.77,.88,.94,1.05]]
wall=surface('土墙',(.35,.26,.16))
silk=surface('窗纸',(.43,.37,.29))
back=surface('院落·实景纹理',(.2,.2,.2),texture=yard,glow=1.32)
paving=surface('院落石板',(.2,.2,.2),texture=yard,boost=.18,bump=.0006)
bs=paving.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Strength'].default_value=.82;bs.inputs['Specular IOR Level'].default_value=.04;bs.inputs['Roughness'].default_value=.96
paving.node_tree.links.new(paving.node_tree.nodes.get('Image Texture').outputs[0],bs.inputs['Emission Color'])
def box(name,pos,size,material,gray=158,rot=0,bevel=.007,style='board'):
 bpy.ops.mesh.primitive_cube_add(size=1,location=pos);ob=bpy.context.object;ob.data.transform(Matrix.Diagonal(V((*size,1))))
 ob.rotation_euler.z=rot
 a,b,d=size
 def paint(x,y,z,n):
  u,v,w=x/a+.5,y/b+.5,z/d+.5
  r=u if abs(n.x)<.5 else v
  if style=='slab':return (.455+.147*u,.025+.072*v)
  if style=='stone':return (.64+.151*r,.121+.118*(v if abs(n.z)>.5 else w))
  if style=='beam':return (.696+.081*(v if abs(n.z)>.5 else w),.35+.6*r)
  if style=='leaf':return (.892+.077*r,.31+.275*w)
  return (.684+.091*r,.348+.582*w)
 uv(ob,paint)
 return finish(ob,name,material,gray,min(min(size)*.24,bevel))
def cyl(name,pos,r,h,material,gray=88,turn=0):
 bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=r,depth=h,location=pos)
 ob=bpy.context.object;ob.rotation_euler.z=turn
 uv(ob,lambda x,y,z,n:(.679+.112*(x/r*.47+.5),.32+.65*(z/h+.5)))
 for f in ob.data.polygons:f.use_smooth=abs(f.normal.z)<.01
 return finish(ob,name,material,gray,.005)
for side,i in [(1,'1'),(-1,'2')]:
 x=side*1.5
 for name,w,z,h in [('Stone',.542,.117,.19),('Foot',.57,.025,.048),('Cap',.56,.221,.046)]:
  box(name+i,(x,0,z),(w,w,h),granite,154,style='stone',bevel=.011)
 cyl('P'+i,(x,0,1.84),.225,3.17,wood,84)
 cyl('Base'+i,(x,0,.261),.239,.038,plank,108)
 cyl('Collar'+i,(x,0,.307),.229,.016,iron)
c=coll('02 · 门扇与门槛')
box('T1',(0,.65,.066),(4.90,.172,.132),wood,135,bevel=.012,style='beam')
for side,i in [(1,'1'),(-1,'2')]:
 # spindle is fixed at the corner of the clear opening
 hinge=V((side*2.45,.686,0));ang=side*.082
 M=Matrix.Rotation(ang,3,'Z')
 def at(x,y,z):return hinge+M@V((side*x,y,z))
 def panel(n,x,y,z,sx,sy,sz,material=plank,g=186,style='board'):
  return box(n,at(x,y,z),(sx,sy,sz),material,g,rot=ang,style=style)
 panel('D'+i,0,1.22,1.458,.072,2.44,2.865)
 for j in range(9):
  panel('Board'+i,-.049,.14+j*.27,1.458,.03,.267,2.83,plank,191,'leaf' if j%2 else 'board')
 for z in [.134,1.53,2.78]:panel('Rail'+i,-.082,1.21,z,.05,2.425,.119,wood,161,'beam')
 for y in [.075,2.348]:panel('Edge'+i,-.079,y,1.458,.046,.125,2.81,wood,160)
 for y in [.21,.96,1.68,2.21]:
  for z in [.134,1.53,2.78]:
   bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=.019,location=at(-.108,y,z))
   finish(bpy.context.object,'Stud'+i,iron,111,0)
 bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.109,depth=.043,location=at(-.084,1.96,1.27),rotation=(0,math.pi/2,ang))
 finish(bpy.context.object,'Boss'+i,iron,111,.005)
 bpy.ops.mesh.primitive_torus_add(major_radius=.096,minor_radius=.014,location=at(-.14,1.96,1.192),rotation=(.06,math.pi/2,ang))
 finish(bpy.context.object,'Ring'+i,iron,82,0)
 panel('Peg'+i,-.113,1.96,1.274,.1,.045,.047,iron,93)
 box('Jamb'+i,(2.54*side,.55,1.48),(.195,.238,2.96),wood,132)
 for j in range(3):
  x=side*(2.68+j*.94)
  box('Stud',(x,.59,1.55),(.096,.116,3.11),plank,140)
  box('Wainscot',(x+side*.47,.644,.43),(.944,.09,.86),plank,152)
  box('Shade',(x+side*.47,.632,1.93),(.944,.04,2.14),silk,240)
  for z in [.88,1.21,2.44,2.8]:box('Ledge',(x+side*.47,.58,z),(.94,.092,.077),wood,141,style='beam')
  for k in range(1,7):box('Lattice',(x+side*.136*k,.59,1.82),(.028,.046,1.93),wood,151)
box('Beam',(0,.46,3.067),(11,.46,.31),wood,126,style='beam')
box('Canopy',(0,.24,3.52),(10.65,3.7,.18),plank,140,style='beam')
for j in range(31):box('Rafter',(-5+j*.335,.31,3.31),(.111,3.5,.18),wood,146,style='beam')
c=coll('03 · 石地')
box('Hall',(0,-3.69,-.076),(11,8.8,.13),grout,195)
for j in range(12):
 for k in range(-5,6):
  x=k*1.13+(j%2)*.565
  ob=box('Paving',(x,.37-j*.605,-.041),(1.127,.602,.081),random.choice(slabs),222,style='slab',bevel=.0018)
  if random.randrange(2):ob.rotation_euler.z=math.pi
c=coll('04 · 院落远景与地面投影')
def grid(name,verts,coords,faces,gray):
 m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);m.update();t=m.uv_layers.new()
 for k,loop in enumerate(m.loops):t.data[k].uv=coords[loop.vertex_index]
 o=bpy.data.objects.new(name,m);finish(o,name,back,gray,0);o.visible_shadow=False;o.visible_diffuse=False
 return o
verts=[];coords=[];faces=[]
for j in range(37):
 y=.48+6.52*j/36
 for i in range(25):
  x=(i/24-.5)*11.6-.55
  verts.append((x,y,-.10));coords.append(((x+.55)/11.6+.5,.015+.322*(1.0-1/(1+1.6*j/36))*1.625))
  if i*j: 
   h=len(verts)-1;faces.append((h-26,h-25,h,h-1))
court=grid('Yard',verts,coords,faces,220);court.data.materials[0]=paving
grid('House',[(-6.35,7,-.1),(5.25,7,-.1),(5.25,7,5.72),(-6.35,7,5.72)],[(0,.337),(1,.337),(1,1),(0,1)],[(0,1,2,3)],202)
c=coll('05 · 晨光')
def light(name,kind,pos,target,energy,color,width):
 data=bpy.data.lights.new(name,kind);data.energy=energy;data.color=color
 ob=add(bpy.data.objects.new(name,data));ob.location=pos;ob.rotation_euler=(V(target)-V(pos)).to_track_quat('-Z','Y').to_euler()
 if kind=='AREA':data.shape='DISK';data.size=width
 else:data.angle=width
light('窗侧暖光','AREA',(-3.8,-2.35,2.6),(0,0,1),83,(1,.74,.52),3)
light('天光','AREA',(1,-3.5,2.8),(0,0,1),29,(.78,.85,1),4.5)
light('外院反射','AREA',(-.5,3.12,3.52),(0,.6,.9),136,(1,.85,.66),5)
light('朝阳','SUN',(-4.3,8.5,5.9),(0,0,0),4.9,(1,.69,.38),.034)
# irregular leaf shadows cast onto threshold and posts
r=random.Random(247)
fv=[];ff=[]
for _ in range(44):
 x=r.uniform(-3,2.2);z=r.uniform(1.6,4.5)
 for j in range(23):
  u=x+r.gauss(0,.24);v=z+r.gauss(0,.22);w=r.uniform(.025,.125);h=w*.43
  start=len(fv)
  fv.extend([(u-w,3.1,v),(u,3.1,v-h),(u+w,3.1,v+h),(u,3.1,v+h*1.6)])
  ff.append((start,start+1,start+2,start+3))
me=bpy.data.meshes.new('树荫');me.from_pydata(fv,[],ff);me.update()
leaves=add(bpy.data.objects.new('树荫',me));leaves.visible_camera=False;leaves.visible_glossy=False;leaves.visible_diffuse=False
c=coll('06 · 机位')
def camera(key,eye,target,lens):
 ca=add(bpy.data.objects.new('CAM.'+key,bpy.data.cameras.new(key)));ca.data.lens=lens;ca.data.sensor_width=36
 ca.location=eye;ca.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler()
 return ca
params={'wide':((1.25,-5.29,1.38),(.14,.02,1.17),25),'s3_st5':((2.12,-4.87,1.55),(.39,-.24,.88),38),'s3_st8':((1.33,-4.96,1.18),(.45,-.26,.92),42)}
cams={k:camera(k,*v)for k,v in params.items()}
s.camera=cams['wide'];bpy.context.view_layer.update()
def xy(v):
 a,b,z=world_to_camera_view(s,s.camera,V(v));return [round(a*960,2),round((1-b)*540,2),round(z,3)]
def render(path,width):
 s.render.resolution_x=width;s.render.resolution_y=width*9//16;s.render.filepath=str(path)
 bpy.ops.render.render(write_still=True)
c=coll('07 · 站位')
cast={}
source=(root.parent/'inn052/build.py').read_text(encoding='utf8')
def rgb(m):return tuple(int(m[i:i+2],16)/255 for i in (0,2,4))
exec(source[source.index('def unit('):source.index('# 每项仅')].replace('(.14,1),(.76,1)','(.14,1),(.17,1),(.196,1),(.226,1),(.238,1),(.30,1),(.76,1)'))
state={'c6':[.895,0,1.04,'348B6A'],'c1':[-.36,-.80,1.74,'537FB4']}
for k,(x,y,h,col) in state.items():
 ob=cast[k]=unit(k,x,y,0,h,.225 if k=='c6' else .208,col,.155 if k=='c6' else 0)
 if k=='c6':
  for vtx in ob.data.vertices:
   z=vtx.co.z; depth=max(0,min(1,(.246-z)/.076))
   u=max(0,min(1,(-vtx.co.x*.86-vtx.co.y*.51+.055)/.22))
   vtx.co.x-=.76*depth*u;vtx.co.y-=.45*depth*u
  ob.data.update()
bpy.context.view_layer.update()
c.hide_render=True;c.hide_viewport=True
s.render.resolution_x=1920;s.render.resolution_y=1080
s.render.filepath='//wide.png'
bpy.context.view_layer.update()
bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0
layout=root/'porch.blend';bpy.ops.wm.save_as_mainfile(filepath=str(layout))
anchors=['D1','D2','P1','P2','Stone1','Stone2','T1','Ring1','Ring2']
def stamp():
 return hashlib.sha256(repr([(name,tuple(bpy.data.objects[name].matrix_world),tuple(bpy.data.objects[name].dimensions))for name in anchors]).encode()).hexdigest()
st=stamp()
rows=[]
draft='--draft' in sys.argv
if draft:s.cycles.samples=4
for k,ca in cams.items():
 s.camera=ca;bpy.context.view_layer.update();assert stamp()==st
 bg=root/(k+'.png');render(bg,960 if draft else (2304 if k=='wide' else 1600))
 if k=='wide':continue
 a=cast['c6'];p=bpy.data.objects['P1']
 gap=min(((a.matrix_world@v.co).xy-p.location.xy).length-.225 for v in a.data.vertices)
 print("contact",gap,flush=True);assert abs(gap)<.0001
 proj={n:xy(bpy.data.objects[n].location)for n in anchors}
 eye,target,lens=params[k]
 rows.append(dict(index=len(rows)+1,shot=k,camera=ca.name,eye=eye,target=target,lens=lens,enter=state,view=state,exit=state,event='',contacts={'c6':'P1'},fixed=st,screen=proj,gap_m=round(gap,6),backgroundSha256=sha(bg)))
s.render.engine='BLENDER_WORKBENCH';s.display.render_aa='8';s.view_settings.look='None';s.view_settings.view_transform='Standard';s.view_settings.exposure=0
q=s.display.shading;q.light='FLAT';q.color_type='OBJECT';q.show_cavity=False;q.show_shadows=False;q.show_specular_highlight=False
leaves.hide_render=True
for row in rows:
 k=row['shot'];s.camera=cams[k];bpy.context.view_layer.update();assert stamp()==st
 c.hide_render=True;c.hide_viewport=True;render(out/(k+'_clean.png'),960)
 c.hide_viewport=False;c.hide_render=False
 path=out/(k+'.png');render(path,960)
 row['imageSha256']=sha(path)
save(root/'porch.json',dict(layoutSha256=sha(layout),geometry=st,anchors=anchors,wide=dict(camera='CAM.wide',sha256=sha(root/'wide.png'),eye=params['wide'][0],target=params['wide'][1],lens=params['wide'][2]),shots=rows))


from pathlib import Path
import bpy, random, sys, math
from math import sin,cos,exp,pi
from mathutils import Vector as V
R=random.Random(114)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;u=Path(__file__).resolve().parent/'rustle'/'grove';u.mkdir(exist_ok=True)
s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.max_bounces=5;s.cycles.use_denoising=True
ad=bpy.context.preferences.addons['cycles'].preferences
ad.compute_device_type='OPTIX';ad.get_devices()
for d in ad.devices:d.use=(d.type=='OPTIX')
s.cycles.device='GPU'
s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.fps=24;s.render.film_transparent=False;s.render.use_persistent_data=True
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.world=bpy.data.worlds.new('Canopy');s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.029,.052,.052,1)
def put(o):
 s.collection.objects.link(o);return o
def mat(name,tint,dew=False):
 m=bpy.data.materials.new(name);m.use_nodes=True;g=m.node_tree;N=g.nodes.new;link=g.links.new
 p=g.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*tint,1)
 p.inputs['Roughness'].default_value=.035 if dew else .475
 if dew:
  p.inputs['Transmission Weight'].default_value=.993;p.inputs['IOR'].default_value=1.333
 else:
  a=N('ShaderNodeTexCoord')
  n=N('ShaderNodeTexNoise');n.inputs['Scale'].default_value=155;n.inputs['Detail'].default_value=3.1;link(a.outputs['Object'],n.inputs['Vector'])
  r=N('ShaderNodeValToRGB')
  for k,x in enumerate([.34,1.5]):
   r.color_ramp.elements[k].position=[.35,.69][k];r.color_ramp.elements[k].color=(*(min(1,y*x) for y in tint),1)
  link(n.outputs['Fac'],r.inputs['Fac']);link(r.outputs[0],p.inputs[0])
  b=N('ShaderNodeBump');b.inputs['Distance'].default_value=.00011;b.inputs['Strength'].default_value=.25;link(n.outputs['Fac'],b.inputs['Height']);link(b.outputs['Normal'],p.inputs['Normal'])
  tr=N('ShaderNodeBsdfTranslucent');link(r.outputs[0],tr.inputs[0]);mix=N('ShaderNodeMixShader');mix.inputs[0].default_value=.31;link(p.outputs[0],mix.inputs[1]);link(tr.outputs[0],mix.inputs[2]);link(mix.outputs[0],g.nodes.get('Material Output').inputs[0])
 return m
mats=[mat('blade',c)for c in [(.058,.13,.02),(.13,.221,.044),(.041,.145,.047),(.11,.18,.017),(.055,.124,.055),(.191,.294,.066),(.26,.29,.12)]]
drops=mat('water',(.98,1,.99),True)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3);ball=bpy.context.object.data
for face in ball.polygons:face.use_smooth=True
ball.materials.append(drops);bpy.data.objects.remove(bpy.context.object,do_unlink=True)
verts=[];faces=[];ids=[]
def blade(base,way,bend,w,idx,steps=13,tilt=.0,fern=False,wet=0):
 i=len(verts);ang=math.atan2(way[1]+bend[1],way[0]+bend[0])
 for z in range(steps+1):
  t=z/steps;c=base+way*t+bend*t*t
  w2=w*(.01+(.92*(1-t**1.95)**.71+.05) *(.33+.76*sin(pi*t)**.52 if fern else 1))
  ang2=ang+tilt*(t-.43);D=V((-sin(ang2),cos(ang2),tilt+(t-.5)*.5))
  for a in [-1,-.065,.065,1]:
   verts.append(c+D*(a*w2)+V((0,0,(abs(a)-.04)*w2*(.22+.12*cos(t*12))+.00025*(abs(a)<.2))))
  if z:
   h=i+z*4
   for j in range(3):
    faces.append((h+j-4,h+j+1-4,h+j+1,h+j));ids.append(idx if j!=1 else 6)
  if .24<t<.97 and R.random()<wet:
   rr=R.uniform(.00043,.00226);o=put(bpy.data.objects.new('dew',ball));o.location=c+D*(w2*R.uniform(-.75,.75))+V((0,-rr*.53,.56*rr));o.scale=(rr,rr*.91,rr*.96);o.parent=ctrl
def patch(loc,kind,side=1,main=False):
 global ctrl
 ctrl=put(bpy.data.objects.new('stem',None));ctrl.location=loc
 if kind==1:
  for _ in range(R.randint(13,31)):
   az=R.uniform(-pi,pi);d=V((cos(az),sin(az),0));length=R.uniform(.13,.34)
   blade(d*.007,(V((0,0,1))+d*.19)*length,d*length*R.uniform(.26,.88)-V((0,0,length*R.uniform(.18,.96))),R.uniform(.0018,.0057),R.randrange(5),11,R.uniform(-.85,.97),wet=.065 if loc[1]<.3 else 0)
 else:
  way=V((.19*side,.04,.443));bend=V((.086*side,-.071,-.315))
  blade(V((0,0,0)),way,bend,.00185,5,34,.52)
  for j in range(5,27):
   t=j/26.7;h=way*t+bend*t*t
   for a in [-1,1]:
    sz=.068*(1.04-t**4)*R.uniform(.67,1.11)
    blade(h,V((.33*side,a,.36*a+.04))*sz,V((side*.28,-a*.04,R.uniform(-.54,-.15)))*sz,min(.00535,sz*.18),R.choice([0,2,4,5] if not main else [0,1,2,2,2]),13,R.uniform(.24,.67),True,.14 if main else 0)
 mesh=bpy.data.meshes.new('fern');mesh.from_pydata(verts,[],faces)
 for m in mats:mesh.materials.append(m)
 for f,j in zip(mesh.polygons,ids):f.material_index=j;f.use_smooth=True
 o=put(bpy.data.objects.new('green',mesh));o.parent=ctrl
 verts.clear();faces.clear();ids.clear()
 phase=R.random()*5;start=32+loc[0]*26+R.uniform(-2,2);power=R.uniform(.02,.16) if abs(loc[1])<.21 else .015
 if main:power=.23;start=29
 for fr in range(1,100,2):
  t=fr-start;dip=power*(exp(-((t-7)/4.6)**2)-.25*exp(-((t-15)/4.5)**2)+.12*exp(-((t-22)/5)**2))
  ctrl.rotation_euler=(.019*sin(fr*.061+phase)-dip*.36,dip+.023*cos(fr*.08+phase),.014*sin(fr*.123+phase))
  ctrl.keyframe_insert(data_path='rotation_euler',frame=fr)
bpy.ops.mesh.primitive_plane_add(size=7,location=(0,0,-.021));bpy.context.object.data.materials.append(mat('earth',(.018,.016,.009)))
for j in range(204):
 y=R.uniform(.083,.91);x=R.uniform(-.52,.52)
 patch((x,y,R.uniform(-.09,.12)+y*.12),int(j%6!=0),R.choice([-1,1]))
for j in range(20):
 x=R.choice([-1,1])*R.uniform(.116,.43)
 patch((x,R.uniform(-.28,.12),R.uniform(-.12,-.03)),1)
patch((.123,.042,-.085),1)
patch((-.139,.019,-.042),1)
patch((-.172,-.01,.007),0,1,True)
def face(obj,point):
 obj.rotation_euler=(V(point)-obj.location).to_track_quat('-Z','Y').to_euler()
def lamp(x,y,z,p,size,c):
 d=bpy.data.lights.new('shaft','AREA');o=put(bpy.data.objects.new('key',d));d.shape='DISK';d.size=size;d.energy=p;d.color=c
 o.location=(x,y,z);face(o,(0,0,.15))
lamp(.36,.71,.98,9,.67,(.76,.88,1))
lamp(-.45,-.01,1.65,6,.97,(.88,1,.82))
lamp(.12,-.51,.58,1.0,.47,(.58,.79,1))
d=bpy.data.cameras.new('85');c=s.camera=put(bpy.data.objects.new('eye',d));d.lens=82;d.dof.use_dof=True;d.dof.aperture_fstop=3.8;d.dof.aperture_blades=9;d.clip_start=.015
for j,x,f in [(1,-.052,.979),(21,-.042,.925),(47,-.027,.914),(70,-.013,.91),(96,.002,.915)]:
 c.location=(x,-.886,.386);face(c,(x*.38,-.006,.155));d.dof.focus_distance=f
 c.keyframe_insert(data_path='location',frame=j);c.keyframe_insert(data_path='rotation_euler',frame=j);d.dof.keyframe_insert(data_path='focus_distance',frame=j)
for f in ([23,37] if 'test'in sys.argv else range(1,83)):
 path=u/('%03d.png'%f)
 if path.exists():continue
 s.frame_set(f);s.render.filepath=str(path);bpy.ops.render.render(write_still=True)


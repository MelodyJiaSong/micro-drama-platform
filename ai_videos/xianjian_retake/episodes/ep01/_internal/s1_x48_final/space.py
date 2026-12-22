"""Three independent baffles. No photographic inputs, no per-frame poses."""
import bpy as b
from mathutils import Vector
from pathlib import Path
base=Path(__file__).parent/'layout'
base.mkdir(exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.use_denoising=True
s.render.resolution_percentage=100;s.render.resolution_x=960;s.render.resolution_y=540
s.world=b.data.worlds.new('soft');s.world.color=(.29,.32,.4)
def mat(name,rgb):
 m=b.data.materials.new(name);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs[0].default_value=(*rgb,1);return m
W=mat('white',(.93,.96,1));G=mat('green',(.06,.63,.26));N=mat('room',(.18,.23,.29));L=mat('edge',(.31,.36,.44))
b.ops.object.camera_add(location=(-1.5,-6.3,2.48));s.camera=b.context.object
def orient(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
orient(s.camera,(0,0,1.05));s.camera.data.type='ORTHO';s.camera.data.ortho_scale=4.85
for p,e in [((-2,-3,5),355),((1,3,5),490)]:
 b.ops.object.light_add(type='AREA',location=p);o=b.context.object;orient(o,(0,0,1));o.data.energy=e;o.data.size=4
def box(x,y,z,a,bb,c,m=N):
 b.ops.mesh.primitive_cube_add(size=1,location=(x,y,z));o=b.context.object;o.dimensions=(a,bb,c);o.data.materials.append(m);return o
def ell(p,sc,m):
 b.ops.mesh.primitive_uv_sphere_add(segments=28,ring_count=18,location=p);o=b.context.object;o.scale=sc;o.data.materials.append(m);b.ops.object.shade_smooth();return o
def link(a,c,r,m):
 a,c=Vector(a),Vector(c);o=ell((a+c)*.5,(r,r,(a-c).length/2+r*.65),m);orient(o,a)
def figure(x,y,h,m,step=0):
 def p(a,zz,d=0):return(x+(-a if x>.5 else a),y+d,h+zz)
 ell(p(0,1.14),(.168,.227,.34),m);ell(p(0,.89),(.15,.19,.14),m);ell(p(0,1.61),(.13,.126,.166),m)
 link(p(0,1.36),p(0,1.5),.076,m)
 for j in (-1,1):
  a=p(0,1.33,.202*j);c=p(-.042,1.02,.285*j);d=p(.085,.82,.308*j)
  link(a,c,.069,m);link(c,d,.055,m);ell(d,(.06,.05,.087),m)
  a=p(0,.88,.106*j);c=p(.052+step*j*.18,.49,.103*j);d=p(step*j*.315,.097,.117*j)
  link(a,c,.1,m);link(c,d,.075,m);ell(Vector(d)+Vector((.036,0,-.04)),(.132,.065,.058),m)
def sword(x,z):
 box(x,0,z,1.34,.127,.039,G);box(x-.69,0,z,.048,.32,.057,G);box(x-.857,0,z,.29,.048,.048,G)
def clear():
 for o in list(s.objects):
  if o.type=='MESH':b.data.objects.remove(o,do_unlink=True)
def render(id):
 s.render.filepath=str(base/(id+'.png'));b.ops.render.render(write_still=True);clear()
box(0,0,-.05,30,32,.1);figure(-.8,0,0,W);figure(.8,0,0,G);box(0,0,.42,.65,.8,.84,L);render('pair')
box(0,0,-.05,30,30,.1);figure(-.28,0,.41,W,1);sword(-.28,.39);render('g2')
box(0,0,-.45,30,30,.1);figure(.0,0,.42,W,1);sword(.08,.4)
box(1.61,0,-.03,1.92,2,.76,N);box(1.61,0,2.55,1.92,2,4.2,N);box(.92,0,.395,.16,2,.14,L);render('g3')

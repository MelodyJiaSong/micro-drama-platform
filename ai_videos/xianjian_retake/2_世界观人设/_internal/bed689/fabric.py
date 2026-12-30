import bpy,sys,math,json,random
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi,exp
p=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.frame_end=50
def support(pos,dim,sphere=True):
 if sphere:bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=14,location=pos)
 else:bpy.ops.mesh.primitive_cube_add(location=pos)
 o=bpy.context.object;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 o.modifiers.new('碰撞面','COLLISION');o.collision.thickness_outer=.005;o.collision.cloth_friction=18
support((1.22,5.8,.236),(2.03,1.039,.45),False)
for (a,b,c,d,e,f) in [(1.639,5.852,.452,.321,.531,.266),(1.9,5.739,.486,.328,.396,.185),(1.771,6.037,.466,.662,.281,.194),(1.43,5.666,.43,.317,.361,.19),(1.971,5.54,.459,.248,.269,.173)]:support((a,b,c),(d,e,f))
N=55;M=50
v=[];f=[]
for j in range(M+1):
 for i in range(N+1):
  u=i/N;w=j/M
  x=1.722+1.057*(u-.5)+.057*sin(4.4*w)+.015*cos(12*w+2*u)
  y=5.771+(w-.5)*1.036+.048*sin(9.41*u-2.8*w)
  z=.803+.045*sin(27*u+4*w+1.5*sin(5*w))+.043*cos(22*w+2.6*sin(6*u))+.053*cos(9*w+3.5*u)+.028*sin(17*u+14*w)
  v.append((x,y,z))
  if i*j:
   n=j*(N+1)+i;f.append([n-N-2,n-N-1,n,n-1])
mesh=bpy.data.meshes.new('亚麻');mesh.from_pydata(v,[],f);mesh.update()
o=bpy.data.objects.new('薄被',mesh);s.collection.objects.link(o);bpy.context.view_layer.objects.active=o
cl=o.modifiers.new('自由落体','CLOTH')
cl.settings.quality=7;cl.settings.mass=.312;cl.settings.tension_stiffness=19;cl.settings.compression_stiffness=15;cl.settings.shear_stiffness=6.0;cl.settings.bending_stiffness=.075;cl.settings.air_damping=.8
cl.collision_settings.use_self_collision=True;cl.collision_settings.collision_quality=5;cl.collision_settings.self_distance_min=.009;cl.collision_settings.distance_min=.004
for i in range(1,41):
 s.frame_set(i);dg=bpy.context.evaluated_depsgraph_get();eva=o.evaluated_get(dg)
 a=[list(v.co)for v in eva.data.vertices]
 if i%5==0:
  print('cloth',i,[tuple(round(fn(pt[k]for pt in a),4) for fn in (min,max))for k in range(3)],flush=True)
  if i>=10:(p/f'fold{i}.json').write_text(json.dumps([N,M,a,f]),'utf8')


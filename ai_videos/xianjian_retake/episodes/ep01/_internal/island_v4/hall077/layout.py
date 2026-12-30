from pathlib import Path
import bpy, sys, math, json
from mathutils import Vector
w=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(w.parent/'hall074/hall_review.blend'))
s=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
import mathutils
from bpy_extras.object_utils import world_to_camera_view
s.frame_set(1)
mode=sys.argv[-1]
for o in list(s.objects):
 if o.name.split(' ')[0] not in ['C1','C2','C3','C4','C5']:bpy.data.objects.remove(o,do_unlink=True)
actors=list(s.objects)
roots=[]
for i,(dx,dy) in enumerate([(0.345,3.88),(.319,4.04),(.189,4.02),(-.26,3.81),(-.19,3.74)],1):
 r=bpy.data.objects.new('Move%d'%i,None);s.collection.objects.link(r)
 roots.append(r)
 r.location=(dx,dy,0)
 for o in actors:
  if o.name.startswith('C%d '%i):o.parent=r
for r,k0,k1,x1,y1 in [(roots[3],84,101,-.26,3.69),(roots[4],116,134,-.19,4.52),(roots[1],198,216,.404,4.04)]:
 r.keyframe_insert('location',frame=k0)
 r.location=(x1,y1,0);r.keyframe_insert('location',frame=k1)
cam=bpy.data.objects.new('East.077',bpy.data.cameras.new('EastLens'));s.collection.objects.link(cam)
cam.location=(0,0,1.56);cam.rotation_euler=(math.pi/2,0,0)
cam.data.lens=1180*36/1280;cam.data.shift_x=(640-615)/1280;cam.data.shift_y=(190-360)/1280
s.camera=cam
bpy.context.view_layer.update()
g=[]
def box(name,x,y,z,a,b,c,v=.4):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z))
 o=bpy.context.object;o.name=name;o.dimensions=(a,b,c);o.color=(v,v,v,1);g.append(o);return o
def bar(name,p,q,w,v):
 p,q=Vector(p),Vector(q)
 o=box(name,*((p+q)*.5),w,w,(p-q).length,v)
 o.rotation_euler=(q-p).to_track_quat('Z','Y').to_euler()
 return o
X=1.202
A,B=4.07,5.67
for i in range(16):box('Plank',-1.28+.16*i+.08,7,-.042,.16,14,.084,.42+.02*(i%3))
box('Far plaster',0,15.7,1.1,22,.18,6.6,.56)
box('Roof',0,8,3.02,4,16,.13,.22)
for y1,y2 in [(0,A),(B,15.7)]:
 m=math.ceil((y2-y1)/.86);step=(y2-y1)/m
 for j in range(m):
  y=y1+step*(j+.5)
  box('Red leaf',X+.039,y,1.28,.074,step-.007,2.56,.26)
  box('Paper',X-.008,y,1.64,.03,step-.092,1.26,.64)
  for u in [-.32,0,.32]:box('Stile',X-.033,y+step*u,1.64,.026,.033,1.26,.23)
  for z in [1.1,1.4,2.04,2.21]:box('Grid',X-.036,y,z,.025,step,.027,.21)
for y in [A-.06,B+.06,7.72,10.4,13.24,15.4]:
 box('Pillar',X-.027,y,1.44,.128,.12,2.88,.145)
 box('Overhead',-.2,y,2.64,2.9,.21,.24,.2)
box('Lintel',X+.07,(A+B)/2,2.54,.23,B-A,.56,.19)
box('RoomFloor',2.38,4.8,-.04,2.4,3.2,.08,.24)
box('RoomBack',3.45,4.8,1.15,.16,3.2,2.3,.13)
box('RoomSide',2.38,B+.12,1.15,2.4,.14,2.3,.12)
for y in [1,2.35,4.45,6.5,8.6,10.8,12.9]:
 box('Square cap',-1.24,y,.468,.115,.115,.936,.19)
box('Gallery handrail',-1.24,6.45,.797,.095,12.9,.098,.22)
for i in range(48):box('Railing',-1.24,.25+i*.267,.386,.046,.046,.772,.26)
for y in [4.9,9.25,13]:box('Column',-1.41,y,0,.17,.22,5.7,.18)
for i in range(17):box('Step',-1.79,12.2-.27*i,-.082-i*.164,1.02,.269,.164,.32)
for x in [-1.29,-2.32]:
 bar('Stair rail',(x,12.2,1.05),(x,7.88,-1.57),.086,.19)
 for i in range(9):box('Stair post',x,12.2-.54*i,.51-.328*i,.088,.088,1.09,.23)
box('Stairs landing',-4.38,14,-.09,6.35,3.6,.18,.34)
box('Landing rail',-4.6,12.28,.99,6.54,.08,.08,.25)
for i in range(18):box('Post',-1.27-i*.35,12.28,.50,.071,.071,1,.26)
box('Gallery across court',-7.3,7,-.1,1.68,14,.20,.33)
box('Courtyard',-4.45,7,-2.9,11,16,.22,.53)
for y in [1,3.6,6.2,8.8,11.4]:
 box('West column',-6.59,y,0,.21,.21,5.6,.23)
box('West balustrade',-6.6,7,.8,.08,14,.08,.2)
for i in range(45):box('West rail',-6.6,i*.3,.4,.045,.045,.82,.22)
for i in range(12):box('Tile',-7+i*.22,7,2.95+(i-6)*.08,.23,14,.09,.28)
box('West',-8.23,7,.5,.22,16,7,.58)
box('Console',.72,14.73,.706,.57,.53,.066,.26)
for i in [-1,1]:
 for j in [-1,1]:box('Leg',.72+i*.23,14.73+j*.21,.35,.048,.048,.70,.21)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.165,location=(.72,14.73,.89))
o=bpy.context.object;o.name='Vase';o.color=(.67,.67,.67,1);g.append(o)
wide=cam.copy();wide.data=cam.data.copy();s.collection.objects.link(wide);wide.name='Survey'
wide.data.lens=19;wide.data.shift_x=wide.data.shift_y=0
wide.location=(-.54,.8,1.64);wide.rotation_euler=(Vector((.09,6,.9))-wide.location).to_track_quat('-Z','Y').to_euler()
s.render.image_settings.compression=10
s.render.image_settings.color_mode='RGB'
s.render.use_overwrite=True
def still(k,name):
 s.frame_set(k);s.render.filepath=str(w/(name+'.png'));bpy.ops.render.render(write_still=True)
def hide(os,flag):
 for o in os:o.hide_render=flag
def material(n,col,texture=None):
 m=bpy.data.materials.new(n);m.diffuse_color=(*col,1);m.use_nodes=True
 if texture:
  t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=texture
  m.node_tree.links.new(t.outputs[0],m.node_tree.nodes.get("Principled BSDF").inputs[0])
  m.node_tree.nodes.active=t
 return m
im=bpy.data.images.load(str(next(w.parents[4].glob("2_*/background/yuhang/bg32*/*.png"))));im.pack()
ma=material('BG32',(1,1,1),im);dark=material('Room',(.026,.012,.006))
plates=[]
def card(n,screen,mat,dist):
 verts=[((x-615)*dist/1180,dist,1.56-(y-190)*dist/1180) for x,y in screen]
 mesh=bpy.data.meshes.new(n);mesh.from_pydata(verts,[],[(3,2,1,0)])
 ob=bpy.data.objects.new(n,mesh);s.collection.objects.link(ob);plates.append(ob)
 uv=mesh.uv_layers.new()
 for loop in mesh.loops:
  x,y=screen[loop.vertex_index];uv.data[loop.index].uv=((x+48)/1329,1-(y+6.8)/747.97)
 mesh.materials.append(mat)
 return ob
card('Locked backdrop',[(-1,-1),(1281,-1),(1281,721),(-1,721)],ma,17)
def project(x,y,z):
 return (615+1180*x/y,190-1180*(z-1.56)/y)
def quad():
 return [project(X,B,2.22),project(X,A,2.22),project(X,A,.269),project(X,B,.269)]
card('Room shadow',quad(),dark,7.8)
card('Front jamb mask',[(963.6,0),(1281,0),(1281,721),(963.6,721)],ma,3.55)
panels=[]
for hinge,sign in [(A,1),(B,-1)]:
 verts=[];faces=[]
 for i in range(17):
  for z in [.269,2.22]:verts.append((0,sign*i*.05,z))
  if i:faces.append((2*i-2,2*i-1,2*i+1,2*i))
 mesh=bpy.data.meshes.new('Leaf')
 mesh.from_pydata(verts,[],faces)
 o=bpy.data.objects.new('Hinged leaf',mesh);s.collection.objects.link(o);panels.append(o);o.location=(X,hinge,0)
 uv=mesh.uv_layers.new()
 for l in mesh.loops:
  _,y,z=verts[l.vertex_index];x,y=project(X,hinge+y,z)
  uv.data[l.index].uv=((x+48)/1329,1-(y+6.8)/747.97)
 mesh.materials.append(ma);o.color=(.25,.25,.25,1)
 o.rotation_euler.z=-sign*math.pi*.49;o.keyframe_insert('rotation_euler',frame=134)
 o.rotation_euler.z=0;o.keyframe_insert('rotation_euler',frame=158 if sign==1 else 162)
hide(plates,True)
hide(actors,True)
for ob in panels:
 for vert in ob.data.vertices:
  if vert.co.z<.3:vert.co.z=0
s.camera=wide;still(1,'wide');s.camera=cam
hide(actors,False)
still(216,'projection')
bpy.ops.wm.save_as_mainfile(filepath=str(w/'hall.blend'))
for ob in panels:
 for vert in ob.data.vertices:
  if vert.co.z<.3:vert.co.z=.269
hide(g,True);hide(actors,True);hide(plates,False)
sh=s.display.shading;sh.color_type='TEXTURE';sh.light='FLAT';sh.show_cavity=False
still(216,'closed')
still(1,'open')
materials={}
for o in actors:
 if 'contact' in o.name:o.hide_render=True
 col=tuple(o.color[:3])
 if col not in materials:materials[col]=material('Costume',col)
 o.data=o.data.copy()
 o.data.materials.clear();o.data.materials.append(materials[col])
hide([o for o in actors if 'contact' not in o.name],False);sh.light='STUDIO';sh.show_cavity=True
sh.studiolight_rotate_z=0.5
s.view_settings.exposure=.26
s.render.filepath=str(w/'frames')+'/'
bpy.ops.wm.save_as_mainfile(filepath=str(w/'blocking.blend'))
if mode=='full':
 for k in range(1,217):
  still(k,'frames/'+f'{k:04}')
else:
 for k in [1,72,104,138,216]:still(k,'trial'+str(k))
for ob in panels:
 for vert in ob.data.vertices:
  if vert.co.z<.3:vert.co.z=0
hide(actors,True);hide(g,False);hide(plates,True)
sh.color_type='OBJECT';sh.studiolight_rotate_z=0;s.view_settings.exposure=0
for n,shade in enumerate([.61,.36,.04,.158,.24],1):
 root=bpy.data.objects[f'C{n} tunic']
 for h,r,z in [(.76,.158,.47),(.993,.191,.476),(1.59,.119,.134)]:
  bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=14)
  obj=bpy.context.object;obj.name=f'Position {n}';obj.scale=(r,r,z);obj.color=(shade,shade,shade,1)
  for poly in obj.data.polygons:poly.use_smooth=True
  obj.location.z=(.52 if h==.76 else h)*[1,.995,.911,1.025,.976,.983][n]
  if h==.76:obj.scale.z=obj.location.z
  c=obj.constraints.new('COPY_LOCATION');c.target=root;c.use_z=False
s.render.filepath=str(w/'map')+'/'
s.render.resolution_percentage=75
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(w/'position.blend'))
if mode=='full':bpy.ops.render.render(animation=True)
else:
 for k in [1,72,104,138,216]:still(k,'m'+str(k))

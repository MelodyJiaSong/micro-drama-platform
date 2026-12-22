import bpy,math
from mathutils import Vector
from pathlib import Path
D=Path(__file__).resolve().parents[4]/'2_世界观人设/props/p27_白瓷桂花壶'
D.mkdir(exist_ok=True,parents=True)
(D/'_internal').mkdir(exist_ok=True);(D/'views').mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=12
s.cycles.use_denoising=True
s.render.resolution_x=864
s.render.resolution_y=960
s.render.resolution_percentage=100
s.world=bpy.data.worlds.new('Soft grey')
s.world.color=(.22,.21,.195)
def mat(name,rgb,rough=.23):
    m=bpy.data.materials.new(name);m.use_nodes=True
    node=m.node_tree.nodes['Principled BSDF']
    node.inputs['Base Color'].default_value=(*rgb,1)
    node.inputs['Roughness'].default_value=rough
    return m
ivory=mat('月白釉',(.87,.82,.71))
clay=mat('口沿',(.59,.41,.24))
slate=mat('底台',(.08,.095,.1),.9)
def lathe(name,profile,m):
    verts=[];faces=[];n=96
    for j,(z,r) in enumerate(profile):
        for i in range(n):
            q=math.tau*i/n;verts.append((r*math.cos(q),r*math.sin(q),z))
            if j:
                ix=j*n+i;iy=j*n+(i+1)%n;faces.append((ix-n,iy-n,iy,ix))
    obj=bpy.data.meshes.new(name);obj.from_pydata(verts,[],faces);obj.update()
    o=bpy.data.objects.new(name,obj);s.collection.objects.link(o);o.data.materials.append(m)
    for poly in obj.polygons:poly.use_smooth=True
    o.modifiers.new('curve','SUBSURF').render_levels=2
    return o
lathe('桂花酒壶',[(.01,0),(.01,.33),(.04,.34),(.075,.33),(.10,.25),(.14,.32),(.26,.47),(.51,.52),(.76,.46),(1.05,.27),(1.32,.15),(1.64,.14),(1.81,.19),(1.86,.24),(1.89,.24),(1.89,.202),(1.85,.196),(1.67,.11),(1.3,.11),(.8,.26),(.4,.35),(.16,.15),(.16,0)],ivory)
lathe('窄釉线',[(1.864,.239),(1.871,.241),(1.88,.24)],clay)
lathe('盖',[(1.886,0),(1.89,.21),(1.91,.2),(1.94,.07),(1.98,.043),(2,.083),(2.049,.065),(2.05,0)],ivory)
c=bpy.data.curves.new('单耳','CURVE');c.dimensions='3D';c.bevel_depth=.033;c.bevel_resolution=6;c.resolution_u=28
curve=c.splines.new('BEZIER');curve.bezier_points.add(5)
for pt,(x,z) in zip(curve.bezier_points,[(-.13,1.55),(-.24,1.665),(-.42,1.645),(-.53,1.44),(-.425,.97),(-.42,.74)]):
    pt.co=(x,0,z);pt.handle_left_type=pt.handle_right_type='AUTO'
obj=bpy.data.objects.new('单耳',c);s.collection.objects.link(obj);obj.data.materials.append(ivory)
bpy.ops.mesh.primitive_plane_add(size=150);bpy.context.object.data.materials.append(slate)
def aim(o,z=1):o.rotation_euler=(Vector((0,0,z))-o.location).to_track_quat('-Z','Y').to_euler()
for pos,w,sz in [((-3,-4,4.3),430,3),((2,1.6,3.7),440,2),((1,-4,1),50,3)]:
    bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.data.energy=w;o.data.size=sz;aim(o)
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam
cam.data.type='ORTHO';cam.data.ortho_scale=2.55
for i,pos in enumerate([(0,-6,1.9),(-4,-4,2.8),(0,6,1.9),(-6,0,1.9)]):
    cam.location=pos;aim(cam)
    s.render.filepath=str(D/(D.name+'.png') if i==0 else D/'views'/f'angle{i}.png')
    if i==0:bpy.ops.wm.save_as_mainfile(filepath=str(D/'_internal'/'p27.blend'))
    bpy.ops.render.render(write_still=True)


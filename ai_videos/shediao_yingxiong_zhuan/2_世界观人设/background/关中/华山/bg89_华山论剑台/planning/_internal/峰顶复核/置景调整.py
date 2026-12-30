import bpy
from mathutils import Vector
from pathlib import Path
p=Path(__file__).parent/'新稿/bg89.blend'
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False)
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene;print('SCENES',list(bpy.data.scenes.keys()),list(s.collection.children.keys()))
night=bpy.data.scenes.get('华山论剑台 · 月隐')
if not night:
 night=s.copy();night.name='华山论剑台 · 月隐'
 day=next(c for c in night.collection.children if c.name.startswith('09 '))
 night.view_layers[0].layer_collection.children[day.name].exclude=True
 night.world=s.world.copy()
 for n in night.world.node_tree.nodes:
  if n.type=='VECT_MATH' and n.operation=='DOT_PRODUCT':n.inputs[1].default_value=(0,0,-1)
 bg=night.world.node_tree.nodes.get('Background')
 for link in list(bg.inputs[0].links):night.world.node_tree.links.remove(link)
 bg.inputs[0].default_value=(.156,.247,.41,1)
 night.camera=next(c for c in s.objects if c.type=='CAMERA' and c.name.startswith('B '))
night.use_fake_user=True
bpy.context.window.scene=s
night.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=1.66
night.view_settings.exposure=-2.15
for o in s.objects:
 if o.name.startswith('前景 · 碎岩'):
  xs,ys,zs=zip(*[o.matrix_world@Vector(pt)for pt in o.bound_box])
  if min(xs)<-2.88 and max(xs)>-8.1 and min(ys)<-6 and max(ys)>-9.74:o.location.z-=max(zs)+.28
 if o.name.startswith('松 · ')and not o.name.endswith(tuple(str(i)for i in range(10))):
  o.location.y+=.41
s.camera=next(c for c in s.objects if c.name.startswith('A · '))
s.render.filepath='//../bg89_广角3D.jpg';night.render.filepath='//../bg89_月隐.jpg'
s.cycles.samples=20;night.cycles.samples=20
bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)

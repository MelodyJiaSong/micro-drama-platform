from pathlib import Path
import bpy
w=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(w/'hall_review.blend'))
s=bpy.context.scene
s.camera=bpy.data.objects['HallAct01']
bpy.context.preferences.filepaths.save_version=0
for o in list(s.objects):
 if o.type!='MESH':continue
 if o.name.split(' ')[0] in ['C1','C2','C3','C4','C5']:o.hide_render=True
 else:o.color=(sum(o.color[:3])/3,)*3+(1,)
for n,g in enumerate([.52,.33,.054,.16,.235],1):
 root=bpy.data.objects[f'C{n} tunic']
 for h,r,z in [(.76,.158,.47),(.993,.191,.476),(1.59,.119,.134)]:
  bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=14)
  obj=bpy.context.object;obj.name=f'Position {n}';obj.scale=(r,r,z)
  obj.color=(g,g,g,1)
  for poly in obj.data.polygons:poly.use_smooth=True
  # lock vertical to the ground, use only xy position
  obj.location.z=(.52 if h==.76 else h)*[1,.995,.911,1.025,.976,.983][n]
  if h==.76:obj.scale.z=obj.location.z
  c=obj.constraints.new('COPY_LOCATION');c.target=root;c.use_z=False
s.render.filepath=str(w/'map')+'/'
s.render.resolution_percentage=75
s.display.render_aa='5' if False else '8'
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(w/'positions.blend'))
bpy.ops.render.render(animation=True)

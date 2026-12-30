import bpy
s=bpy.context.scene;obs=bpy.data.objects
for c in s.collection.children:c.hide_viewport=False
for f in [2894,2909,2916,2919,2923,2935,2947,2956]:
 s.frame_set(f);bpy.context.view_layer.update()
 print(f,'符',list(round(q,3) for q in obs['五符主控'].matrix_world.translation))
 if f==2916:
  for o in s.objects:
   if o.parent and o.parent.name.startswith('藏符叶') or o.name.startswith('藏符叶') or o.type=='MESH'and 18<o.matrix_world.translation[0]<18.9 and 48<o.matrix_world.translation[1]<49.5:
    print(o.name,tuple(round(x,3) for x in o.matrix_world.translation),tuple(round(x,3)for x in o.dimensions),getattr(o.parent,'name',None))
print([c.name for c in s.collection.children])

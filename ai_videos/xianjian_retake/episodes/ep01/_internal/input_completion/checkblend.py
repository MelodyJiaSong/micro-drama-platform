import bpy,sys
for f in sys.argv[sys.argv.index('--')+1:]:
 bpy.ops.wm.open_mainfile(filepath=f)
 s=bpy.context.scene
 images=[i for i in bpy.data.images if i.source=='FILE' and i.users]
 print('STAGE:',s.camera.name,len(s.timeline_markers),len(images),all(i.packed_file for i in images))
 assert s.camera and len(s.timeline_markers)>=11 and images and all(i.packed_file for i in images)


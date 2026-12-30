import bpy
from pathlib import Path
from mathutils import Vector as V
s=bpy.context.scene;w=Path(__file__).resolve().parent
for f in range(1520,1572):
 s.frame_set(f);o=s.camera
 o.location+=V((.42,.48,.14))
 o.rotation_quaternion=(V((1.61,-24.9,.918))-o.location).to_track_quat('-Z','Y')
 o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f)
s.frame_set(1);s.render.filepath='//inserts/f'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(w/'Orchard.blend'),compress=True)


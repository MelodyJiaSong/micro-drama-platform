import bpy
from mathutils import Vector
s=bpy.context.scene
print('SCENE',s.name,s.camera.name,len(s.objects))
for o in s.objects:
 if o.type=='CAMERA' and o.name.startswith('bed'):
  hit=s.ray_cast(bpy.context.evaluated_depsgraph_get(),o.location,o.matrix_world.to_quaternion()@Vector((0,0,-1)))
  print(o.name,tuple(round(x,2)for x in o.location),hit[4].name if hit[0] else None,round((hit[1]-o.location).length,2))
 if o.name.startswith('帐顶') or o.name in ['床榻.004','衾.004','桌面.007','隔墙.007','枕.004'] :print(o.name,o.type,[c.name for c in o.users_collection],tuple(round(x,2)for x in o.location),tuple(round(x,2)for x in o.dimensions),o.hide_render)


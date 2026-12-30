import bpy
for o in bpy.context.scene.objects:
 x,y,z=o.location
 if o.type=='MESH' and 4.9<x<10.25 and 1.95<y<6.2 and 3.5<z<7.2 and not o.name.startswith(('棂','筒瓦','瓦片','榫')):
  print(o.name,tuple(round(f,2) for f in o.location),tuple(round(f,2) for f in o.dimensions))


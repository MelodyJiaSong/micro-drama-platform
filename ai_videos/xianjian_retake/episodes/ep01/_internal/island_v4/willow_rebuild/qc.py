import bpy as b,json
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from pathlib import Path
D=Path(b.data.filepath).parent
sc=b.context.scene
mp=json.loads((D/'map.json').read_bytes());old=json.loads((D.parent/'map.json').read_bytes())
assert sc.camera.name=='willow_front',sc.camera.name
assert sc.unit_settings.scale_length==1
for card,a in mp.items():
 if card!='willow':assert old[card]==a
 for label,(name,*xyz) in a['anchors'].items():assert (sc.objects[name].location-V(xyz)).length<.001
 for role,x in a['views'].items():
  o=sc.objects[x['camera']];assert o.type=='CAMERA'
  assert (o.location-V(x['eye'])).length<.001
  assert (o.rotation_euler.to_quaternion()@V((0,0,-1))).dot((V(x['target'])-o.location).normalized())>.999
  assert abs(o.data.lens-x['lens'])<.01
 print(card,len(a['views']),len(a['anchors']))
g=b.context.evaluated_depsgraph_get()
def bvh(name):
 ob=sc.objects[name].evaluated_get(g);d=ob.data
 return BVHTree.FromPolygons([ob.matrix_world@p.co for p in d.vertices],[q.vertices[:]for q in d.polygons])
pairs=bvh('搭衣苔石').overlap(bvh('月白衣与靛蓝披帛'))
print('cloth overlaps',len(pairs));assert not pairs
print('meshes',len(b.data.meshes),'faces',sum(len(d.polygons) for d in b.data.meshes),'camera',sc.camera.name)
print('external', [x.filepath for x in b.data.images if x.filepath and not x.packed_file])


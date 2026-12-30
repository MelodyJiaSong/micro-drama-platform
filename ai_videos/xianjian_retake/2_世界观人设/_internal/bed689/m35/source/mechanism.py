"""Cycle the visible hatch and check the evaluated meshes and the linked release."""
from roomlib import *
from mathutils.bvhtree import BVHTree
def opening(s,obs,req):
 layer=bpy.context.view_layer
 h=s.objects['暗板 · 提起（X 轴 −88°）']
 tab=s.objects['卧 · 床脚内藏木舌'];bolt=s.objects['卧 · 暗口内销']
 def bvh(o):
  t=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
  mesh=t.to_mesh()
  try:return BVHTree.FromPolygons([t.matrix_world@v.co for v in mesh.vertices],[tuple(p.vertices)for p in mesh.polygons])
  finally:t.to_mesh_clear()
 near={q[6]for q in obs if q[2]<1.11 and q[5]>-.16 and q[3]>2.26 and q[0]<3.24 and q[4]>5.08 and q[1]<6.289}
 others={name:bvh(s.objects[name])for name in sorted(near-{h.name,tab.name,bolt.name})if s.objects[name].type=='MESH'}
 original=[]
 records=[]
 for angle in [0,1,2,3,5,10,20,30,45,60,75,85,88,45,1,0]:
  h.rotation_euler.x=radians(-angle);layer.update()
  lid=bvh(h)
  touch=[k for k,b in {**others,bolt.name:bvh(bolt)}.items()if lid.overlap(b)]
  disp=[round(obj.matrix_world.translation.x-obj.location.x,5)for obj in (tab,bolt)]
  req(not touch,('开合穿模',angle,touch[:5]))
  if angle>=3:req(abs(disp[0]-.022)<.0001 and abs(disp[1]+.078)<.0001,('木舌未退',angle,disp))
  if angle==0:req(not any(disp),('机关未复位',disp))
  records.append(dict(angle=angle,intersections=touch,tab=disp[0],bolt=disp[1]))
 return dict(parts=len(others),samples=records)


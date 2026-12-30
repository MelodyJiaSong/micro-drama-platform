import bpy,math,json,sys
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
w=Path(__file__).resolve().parent
plans=json.loads((w/'design.json').read_bytes())
def setup(k,rows):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene
 sc.render.resolution_x=1280;sc.render.resolution_y=720;sc.render.resolution_percentage=100;sc.frame_end=len(rows)
 folder=w/'layouts'/k;folder.mkdir(exist_ok=True,parents=True)
 def box(name,position,size,col):
  mesh=bpy.data.meshes.new(name)
  mesh.from_pydata([(i*size[0]/2,j*size[1]/2,l*size[2]/2) for i in [-1,1] for j in [-1,1] for l in [-1,1]],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)])
  obj=bpy.data.objects.new(name,mesh);obj.location=position;col.objects.link(obj)
  return obj
 box('地面',(0,0,-.05),(13,14,.1),sc.collection)
 sources={}
 for r in rows:
  col=bpy.data.collections.new(r['id']+'_'+r['title']);sc.collection.children.link(col)
  cam=bpy.data.cameras.new(r['key']);cam.lens=r['lens'];cam.sensor_width=36;cam.sensor_fit='HORIZONTAL'
  ob=bpy.data.objects.new(r['key'],cam);ob.location=(r['cx'],-r['dist'],r['eye']);ob.rotation_euler[0]=math.pi/2;col.objects.link(ob)
  marker=sc.timeline_markers.new(r['id'],frame=r['num']);marker.camera=ob
  if r['num']==1:sc.camera=ob
  if r['source'] not in sources:
   bg=box('景片_'+r['place'],(0,3.7,1.3),(14,.01,7.875),sc.collection)
   bg['texture']=r['source'];sources[r['source']]=bg.name
   for name,x in zip(r['anchors'],[-3.5,3.5]):box(name,(x,2.6,1.2),(.35,.4,2.4),sc.collection)
  for a in r['actors']:
   obj=box(a['name']+'_'+r['id'],(a['x'],a['y'],a['h']/2),(.4,.26,a['h']),col)
   obj.color=tuple(int(a['color'][i:i+2],16)/255 for i in (1,3,5))+(1,)
   obj['package']=a['pid'];obj['face']=a['face'];obj['pose']=a['pose']
  bpy.context.view_layer.update()
  def screen(x,y,z):
   v=world_to_camera_view(sc,ob,Vector((x,y,z)))
   return (round(1280*v.x,3),round(720*(1-v.y),3))
  r['plane']=[screen(-7,3.7,1.3+7.875/2),screen(7,3.7,1.3-7.875/2)]
  r['fov']=cam.angle_x
  for a in r['actors']:
   a['feet']=screen(a['x'],a['y'],0);a['head']=screen(a['x'],a['y'],a['h'])
  if r['props']:
   p=box('迎向李逍遥的刻石',(-.94,.27,.835),(.64,.28,1.67),col)
   p.rotation_euler[2]=-.73
   def face(u,z):return screen(-1.034+u*.745,.166-u*.667,z)
   r['tablet']=[face(-.32,1.62),face(.32,1.62),face(.32,0),face(-.32,0)]
   r['letters']=[face(0,z) for z in (1.47,1.29,1.11,.93)]
  r['posts']=[screen(x,2.6,1.15) for x in [-3.5,3.5]]
 bpy.ops.wm.save_as_mainfile(filepath=str(folder/'layout.blend'),compress=True)
 (folder/'projection.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),'utf8')
for k,rows in plans.items():
 if not (w/'layouts'/k/'projection.json').exists():setup(k,rows)

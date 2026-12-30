import bpy,math,json
from mathutils import Vector
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
out=Path(__file__).parent
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=3;s.cycles.max_bounces=0
s.world=bpy.data.worlds.new('底');s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.32,.275,.24,1)
s.render.resolution_x=512;s.render.resolution_y=768;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
bpy.ops.object.camera_add(location=(0,-5.4,1.28))
cam=s.camera=bpy.context.object;cam.data.lens=99
cam.rotation_euler=(Vector((0,0,.89))-cam.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.light_add(type='AREA',location=(-2,-3,4))
light=bpy.context.object;light.data.energy=390;light.data.shape='DISK';light.data.size=4
light.rotation_euler=(Vector((0,0,1))-light.location).to_track_quat('-Z','Y').to_euler()
root=bpy.data.objects.new('垂直转轴',None);s.collection.objects.link(root)
def finish(o,name,col):
 o.parent=root;o.name=name
 m=bpy.data.materials.get(col)
 if not m:
  m=bpy.data.materials.new(col);m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*[(int(col[j:j+2],16)/255)**2.2 for j in (0,2,4)],1)
 o.data.materials.append(m)
 return o
def ball(n,p,sc,col):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=p)
 o=finish(bpy.context.object,n,col);o.scale=sc;return o
def rod(n,a,b,r,col):
 v=Vector(b)-Vector(a)
 bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=r,depth=v.length,location=(Vector(a)+Vector(b))/2)
 o=finish(bpy.context.object,n,col);o.rotation_euler=v.to_track_quat('Z','Y').to_euler();return o
skin='d1a284';fur='302c2a';tan='815940';blue='3d4856';gold='bf8a49';dark='312d28'
ball('头',(0,-.012,1.62),(.086,.104,.127),skin)
ball('鼻',(0,-.113,1.61),(.016,.025,.026),skin)
ball('发',(0,.035,1.668),(.09,.105,.105),dark)
ball('束发',(0,.084,1.742),(.048,.057,.052),dark)
ball('马尾',(0,.132,1.57),(.052,.05,.18),dark)
rod('颈',(0,0,1.42),(0,0,1.57),.063,skin)
ball('骑袍',(0,0,1.23),(.195,.136,.302),blue)
ball('背裘',(0,.14,.978),(.32,.114,.537),fur)
bpy.ops.mesh.primitive_cone_add(vertices=36,radius1=.324,radius2=.20,depth=.92, location=(0,.122,.932))
o=finish(bpy.context.object,'下摆',fur);o.scale.y=.5
bpy.ops.mesh.primitive_cone_add(vertices=36,radius1=.198,radius2=.149,depth=.51, location=(0,-.024,.823))
o=finish(bpy.context.object,'裙摆',blue);o.scale.y=.74
for side in [-1,1]:
 ball('耳',(side*.085,0,1.621),(.016,.021,.032),skin)
 ball('眼',(side*.039,-.104,1.64),(.012,.008,.006),dark)
 ball('肩',(side*.194,0,1.34),(.108,.127,.154),fur)
 rod('袖',(side*.213,-.01,1.345),(side*.24,-.053,1.052),.058,'c1aa88')
 rod('护腕',(side*.24,-.053,1.063),(side*.233,-.059,.89),.05,tan)
 ball('手',(side*.23,-.056,.85),(.036,.048,.077),skin)
 rod('裤',(side*.101,0,.74),(side*.127,0,.31),.09,'4b423c')
 rod('靴',(side*.125,0,.34),(side*.137,0,.068),.062,dark)
 foot=ball('靴尖',(side*.145,-.073,.048),(.067,.157,.048),dark);foot.rotation_euler.z=side*.11
bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=.181,depth=.089,location=(0,-.006,1.08))
o=finish(bpy.context.object,'革带',tan);o.scale.y=.79
rod('扣',(0,-.149,1.08),(0,-.171,1.08),.033,gold)
rod('背带',(-.113,-.118,1.15),(.136,-.098,1.45),.019,tan)
rod('后带',(.136,.201,1.45),(-.137,.279,1.1),.016,tan)
points=[(.17,.208,1.42),(.203,.22,1.555),(.281,.23,1.671),(.269,.227,1.737),(.232,.217,1.795)]
for i in range(4):rod('弓',points[i],points[i+1],.012 if i!=3 else .009,gold if i%2 else tan)
rod('弦',points[0],points[-1],.002,dark)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'相机与转轴.blend'))
data={}
for i in range(8):
 root.rotation_euler.z=math.radians(-45*i);bpy.context.view_layer.update()
 def xy(p):
  v=world_to_camera_view(s,cam,root.matrix_world@Vector(p))
  return [round(1024*v.x),round(1536*(1-v.y))]
 data[i]={key:xy(p)for key,p in {'鼻':(0,-.138,1.61),'左手':(.23,-.056,.85),'右手':(-.23,-.056,.85),'左靴':(.137,0,.068),'右靴':(-.137,0,.068),'弓梢':points[-1],'带扣':(0,-.171,1.08)}.items()}
 s.render.filepath=str(out/('axis'+str(i)+'.png'));bpy.ops.render.render(write_still=True)
(out/'投影.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')

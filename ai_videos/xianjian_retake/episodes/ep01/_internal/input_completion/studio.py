import bpy,math,json,sys,time
from pathlib import Path
from mathutils import Vector
import numpy as np
rows=json.loads(Path("C:/workspace/XianjianEnvironmentLab/grid.json").read_bytes())['rows']
w,h=321,181
xx,yy=np.meshgrid(np.linspace(0,1,w),np.linspace(1,0,h))
uv=np.column_stack((xx.flatten(),yy.flatten())).astype('f')
inds=np.arange(w*h).reshape(h,w)[:-1,:-1].flatten()
tri=np.stack([inds,inds+w+1,inds+1,inds,inds+w,inds+w+1],axis=-1).reshape(-1,3)
def camera(sc,name,eye,at,lens):
 c=bpy.data.cameras.new(name);c.lens=lens;c.sensor_width=36;c.sensor_fit='HORIZONTAL'
 ob=bpy.data.objects.new(name,c);sc.collection.objects.link(ob);ob.location=eye
 ob.rotation_euler=(Vector(at)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
 return ob
def build(row):
 d=Path(row['out']);dst=d/'studio.blend'
 if dst.exists() and (d/'cycles.png').exists() and (d/'oblique.png').exists():return
 for _ in range(360):
  if (d/'mesh.f32').is_file():break
  time.sleep(.5)
 else:return
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.max_bounces=1;sc.cycles.use_denoising=True
 prefs=bpy.context.preferences.addons['cycles'].preferences
 prefs.compute_device_type='OPTIX';prefs.refresh_devices()
 assert any(d.type=='OPTIX' for d in prefs.devices)
 for dev in prefs.devices:dev.use=dev.type=='OPTIX'
 sc.cycles.device='GPU'
 sc.render.threads_mode='FIXED';sc.render.threads=8
 sc.render.resolution_percentage=100;sc.render.resolution_x=1280;sc.render.resolution_y=720
 sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
 sc.view_settings.view_transform='Standard'
 sc.world=bpy.data.worlds.new('Sky');sc.world.color=(.06,.07,.09)
 z=np.fromfile(d/'mesh.f32',dtype='<f')
 verts=np.column_stack(((uv[:,0]-.5)*1.44*z,z,(uv[:,1]-.5)*.81*z))
 mesh=bpy.data.meshes.new("Estimated surfaces");mesh.from_pydata(verts.tolist(),[],tri.tolist());mesh.update()
 layer=mesh.uv_layers.new(name="Source");layer.data.foreach_set('uv',uv[tri.flatten()].ravel())
 ob=bpy.data.objects.new(row['title'],mesh);sc.collection.objects.link(ob)
 ob['source_sha256']=row['sha256'];ob['scale']='Relative depth only. No geometry inferred behind the camera.'
 mat=bpy.data.materials.new("Measured albedo estimate");mat.use_nodes=True
 tree=mat.node_tree;p=tree.nodes.get("Principled BSDF")
 pic=tree.nodes.new("ShaderNodeTexImage");pic.image=bpy.data.images.load(row['src']);pic.image.pack()
 tree.links.new(pic.outputs['Color'],p.inputs['Base Color']);tree.links.new(pic.outputs['Color'],p.inputs['Emission Color'])
 p.inputs['Emission Strength'].default_value=.79;p.inputs['Roughness'].default_value=.86
 ob.data.materials.append(mat);mesh.polygons.foreach_set("use_smooth",np.ones(len(tri),dtype=bool))
 sun=bpy.data.lights.new('Soft key','SUN');sun.energy=.62;sun.angle=.16
 so=bpy.data.objects.new('Key',sun);sc.collection.objects.link(so);so.rotation_euler=Vector((.43,.84,-.47)).to_track_quat('-Z','Y').to_euler()
 camera(sc,'Original',(0,0,0),(0,8,0),25)
 sc.camera=camera(sc,'Comparison',(.18,.20,.025),(0,8,0),36/(.75*16/9))
 side=camera(sc,'Depth inspection',(7,-6,6),(0,9,0),23)
 top=camera(sc,'Top inspection',(0,8,24),(0,8,0),23);top.data.type='ORTHO';top.data.ortho_scale=26
 sc.render.filepath=str(d/'cycles.png')
 bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
 bpy.ops.render.render(write_still=True)
 sc.camera=side;sc.render.resolution_x=800;sc.render.resolution_y=450;sc.cycles.samples=3;sc.render.filepath=str(d/'oblique.png')
 bpy.ops.render.render(write_still=True)
 print("LAB_OK",row['id'],flush=True)
for row in rows:build(row)


import sys,json,hashlib,shutil,bpy,time
from pathlib import Path
from mathutils import Vector
W=Path(__file__).parent;sys.path.insert(0,str(W))
from moonlib696 import *
from moonshell696 import shell
from moonaltar696 import shrine
from mooncourt696 import external
from moondress696 import medication,side_room,pool
from mooncamera696 import shoot,lights,areas
def finish(R,path):
 scene=R.scene
 # plaque outline meshes; no external font reference
 deps=bpy.context.evaluated_depsgraph_get()
 for obj in [o for o in scene.objects if o.type=='FONT']:
  n=obj.name
  geo=bpy.data.meshes.new_from_object(obj.evaluated_get(deps))
  o=bpy.data.objects.new('石刻',geo);obj.users_collection[0].objects.link(o);o.matrix_world=obj.matrix_world
  o['part']=obj['part'];bpy.data.objects.remove(obj,do_unlink=True);o.name=n
 for f in list(bpy.data.curves):
  if f.users==0:bpy.data.curves.remove(f)
 for f in list(bpy.data.fonts):
  if f.filepath and f.users==0:bpy.data.fonts.remove(f)
 for mat0 in bpy.data.materials:
  if mat0.name.startswith("逍 · "):mat0.name=mat0.name.replace('逍 · ','月 · ')
 scene.render.engine='CYCLES';scene.cycles.samples=64;scene.cycles.use_denoising=True
 scene.cycles.max_bounces=5;scene.cycles.diffuse_bounces=3;scene.cycles.transmission_bounces=4
 scene.render.resolution_x=1920;scene.render.resolution_y=1080
 scene.render.resolution_percentage=100;scene.unit_settings.system='METRIC'
 scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
 scene.view_settings.exposure=-.137
 scene['说明']='静态勘景。主殿在中，造像靠西；由南门进入向左转。往北两道甬道通丹房与清泉，侧室经清泉室进入。'
 scene['存档地图']='PAL98 scene 21 / 门外 20 · 走查图例见本实例实勘记录'
 scene['实例']=R.state;scene['编号']=path.name
 scene['米制换算']='内部 0.56 m/格，门外取 0.61 × 0.65 m/格，按古装演员行动设计。'
 mat=['铅青石墙','砂岩','石英砾石','铜胎','白石','朱红双线织毯']
 for k in R.stages:
  n=areas[k]
  anchors={**R.anchors[n]}
  R.meta[k]=dict(anchors=anchors,views=R.cameras[k],materials=mat,room=n)
 R.meta['link']=dict(anchors={},views=R.cameras['link'],materials=['结构校验'])
 inf=bpy.data.texts.new('水月宫 · 勘景说明')
 inf.write(scene['说明']+'\n'+scene['米制换算']+'\n外门正对南，双坡檐平出，石路绕至桥头。相机在第 08 组。正面 front、反向 reverse、侧向 side、总览 wide、俯视 plan。切换相机后请进入相机视图，俯视机位以近裁面剖开屋顶，完整房屋仍在工程内。')
 for sc in bpy.data.screens:
  for area in sc.areas:
   if area.type=='VIEW_3D':
    v=area.spaces.active;v.overlay.show_overlays=False;v.show_region_ui=False;v.shading.type='SOLID'
    v.shading.color_type='MATERIAL';v.shading.light='STUDIO';v.shading.show_cavity=True;v.shading.cavity_type='BOTH';v.shading.show_shadows=True;v.shading.show_specular_highlight=True
    v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=10;v.camera=scene.camera
    v.clip_start=.01;v.clip_end=470
 bpy.context.view_layer.update()
 cfg=path/(R.state+'.blend');assert not cfg.is_file()
 bpy.ops.wm.save_as_mainfile(filepath=str(cfg),compress=True,check_existing=False)
 save(path/(R.state+'_map.json'),R.meta)
 save(path/(R.state+'_site.json'),dict(instance=R.state,project=digest(cfg),layout=digest(path/(R.state+'_map.json')),root=R.root.name,zones={k:v.name for k,v in R.areas.items()},links=R.links,anchors=R.anchors,
  objects=len(scene.objects),meshes=len([o for o in scene.objects if o.type=='MESH']),lights=len([o for o in scene.objects if o.type=='LIGHT']),cameras=len([o for o in scene.objects if o.type=='CAMERA']),faces=sum(len(o.data.polygons)for o in scene.objects if o.type=='MESH')))
 print('SAVED',cfg.name,len(scene.objects),cfg.stat().st_size,flush=True)
def build(directory,kind):
 print('BEGIN',kind,flush=True)
 random.seed(20141209)
 bpy.ops.wm.read_factory_settings(use_empty=True)
 scene=bpy.context.scene;scene.name=kind
 R=Set(scene,'水月宫 · '+{'shuiyue':'基准','shuiyue_after':'遇袭后','shuiyue_cut':'第 3 集接戏'}[kind],kind)
 for i,fn in enumerate((shell,medication,pool,side_room,shrine,external,lights,shoot)):
  random.seed(6730+i);fn(R);print(fn.__name__,len(scene.objects),flush=True)
 finish(R,directory)
args=sys.argv[sys.argv.index('--')+1:]
directory=W/args[0];(directory/'source').mkdir(exist_ok=True,parents=True)
for f in [*W.glob('moon*696.py'),W/'roomlib.py']:
 q=directory/'source'/f.name
 if q.exists():assert digest(q)==digest(f),(f,'已变更')
 else:shutil.copy2(f,q)
for instance in args[1:]:build(directory,instance)


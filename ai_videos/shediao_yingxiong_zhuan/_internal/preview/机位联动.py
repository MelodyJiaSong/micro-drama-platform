"""读取本剧开篇布景副本，做相机与几何联动测试。"""
from pathlib import Path
import bpy,hashlib,math,json,sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
base=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def point(cam,eye,target,lens,f):
 cam.location=eye;cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=lens
 for key in ['location','rotation_euler']:cam.keyframe_insert(key,frame=f)
 cam.data.keyframe_insert('lens',frame=f)
def test(k):
 place=base/k;layout=place/(k+'.blend')
 bpy.ops.wm.open_mainfile(filepath=str(layout),load_ui=False)
 bpy.context.preferences.filepaths.save_version=0
 s=bpy.context.scene;s.name='布景检查';cam=s.camera
 s.frame_start=1;s.frame_end=120;s.render.fps=24;s.render.resolution_percentage=100
 s.render.resolution_x=1280;s.render.resolution_y=720
 if k=='bg2':
  shore=next(o for o in s.objects if o.name.startswith('地形 · 前岸'))
  for v in shore.data.vertices:
   if v.co.y>8:v.co.y=8
  with bpy.data.libraries.load(str(base/'bg1/bg1.blend'),link=False)as (src,dst):
   dst.objects=[n for n in src.objects if n.startswith('水域 ·')]
  water=dst.objects[0];s.collection.objects.link(water);water.location.y+=5
  # 不改变道具和桌凳原有坐标。
  eye=(.38,-2.41,1.91);target=(-1.07,1.51,1.085);end=(.71,3.31,1.21);end_t=(-1.32,8.1,.75);foc=(25,29)
  # 摄影机经过中间过道，从门内右侧望向江面。
  targets={'西桌':(-2.,1.48,.85),'门凳':(.99,4.14,.441),'大江':(-2.5,14.,-.27)}
  point(cam,(.61,1.05,1.64),(.05,4.9,1.08),25,68)
 else:
  eye=(.5,-8.8,2.48);target=(0,1.1,1.15);end=(-1.7,-4.1,1.53);end_t=(0,1.,1.13);foc=(23,36)
  targets={'说书台':(0.,1.,.452),'左松':(-3.7,1.,1.2),'右松':(3.85,2.,1.2)}
 for f,a,b,l in [(1,eye,target,foc[0]),(120,end,end_t,foc[1])]:point(cam,a,b,l,f)
 for f,title in [(1,'全貌'),(68,'过道' if k=='bg2' else '近岸'),(120,'江面视线' if k=='bg2' else '台前')]:s.timeline_markers.new(title,frame=f)
 s.frame_set(1)
 geo=s.copy();geo.name='同机位几何';geo.use_fake_user=True
 mat=bpy.data.materials.new('灰模');mat.diffuse_color=(.61,.61,.61,1);mat.node_tree.nodes.get('Principled BSDF').inputs[0].default_value=mat.diffuse_color
 geo.world=s.world.copy();geo.world.node_tree.nodes.get('Background').inputs[0].default_value=(.72,.72,.72,1.)
 geo.view_layers[0].material_override=mat
 geo.render.filepath='//geometry/';s.render.filepath='//scenery/'
 for screen in bpy.data.screens:
  for a in screen.areas:
   if a.type=='VIEW_3D':
    sp=a.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL'
 dest=place/'机位联动.blend'
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
 bpy.ops.wm.open_mainfile(filepath=str(dest),load_ui=False)
 s=bpy.data.scenes['布景检查'];geo=bpy.data.scenes['同机位几何']
 assert s.camera==geo.camera and len(s.objects)==len(geo.objects)
 out=[]
 for f in range(1,121):
  bpy.context.window.scene=s;s.frame_set(f)
  ev=s.camera.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.matrix_world.copy();lens=ev.data.lens
  bpy.context.window.scene=geo;geo.frame_set(f)
  ev2=geo.camera.evaluated_get(bpy.context.evaluated_depsgraph_get())
  assert ev2.matrix_world==m and abs(ev2.data.lens-lens)<1e-6
  bpy.context.window.scene=s;s.frame_set(f)
  r={n:[round(x,4) for x in world_to_camera_view(s,s.camera,Vector(pt))]for n,pt in targets.items()}
  out.append(dict(frame=f,camera=list(m.translation),lens=lens,projected=r))
 assert len({tuple(x['camera'])for x in out})==120
 for scene,n in [(s,'布景'),(geo,'几何')]:
  for f in ([1,120] if k=='bg2'else [120]):
   bpy.context.window.scene=scene;s.frame_set(f);geo.frame_set(f);scene.frame_set(f);scene.render.filepath=str(place/(n+str(f)+'.jpg'))
   scene.cycles.samples=4 if scene==s else 2
   bpy.ops.render.render(scene=scene.name,write_still=True)
 (place/'机位联动.json').write_text(json.dumps(dict(source=sha(layout),file=sha(dest),fps=24,frames=out),ensure_ascii=False,indent=2),encoding='utf8')
 print(k, len(out),flush=True)
for k in sys.argv[sys.argv.index('--')+1:] or ['bg2','bg1']:test(k)

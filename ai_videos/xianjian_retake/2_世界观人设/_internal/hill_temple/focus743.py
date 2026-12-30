"""同一只读开档中，取西墙旧物与木脚的两幅额外对照。"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from walkcheck import *
from lumina import camera,setup_gpu
from bpy_extras.object_utils import world_to_camera_view
from edition import master,stage
from datetime import datetime
FIX='西墙矮方木件'
SHOTS=[
 ('west_wall',[.23,5.19,1.58],[-4.89,5.23,.62],25.2,1.27,['门旁残灯','倒匾','横倒残灯',FIX,'断栅']),
 ('west_foot',[-3.58,5.71,.832],[-5.09,6.047,.156],38.5,1.32,['横倒残灯',FIX])]
def capture(scene,origin,root,project):
    d=root/'close'
    d.mkdir(parents=True,exist_ok=True)
    out=d/'west.json'
    assert sha(origin)==project==load(root/'fixture.json')['project']
    layout=load(root/'temple_layout.json')['shrine_hall']['anchors']
    if out.exists():
        row=load(out)
        assert row['project']==project and all(sha(d/(n+'.png'))==s['sha256']for n,s in row['views'].items())
        return
    scene.frame_set(1)
    scene.render.resolution_x=1440;scene.render.resolution_y=810;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
    scene.cycles.samples=28;scene.cycles.adaptive_threshold=.027;scene.cycles.use_denoising=True;scene.cycles.max_bounces=7
    scene.render.use_persistent_data=True
    record=dict(project=project,layout=sha(root/'temple_layout.json'),script=sha(Path(__file__)),pid=os.getpid(),
        time=datetime.now().astimezone().isoformat(),samples=scene.cycles.samples,frame=scene.frame_current,views={})
    for k,eye,aim,lens,ev,targets in SHOTS:
        pos=camera('临时观察','现场 · '+k,eye,aim,lens)
        scene.camera=pos;scene.view_settings.exposure=ev
        bpy.context.view_layer.update()
        vis={}
        for n in targets:
            obj,*pt=layout[n];vec=V(pt)-V(eye)
            screen=list(world_to_camera_view(scene,pos,V(pt)))
            ray=scene.ray_cast(bpy.context.evaluated_depsgraph_get(),V(eye),vec.normalized(),distance=vec.length+.05)
            vis[n]=dict(position=pt,normalised=screen,intercept=ray[4].name if ray[0]else None,intersection=list(ray[1]) if ray[0]else None)
        stamp(k,'取景',[(k0,v['intercept'])for k0,v in vis.items()])
        assert all(0<t<1 for t in vis[FIX]['normalised'][:2])
        dest=d/(k+'.png')
        scene.render.filepath=str(dest)
        bpy.ops.render.render(write_still=True)
        assert dest.is_file() and sha(origin)==project
        record['views'][k]=dict(eye=eye,aim=aim,lens=lens,ev=ev,points=vis,sha256=sha(dest))
        bpy.data.objects.remove(pos,do_unlink=True)
    dump(out,record)
if __name__=='__main__':
    origin=master('temple')
    bpy.ops.wm.open_mainfile(filepath=str(origin),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    setup_gpu(scene)
    capture(scene,origin,stage('temple'),sha(origin))

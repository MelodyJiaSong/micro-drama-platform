"""在只读开档中分别输出另一时段和 360° 经纬图。无合成，无图像贴景。"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from press import *
from edition import *
from walkcheck import sha
def build(k,mode):
    path=master(k)
    root=stage(k)
    cases=load(root/(k+'_cues.json'))
    assert cases['stage']==k
    folder=root/mode
    folder.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene;s.frame_set(cases['alternate']if mode=='alternate'else 1)
    source=sha(path)
    setup_gpu(s)
    s.render.use_persistent_data=True
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.render.resolution_percentage=100
    if mode=='panorama':
        s.render.resolution_x=4096;s.render.resolution_y=2048
        s.cycles.samples=42
    elif mode=='alternate':
        s.render.resolution_x=1600;s.render.resolution_y=900
        s.cycles.samples=28
    else:raise KeyError(mode)
    s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.026;s.cycles.max_bounces=7
    for key in TITLES:
        if SITES[key]!=k:continue
        record=folder/(key+'.json')
        still=folder/(key+'.png')
        if record.exists():
            proof=load(record)
            assert proof['project']==source and proof['sha256']==sha(still)
            continue
        if mode=='alternate':
            s.camera=s.objects[key+'_front']
            s.view_settings.exposure={'hill':-.137,'temple':.711,'shrine_hall':1.789}[key]
            s.view_settings.look='AgX - Medium High Contrast' if key=='hill'else 'AgX - Medium Low Contrast'
        else:
            eye,target={'hill':(loc('hill',158.02,60.571,1.661),loc('hill',147.,58.337,1.599)),
                        'temple':((.912,-9.461,1.237),(-1.7,4.,1.479)),
                        'shrine_hall':((.785,5.321,1.561),(-.59,10.385,1.32))}[key]
            aim=(target[0],target[1],eye[2])
            ob=camera('检查 · 球面全景',key+'_sphere',eye,aim,18)
            ob.data.type='PANO';ob.data.panorama_type='EQUIRECTANGULAR'
            ob.data.longitude_min=-pi;ob.data.longitude_max=pi;ob.data.latitude_min=-pi*.5;ob.data.latitude_max=pi*.5
            s.camera=ob;s.view_settings.exposure={'hill':.701,'temple':.113,'shrine_hall':1.28}[key]
        s.render.filepath=str(still)
        bpy.context.view_layer.update()
        stamp(mode,key,s.camera.name,list(s.camera.location),s.frame_current)
        bpy.ops.render.render(write_still=True)
        dump(record,dict(project=source,site=k,area=key,frame=s.frame_current,camera=s.camera.name,
            eye=list(s.camera.location),rotation=list(s.camera.rotation_quaternion),target=list(s.camera['落点']),
            exposure=s.view_settings.exposure,transform=s.view_settings.view_transform,look=s.view_settings.look,
            type=s.camera.data.type,size=[s.render.resolution_x,s.render.resolution_y],samples=s.cycles.samples,
            path=still.relative_to(REPO).as_posix(),sha256=sha(still)))
if __name__=='__main__':build(*sys.argv[sys.argv.index('--')+1:])

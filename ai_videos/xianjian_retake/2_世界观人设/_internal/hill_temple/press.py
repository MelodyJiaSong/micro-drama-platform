"""打开磁盘上的工程，渲染摄影机，保存逐张证据。"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from lumina import *
def render(s,folder,cams,width,samples):
    folder.mkdir(parents=True,exist_ok=True)
    setup_gpu(s)
    s.render.resolution_x=width;s.render.resolution_y=round(width*9/16)
    s.render.resolution_percentage=100
    s.render.use_persistent_data=True
    s.cycles.samples=samples;s.cycles.use_denoising=True
    s.cycles.adaptive_threshold=.044 if samples<20 else .027
    s.cycles.max_bounces=4 if samples<14 else 7
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    for name in cams:
        o=bpy.data.objects[name];s.camera=o
        s.render.filepath=str(folder/(name+'.png'))
        s.view_settings.exposure=o.get('曝光',.885 if '三更' in s.world.name else exposure(name))
        stamp('rendering',name)
        bpy.ops.render.render(write_still=True)
        stamp('done',name)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    project,folder,width,samples,*cams=args
    src=Path(project)
    if not src.is_absolute():src=HERE/src
    bpy.ops.wm.open_mainfile(filepath=str(src))
    target=Path(folder)
    if not target.is_absolute():target=HERE/target
    s=bpy.context.scene
    if project.startswith('_build/probe'):
        world('temple');cameras('temple')
    render(s,target,cams,int(width),int(samples))

"""同机位局部试光，只渲染选定视窗。测量不作为送审画面。"""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from levels import load,D
import bpy
from glint import glean
if __name__=='__main__':
    key,log=sys.argv[sys.argv.index('--')+1:]
    _,m,s=load('marsh10',key)
    d=glean(s,m,560,.86)
    from mathutils import Vector as V
    o=next(o for o in s.objects if o.type=='LIGHT' and o.data==d)
    o.location=V((2.958,37.354,1.436));o.rotation_euler=(V((1.318,37.716,.28))-o.location).to_track_quat('-Z','Y').to_euler();d.spot_size=.78;d.spot_blend=.776
    bpy.context.view_layer.update()
    r=s.render
    r.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=10;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    r.use_persistent_data=True;c.max_bounces=3;c.diffuse_bounces=2;c.use_adaptive_sampling=False
    r.image_settings.file_format='PNG'
    r.image_settings.color_mode='RGB'
    r.resolution_percentage=100;r.resolution_x=1152;r.resolution_y=648
    r.use_border=r.use_crop_to_border=True
    f=D/'reconciliation'/log;f.mkdir()
    for tag,(a,b,u,v) in [('front',(480,322,752,445)),('side',(481,316,759,442)),('plan',(810,306,984,384))]:
        s.camera=s.objects[('funeral_'if key=='tomb_after'else'')+'tomb_'+tag]
        bpy.context.view_layer.update()
        for power in ([628,1222]if tag=='front'else[628]):
            d.energy=power
            r.border_min_x=(a+.13)/1152;r.border_max_x=(u+.13)/1152
            r.border_min_y=(648-v+.13)/648;r.border_max_y=(648-b+.13)/648
            r.filepath=str(f/(tag+'_'+str(power)+'.png'))
            bpy.ops.render.render(write_still=True)
            print(tag,power,'测光完成',flush=True)

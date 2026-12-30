"""用于建造迭代的落盘测试，未签发。"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from lumina import *
from timber import *
from finish import *
from tiles import *
from shrine import *
from relics import *
from landscape import *
from grove import *
def make(k):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    palette(k)
    world(k);cameras(k)
    base_land(k)
    if k=='temple':
        build_frame();roof();build_altar();build_relics()
    story_props(k);trees(k)
    if 'leaves' in sys.argv:
        from understory import cover
        cover(k)
    if 'air' in sys.argv:
        from valley import surround
        surround(k)
    from moving import takes
    takes(k)
    prep()
    stamp('合计',len(bpy.data.objects),sum(len(m.polygons)for m in bpy.data.meshes))
    dump(WORK/(k+'_sample.json'),ANCH)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(WORK/(k+'_probe.blend')),compress=False)
    stamp('OK')
if __name__=='__main__':make(sys.argv[sys.argv.index('--')+1])

"""部件构建探针，不写正式母工程。"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from timber import *
from finish import *
from tiles import *
from shrine import *
from relics import *
bpy.ops.wm.read_factory_settings(use_empty=True)
palette('temple')
build_frame();roof();build_altar();build_relics();prep()
for ob in bpy.data.objects:
    if ob.type=='MESH':
        if ob.data.validate(verbose=False,clean_customdata=False):print('INVALID',ob.name)
print('合计',len(bpy.data.objects),sum(len(m.polygons)for m in bpy.data.meshes),flush=True)
dump(WORK/'sample.json',ANCH)
bpy.ops.wm.save_as_mainfile(filepath=str(WORK/'probe.blend'),compress=False)

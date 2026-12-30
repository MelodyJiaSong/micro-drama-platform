"""从网页取得的二进制在 Blender 后台重新打开。"""
import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from walkcheck import *
from edition import *
k,download,dest=sys.argv[sys.argv.index('--')+1:]
obj=Path(download)
approved=sha(master(k))
assert obj.name==SITES[k]+'.blend' and sha(obj)==approved
bpy.ops.wm.open_mainfile(filepath=str(obj),use_scripts=False,load_ui=False)
src=bpy.context.scene
assert Path(bpy.data.filepath).samefile(obj)
images=[a for a in bpy.data.images if a.source=='FILE' and a.users]
ext=[a.filepath for a in images if not a.packed_file]
cameras={name:sorted(o.name for o in src.objects if o.type=='CAMERA' and o.get('空间')==name)
    for name in TITLES if SITES[name]==SITES[k]}
missing=[a for a,c in cameras.items()if not set(q['camera'] for q in load(layout(k))[a]['views'].values()).issubset(c)]
handles=[o.name for o in bpy.data.libraries]
evidence=dict(sha256=approved,downloaded=obj.name,pid=os.getpid(),version=bpy.app.version_string,
    scene=src.name,objectCount=len(src.objects),loaded=bool(bpy.data.filepath),metric=src.unit_settings.system,
    scale=src.unit_settings.scale_length,cameras=cameras,images=len(images),bytesPacked=sum(a.packed_file.size for a in images if a.packed_file),
    external=ext,libraries=handles,missingCameraSets=missing,unchanged=sha(obj)==approved)
dump(Path(dest),evidence)
assert not (missing or ext or handles) and evidence['unchanged'] and len(images)>0
stamp('网页下载开档',evidence)

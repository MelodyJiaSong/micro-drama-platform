"""只修复山神庙南侧盘道。保留原工程、其余植被及材质，写入新版本。"""
import sys,shutil,re,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from walkcheck import *
from edition import *
def fix():
    k='temple'
    initial=HERE/'m07'
    dest=HERE/'m08'
    before=initial/'temple.blend'
    after=dest/'temple.blend'
    assert not after.exists()
    report=load(initial/'temple_walk.json')
    assert sha(before)==report['project']
    candidates={}
    for name,(gap,point)in load(initial/'temple_margins.json').items():
        if name.startswith('山嘴坡积林') and gap<.015:candidates[name.split(' · ')[0]]=[gap,point]
    assert len(candidates)==8 and all(re.fullmatch('山嘴坡积林[0-9]{3}',v)for v in candidates)
    assert all(r[-1].split(' · ')[0]in candidates for n in ['hits','obstructions']for r in report['temple'][n])
    dest.mkdir(exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(before),use_scripts=False,load_ui=True)
    before_count=len(bpy.data.objects)
    log={}
    for n,detail in candidates.items():
        batch=[o for o in bpy.data.objects if o.name.startswith(n+' · ')]
        assert batch and all(o.type=='MESH' and o.get('功能')in ('canopy','trunk')for o in batch)
        log[n]=dict(obstruction=detail,parts=[o.name for o in batch],root=list(batch[0].location))
        for o in batch:bpy.data.objects.remove(o,do_unlink=True)
    bpy.context.view_layer.update()
    for ext in ('layout','cues','anchors','included'):
        source=initial/f'temple_{ext}.json';target=dest/source.name
        if target.exists():assert target.read_bytes()==source.read_bytes()
        else:shutil.copyfile(source,target)
    for k1,card in load(dest/'temple_layout.json').items():
        for role,(ob,*p)in card['anchors'].items():assert ob in bpy.data.objects
    assert all(im.packed_file for im in bpy.data.images if im.source=='FILE'and im.users)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(after),compress=True,relative_remap=False)
    dump(dest/'修枝.json',dict(input=sha(before),project=sha(after),removed=log,oldCount=before_count,newCount=len(bpy.data.objects)))
    stamp('只处理下盘道侵入净空的低树',list(candidates),sha(after))
if __name__=='__main__':fix()

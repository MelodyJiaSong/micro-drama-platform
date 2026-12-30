"""同一 m07 脚底及摄影机，仅替换两簇药草。新工程与旧版分别保管。"""
import os,shutil
os.environ['XJ_HILL_M09_730']='1'
from proof_sets import *
def accept():
    old=HERE/'m07';dest=HERE/'m09';build=WORK/'botanical730'
    dest.mkdir(exist_ok=True)
    p=load(build/'plants.json')
    assert p['source']==sha(old/'hill.blend') and p['script']==sha(HERE/'botanical_repair.py')
    assert all(rec['before']['detached']>0 and rec['after']['detached']==0 for rec in p['plants'].values())
    for ext in ['layout','included','anchors']:
        src=old/f'hill_{ext}.json';target=dest/src.name
        if not target.exists():shutil.copyfile(src,target)
        assert target.read_bytes()==src.read_bytes()
    cues=load(old/'hill_cues.json')
    row={a:cues[a] for a in ['alternate','default','unit','stage','scale','off']}
    cf=dest/'hill_cues.json'
    if not cf.exists():dump(cf,row)
    assert load(cf)==row
    if not (dest/'plants.json').exists():shutil.copyfile(build/'plants.json',dest/'plants.json')
    model=dest/'hill.blend'
    if not model.exists():
        src=build/'hill.blend'
        assert src.resolve().parent==build.resolve() and model.resolve().parent==dest.resolve() and model.parent.parent==HERE
        assert sha(src)==p['project']
        src.rename(model)
    assert sha(model)==p['project'] and load(dest/'plants.json')==p
    return dest
def walk():
    folder=accept();file=folder/'hill_walk.json'
    if not file.exists():run('walkcheck.py',['m09/hill.blend','hill','m09'],'resume730/m09_walk',3)
    data=load(file)
    assert data['project']==sha(folder/'hill.blend') and not data['issues']
    assert data['hill']==load(HERE/'m07/hill_walk.json')['hill']
    print('全部路面、阻挡及余量与 m07 相同。',flush=True)
if __name__=='__main__':
    walk()
    if 'levels'in sys.argv:
        rec=HERE/'m09/levels/hill/checked.json'
        if not rec.exists():levels('hill')
        assert load(rec)['project']==sha(HERE/'m09/hill.blend') and not load(rec)['errors']

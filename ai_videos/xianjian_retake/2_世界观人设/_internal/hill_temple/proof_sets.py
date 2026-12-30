"""从选定工程的磁盘版本导出逐级几何与独立开档凭证。"""
from test_builds import *
from edition import REV,version,stage,master
from screenings import sha
def levels(k):
    ver=version(k);folder=stage(k)
    assert not load(folder/f'{k}_walk.json')['issues']
    if k=='temple':
        run('spill.py',[ver],ver+'_spill',2)
        for label,info in load(folder/'spill.json')['area'].items():
            if label!='门外散射':assert info['over']==info['outside']==info['under']==0
    run('unpack.py',[k,ver],ver+'_'+k+'_unpack',3)
    import lighter
    lighter.stage(k,ver)
    run('recall_glb.py',[ver,k],ver+'_'+k+'_recall',3)
    z=load(folder/'levels'/k/'checked.json')
    assert z['project']==sha(master(k))and z['errors']==[]
def assemble():
    run('linkview.py',[REV,'--measure'],REV+'_weld',3)
    report=load(HERE/REV/'joined.json')
    assert not report['issues'] and not report['maxSeamAfterSnap'] and len(report['crossings'])==445
if __name__=='__main__':
    for k in sys.argv[1:]:
        if k=='join':assemble()
        else:levels(k)

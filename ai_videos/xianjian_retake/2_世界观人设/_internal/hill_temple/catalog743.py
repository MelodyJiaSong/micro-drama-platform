"""工程重开时旧材质已经没有使用者。核对新旧清单并重新生成布局关联测量。"""
import sys,os,hashlib,datetime
from pathlib import Path
os.environ['XJ_HILL_M11_730']='1'
from integrate743 import *
SAVED=E/'before_material_fix'
B=WORK/'west743/c02'
def detach(f):
    if not f.exists():return
    rel=f.relative_to(ROOT)
    t=SAVED/rel
    t.parent.mkdir(parents=True,exist_ok=True)
    assert f.resolve().is_relative_to(ROOT.resolve()) and t.resolve().is_relative_to(SAVED.resolve())
    if t.exists():
        if sha(t)!=sha(f):raise ValueError(f)
        return
    f.rename(t)
def proceed():
    project=sha(ROOT/'temple.blend')
    assert project==load(E/'fixture_installed.json')['project']==sha(B/'temple.blend')
    assert project=='1e63da2dc3771a00bfb926524ea2378ff130f2d22df81b674c71572ca7b834e7'
    SAVED.mkdir(parents=True,exist_ok=True)
    if not (E/'material743.json').exists():
        original=load(B/'temple_layout.json')
        evidence=SAVED/'temple_verified.json'
        if not evidence.is_file():evidence=ROOT/'temple_verified.json'
        v=load(evidence)
        assert v['problems']==['红陶','红陶'] and v['project']==project and v['layout']==sha(B/'temple_layout.json')
        for k in original:
            materials=original[k]['materials']
            assert materials.count('红陶')==1 and '瓦红剥彩'in materials
            materials.remove('红陶')
        for f in ('temple_layout','temple_verified','temple_walk','temple_lenses','threshold','stone_landings','west','fixture','spill'):
            path=ROOT/(f+'.json')
            if (SAVED/path.name).exists():continue
            if f in ('temple_layout','west','fixture'):assert sha(path)==sha(B/path.name)
            detach(path)
        for f in ('spill','temple_unpack','temple_lenses','temple_threshold','temple_walk'):
            for src in [LOG/('m11_'+f+'.log'), LOG/'resume730'/('m11_'+f+'.log')]:
                if src.exists():keep(src,LOG/'resume743/pre_material'/src.relative_to(LOG))
        dump(ROOT/'temple_layout.json',original)
        updated=sha(ROOT/'temple_layout.json')
        patch=load(B/'fixture.json');assert patch['layout']==v['layout']
        patch.update(layout=updated,materialAdjustment=dict(previous=v['layout'],reason='原陶塑材质红陶已由瓦红剥彩接替，复开后删除未使用材质的登记项，几何与着色不变。',script=sha(Path(__file__)),proof=sha(SAVED/'temple_verified.json')))
        dump(ROOT/'fixture.json',patch)
        west=load(B/'west.json')
        west['fixture']=sha(ROOT/'fixture.json')
        dump(ROOT/'west.json',west)
        dump(E/'material743.json',dict(project=project,before=sha(B/'temple_layout.json'),after=updated,
          at=datetime.datetime.now().astimezone().isoformat(),fixture=sha(ROOT/'fixture.json'),west=sha(ROOT/'west.json')))
    assert load(E/'material743.json')['after']==sha(ROOT/'temple_layout.json')
    if not (ROOT/'temple_walk.json').exists():
        run('walkcheck.py',['m11/temple.blend','temple','m11'],'resume743/new_walk',3)
    before=load(SAVED/'temple_walk.json')
    after=load(ROOT/'temple_walk.json')
    assert after==dict(before,layout=sha(ROOT/'temple_layout.json')) and not after['issues']
    print('旧陶料清单已核准，走格、通道、几何一致',flush=True)
    from post730 import perform
    field_issue=None
    try:verify('field')
    except Exception as err:
        import traceback
        traceback.print_exc()
        field_issue=err
    if (ROOT/'temple_lenses.json').exists() and not load(ROOT/'temple_lenses.json')['issues']:
        verify('render')
    if field_issue:raise field_issue
if __name__=='__main__':proceed()

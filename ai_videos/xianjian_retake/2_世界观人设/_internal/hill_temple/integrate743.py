"""山神庙共用工程。验证旧件、候选实测、完整留档后再更新尚未登记的 m11 草样。"""
from pathlib import Path
import os,sys,shutil,time,datetime,re,json
os.environ['XJ_HILL_M11_730']='1'
from test_builds import run,LOG
from spatial import *
from screenings import sha
PREV='dc60d9b1083904358bb6e6340d70d9add6a282875decfbe9aed7d690c8c4b329'
POINT='西墙矮方木件'
from edition import REV
ROOT=HERE/'m11'
E=HERE/'evidence/resume743'
SNAP=E/'pre_fixture'
LOGSAVE=LOG/'resume743'/'log_before_west'
RANGES=('temple','shrine_hall')
def slots():
    own={file.name for file in ROOT.glob('*.json') if file.name.startswith(RANGES)}
    own.update({'temple.blend','west.json','spill.json','joined.json','stone_landings.json','threshold.json'})
    for part in ['scout','alternate','panorama','clearance','color']:
        own.update(file.relative_to(ROOT).as_posix()for file in (ROOT/part).glob('*') if file.name.startswith(RANGES))
    for n in ['temple_topology','gate_cross','broken_wood','well_side','southern_bend','structure','rear','east_cut','altar_detail','lateral_walk','ceramics']:
        own.add('details/'+n+'.png')
    own.update(['details/temple.json','details/temple_done.json'])
    own.update(file.relative_to(ROOT).as_posix()for file in (ROOT/'levels/temple').rglob('*')if file.is_file())
    assert all('hill' not in n and '..'not in n for n in own)
    return sorted(own)
def keep(src,dst):
    assert src.is_file()
    if not dst.is_file():
        dst.parent.mkdir(parents=True,exist_ok=True)
        with src.open('rb') as a,dst.open('xb') as b:shutil.copyfileobj(a,b)
    assert sha(src)==sha(dst)
def prove(trial):
    assert trial.isalnum()and trial.isascii()
    work=WORK/'west743'/trial
    record=load(work/'fixture.json')
    assert record['before']==PREV and record['script']==sha(HERE/'fixture743.py')
    h=sha(work/'temple.blend')
    assert h==record['project']==load(work/'west.json')['project']
    assert record['layout']==sha(work/'temple_layout.json')
    assert len(record['opened']['floor'])==4 and all(-.0005<e['gap']<=0 for e in record['opened']['floor'])
    w=load(work/'temple_walk.json')
    orig=SNAP if (SNAP/'temple_walk.json').exists()else ROOT
    assert w['project']==h and w['layout']==record['layout']and not w['issues']
    old=load(orig/'temple_walk.json')
    assert old['project']==PREV and w['shrine_hall']==old['shrine_hall']and w['temple']==old['temple']
    for k in RANGES:
        assert load(work/(k+'_landings.json'))==load(orig/(k+'_landings.json'))
        l=load(work/'temple_layout.json')[k]
        prior=load(orig/'temple_layout.json')[k]
        assert l['views']==prior['views']
        links=dict(l['anchors'])
        if k=='shrine_hall':assert links.pop(POINT)[0]==record['wood']['object']
        assert links==prior['anchors']
        assert set(prior['materials'])<=set(l['materials'])
    print('实测通过',h,'板脚高差',*[a['gap']for a in record['opened']['floor']],flush=True)
    return work
def status_check():
    from district import District
    r=District()
    assert r.snapshot()==load(HERE/'m08/registration/pending.json'),'待审登记变更，必须复核'
    print('本组现登记 m08 未变',flush=True)
def promote(trial,commit=False):
    work=prove(trial)
    manifest=E/'fixture_manifest.json'
    if (E/'fixture_installed.json').exists():
        assert load(E/'fixture_installed.json')['trial']==trial
        assert sha(ROOT/'temple.blend')==sha(work/'temple.blend')
        return
    status_check()
    if manifest.exists():
        o=load(manifest)
        assert o['trial']==trial
    else:
        assert sha(ROOT/'temple.blend')==PREV==load(ROOT/'west.json')['project']
        assert not (ROOT/'fixture.json').exists()
        names=slots()
        assert 'levels/temple/checked.json'in names and 'scout/shrine_hall_front.png'in names
        original={n:sha(ROOT/n)for n in names}
        sources={s.name:sha(s)for s in work.iterdir()if s.is_file() and (s.name in names or s.name=='fixture.json')}
        assert set(sources)=={'temple.blend','temple_layout.json','temple_anchors.json','temple_cues.json','temple_included.json',
           'temple_walk.json','west.json','fixture.json'}|{f'{k}_{suffix}.json'for k in RANGES for suffix in ['landings','margins','limit']}
        o=dict(trial=trial,old=original,new=sources)
        print('待归档',len(original),'候选',len(sources),flush=True)
        if not commit:return
        for n,h in original.items():
            keep(ROOT/n,SNAP/n)
            assert sha(SNAP/n)==h
        for folder in [LOG,LOG/'resume730']:
            for f in folder.glob('m11*.log'):
                if 'hill_'not in f.name:keep(f,LOGSAVE/f.relative_to(LOG))
        dump(manifest,o)
    if not commit:return
    for n,h in o['old'].items():
        assert sha(SNAP/n)==h
        target=ROOT/n
        assert target.resolve().is_relative_to(ROOT.resolve())
        if target.exists():
            real=sha(target)
            assert real==h or real==o['new'].get(n),n
    for n,h in o['new'].items():
        assert sha(work/n)==h
    for n,h in o['old'].items():
        if n in o['new']:continue
        target=ROOT/n
        if target.is_file():
            assert target.resolve().is_relative_to(ROOT.resolve()) and sha(target)==h==sha(SNAP/n)
            saved=WORK/'west743/before'/n
            saved.parent.mkdir(exist_ok=True,parents=True)
            assert saved.resolve().is_relative_to((WORK/'west743').resolve()) and not saved.exists()
            target.rename(saved)
    for n,h in o['new'].items():
        f=ROOT/n
        if f.is_file() and sha(f)==h:continue
        tmp=ROOT/(n+'.stage743')
        keep(work/n,tmp)
        assert not f.exists()or sha(f)==o['old'][n]
        tmp.replace(f)
        assert sha(f)==h
    out=E/'fixture_installed.json'
    dump(out,dict(trial=trial,when=datetime.datetime.now().astimezone().isoformat(),manifest=sha(manifest),project=sha(ROOT/'temple.blend')))
    print('已安装',out,flush=True)
def verify(mode):
    from post730 import perform
    assert load(E/'fixture_installed.json')['project']==sha(ROOT/'temple.blend')
    if mode=='field':
        perform('field')
        a=load(ROOT/'temple_verified.json');assert not a['problems']and not a['unpacked']
        assert a['project']==sha(ROOT/'temple.blend') and a['layout']==sha(ROOT/'temple_layout.json')
        assert a['textures']==load(SNAP/'temple_verified.json')['textures']
        same=load(SNAP/'joined.json')
        same['instances']['temple']=a['project']
        assert same==load(ROOT/'joined.json')
        print('重开、石台、格窗、LOD 及两景接缝通过',flush=True)
    elif mode=='render':
        perform('render')
        for key in RANGES:
            q=load(ROOT/'clearance'/(key+'.json'))
            assert q['project']==sha(ROOT/'temple.blend')
            assert not q['issues'] and not q['limit']
        assert POINT in q['access'] and len(q['westWood'])==4
        print('站位、接触、机位、变光与全景通过',flush=True)
    else:raise ValueError(mode)
if __name__=='__main__':
    trial,*actions=sys.argv[1:]
    promote(trial,'install'in actions)
    for a in actions:
        if a!='install':verify(a)

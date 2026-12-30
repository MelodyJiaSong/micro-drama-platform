"""复核石台的原始实机格、实际落点与四周退一步的高度差。只运行本组静态测试。"""
import os,sys
os.environ['XJ_HILL_M09_730']='1'
from proof_sets import *
from spatial import *
from blindwalk import proof
def band():
    folder=stage('temple')
    rec=load(HERE/'m09/terrace.json')
    cur=sha(master('temple'))
    assert rec['project']==sha(HERE/'m09/temple.blend') and rec['source']==sha(HERE/'m08/temple.blend')
    if folder.name=='m10':
        fix=load(folder/'slabs_uv.json')
        assert fix['project']==cur and fix['original']==rec['project'] and not fix['reopened']['missing']
        assert fix['fix']==sha(HERE/'slab730.py') and fix['unwrap']==sha(HERE/'finish.py')
        for t in ('temple','shrine_hall'):
            for suffix in ('landings','margins','limit'):
                name=t+'_'+suffix+'.json'
                assert load(folder/name)==load(HERE/'m09'/name),name
        x=load(folder/'temple_walk.json')
        assert x['project']==cur and {**x,'project':rec['project']}==load(HERE/'m09/temple_walk.json')
    elif folder.name=='m11':
        fix=load(folder/'west.json')
        assert fix['project']==cur and fix['source']==sha(HERE/'m10/temple.blend')
        assert fix['script']==sha(HERE/'sash730.py') and not fix['pbr']['missing']
        if 'fixture'in fix:
            history=HERE/'evidence/resume743/pre_fixture'
            patch=load(folder/'fixture.json')
            assert patch['project']==cur and sha(folder/'fixture.json')==fix['fixture']
            assert patch['script']==sha(HERE/'fixture743.py') and patch['layout']==sha(folder/'temple_layout.json')
            assert sha(history/'west.json')==fix['opening']
            assert fix['initial']==patch['before']==sha(history/'temple.blend')==load(history/'west.json')['project']
            assert patch['opened']['skirt']==fix['skirt']==load(history/'west.json')['skirt']
            assert patch['opened']['pbr']==fix['pbr']
            assert len(patch['opened']['floor'])==4 and all(-.0005<v['gap']<=0 for v in patch['opened']['floor'])
        assert fix['pbr']['border']==load(HERE/'m10/slabs_uv.json')['reopened']['border']
        for k in ('temple','shrine_hall'):
            assert load(folder/(k+'_landings.json'))==load(HERE/'m10'/(k+'_landings.json'))
        w=load(folder/'temple_walk.json')
        assert w['project']==cur and w['layout']==sha(folder/'temple_layout.json') and not w['issues']
    else:assert rec['project']==cur
    assert rec['method']==sha(HERE/'terrace730.py')
    runlog=HERE/'evidence/resume730/stone/walk.json'
    assert sha(runlog)==rec['walk']
    def tiles(name):
        return {(u,v):(x,y,z,mat) for u,v,x,y,z,mat in load(HERE/name/'temple_landings.json')}
    old=tiles('m08');new=tiles(folder.name)
    assert len(new)==len(old)==3140 and not load(folder/'temple_walk.json')['issues']
    assert sorted(new)==sorted(old)
    edge=lambda u,v:69<=u<=84 and 4<=v<=13 and (u<=70 or u>=83 or v<=5 or v>=12)
    ring={p for p in new if edge(*p)}
    outer={p for p in new if 68<=p[0]<=85 and 3<=p[1]<=14 and (p[0]in(68,85)or p[1]in(3,14))}
    assert len(ring)==88 and len(outer)==56
    def stone(row):return ('青灰石铺台'in row[-1] or '新排石缝' in row[-1])and abs(row[2])<=.023
    adj=[]
    for u,v in sorted(ring):
        for u2,v2 in ((u-1,v),(u+1,v),(u,v-1),(u,v+1)):
            if (u2,v2)in outer:
                adj.append(dict(stone=[u,v],ground=[u2,v2],step=round(new[u,v][2]-new[u2,v2][2],6)))
    floor=[dict(grid=p,old=old[p],new=new[p])for p in sorted(ring|outer)]
    claim=dict(original=rec['source'],version=cur,survey=proof(runlog),physical=proof(folder/'temple_walk.json'),
       landing=proof(folder/'temple_landings.json'),evidence=proof(HERE/'m09/terrace.json'),grid=proof(HERE/'game/sweep/temple/grid.json'),
       note='PAL98 S8。南、东立面两格与东南角、东侧至东北端、南侧到西南角有画面。屋后和西墙被遮蔽处按东端边线和房屋投影外推，尺寸按真人尺度设计。',
       previous=sum(stone(old[p])for p in ring),supported=sum(stone(new[p])for p in ring),
       missing=[p for p in ring if not stone(new[p])],sides=stone_apron(),outside=len(outer),
       exteriorMismatch=[p for p in outer if new[p][-1]!='主地表'],steps=adj,
       maximum=max(q['step']for q in adj),minimum=min(q['step']for q in adj),positions=floor)
    if folder.name=='m10':claim['mapping']=proof(folder/'slabs_uv.json')
    if folder.name=='m11':claim['mapping']=proof(folder/'west.json')
    if (folder/'stone_landings.json').exists():
        import json
        assert load(folder/'stone_landings.json')==json.loads(json.dumps(claim))
    else:dump(folder/'stone_landings.json',claim)
    print('石台新旧覆盖',claim['previous'],claim['supported'],'外围',claim['outside'],'单级落差',claim['minimum'],claim['maximum'],claim['missing'],claim['exteriorMismatch'],flush=True)
    assert not claim['missing']and not claim['exteriorMismatch'] and len(adj)==52 and .10<claim['minimum']<=claim['maximum']<.21
    assert all(new[p]==old[p] for p in new if p not in ring)
def perform(mode):
    root=stage('temple')
    ver=root.name
    assert ver in ('m09','m10','m11')
    band()
    if mode=='stone':return
    if mode=='field':
        for name,file,args in [('lenses','site_lenses.py',['temple',ver]),('threshold','openings.py',[])]:
            dest=root/('temple_lenses.json'if name=='lenses'else 'threshold.json')
            if not dest.exists():run(file,args,'resume730/'+ver+'_temple_'+name,3)
            q=load(dest)
            assert q['project']==sha(master('temple')) and not q.get('issues') and not q.get('issueCount')
        if not(root/'levels/temple/checked.json').exists():levels('temple')
        if not (root/'joined.json').exists():assemble()
        return
    if mode=='render':
        import rangemap,camera_tests
        if any(not (root/'clearance'/(k+'.json')).exists()for k in ['temple','shrine_hall']):
            run('measure_set.py',['temple'],'resume730/'+ver+'_temple_scale',3)
        for k in ('temple','shrine_hall'):
            q=load(root/'clearance'/(k+'.json'))
            assert not q['issues']and not q['limit']
            if not (root/'clearance'/(k+'_map.json')).exists():rangemap.project(k)
        camera_tests.one('temple')
        return
    raise ValueError(mode)
if __name__=='__main__':
    for task in sys.argv[1:]:perform(task)

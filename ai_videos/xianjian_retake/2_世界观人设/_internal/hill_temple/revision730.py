"""组 05 只在本地比对并合并本组新版本。受理 m08 原件后再切换候选。"""
from edition_check import *
from dossier import locked,proof
from acceptance import review_rows
def prior_snapshot():
    source=HERE/'m08/registration/pending.json'
    expected=load(source)
    assert expected['projects']['hill']['blender']['sha256']==sha(HERE/'m07/hill.blend')
    assert expected['projects']['temple']['blender']['sha256']==sha(HERE/'m08/temple.blend')
    return expected
def inherit_images(r,old):
    # 复用原图的原始 ID 与版本，新增引用不复制原始图或历史来源。
    n=0
    for a in old['assets']:
        if not a['id'].startswith('s696_m08_')or not a.get('photo'):continue
        assert a==r.ac[a['id']]
        p=REPO/a['path'];assert rangecheck(p)and p.parent.name==a['subject']
        key=a['subject']+'/'+p.stem
        receipt=load(HERE/'photo'/key/'receipt.json')
        assert a['sha256']==receipt['sha256']==sha(p)and a['photo']['requestId']==receipt['requestId']
        assert [r.ac[row['id']]['path']for row in a['sources']]==[load(HERE/'photo'/ref/'receipt.json')['path']for ref in receipt['refs']]
        assert key not in r.assigned
        r.assigned[key]=assetlink(a);r.ours.add(a['id']);n+=1
    print('沿用同源登记',n,'条。',flush=True)
def run(write=False):
    assert REV==version('hill')==version('temple')==version('shrine_hall')=='m11'
    for k in TITLES:locked(k)
    prior=prior_snapshot()
    if write:
        gathered={name for _t,ver,name,k,*rest in review_rows()if ver=='m08'}
        assert gathered>={'h08_v2_court','h08_743_hall','h08_v2_hill'},'首审未收齐，保留原版页面'
        assert all((ROOT/'说明'/(k+'.md')).is_file() and (ROOT/'color'/(k+'.json')).is_file()for k in TITLES)
        assert (ROOT/'修订依据.md').is_file()
    r=District()
    ensure_eq(r.snapshot(),prior,'组 05 m08 待审原件')
    inherit_images(r,prior)
    for site in BOTH:r.build(site)
    r.position()
    r.validate_fields()
    for k in TITLES:
        e=r.homes[k]
        assert e['status']=='pending'and 'inspection'not in e
        assert e['blender']['sha256']==sha(master(k))and e['layout']['sha256']==sha(layout(k))
        if k=='hill':assert e['views']==prior['homes'][k]['views']
    # 审计原件不动，四个共享文件只允许工具精确替换授权成员。
    assert r.r['assets'][:len(r.current.init['assets'])]==r.current.init['assets']
    assert len(r.s['passages'])==len(r.sp.init['passages'])
    result=checks(r)
    er.inspect_catalog(DRAMA,r.reg,ar.fingerprint)
    assert all(not x['environmentGaps'] or set(x['environmentGaps'])<=set(['外观与空间验收','待实机复走与独立复核'])for x in result['fields'].values())
    result['base']=proof(HERE/'m08/registration/pending.json')
    result['fixture']=[proof(HERE/f)for f in ('m11/fixture.json','m11/close/west.json','evidence/resume743/west_wood/walk.json')]
    result['repairs']=[proof(HERE/f)for f in ('m09/plants.json','m11/surface.json','m11/山径画面差值.json','m09/terrace.json','m10/slabs_uv.json','m11/west.json','m11/stone_landings.json','m11/joined.json','m11/两版依赖实测.json')]
    for k in TITLES:
        print(k,[(d,v['id'])for d,v in r.homes[k]['views'].items()],flush=True)
    publish(r,'pending',result,write)
    if write:inspect_schemas('pending')
if __name__=='__main__':run(sys.argv[1:]==['stage'])

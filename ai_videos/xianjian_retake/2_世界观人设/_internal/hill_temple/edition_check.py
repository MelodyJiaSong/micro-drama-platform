"""四处共享记录按当前原文增量送检。待验收期间只写 pending；结论由正式入口校验。"""
from district import *
from dossier import raw_assets,home_file,levels_for
from pathlib import Path
import hashlib,sys
sys.path.insert(0,str(WORK/'libs'))
from jsonschema import Draft202012Validator
from datetime import datetime
def stampid():
    return REV+'_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f')
def schema(name,model):
    ref=REPO/'tools/schemas'/(name+'.schema.json')
    spec=load(ref);v=Draft202012Validator(spec)
    problem=[]
    for ex in v.iter_errors(model):
        problem.append((str(ex.json_path),ex.message[:194]))
        if len(problem)>12:break
    print(name+' 校验器',len(problem),'项错误',problem,flush=True)
    if problem:raise ValueError(problem)
    return filelink(ref)
def group_assert(r):
    assert set(r.tx.batches)=={REG,SPACES,SV,DECK}
    old_assets=r.current.init['assets']
    added=r.r['assets'][len(old_assets):]
    known={a['id']:a for a in r.r['assets']}
    for i,b in enumerate(old_assets):
        a=r.r['assets'][i]
        if a!=b:
            assert b['subject']in TITLES and b['id'].startswith('s696_')
            assert {**b,'status':a['status']}==a
    assert all(z['subject']in TITLES and z['id'].startswith(PFX)and rangecheck(REPO/z['path'])for z in added)
    for key,raw in r.current.init.items():
        if key not in ('assets','buildings','environments'):assert r.r[key]==raw
    book=next(g for g in r.cards.init['groups']if g['id']=='hillroad')
    current=next(g for g in r.cards.new['groups']if g['id']=='hillroad')
    people={x['id']:x for x in current['cards']}
    for old in book['cards']:
        record=people[old['id']]
        if old['id']not in TITLES:assert old==record
        elif 'shots' in old:assert old['shots']==record['shots']
    assert all(key in TITLES for key in set(people)-{a['id']for a in book['cards']})
    for k,home in r.homes.items():
        assert home['master']==home['views']['正向']
        assert all(known[home['views'][q]['id']]['sha256']==sha(home_file(k,t))for t,q in ANG.items())
        record=people[k]
        assert record['name']==TITLES[k] and len(record['images'])==5
        assert home['title']==card_title(k) and home['areaTitle']==TITLES[k]
        for item in record['images']:assert item['path']==known[home['views'][item['label']]['id']]['path']
        entry=r.sv.new[SITES[k]+'/'+k]
        assert entry['hash']==home['blender']['sha256'] and len(entry['files'])>=2
        for item in entry['files']:
            assert item['sha256']==sha(REPO/item['path'])
        assert not r.tree.gaps(NODES[k],SITES[k]),(k,r.tree.gaps(NODES[k],SITES[k]))
    return {'records':len(r.ours),'added':len(added),'kept':len(old_assets),'sites':list(BOTH),'nodes':NODES,
        'views':sum(len(h['views'])for h in r.homes.values()),'surveyFrames':sum(len(r.sv.new[SITES[k]+'/'+k]['files'])for k in TITLES)}
def checks(r):
    r.verify()
    result=group_assert(r)
    result['schemas']=[schema('drama-assets',r.r),schema('environment-spaces',r.s)]
    result['fields']={}
    for k in TITLES:
        home=r.reg.environments[k]
        result['fields'][k]=dict(fingerprint=ar.fingerprint(home),placement=er.spatial_fingerprint(r.tree,NODES[k]),
             project=home.blender.sha256,layout=home.layout.sha256,environmentGaps=home.gaps(),releaseGaps=home.release_gaps(r.table))
    return result
def manifest(r):
    return {k:dict(home=deepcopy(e),files=[r.ac[q['id']]for q in [e['blender'],e['layout'],*e['views'].values()]],
        measurements=deepcopy(r.sv.new[SITES[k]+'/'+k]),instance=deepcopy(r.r['buildings'][SITES[k]]))for k,e in r.homes.items()}
def publish(r,phase,result,write=False):
    marker=stampid()+'_'+phase
    root=ROOT/'registration';root.mkdir(parents=True,exist_ok=True)
    saved=root/(phase+'.json')
    if write and saved.exists():raise FileExistsError(saved)
    audit=AUDIT/(marker+'.json')
    rollup=manifest(r)
    report=r.tx.save(audit,write)
    print('事务',report['mode'],len(report['completed']),audit,flush=True)
    for record in report['files']:print(record['file'],len(record['edits']),record['newBytes']-record['oldBytes'],'字节差',flush=True)
    if not write:
        dump(AUDIT/(marker+'_dry.json'),result);return
    intended=District()
    scoped=intended.snapshot()
    for k,e in rollup.items():
        assert scoped['homes'][k]==e['home']and scoped['projects'][SITES[k]]==e['instance']
        assert scoped['survey'][SITES[k]+'/'+k]==e['measurements']
        assert all(file==intended.ac[file['id']]for file in e['files'])
    assert scoped['tree']=={k:r.s['nodes'][k] for k in scoped['tree']}
    assert scoped['passages']==passages(r.s['passages'])
    assert scoped['cards']==[g for g in r.cards.new['groups'] if g['id']=='hillroad']
    dump(saved,scoped)
    dump(root/(phase+'_receipt.json'),dict(transaction=filelink(audit),report=result,manifest=rollup))
    for k in TITLES:print('重读',k,raw_assets(k)['fullURL'],flush=True)
def inspect_schemas(phase,web=None):
    raw=load(REG);geo=load(SPACES);card=load(DECK)
    results={}
    checks=[schema('drama-assets',raw),schema('environment-spaces',geo)]
    registered=ar.Registry.model_validate(raw);tree=ar.SpatialCatalog.model_validate(geo)
    registered._space_ids=tree.validate_assets(registered);registered._spatial=tree
    er.inspect_catalog(DRAMA,registered,ar.fingerprint)
    material={a.id:a for a in registered.assets}
    for x in registered.assets:
        if x.id.startswith(PFX):ar.verify_file(REPO,x)
    for k in TITLES:
        current=registered.environments[k]
        assert current.instance==SITES[k]and registered._space_ids[(SITES[k],k)]==NODES[k]
        assert current.blender.sha256==sha(master(k))and current.layout.sha256==sha(layout(k))
        er.check_spatial_files(DRAMA,material,tree,NODES[k],current)
        claims=raw['environments'][k]['views']
        assert all(v['sha256']==sha(home_file(k,d))for d,q in ANG.items()for v in [claims[q]])
        loaded=load(SV)[SITES[k]+'/'+k]
        assert loaded['hash']==current.blender.sha256
        assert all(x['sha256']==sha(REPO/x['path'])for x in loaded['files'])
        gaps=current.release_gaps(material)
        nav=tree.gaps(NODES[k],SITES[k])
        receipt={}
        if web:
            page=REPO/'.audit/hill_temple/web'/web/k/'checks.json'
            if page.is_file():
                w=load(page)
                if w.get('passed') and w.get('opened',{}).get('sha256')==current.blender.sha256 and len(w.get('angles',[]))==5:
                    receipt=filelink(page)
        result=dict(project=current.blender.sha256,area=k,instance=SITES[k],layout=current.layout.sha256,
            views=claims,schema=True,validated=checks,spatialGaps=nav,releaseGaps=gaps,
            web=bool(receipt),pageReceipt=receipt,formal=current.status,at=datetime.now().astimezone().isoformat(),
            final=bool(phase=='current'and current.status=='current' and not gaps and not nav and receipt and current._field_review and current._field_review.get('passed')))
        dump(ROOT/'checks'/(k+'.json'),result)
        print(k,'schema',result['schema'],'发布',result['final'],'缺项',gaps,nav,flush=True)
        results[k]=result
    return results
if __name__=='__main__':
    option=sys.argv[1]if len(sys.argv)>1 else'dry'
    if option in ('candidate','dry'):
        r=District();r.prepare('initial')
        result=checks(r)
        publish(r,'pending',result,option=='candidate')
        if option=='candidate':inspect_schemas('pending')
    elif option=='read':inspect_schemas(sys.argv[2],sys.argv[3]if len(sys.argv)>3 else None)
    else:raise KeyError(option)

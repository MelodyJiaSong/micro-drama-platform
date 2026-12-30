"""在本次资产的在库版本上实际执行仓库验证，不改共用校验逻辑或正式发布状态。"""
import collections,sys,json,inspect,re,hashlib,datetime
from pathlib import Path
here=Path(__file__).resolve().parent
drama=here.parents[2]
sys.path[:0]=[str(Path.cwd()),str(Path.cwd()/'tools')]
from tools import asset_registry as ar
from tools import environment_review as er
def rd(f):return json.loads(f.read_bytes())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def check(tag):
    assert re.fullmatch('[a-z0-9_]+',tag)
    p=here/'reconciliation'/('publish_readback_'+tag+'.json')
    assert not p.exists()
    versions=rd(here/'deliveries.json')
    file=drama/'_internal'/'asset_registry.json'
    catalog=sha(file)
    live=ar.navigation_registry(drama)
    print('仓库结构与空间表读取成功。',flush=True)
    assert rd(drama/'workflow.json')['environment_review']==er.RULE
    er.inspect_catalog(drama,live,ar.fingerprint)
    groups={};counts=collections.Counter()
    for home in live.environments.values():
        for item in [home,*home.variants.values()]:
            k=item.instance
            if k not in versions:continue
            site=live.buildings[k].site
            key=live._space_ids[(site,home.area)]
            assert item.blender.version==versions[k]
            test=item._field_review
            assert 'passed'in test
            row=k+'/'+key
            line=dict(camera=item.card,sha=item.blender.sha256,version=item.blender.version,
                      status=item.status,hasInspection=bool(item.inspection),
                      passed=test['passed'],reason=test.get('reason',''))
            groups.setdefault(row,[]).append(line)
            counts[line['reason'] or '已通过']+=1
    assert len(groups)==28 and sum(counts.values())==42,(len(groups),counts)
    assert {key.split('/')[0]for key in groups}==set(versions)
    tools=Path(er.__file__)
    checks=[]
    for n,s in enumerate(tools.read_text('utf8').splitlines(),1):
        if any(t in s for t in ['rounds: list[Round]','i >= len(study.rounds)','require(state.inspection,','require(not last','def check_round(','def validate(owner, state']):checks.append([n,s.strip()])
    done=sum(all(x['status']=='current' and x['passed'] for x in L) for L in groups.values())
    assert versions==rd(here/'deliveries.json')
    if catalog!=sha(file):
        after=rd(file);assets=after['environments']
        for entries in groups.values():
            for row in entries:
                ent=assets[row['camera']]
                if not any(e['blender']['sha256']==row['sha'] and e['status']==row['status'] and bool(e.get('inspection'))==row['hasInspection'] for e in [ent,*ent.get('variants',{}).values()]):
                    raise RuntimeError('同组并发变化，须按写入后的内容重新跑')
    result=dict(when=datetime.datetime.now().astimezone().isoformat(timespec='seconds'),tool=tools.resolve().relative_to(Path.cwd()).as_posix(),toolSha=sha(tools),registrySha=catalog,versions=versions,method='asset_registry.navigation_registry / environment_review.inspect_catalog',rules=checks,counts=counts,released=done,groups=groups)
    with p.open('x',encoding='utf8',newline='\n')as f:f.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(p.name,'正式发布',done,'/',len(groups),'机位',dict(counts),flush=True)
    print(checks)
if __name__=='__main__':check(sys.argv[1])

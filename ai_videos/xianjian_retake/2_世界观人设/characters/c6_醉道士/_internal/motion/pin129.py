"""本组登记只插入证据和对应的验收指针，其他包与历史内容必须逐字节保留。"""
import sys,json,os,hashlib,datetime
from pathlib import Path
M=Path(__file__).resolve().parent
C=M.parents[1]
D=C.parents[2]
ROOT=D.parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'tools')]
from tools.asset_registry import Registry,Asset,CharacterPackage,fingerprint,digest
from gen_turntable_videos import DramaLock
def doc(data):
    return (json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode('utf8')
def indent(data):
    return ('    '+json.dumps(data,ensure_ascii=False,indent=2).replace('\n','\n    ')).encode('utf8')
def rel(p):return p.relative_to(ROOT).as_posix()
def create_if_absent(f,data):
    if f.is_file():assert f.read_bytes()==data
    else:
        with f.open('xb')as stream:stream.write(data)
def apply(path,old,new,description):
    assert path.resolve()==D/'_internal/asset_registry.json'
    assert old!=new
    before=hashlib.sha256(old).hexdigest()
    after=hashlib.sha256(new).hexdigest()
    tmp=path.with_name('.c6_129_'+str(os.getpid())+'.tmp')
    with tmp.open('xb')as fp:
        fp.write(new);fp.flush();os.fsync(fp.fileno())
    try:
        assert digest(tmp)==after and digest(path)==before,'有并行修改，中止并重新核对'
        os.replace(tmp,path)
        assert digest(path)==after,'写后出现并行变动，重新核对'
    finally:
        if tmp.exists():tmp.unlink()
    dest=M/'checks/observed'/('registry_'+after[:14]+'.json')
    create_if_absent(dest,doc(dict(action=description,before=before,after=after,when=datetime.datetime.now().astimezone().isoformat())))
    print('已核对登记差异',description,before,after)
def checked(enact=False):
    path=D/'_internal/asset_registry.json'
    review=M/'reviews/base129'
    report=review/'report.md';blind=review/'blind.md'
    audit=ROOT/'.audit/adhoc_agents/2026-12-29/c6-motion-129/spawns/base129/output.md'
    assert digest(report)==digest(audit)=='4def2cc1e33171338b2da50fce7d4d57edc6688f417f1b49adc6759384208058'
    assert digest(blind)=='288bc8b736b0f51a9f77dca16eec91242738ce82a6001afa454dc8014b6f1a06'
    content=report.read_text(encoding='utf8')
    assert '五项原件通过本次选包核验' in content and 'status: complete' in content and 'blockers: []' in content
    old=path.read_bytes()
    j=json.loads(old)
    original=next(item for item in j['packages']if item['id']=='c6_base-01')
    package=CharacterPackage.model_validate(original)
    anchor=fingerprint(package)
    assert anchor=='985563c0fb0d0d6319ca81492359297135d9e3d8821afbcb5fd05be31a704644'
    src=[original[x]for x in ['portrait','views','expressions','card','voice']]
    files={a['id']:a for a in j['assets']}
    for link in src:
        f=files[link['id']]
        assert f['subject']=='c6' and f.get('character')=='醉道士'
        assert digest(ROOT/f['path'])==f['sha256']==link['sha256'] and f['sha256']in content
        assert f['version']==link['version']and f['status']in ('current','source')
    proof=review/'inspection.json'
    reviewer='Codex · base129'
    detail=dict(reviewer=reviewer,work_unit_id=package.id,package=package.id,fingerprint=anchor,status='complete',
                scope='J43 定妆与三视图、开心悲伤愤怒、整卡、音色与讨酒表演。原样含配乐及杂响，限参考。没有语音识别、声纹验证、动作批准或用户签批。',
                decision='定妆及三视图通过，表情通过，整卡通过，声样回听通过。声源同一性未另证。',
                evidence=[dict(path=rel(f),sha256=digest(f))for f in (report,blind)],sources=src)
    create_if_absent(proof,doc(detail))
    pointer={'id':'c6_base-01_inspection_129','version':package.version,'sha256':digest(proof)}
    asset=dict(**pointer,variant=package.version,subject='c6',category='角色',title='醉道士 · 定妆、表情与声样核查',kind='plan',
                   slot='plan',status='source',path=rel(proof),sources=src,shot=None,character='醉道士')
    Asset.model_validate(asset)
    current={**original,'inspection':dict(reviewer=reviewer,evidence=pointer,fingerprint=anchor)}
    if 'inspection'in original:
        assert original==current and files[pointer['id']]==asset
        assert not package.gaps()
        print('已绑定，无改动',anchor);return
    assert pointer['id']not in files
    a=indent(original)
    b=indent(files[package.card.id])
    assert old.count(a)==old.count(b)==1
    new=old.replace(a,indent(current),1).replace(b,b+b',\n'+indent(asset),1)
    assert new.replace(indent(current),a,1).replace(b+b',\n'+indent(asset),b,1)==old
    updated=json.loads(new)
    reg=Registry.model_validate(updated)
    assert not next(x for x in reg.packages if x.id==package.id).gaps()
    assert [p for p in updated['packages']if p['id']!=package.id]==[p for p in j['packages']if p['id']!=package.id]
    assert [a for a in updated['assets']if a['id']!=pointer['id']]==j['assets']
    print('五项实物、盲审原件及新登记预检通过',anchor,len(old),len(new))
    if enact:apply(path,old,new,'c6_base-01 定妆、三视图、三表情、整卡及声样独立证据')
if __name__=='__main__':
    with DramaLock(C.parent):checked(sys.argv[1:]==['--record'])

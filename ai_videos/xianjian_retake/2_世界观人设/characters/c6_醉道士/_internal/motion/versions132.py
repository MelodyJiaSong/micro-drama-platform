"""核实旧预演输出与电影图源件。它们只在各招式原有的版本目录展示。"""
from nav129 import *
from checks import refhash

# 此前只链接了 v006 彩色、白模，旧版的分析图、机位和分解帧仍在原目录。
stills={
 'k6002':'0000 0006 0082 0174 0214 0285 0372 0438 0489 0520 0584 0623 0675 0746 0806 0883 0925 0957 0968 0999 1059 1061',
 'k6003':'0000 0004 0027 0060 0075 0097 0118 0129 0170 0223 0235 0243 0260 0288 0307 0351 0353',
 'k6004':'0000 0015 0054 0088 0124 0180 0288 0384 0456 0561 0610 0634 0672 0705 0707',
 'k6005':'0000 0009 0057 0096 0136 0176 0220 0254 0257',
 'k6006':'0000 0004 0038 0062 0078 0099 0119 0138 0167 0191',
 'k6007':'0000 0006 0045 0086 0100 0122 0148 0181 0214 0215'}
views='analysis Back bare Contact core Detail Front Master Side ThreeQuarter Top white'.split()
source_art='k6001/v04/formation k6002/v02/clear k6002/v05/ankle k6003/v04/impact k6004/v01/peak k6005/v07/transfer k6006/v05/plant2 k6007/v05/exhale'.split()

def inventory():
    records={}
    def item(path,kind,**info):
        assert path.is_file() and path.stat().st_size and path.is_relative_to(C) and relative(path)not in records
        records[relative(path)]=dict(kind=kind,sha=digest(path),**info)
    for k,frames in stills.items():
        out=M/'takes/v006'/k
        report=M/'checks/v006'/k/'source.json'
        src=load(report)
        assert src['cue']==k and src['revision']=='v006' and src['state']=='通过'
        dest=head(k).parent/'ref/unity/v006'
        for file in [x+'.png'for x in views]+['f'+n+'.jpg'for n in frames.split()]:
            p=dest/file
            if file=='analysis.png':
                item(p,'旧版动作分析',technical=relative(report),fileHash=digest(report))
            else:
                q=out/file
                assert q.is_file() and digest(q)==digest(p),p
                item(p,'旧版分解帧'if file.endswith('.jpg')else'旧版机位与分层',original=relative(q))
    raw=load(M/'checks/observed/film_receipts129.json')
    films=load(M/'checks/observed/selected_film129.json')['requests']
    selected={x['sha256']:x for x in films.values()}
    for identifier in source_art:
        k,v,stem=identifier.split('/')
        file=head(k).parent/'ref/film'/v/(stem+'.png')
        checksum=digest(file)
        if identifier in raw:
            found=[x['origin'] for x in raw[identifier] if x['ok']and C/x['relative']==file and x['sha']==checksum]
            assert len(found)==1
            origin=found[0]
        else:
            assert identifier=='k6005/v07/transfer'
            origin=selected[checksum]['id']
        assert origin
        item(file,'电影图源件',origin=origin,used=checksum in selected)
    assert sum(x.get('used',False)for x in records.values())==7
    assert len(records)==163
    return dict(original=load(NAV/'before-all.json')['nextRole'],files=records)

def verify():
    inventory_now=inventory()
    assert inventory_now==load(NAV/'version-sources.json')
    return inventory_now['files']

def freeze():
    data=inventory()
    target=NAV/'version-sources.json'
    if not target.exists():
        with target.open('x',encoding='utf-8')as f:json.dump(data,f,ensure_ascii=False,indent=2)
    assert load(target)==data
    print('来源记录',Counter(q['kind']for q in data['files'].values()),digest(target),flush=True)
if __name__=='__main__':freeze()

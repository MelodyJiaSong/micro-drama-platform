"""从本剧已有的图像审计提取本轮入选原画与原请求的映射。只读原始日志。"""
from book import *
from collections import Counter,defaultdict
from pathlib import Path
def run():
    data=M/'checks/observed'
    pub=data/'navigation129/official-role'
    records=load(pub/'links.json')
    cards=load(pub/'pending.json')['cards']
    mapping={x['file']:x['source']for x in records['entries'] if '/cinema/'in x['file']}
    archive=C.parent/'_internal/request_log.md'
    items=[json.loads(x)for x in re.findall(r'\x60\x60\x60json\s*(\{.*?\})\s*\x60\x60\x60',archive.read_text(encoding='utf-8-sig'),flags=re.S) if 'c6_醉道士' in x]
    req={r['request_id']:r for r in items if r['event']=='request'and r['operation']=='image_gen'}
    result={r['request_id']:r for r in items if r['event']=='result'and r['request_id']in req}
    receipts={}
    for f in (M/'film').rglob('*.recovered.json'):
        q=load(f)
        receipts[q['original_request']]=(f,q)
    origins=defaultdict(list)
    for key in req:
        e=req[key]; obj=(result.get(key)or{}).get('response')or{}
        if key in receipts:obj=receipts[key][1]
        h=(obj.get('localArtifact')or{}).get('sha256')
        if h:
            origins[h].append((key,e,obj))
    findings={};errors=[]
    for path,source in sorted(mapping.items()):
        ref=C.parents[2]/source;art=C.parents[2]/path
        assert digest(ref)==digest(art)
        folder=art.parents[2]
        assert art.relative_to(folder).as_posix() in cards[folder.name]['signed']
        sha=digest(ref)
        if sha not in origins:
            errors.append((ref.name,sha[:10],source,[(rid,r['time'])for rid,r in req.items()if Path(r['target']).name==ref.name][:2]))
            continue
        best=next((r for r in origins[sha] if Path(r[1]['target'])==ref),origins[sha][0])
        rid,e,obj=best
        assert Path(e['target']).is_relative_to(C)and e['provider']=='codex_imagegen'
        findings[path]=dict(original=source,sha256=sha,provider=e['provider'],id=rid,time=e['time'],binding=e['request_fingerprint'],
          recorded=Path(e['target']).relative_to(C).as_posix(),recovery=digest(receipts[rid][0])if rid in receipts else None)
    print('电影图',len(mapping),'逐字节对应生成回执',len(findings),'未对应',len(errors),str(errors[:4])[:455],flush=True)
    print('来源',Counter(r['provider']for r in findings.values()),'通过原请求取回',sum(bool(r['recovery'])for r in findings.values()),flush=True)
    print('近轮',[(r['id'],Path(r['original']).name)for r in findings.values()if r['time']>='2026-12-29T13:39:20'][:6],flush=True)
    if errors:return False
    assert len(findings)==len({f['sha256']for f in findings.values()})==59
    textfile(data/'selected_film129.json',json.dumps(dict(requests=findings,ledger=localledger(archive)),ensure_ascii=False,indent=2))
    return True
def localledger(p):return p.relative_to(ROOT).as_posix()
if __name__=='__main__':assert run()

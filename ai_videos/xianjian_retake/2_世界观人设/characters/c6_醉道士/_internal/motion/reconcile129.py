"""按图核查服务请求、回执与文件。只允许对已登记且无完整产物的 ID 取回原图。"""
from recover129 import key,get,M,C,ROOT,Path,Image,uuid,dt,re,json,sys,hashlib
from book import textfile,digest
def read_log():
    events=[json.loads(x) for x in re.findall(r'\x60\x60\x60json\s*(\{.*?\})\s*\x60\x60\x60',(C.parent/'_internal/request_log.md').read_text(encoding='utf8'),flags=re.S) if 'c6_醉道士' in x and 'film' in x]
    tab={e['request_id']:e for e in events if e['event']=='request' and e['operation']=='image_gen'}
    res={e['request_id']:e for e in events if e['event']=='result' and e['request_id'] in tab}
    return tab,res
def review(fetch):
    tab,res=read_log()
    assert len(tab)>10
    summary={}
    for rid,e in tab.items():
        target=Path(e['target'])
        if not target.is_relative_to(C/'skills') or 'film' not in target.parts:continue
        j=target.parents[3].name[:5];v=target.parent.name
        label=j+'/'+v+'/'+target.stem
        p=M/'film'/j/v
        receipt=p/(target.stem+'.recovered.json')
        marks=dict(origin=rid,relative=target.relative_to(C).as_posix())
        response=res.get(rid,{}).get('response')or{}
        if label in fetch:
            assert not target.exists() and not receipt.exists() and not response.get('localArtifact')
            identifier=key(e)
            output=str(uuid.uuid5(uuid.NAMESPACE_URL,str(target.resolve())))
            print('核对原任务',label,rid,identifier,flush=True)
            try:
                result=get(e,identifier,f'/v1/provider-output/{output}/{target.name}')
                result['downloaded']=dt.datetime.now().astimezone().isoformat()
                with receipt.open('x',encoding='utf8')as fp:json.dump(result,fp,ensure_ascii=False,indent=2)
            except Exception as err:print('未取到原图',repr(err)[:170],flush=True)
        if receipt.exists():
            data=json.loads(receipt.read_text(encoding='utf8'))
            if data['original_request']==rid:
                response=data
                marks['receipt']=digest(receipt)
        if target.is_file():
            with Image.open(target)as im:
                size=im.size;im.verify()
            h=digest(target)
            marks.update(sha=h,dimensions=size,ok=h==(response.get('localArtifact')or{}).get('sha256'))
            if not marks['ok']:print('摘要未绑定',label)
        else:
            log=p/(target.stem+'.log')
            marks.update(ok=False,logBytes=log.stat().st_size if log.is_file()else None)
            print('当前无本地图',label,marks['logBytes'])
        summary.setdefault(label,[]).append(marks)
    assert all(x in summary for x in fetch)
    print('静帧按文件匹配',sum(any(t['ok']for t in v) for v in summary.values()),len(summary))
    textfile(M/'checks/observed/film_receipts129.json',json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=='__main__':review(sys.argv[1:])

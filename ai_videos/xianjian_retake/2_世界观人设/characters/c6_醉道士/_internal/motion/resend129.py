"""静帧网络发送已明确失败后的单次续办。只有记录末态失败且原产物接口也无文件才可执行。"""
import re,json,hashlib,datetime as dt,sys
from pathlib import Path
from reconcile129 import read_log,key,uuid,get,M,C
from supplement import submit,folder
def restore(label):
    k,v,n=label.split('/')
    assert re.fullmatch('k600[1-7]',k) and re.fullmatch('v[0-9]{2}',v)
    index=int(k[-1])
    source=folder(index)/'ref/film'/v/(n+'.png')
    log=M/'film'/k/v/(n+'.log')
    t=log.read_text(encoding='utf8').replace(chr(92)+chr(34),chr(34))
    assert not source.exists() and not log.with_suffix('.recovered.json').exists()
    assert 'HTTP 409' in t and '"returncode": 0' in t and '"timed_out": false' in t
    failure=re.search(r'"last_message":\s*"(FAILED:[^"]+)"',t)
    assert failure is not None and '"status": "failed"' in t
    msg=failure[1]
    assert '网络' in msg and '发送' in msg
    assert '安全系统' not in msg and '拒绝' not in msg and 'violence' not in msg
    tab,result=read_log()
    order=[r for r in tab.values() if Path(r['target']).resolve()==source.resolve()]
    assert len(order)==1
    event=order[0]
    rid=event['request_id']
    identity=key(event)
    assert not (result.get(rid,{}).get('response') or {}).get('localArtifact')
    stamp=dt.datetime.now().astimezone().isoformat()
    nv=n+'2'
    target=source.with_name(nv+'.png')
    link=log.with_suffix('.retry.json')
    assert not target.exists() and not link.exists() and not log.with_name(nv+'.log').exists()
    params={'original':rid,'originalUuid':identity,'failure':hashlib.sha256(log.read_bytes()).hexdigest(),
      'status':'Provider finished. Image failed at network send. No output file.','checked':stamp,
      'target':str(target.relative_to(C))}
    # 原服务端文件若已存在，优先取回，绝不另发。
    output=uuid.uuid5(uuid.NAMESPACE_URL,str(source.resolve()))
    try:
        rec=get(event,identity,f'/v1/provider-output/{output}/{source.name}')
    except RuntimeError as exc:
        if not str(exc).startswith('404 '):raise
        params['fileCheck']=str(exc)[:120]
    else:
        log.with_suffix('.recovered.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding='utf8')
        return
    with link.open('x',encoding='utf8') as fp: json.dump(params,fp,ensure_ascii=False,indent=2)
    try:
        submit(index,v,nv,event['request']['prompt'],[Path(r['path'])for r in event['request']['references']])
    finally:
        fresh,results=read_log()
        current=[r for r in fresh.values() if Path(r['target']).resolve()==target.resolve()]
        if len(current)==1:
            rec=current[0]
            params.update(retry=rec['request_id'],retryUuid=key(rec),hasOutput=target.is_file())
            if target.is_file():params.update(sha256=hashlib.sha256(target.read_bytes()).hexdigest())
            link.write_text(json.dumps(params,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':
    for item in sys.argv[1:]:restore(item)

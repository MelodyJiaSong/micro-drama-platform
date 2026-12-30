"""每次明确查证前一命令退出、没有进入生成、无产物及有效回执，才允许发起接替任务。"""
import sys, os, hashlib, json, subprocess
from photos743 import *
from pathlib import Path
from resume743 import FOLDER, original, when, write
def retry(prior,nextname,uid,req,commit):
    path=W/'photo'/prior
    assert (path/'result.log').exists()
    failure=(path/'result.log').read_text('utf8').replace(chr(92)+'"','"')
    assert uid in failure and '"timed_out": true'in failure and 'Reconnecting... 5/5'in failure and 'HTTP 409:'in failure
    book,rid,oid,args=original(prior,req)
    p=FOLDER/'receipts'/path.name/'check.json'
    check=read(p)
    assert check['provider_request']==rid and check['local']==req and check['output_id']==oid
    assert '409' in check.get('status','') and 'Invalid recovery artifact'in check['status']
    assert '404' in check.get('output_error','') and 'artifact'not in check
    assert 'error' in photo_events(book.path)[req] and 'result' not in photo_events(book.path)[req]
    processes=subprocess.run(['powershell.exe','-NoProfile','-Command',"""Get-CimInstance Win32_Process -Filter "Name='python.exe' or Name='codex.exe' or Name='node.exe'" -ErrorAction Stop | Where-Object { $_.CommandLine -like '*"""+uid+"""*' -or $_.CommandLine -like '*shrine_hall*"""+path.name+"""*' } | Select-Object -ExpandProperty ProcessId"""],capture_output=True,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
    assert not processes.stderr.strip()
    matching={int(x)for x in processes.stdout.split()}
    assert matching<={os.getpid()},matching
    codex=Path.home()/'.codex'
    files=list((codex/'sessions/2026/12/30').glob('*'+uid+'.jsonl'))
    assert len(files)==1
    raw=files[0].read_text('utf8')
    events=[json.loads(r).get('payload',{})for r in raw.splitlines()]
    prompt=(path/'prompt.txt').read_text('utf8')
    assert prompt[:48] in raw and any(e.get('type')=='task_started'for e in events)
    assert not any('image'in str(e.get('type')) or 'function_call'in str(e.get('type'))for e in events)
    assert not list((codex/'generated_images'/uid).glob('*.png'))
    assert not output(prior).exists()and not (path/'receipt.json').exists()
    assert not output(nextname).exists()and not (W/'photo'/nextname).exists()
    refs=read(path/'attempt.json')['refs']
    assert [sha(output(ref)) for ref in refs]==[sha(Path(q))for q in args[5::2]]
    info=dict(checked=when(),prior=prior,priorId=req,thread=uid,provider=rid,session=sha(files[0]),recovery=sha(p),
        reason='原请求执行程序超时退出，五次重连均断开，会话未调用生成工具，无匹配进程、生成缓存、服务产物或成功回执。',next=nextname)
    CORRECTIONS[nextname]=(refs,prompt)
    print(info,flush=True)
    if not commit:return
    out=path/('continued_'+nextname.split('/')[-1]+'.json')
    assert not out.exists();write(out,info)
    try:submit(nextname,True)
    finally:
        log=photo_events(book.path)
        series=[i for i,ev in log.items()if ev.get('request',{}).get('target')==str(output(nextname))]
        if len(series)==1:
            after=W/'photo'/nextname/'origin.json'
            assert not after.exists()
            write(after,dict(**info,retryId=series[0],receipt='result' in log[series[0]]))
if __name__=='__main__':retry(*sys.argv[1:5],sys.argv[5:]==['make'])

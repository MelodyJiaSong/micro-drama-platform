"""第 05 组恢复核对。重新进游戏，按原输入检查媒体服务回执。"""
from pathlib import Path
import hashlib, json, os, sys, uuid
from picture import ROOT, W, RequestLog, read, write, photo_events, sha, output, receipt, Image
from tools.media_client import MediaClient, HttpClient
from datetime import datetime
from io import BytesIO
FOLDER = W/'evidence/resume743'
ATTEMPTS = {'shrine_hall/plan09':'a322441c113f4771ba7ed47e7b407362','shrine_hall/front06':'c050b1c7355541759989be3c34d1078c'}
def when():
    return datetime.now().astimezone().isoformat(timespec='milliseconds')
def replay():
    import resume_check as check
    check.PROOF=FOLDER
    for area in check.TITLES:
        for i in (1,2):
            event=check.replay(area,i)
            check.once(FOLDER/f'{area}_replay{i}.json',event)
            print(area,i,event['pid'],event['frames'],event['matches'],flush=True)
def original(key,request):
    f=output(key)
    book=RequestLog(f)
    event=photo_events(book.path)[request]['request']
    assert Path(event['target'])==f and event['provider']=='codex_imagegen' and event['operation']=='image_gen'
    arg=event['request']['argv']
    assert arg[0]=='--out' and Path(arg[1]).resolve()==f and arg[2]=='--prompt-file'
    assert Path(arg[3]).read_text('utf8')==event['request']['prompt']
    assert [sha(Path(p))for p in arg[5::2]]==[r['sha256']for r in event['request']['references']]
    # 用制作仓库实际客户端构造稳定键，拦截本地编码预演的全部上传和 HTTP 调用。
    class KeyOnly(MediaClient):
        def __init__(self): pass
        def upload(self,path,**kwargs): return {'id':'local-only'}
        def request(self,method,path,**kwargs):
            assert method=='POST' and path=='/v1/provider/codex_image/cli'
            self.key=kwargs['json']['request_id']
            self.output=kwargs['json']['args'][1]['$output']
            return {'value':None}
    client=KeyOnly()
    client.provider_cli('codex_image',arg)
    assert client.output==str(uuid.uuid5(uuid.NAMESPACE_URL,str(f)))
    return book,client.key,client.output,arg
def query(key,request):
    book,rid,oid,argv=original(key,request)
    f=output(key)
    parent=FOLDER/'receipts'/f.stem
    record=parent/'check.json'
    if record.is_file():return read(record)
    parent.mkdir(parents=True,exist_ok=True)
    service=MediaClient()
    meta=dict(local=request,provider_request=rid,output_id=oid,argv=argv,at=when())
    url='/v1/provider-recovery/'+rid
    payload={'files':[f.name]}
    try:
        recovery=book.invoke('media_generation_service','POST /v1/provider-recovery',dict(origin=meta,path=url,body=payload),
            lambda:service.request('POST',url,json=payload,timeout=45))
        meta['recovery']=recovery
    except RuntimeError as exc:
        meta['status']=str(exc)[:400]
    output_url='/v1/provider-output/'+oid+'/'+f.name
    def observe():
        with HttpClient(timeout=75,trust_env=False)as client:
            response=client.get(service.url+output_url,headers=service.headers)
            response.raise_for_status()
            with Image.open(BytesIO(response.content))as pic:
                size=pic.size
                pic.verify()
            return dict(size=size,bytes=len(response.content),sha256=hashlib.sha256(response.content).hexdigest())
    try:
        meta['artifact']=book.invoke('media_generation_service','GET /v1/provider-output',dict(origin=meta,path=output_url,purpose='核实原件，未写为正式交付'),observe)
    except RuntimeError as exc:
        meta['output_error']=str(exc)[:310]
    meta['checked']=when()
    write(record,meta)
    return meta
def recover(key,request):
    import subprocess
    info=query(key,request)
    print(key,info['provider_request'],info.get('status'),info.get('artifact'),info.get('output_error'),flush=True)
    if sys.argv[-1]!='receipt':return
    book,rid,oid,argv=original(key,request)
    assert info['provider_request']==rid and info['output_id']==oid and info['argv']==argv
    assert 'Original request already completed' in info['status'] and info.get('artifact')
    f=output(key)
    source=W/'photo'/key
    target=source/'receipt.json'
    if not target.exists():
        log=FOLDER/'receipts'/f.stem/'existing_response.log'
        assert not f.exists()and not log.exists()
        with log.open('xb') as out:
            resp=subprocess.run([sys.executable,'tools/codex_image.py',*argv],cwd=ROOT,stdout=out,stderr=subprocess.STDOUT)
        assert resp.returncode==0 and f.is_file(),log
    assert sha(f)==info['artifact']['sha256']
    refs=read(source/'attempt.json')['refs']
    result=receipt(key,refs)
    if not target.exists():write(target,result)
    assert result==read(target)
    print(key,result['requestId'],result['sha256'],flush=True)
if __name__=='__main__':
    os.chdir(ROOT)
    if sys.argv[1]=='game':replay()
    elif sys.argv[1]=='query':
        for k,q in ATTEMPTS.items():recover(k,q)

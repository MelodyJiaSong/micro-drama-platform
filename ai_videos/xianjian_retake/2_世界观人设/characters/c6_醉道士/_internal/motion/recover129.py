"""回收中断的三笔静帧。复算原 UUID，只读已受理的文件端点。"""
import datetime as dt, hashlib, io, json, re, sys, uuid
from pathlib import Path
from PIL import Image
M=Path(__file__).resolve().parent
C=M.parents[1]
ROOT=C.parents[4]
sys.path.insert(0,str(ROOT))
from tools.service_request import RequestLog
from tools.media_client import MediaClient,HttpClient

def key(record):
    v=record['request']
    args=[]
    argv=v['argv']
    assert v['prompt']==Path(argv[argv.index('--prompt-file')+1]).read_text(encoding='utf8')
    refs={str(Path(q['path']).resolve()):q['sha256'] for q in v['references']}
    for i,name in enumerate(argv):
        if i and argv[i-1]=='--out':
            assert Path(name).resolve()==Path(record['target'])
            args.append({'__cli_output__':str(Path(name).resolve())})
        elif i and argv[i-1] in ('--prompt-file','--ref'):
            p=Path(name).resolve()
            h=hashlib.sha256(p.read_bytes()).hexdigest()
            if argv[i-1]=='--ref':assert h==refs[str(p)]
            args.append({'path':str(p),'sha256':h})
        else:args.append(name)
    return str(uuid.uuid5(uuid.NAMESPACE_URL,json.dumps(['codex_image','cli',args,{}],sort_keys=True,default=str)))

def get(e,identifier,path):
    client=MediaClient()
    target=Path(e['target'])
    assert target.is_relative_to(C/'skills') and target.suffix=='.png'
    log=RequestLog(target)
    def download():
        with HttpClient(timeout=120,trust_env=False) as h:
            r=h.get(client.url+path,headers=client.headers)
        if r.is_error:raise RuntimeError(str(r.status_code)+' '+r.text[:200])
        data=r.content
        with Image.open(io.BytesIO(data)) as p:
            assert p.format=='PNG' and min(p.size)>500
            dims=p.size
            p.verify()
        with Image.open(io.BytesIO(data)) as p:p.load()
        if target.exists():assert hashlib.sha256(data).digest()==hashlib.sha256(target.read_bytes()).digest()
        else:
            with target.open('xb') as f:f.write(data)
        return dict(provider_request_id=identifier,localArtifact=log.file(target),size=dims,original_request=e['request_id'],recovery='GET existing artifact only')
    return log.invoke('codex_imagegen','download',dict(method='GET',path=path,origin=e['request_id'],provider_request_id=identifier,output=str(target)),download)
def main():
    events=[json.loads(x) for x in re.findall(r'\x60\x60\x60json\s*(\{.*?\})\s*\x60\x60\x60',(C.parent/'_internal/request_log.md').read_text(encoding='utf8'),flags=re.S) if 'c6_醉道士' in x and 'film' in x]
    tab={e['request_id']:e for e in events if e['event']=='request' and e['operation']=='image_gen'}
    confirmed=[e for e in events if e['event']=='result' and e['request_id'] in tab and e.get('response',{}).get('localArtifact')]
    for e in confirmed[-4:]:
        key(tab[e['request_id']])
        ident=str(uuid.uuid5(uuid.NAMESPACE_URL,str(Path(e['target']).resolve())))
        assert ident in e['response']['stdout'],(ident,e['request_id'])
    assert len(confirmed)>=4
    print('同入口成功记录逐一核对 UUID',4,flush=True)
    for rid in ['04f4614b358b476c891de3849c4f3a73','62c8ea74c66548ef82f43ebde6dfcfd8','84657949e85249cfa84184ee77d6082e']:
        e=tab[rid];ident=key(e);target=Path(e['target'])
        print(rid,target.relative_to(C),ident,flush=True)
        receipt=M/'film'/target.parents[3].name[:5]/target.parent.name/(target.stem+'.recovered.json')
        if receipt.exists():
            assert json.loads(receipt.read_text('utf8'))['localArtifact']['sha256']==hashlib.sha256(target.read_bytes()).hexdigest()
            continue
        if '--fetch' not in sys.argv:continue
        try:
            output=str(uuid.uuid5(uuid.NAMESPACE_URL,str(target.resolve())))
            result=get(e,ident,f'/v1/provider-output/{output}/{target.name}')
            print(result['size'],result['localArtifact']['sha256'],flush=True)
            result['downloaded']=dt.datetime.now().astimezone().isoformat()
            with receipt.open('x',encoding='utf8') as stream:json.dump(result,stream,ensure_ascii=False,indent=2)
        except Exception as err:print('未恢复',repr(err)[:240],flush=True)
if __name__=='__main__':main()

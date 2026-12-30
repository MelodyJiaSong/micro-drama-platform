"""Recover a delivered image strictly by its original output ID, via the audited HTTP client. No submission."""
from pathlib import Path
import sys, datetime as dt, hashlib, io, json, uuid
from PIL import Image
from build_input import home,repo
sys.path.insert(0,str(repo))
from tools.service_request import RequestLog
from tools.media_client import MediaClient,HttpClient

def recover(n,label,ver='g01'):
    folder=next((home.parents[1]/('skills' if int(n)<2000 else 'actions')).glob(f'k{n}_*'))
    target=folder/'cinema'/ver/(label+'.png')
    receipt=home/f'stills/k{n}'/ver/(label+'.log')
    if target.exists() or not receipt.is_file():raise ValueError(str(target))
    log=RequestLog(target)
    audit=log.path.read_text('utf-8-sig')
    candidates=[]
    for block in audit.split('\n{')[1:]:
        if str(target.relative_to(repo)).replace('\\','\\\\') not in block:continue
        event=json.JSONDecoder().raw_decode('{'+block)[0]
        if event['event']=='request' and event['operation']=='image_gen' and Path(event['target']).resolve()==target:candidates.append(event)
    if len(candidates)!=1:raise ValueError(('original request count',len(candidates)))
    req=candidates[0];src=req['request']
    assert receipt.with_suffix('.txt').read_text('utf8')==src['prompt']
    for ref in src['references']:assert hashlib.sha256(Path(ref['path']).read_bytes()).hexdigest()==ref['sha256']
    oid=str(uuid.uuid5(uuid.NAMESPACE_URL,str(target.resolve())))
    path=f'/v1/provider-output/{oid}/{target.name}'
    detail=dict(original=req['request_id'],method='GET',path=path,timeout=120,destination=str(target))
    def fetch():
        cli=MediaClient()
        with HttpClient(timeout=120,trust_env=False) as h:
            r=h.get(cli.url+path,headers=cli.headers);r.raise_for_status()
        with Image.open(io.BytesIO(r.content)) as im:
            im.load();assert im.format=='PNG';dims=im.size
        with target.open('xb') as out:out.write(r.content)
        return dict(outputId=oid,dimensions=dims,localArtifact=RequestLog.file(target))
    result=log.invoke('codex_imagegen','download_original',detail,fetch)
    with receipt.open('a',encoding='utf8') as out:
        out.write('\n§128 '+dt.datetime.now(dt.timezone.utc).isoformat()+' 仅按原输出 ID 恢复，rc 仅指本次下载及完整解码。\n'+json.dumps(detail,ensure_ascii=False)+'\nrc=0\n'+result['localArtifact']['sha256']+' '+target.name+'\n')
    print(n,label,result['dimensions'],result['localArtifact']['sha256'],flush=True)

if __name__=='__main__':
    for address in sys.argv[1:]:
        try:recover(*address.split(':'))
        except Exception as exc:print(address,str(exc)[:240],flush=True)

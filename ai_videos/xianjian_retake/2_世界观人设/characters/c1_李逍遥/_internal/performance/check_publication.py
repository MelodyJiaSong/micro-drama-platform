"""Check every published source against the real, read-only 8766 routes. No writes to services."""
from navigation import index,role,drama,home,mirror
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import os,sys,urllib.parse,datetime,hashlib,http.client,json,threading,time
local=threading.local()
def records(data):
    if isinstance(data,list):return data
    paths=[]
    for folder,leaves in data['folders'].items():
        for x in leaves:
            paths.append(folder+'/'+x if isinstance(x,str) else [folder+'/'+x[0],x[1]])
    return paths
def request(path,reader=False):
    if not getattr(local,'client',None):
        local.client=http.client.HTTPConnection('127.0.0.1',8766,timeout=110)
    rel=path.relative_to(drama.parent.parent).as_posix()
    url=('/api/file?'if reader else'/api/media?')+urllib.parse.urlencode({'path':rel})
    target=local.client
    target.request('GET',url,headers={}if reader else {'Range':'bytes=0-31'})
    reply=target.getresponse()
    if reply.status not in (200,206):raise OSError(str(reply.status)+' '+reply.read(143).decode('utf8','replace'))
    if reader:
        data=json.loads(reply.read())
        if data['path']!=rel or 'content' not in data:raise ValueError('wrong reader response')
        content=data['content']
        if path.suffix=='.json':json.loads(content)
        return content
    size=path.stat().st_size
    part=reply.read(min(size,32))
    with path.open('rb')as fd:assert fd.read(32)==part
    if reply.status==206:
        assert reply.getheader('Content-Range','').split('/')[-1]==str(size)
        reply.read()
    else:
        assert int(reply.getheader('Content-Length'))==size
        target.close();local.client=None
    return reply.status
def main(manifest,tag,allfiles=False):
    source=index if manifest=='actual' else home/'_cache/navigation'/manifest
    data=json.loads(source.read_bytes())[role.name]
    out=home/'web'/tag
    out.mkdir(parents=True,exist_ok=True)
    cache=home/'_cache/served.json'
    prior={}if allfiles or not cache.is_file()else json.loads(cache.read_bytes())
    entries=records(data)
    direct={}
    indirect={}
    for row in entries:
        if isinstance(row,str):
            target=drama/row
            direct[target]=row
        else:
            rel,bucket=row
            indirect.setdefault(mirror/(bucket+'.json'),[]).append(rel)
    assert len(entries)==len(set(x if isinstance(x,str)else x[0]for x in entries))
    seen={}
    faults={}
    current=0
    def task(path):
        nonlocal current
        key=path.relative_to(drama).as_posix()
        try:
            stat=path.stat()
            reader=path.suffix in ('.json','.txt','.md','.toml','.yaml','.yml','.jsonl')
            stamp=[stat.st_mtime_ns,stat.st_size]
            if path in indirect:
                stamp.append(hashlib.sha256('\n'.join(sorted(indirect[path])).encode()).hexdigest())
            if stamp==prior.get(key):
                seen[key]=stamp;return
            for attempt in (1,2):
                try:
                    result=request(path,reader)
                    break
                except Exception:
                    if getattr(local,'client',None):local.client.close();local.client=None
                    if attempt==2:raise
            if path in indirect:
                items=json.loads(result)
                for rel in indirect[path]:
                    terms=items[rel].split('\n')
                    assert terms[0]==rel and 'SHA-256' in terms[1]
                    if not rel.endswith('.dat'):
                        assert hashlib.sha256((drama/rel).read_bytes()).hexdigest() in terms[1]
                    else:
                        assert json.loads((drama/rel).with_name('capture.json').read_bytes())['files']['frames.dat']in terms[1]
            seen[key]=stamp
            current+=1
        except Exception as e:faults[key]=repr(e)[:225]
    with ThreadPoolExecutor(max_workers=3) as pool:
        for i,_ in enumerate(pool.map(task,list(indirect)+list(direct)),1):
            if i%750==0:
                cache.write_text(json.dumps(seen,ensure_ascii=False),'utf8')
                print(i,'tested; newly served',current,'fail',len(faults),flush=True)
    cache.write_text(json.dumps(seen,ensure_ascii=False),'utf8')
    result=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),manifest=hashlib.sha256(source.read_bytes()).hexdigest(),direct=len(direct),documents=len(entries),buckets=len(indirect),probes=current,passed=len(seen),failures=faults)
    (out/'访问核对.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8')
    print(str(result)[:850],flush=True)
    if faults:raise SystemExit(2)
if __name__=='__main__':main(*sys.argv[1:])

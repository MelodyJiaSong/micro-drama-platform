"""本人物的可重开交付快照。导出、已下载包重开、导出检查分进程，不把测试目录混入工作工程。"""
import sys,os,time,subprocess,json,urllib.request,urllib.parse,datetime,hashlib,re,traceback,zipfile
from pathlib import Path
from pack import pack,recover,sha,M,C,U,zipfile_name
ROOT=C.parents[4]
SET7='k6001 k6002 k6003 k6004 k6005 k6006 k6007 a613 a614 a617 a618 a620 a622 a623 a624'.split()
KEEP='a611 a612 a615 a616 a619 a621'.split()
def snap(rev):
    t=M/'takes'/rev
    if (t/'source.json').is_file():
        j=json.loads((t/'source.json').read_text('utf8'))
        assert sha(zipfile_name(rev))==j['archiveSha']
        assert all(sha(U/name)==s for name,s in j['hashes'].items())
    else:
        assert not zipfile_name(rev).exists()
        t.mkdir(exist_ok=True,parents=True);pack(rev)
    return t
def download(rev):
    t=M/'takes'/rev
    j=json.loads((t/'source.json').read_text('utf8'))
    fname=t/'download.zip'
    rel=(C/j['artifact']).relative_to(ROOT).as_posix()
    url='http://127.0.0.1:8766/api/media?path='+urllib.parse.quote(rel,safe='')
    if not fname.is_file():
        for i in range(5):
            try:
                with urllib.request.urlopen(url,timeout=75)as r:
                    data=r.read();headers=r.headers
                assert hashlib.sha256(data).hexdigest()==j['archiveSha'],f'内容与源不一致 {len(data)} 字节'
                with fname.open('xb') as fp:fp.write(data)
                with (t/'download_info.json').open('x',encoding='utf8')as log:
                    json.dump(dict(source=url,stamp=datetime.datetime.now().astimezone().isoformat(),mime=headers.get('Content-Type'),bytes=len(data),sha256=sha(fname)),log,ensure_ascii=False,indent=2)
                break
            except Exception as e:
                print('本机工程下载',i,type(e).__name__,str(e),flush=True)
                if i==4:raise
                time.sleep(3+5*i)
    assert sha(fname)==j['archiveSha']
    print('本机校验',fname.stat().st_size,sha(fname),flush=True)
    return fname
def shell(*cmd):
    return subprocess.run(['powershell.exe','-NoProfile','-File',*map(str,cmd)],cwd=ROOT,creationflags=subprocess.CREATE_NO_WINDOW,check=True)
def run(rev,cues,check):
    t=M/'takes'/rev
    if not check:t=snap(rev)
    group='verify' if check else 'export'
    w=rev+'_clean' if check else rev
    missing=[k for k in cues if not (M/'takes'/w/k/(group+'.ok')).exists()]
    if not missing:print('保留完整批次',w);return
    for k in missing:
        if (M/'takes'/w/k).exists():raise FileExistsError('须先核实中断目录，保留已导出的文件 '+k)
    source=download(rev) if check else None
    work=recover(rev,'c6_129_'+w+'_'+str(os.getpid()),source)
    (t/(group+'_work_'+str(os.getpid())+'.txt')).write_text(str(work)+'\n'+' '.join(missing),encoding='utf8')
    print(group,work,missing,flush=True)
    shell(M/'render.ps1','-Project',work,'-Mode',group,'-Revision',w,'-Cues',','.join(missing),'-Width','1280')
    for k in missing:assert (M/'takes'/w/k/(group+'.ok')).exists(),k
def analyze(rev,cues):
    from quality import metric
    from book import prep,outpath
    from state import NAMES
    from support import run as supports
    hold=time.monotonic()
    for cue in cues:
        d=M/'takes'/rev/cue
        while not (d/'export.ok').exists():
            assert time.monotonic()-hold<28800
            logs=sorted(d.parent.glob('export-*.log'))
            if logs and re.search('Exiting batchmode|C6 FINISH export|error CS|Aborting batchmode|Exception:',logs[-1].read_text(encoding='utf8',errors='ignore')):
                if not (d/'export.ok').exists():raise RuntimeError(cue+'未成功导出')
            time.sleep(10)
        if not (d/'quality.json').exists():metric(d)
        supports(d)
        prep(rev,cue,NAMES[cue])
        shell(M/'print_sizes.ps1','-Source',cue)
        print('双版分析与目录',cue,flush=True)
if __name__=='__main__':
    task,rev=sys.argv[1:3]
    assert re.fullmatch('v[0-9]{3}',rev)
    cues=sys.argv[3:] or (SET7+KEEP if task=='verify' and rev=='v007' else SET7)
    assert len(set(cues))==len(cues) and all(k in SET7+KEEP for k in cues)
    if task=='export':run(rev,cues,False)
    elif task=='download':download(rev)
    elif task=='verify':run(rev,cues,True)
    elif task=='batch':
        run(rev,cues,False)
        run(rev,cues+KEEP if rev=='v007' else cues,True)
    elif task=='analyze':analyze(rev,cues)
    else:raise ValueError(task)

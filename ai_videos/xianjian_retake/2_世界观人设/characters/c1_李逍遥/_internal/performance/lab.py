"""Direct controls for this character only. Each operation is an attended, one-off local command."""
import sys, os, time, datetime as dt, subprocess, shutil, itertools, re
from pages import *
from playcheck import view
from unity_run import start
from pal import run
def replay(n,key,save,commands,base=False,occurrence=0):
    assert re.fullmatch('[a-zA-Z0-9_-]+',key)
    p=run(key,save,commands,original=base,verbose=False)
    if n<2000:
        f,m=info(n,key,occurrence);f.close()
        print('New game capture',key,'PID',read(p/'capture.json')['pid'],m['first'],m['last'],m['foes'],m['mp0'],m['mp1'],flush=True)
        write_raw(n,key,False,occurrence)
    return p
def extract_to(n,rev,source,subdir):
    path=home/'runtime'/subdir
    assert re.fullmatch(r'[a-zA-Z0-9_-]+',subdir)
    path.mkdir(exist_ok=False)
    with zipfile.ZipFile(source) as z:
        assert z.testzip()==None and all(s.startswith('C1Motion/') and '..' not in s for s in z.namelist())
        z.extractall(path)
    return path/'C1Motion'
def seal(n,rev,tag,pr=project):
    assert re.fullmatch(r'[a-zA-Z0-9_-]+',rev)
    checklog(tag,n)
    p=bundle(n,rev)/f'k{n}_{rev}_Unity.zip'
    sealed=home/'renders'/rev/f'k{n}'/'source.zip'
    if sealed.is_file():copy(sealed,p)
    elif not p.exists():raise FileNotFoundError(sealed)
    return p
def proof(n,rev,tag,ctag,base=None):
    p=seal(n,rev,tag)
    pr=extract_to(n,rev,p,'open_'+ctag) if base==None else base
    result=start(ctag,['check','-rev',ctag,'-ids',str(n),'-proofWidth','1920'],pr)
    assert result==0
    approve_readout(n,rev,tag,ctag,pr)
def approve_readout(n,rev,tag,ctag,pr):
    # Build a candidate. This is not a review signature.
    checked(n,rev,ctag,tag,ctag,pr.parent/'_internal/performance',pr)
    guide(n,rev,readonly_score(n,pr))
    view(n,rev,pr)
def deliver(tag,rev,ns,operation='rebuild',short=False):
    assert all(re.fullmatch(r'[a-zA-Z0-9_-]+',q) for q in (tag,rev))
    for n in ns:
        if (home/'renders'/rev/f'k{n}').exists():raise ValueError(f'Choose a new revision for k{n}')
    args=[operation,'-produce','still' if short else 'export','-rev',rev,'-ids',','.join(map(str,ns)),'-width',('1120' if short else '1920'),'-movieWidth','1920']
    result=start(tag,args)
    assert result==0
    for n in ns:
        checklog(tag,n)
        sources(n,home/'renders'/rev/f'k{n}'/'source.zip')
if __name__=='__main__':
    op=sys.argv[1]
    if op=='export' or op=='still':
        tag,rev,ids=sys.argv[2:5];ns=list(map(int,ids.split(',')))
        deliver(tag,rev,ns,sys.argv[5] if len(sys.argv)>5 else 'rebuild',op=='still')
    elif op=='proof':
        n,rev,tag,ctag=sys.argv[2:6];proof(int(n),rev,tag,ctag)
    elif op=='open':
        n,rev,tag,ctag=sys.argv[2:6]
        approve_readout(int(n),rev,tag,ctag,home/'runtime'/('open_'+ctag)/'C1Motion')
    else:raise ValueError(op)

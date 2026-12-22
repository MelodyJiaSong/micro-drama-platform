from quest import *
import subprocess as sp
def newfolder(name):
    run=mkdir(here/name)
    for p in (here/'run').iterdir():
        if p.suffix.lower() in ('.mkf','.msg') or p.name.lower()=='word.dat':
            if not (run/p.name).exists():shutil.copyfile(p,run/p.name)
    return run
def capture(name='test',cache='route.json',cap=True,n=-1):
    start=time.time()
    dest=newfolder(name)
    rec=json.loads(Path(cache).read_text('utf8'))
    if n>=0:rec=rec[:n]
    cmds=[]
    for i,(token,keys,d) in enumerate(rec):
        cmds.append(f'K{i}');cmds.extend(keys)
    keys=compress(cmds)+'\n?\nQ\n'
    (dest/'actions.txt').write_text(keys)
    result=sp.run([here/'pal_rec.exe','0',str(int(cap))],input=keys.encode(),cwd=dest,capture_output=True)
    print('replay',name,len(rec),rec[-1][2],result.returncode,result.stdout[:150],result.stderr[-200:],(dest/'frames.dat').stat().st_size if cap else '-',time.time()-start,flush=True)
    print((dest/'events.tsv').read_text().splitlines()[-1])
    if result.returncode:raise SystemExit(1)
    if rec[-1][2]==['END']:assert 'complete' in (dest/'events.tsv').read_text().splitlines()[-1]
    else:
        f,s,x,y,t,c,b=rec[-1][2]
        v=result.stdout.split(b'@')[-1].splitlines()[0].split()
        assert list(map(int,v[:4]+v[6:8]+v[-1:]))==[f,s,x,y,t,c,b]
def logs(dest):
    with (Path(dest)/'events.tsv').open() as f:
        for row in csv.reader(f,delimiter='\t'):
            t,r,s,x,y,k,a,b,c,n=row
            yield SimpleNamespace(t=int(t),r=int(r),s=int(s),x=int(x),y=int(y),k=k,a=int(a),b=int(b),c=int(c),n=int(n))
if __name__=='__main__':
    capture(*sys.argv[1:])

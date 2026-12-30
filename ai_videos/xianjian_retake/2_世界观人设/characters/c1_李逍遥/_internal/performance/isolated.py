"""Re-export from the identical sealed source in its own workspace and compare against an independent opening.""" 
from paired_release import *
def single(n,rev,old,rows,already):
    src=home/'renders'/old/f'k{n}'
    base=home/'runtime'/already
    pr=base/'C1Motion'
    dest=home/'renders'/rev/f'k{n}'
    assert not dest.exists()
    with zipfile.ZipFile(src/'source.zip')as z:
        for x in z.namelist():
            if x.startswith('C1Motion/Assets/'):assert z.read(x)==(base/x).read_bytes(),x
    assert start(rev,['export','-produce','export','-rev',rev,'-ids',str(n),'-width','1920','-movieWidth','1920'],pr)==0
    checklog(rev,n)
    out=base/'_internal/performance/renders'/rev/f'k{n}'
    shutil.copytree(out,dest)
    copy(src/'source.zip',dest/'source.zip')
    for table in ('Composite','White','motion','cameras','transition'):
        fi=table+'.tsv'
        print(fi,sha(src/fi)==sha(dest/fi),flush=True)
    seal(n,rev,rev)
    failures=capture_tag(rev,rows)
    proof(n,rev,rev,f'isolated_{n}_{rev}')
    assert not failures,failures
if __name__=='__main__':single(1010,'life04','life03',{1010:recovery()[1010]},'open_r1010_life03')

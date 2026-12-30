"""One-off release from the checked scene sources. Never attach to another editor."""
from lab import extract_to,seal,home,start,checklog,project
from release import bundle,stage,copy,sha,zipfile,sources
import sys,os,shutil,traceback
def deliver_sealed(base,tag,numbers):
    assert base!=tag
    first=numbers[0]
    def root(n):return home/f'renders/{base}/k{n}/source.zip'
    with zipfile.ZipFile(root(first)) as z: baseline={n:z.read(n) for n in z.namelist() if n.endswith(('.cs','.shader'))}
    assert all(not (home/f'renders/{tag}/k{n}').exists()for n in numbers)
    tmp=extract_to(first,tag,root(first),'make_'+tag)
    for n in numbers[1:]:
        with zipfile.ZipFile(root(n)) as z:
            assert z.testzip()==None
            assert baseline=={k:z.read(k) for k in z.namelist() if k.endswith(('.cs','.shader'))}
            for leaf in z.namelist():
                if leaf.startswith(f'C1Motion/Assets/C1/LibraryC1/k{n}/')or leaf==f'C1Motion/Assets/C1/LibraryC1/k{n}.meta':
                    assert '..' not in leaf and not '\\' in leaf
                    z.extract(leaf,tmp.parent)
    assert start(tag,['export','-produce','export','-rev',tag,'-ids',','.join(map(str,numbers)),'-width','1920','-movieWidth','1920'],tmp)==0
    for n in numbers:
        checklog(tag,n)
        baked=tmp.parent/f'_internal/performance/renders/{tag}/k{n}'
        required=('motion.tsv','transition.tsv','cameras.tsv')+(('contacts.tsv',) if n>=2000 else ())
        if (root(n).parent/'ground.tsv').is_file():required+=('ground.tsv',)
        if (root(n).parent/'limbs.tsv').is_file():required+=('limbs.tsv',)
        for file in required:
            assert (baked/file).read_bytes()==(root(n).parent/file).read_bytes(),(n,file)
        # Never copy trial movies or take materials from another edit.
        dest=home/f'renders/{tag}/k{n}'
        shutil.copytree(baked,dest)
        copy(root(n),dest/'source.zip')
        print(n,'same tested motion, scene and contacts',sha(root(n)),flush=True)
def retest(n,rev,ctag):
    z=seal(n,rev,rev)
    pr=extract_to(n,rev,z,'open_'+ctag)
    assert start(ctag,['check','-rev',ctag,'-ids',str(n),'-proofWidth','1920'],pr)==0
    return pr
if __name__=='__main__':
    mode,tag,base,*nums=sys.argv[1:]
    ids=[int(v)for v in nums]
    if mode=='bake':deliver_sealed(base,tag,ids)
    elif mode=='open':
        for n in ids:
            try:retest(n,tag,base+str(n)+'_'+tag)
            except Exception:traceback.print_exc()
    else:raise ValueError(mode)

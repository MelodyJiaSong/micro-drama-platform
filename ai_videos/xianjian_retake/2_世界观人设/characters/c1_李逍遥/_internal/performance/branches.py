"""Work on a private extraction, retaining the published base scene and all earlier versions."""
from lab import *
def branch(n,master,rev,name,tag):
    assert all(re.fullmatch('[a-zA-Z0-9_-]+',k) for k in (master,rev,name,tag))
    src=home/'renders'/master/f'k{n}'/'source.zip'
    assert src.is_file() and sha(src)==sha(bundle(n,master)/f'k{n}_{master}_Unity.zip'),src
    out=home/'renders'/rev/f'k{n}'
    assert not out.exists() and not bundle(n,rev).exists()
    pr=extract_to(n,master,src,'variant_'+tag)
    result=start(tag,['rebuild','-produce','export','-rev',rev,'-ids',str(n),'-variant',name,'-width','1920','-movieWidth','1440'],pr)
    assert result==0
    checklog(tag,n)
    s=readonly_score(n,pr);assert s['variant']==name,s
    out.parent.mkdir(exist_ok=True,parents=True)
    folder=pr.parent/'_internal/performance/renders'/rev/('k'+str(n))
    shutil.copytree(folder,out)
    sources(n,out/'source.zip',pr)
    p=seal(n,rev,tag,pr)
    assert sha(p)==sha(out/'source.zip')
    print(n,rev,name,sha(p))
if __name__=='__main__':branch(int(sys.argv[1]),*sys.argv[2:])

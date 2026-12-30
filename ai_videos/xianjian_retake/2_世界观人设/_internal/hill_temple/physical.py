"""依次构建一期空景、开档、实测与细节层。失败不继续登记。"""
from proof_sets import *
def build(k):
    ver=version(k);path=stage(k)
    if not master(k).exists():run('principals.py',[k,ver],ver+'_'+k+'_build',3)
    todo=[('walkcheck','walk'),('optics','lenses')]
    for tool,end in todo:
        dest=path/f'{k}_{end}.json'
        if not dest.exists():run(tool+'.py',[ver+'/'+k+'.blend',k,ver],ver+'_'+k+'_'+end,3)
        assert load(dest)['project']==sha(master(k))and not load(dest)['issues'],str(dest)
    if k=='temple':run('openings.py',[],ver+'_threshold',3)
if __name__=='__main__':
    k=sys.argv[1]
    build(k)
    if 'levels'in sys.argv[2:]:levels(k)

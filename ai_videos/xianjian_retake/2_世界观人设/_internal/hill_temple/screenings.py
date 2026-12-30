"""从母工程依次渲染。只保留与每一份母工程哈希一致的结果。"""
from test_builds import *
from backlot import film
import hashlib
def sha(file):
    with file.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def render(name,k,src,folder,shots,width,samples):
    part=HERE/folder
    part.mkdir(parents=True,exist_ok=True)
    tag=part/(k+'.json');file=HERE/src/(k+'.blend')
    current={'source':sha(file),'cameraNames':shots,'width':width,'samples':samples}
    if tag.exists():
        assert current==load(tag),'渲染参数已变更，请另建目录'
    else:dump(tag,current)
    missing=[q for q in shots if not(part/(q+'.png')).is_file()]
    if missing:run('press.py',[src+'/'+k+'.blend',folder,width,samples,*missing],src+'_'+k+'_'+name,4)
    from PIL import Image
    summary={}
    for q in shots:
        f=part/(q+'.png')
        with Image.open(f) as img:
            assert img.width==width and img.height==round(width*9/16)
            img.verify()
        summary[q]={'file':f.relative_to(REPO).as_posix(),'sha256':sha(f)}
    dump(part/(k+'_done.json'),summary)
if __name__=='__main__':
    version=sys.argv[1]
    todo=sys.argv[2:] or ['views','shots','story']
    for task in todo:
        for k in ['temple','hill']:
            from edition import version as version_for
            if version_for(k,version)!=version:continue
            if task=='views':
                shots=[card+'_'+angle for card in TITLES if SITES[card]==k for angle in ANG]
                render(task,k,version,version+'/scout',shots,1920,36)
            if task=='shots':
                shots=[d['shot']for d in film().values()if d['instance']==k]
                render(task,k,version,version+'/projection',shots,1280,24)
            if task=='story':
                keys=('temple_topology gate_cross broken_wood well_side southern_bend structure rear east_cut altar_detail lateral_walk ceramics' if k=='temple'else 'hill_topology town_edge slope_sign branch_high herb_violet herb_vermilion')
                render(task,k,version,version+'/details',keys.split(),1440,28)


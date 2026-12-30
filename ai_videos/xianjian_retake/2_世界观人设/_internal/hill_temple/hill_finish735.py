"""以选定的材质母工程重建山径交接证据和配对落点，不复用旧工程渲染结果。"""
import os,sys,shutil
os.environ['XJ_HILL_M11_730']='1'
from proof_sets import *
from pathlib import Path
from PIL import Image
from datetime import datetime
D=HERE/'m11'
ORIG=HERE/'m09'
PROTOTYPE=HERE/'evidence/resume730/pre_surface'
def samecopy(src,dst):
    if not dst.is_file():
        dst.parent.mkdir(parents=True,exist_ok=True)
        with src.open('rb') as fi,dst.open('xb') as fo:
            shutil.copyfileobj(fi,fo)
    assert sha(src)==sha(dst)
def fresh(path,obj):
    if not path.exists():dump(path,obj)
    assert load(path)==obj
def start(trial):
    assert master('hill')==D/'hill.blend' and REV=='m11'
    assert trial.isascii() and trial.isalnum()
    src=WORK/'moist735'/trial
    x=load(src/'surface.json')
    assert x['source']==sha(ORIG/'hill.blend') and x['project']==sha(src/'hill.blend') and x['script']==sha(HERE/'surface735.py')
    before=load(ORIG/'plants.json')
    assert before['project']==x['source']and before['script']==sha(HERE/'botanical_repair.py')
    assert x['plants']=={k:z['after']for k,z in before['plants'].items()}
    t=load(ORIG/'hill_layout.json')
    diff=set(x['materials'])-set(t['hill']['materials'])
    print('独立材质',sorted(diff),flush=True)
    assert len(diff)==4 and all('叶脉'in p for p in diff)
    for key in ('hill.blend','surface.json'):samecopy(src/key,D/key)
    # 按开档工具的 before/after 结构交付两次真实三角面测量，保留各次来源。
    fresh(D/'plants.json',dict(project=x['project'],source=x['source'],script=x['script'],
      beforeFile={'path':'m09/plants.json','sha256':sha(ORIG/'plants.json')},
      afterFile={'path':'m11/surface.json','sha256':sha(D/'surface.json')},
      plants={k:{'before':before['plants'][k]['after'],'after':v}for k,v in x['plants'].items()}))
    for part in ('included','anchors','cues'):
        name='hill_'+part+'.json'
        samecopy(ORIG/name,D/name)
    t['hill']['materials']=sorted(x['materials'])
    fresh(D/'hill_layout.json',t)
    return x
def process():
    assert REV=='m11'and stage('hill')==D
    trial,*modes=sys.argv[1:]
    x=start(trial)
    if 'shape' in modes:
        if not(D/'hill_walk.json').exists():run('walkcheck.py',['m11/hill.blend','hill','m11'],'resume730/m11_hill_walk',3)
        walk=load(D/'hill_walk.json')
        assert walk['project']==x['project']and not walk['issues']and walk['layout']==sha(D/'hill_layout.json')
        assert walk['hill']==load(ORIG/'hill_walk.json')['hill']
        if not(D/'hill_lenses.json').exists():run('site_lenses.py',['hill','m11'],'resume730/m11_hill_lenses_b',3)
        lens=load(D/'hill_lenses.json')
        assert lens['project']==x['project']and not lens['issues'] and lens['scouts']==load(ORIG/'hill_lenses.json')['scouts']
        assert lens['plants']==x['plants']
        print('帧、镜头、走格、通行和阻挡均与 m09 完全一致。',flush=True)
    if 'static' in modes:
        if not (D/'clearance/hill.json').exists():run('measure_set.py',['hill'],'resume730/m11_hill_static',3)
        m=load(D/'clearance/hill.json')
        assert not m['issues']and not m['limit'] and m['project']==x['project']
        assert m['access']==load(ORIG/'clearance/hill.json')['access']
        if not (D/'clearance/hill_map.json').exists():
            import rangemap
            rangemap.project('hill')
    if 'levels' in modes:
        if not(D/'levels/hill/checked.json').is_file():levels('hill')
        z=load(D/'levels/hill/checked.json')
        assert z['project']==x['project']and not z['errors']
        a=load(D/'hill_verified.json')
        assert not a['problems'] and not a['unpacked']
        old=load(ORIG/'hill_verified.json')
        assert all(a[k]==old[k]for k in ['anchors','cameras','textures','lighting'])
        print('完成独立开档、贴图和三档简化。',flush=True)
    if 'join'in modes:
        assert (PROTOTYPE/'joined.json').exists()
        if not (D/'joined.json').exists():assemble()
        old=load(PROTOTYPE/'joined.json');p=load(D/'joined.json')
        old['instances']['hill']=x['project']
        assert old==p
    if 'render'in modes:
        import camera_tests
        camera_tests.one('hill')
    if 'compare'in modes:
        from dossier import home_file,figures,locked,camera_light,metrics
        from handoff import make
        locked('hill')
        camera_light('hill')
        checks={}
        for vect in ['scout/hill_'+a for a in ('side','front','reverse','wide','plan')]+['details/herb_violet','details/herb_vermilion','alternate/hill','panorama/hill']:
            path=vect+'.png'
            q={}
            for root in [HERE/'m07',ORIG,D]:
                q[root.name]=metrics(root/path)
            checks[vect]=q
        def y(path,box):
            with Image.open(path)as im:a=np.asarray(im.convert('RGB'),np.float64)
            l,u,r,b=box
            v=a[u:b,l:r]@np.array([.2126,.7152,.0722])
            rgb=a[u:b,l:r].mean((0,1)).round(2).tolist()
            return dict(path=path.relative_to(REPO).as_posix(),sha256=sha(path),bounds=box,mean=rgb,
              luma=np.percentile(v,[1,10,50,90,99]).round(3).tolist(),n=int(v.size))
        sample=[y(home_file('hill','side'),[719,663,1053,754])]
        sample+=[y(HERE/k/'scout/hill_side.png',[1018,702,1286,864])for k in ['m07','m09','m11']]
        print('路面亮度分位数',*[q['luma']for q in sample],flush=True)
        fresh(D/'山径画面差值.json',dict(samples=sample,description='写实图与工程按可见的主体路面分别取样。解码为 8 位 sRGB，再按亮度权重 0.2126、0.7152、0.0722 取第 1、10、50、90、99 百分位。右边和下边不包含。画面视点不同，不作物理反射率或合格线。',measurements=checks))
        make('hill')
if __name__=='__main__':process()

"""逐张校验送审照片并生成审查用缩略对比。原图和试拍只读，不替审查者记录已阅。"""
from inspect_angles import grid
from pathlib import Path
import json,hashlib,sys
from PIL import Image
here=Path(__file__).resolve().parent
def digest(p):
    h=hashlib.sha256()
    with open(p,'rb')as f:
        for it in iter(lambda:f.read(1<<20),b''):h.update(it)
    return h.hexdigest()
def read(p):return json.loads(Path(p).read_bytes())
def run(folder,label):
    d=here/'review'/folder
    assert d.resolve().parent==here/'review'
    t=read(d/'journal.json')
    assert t['baseline']==digest(d/'baseline.md')
    f=here/'kits/v2'/(label+'.json')
    v=read(f);assert v['space']==t['identity']
    results={}
    def visit(a):
        if isinstance(a,dict) and 'path'in a and 'sha256'in a:
            p=Path(a['path']);results[p.as_posix()]=dict(exists=p.is_file(),bytes=p.stat().st_size if p.is_file() else 0,sha=digest(p)if p.is_file()else None,listed=a['sha256'])
            if p.is_file() and p.suffix in ('.jpg','.png'):
                with Image.open(p)as im:
                    results[p.as_posix()].update(width=im.width,height=im.height);im.verify()
        elif isinstance(a,(list,dict)):
            for x in (a.values()if type(a)==dict else a):visit(x)
    visit(v)
    with (d/'checked_materials.json').open('x',encoding='utf8')as w:json.dump(results,w,ensure_ascii=False,indent=1)
    print(folder,len(results),'偏差',[k for k,r in results.items()if r['sha']!=r['listed']],flush=True)
    for c,row in v['cameras'].items():
        photos=[]
        for a in row['views']:
            for j,k in enumerate(['views','comparisons']):
                p=Path(row[k][a]['path']);photos.append((p,c+' · '+a+' · '+('原图 '+p.parent.parent.name if not j else '试拍')))
        grid(d,photos,2,'views_'+c,730)
    items=[(Path(r['path']),k)for k,r in v['details'].items()]
    for i in range(0,len(items),8):grid(d,items[i:i+8],2,'details_'+str(i//8),702)
if __name__=='__main__':
    for spec in sys.argv[1:]:run(*spec.split(':'))

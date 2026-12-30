"""旧墓同机位显示值复测。采用已冻结证据中的框，分开记录工程与定装的石碑参照。"""
import sys,json,hashlib
from pathlib import Path
from PIL import Image
import numpy as np
base=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_bytes())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def measure(p,rois,ell=False):
    with Image.open(p)as im:
        z=np.asarray(im.convert('RGB'),dtype=float)
    res={}
    for region,box in rois.items():
        if ell:
            x,y,w,h=box
            a,b=np.ogrid[:z.shape[0],:z.shape[1]]
            arr=z[((b-x)/w)**2+((a-y)/h)**2<=1]
        else:
            x,y,x1,y1=box;arr=z[y:y1,x:x1].reshape(-1,3)
        y=arr@np.array([.2126,.7152,.0722])
        res[region]=dict(范围=box,n=len(arr),代表色=np.median(arr,axis=0).round(2).tolist(),明暗分位=np.round(np.percentile(y,[10,50,90]),2).tolist(),绿减红=float(np.median(arr[:,1]-arr[:,0])))
    k='石面'if '石面'in res else'左邻新冢'
    return dict(原图=p.relative_to(base).as_posix(),图像摘要=digest(p),取样=res,明暗差=round(res['旧冢']['明暗分位'][1]-res[k]['明暗分位'][1],2))
def verify(ver):
    out={}
    for name,card,review in [('tomb','tomb','tomb04'),('tomb_after','funeral_tomb','buried04')]:
        c=base/'review'/review
        report=next(c.rglob('tone.json'));roi=read(report)['records']
        control=next(c.rglob('control_readings.json'));mask=read(control)['records']
        row={'框来自':[digest(report),digest(control)]}
        out[name]=row
        for tag,suf in [('正向','front'),('侧向','side')]+([('俯视布局','plan')]if name=='tomb_after'else[]):
            row[tag]={}
            for code,pts in [('定装','views'),('marsh09','comparisons'),(ver,'comparisons')]:
                p=base/'photos/hd08'/card/(suf+'.png')if code=='定装'else base/code/('renders_'+name+'_1152')/(card+'_'+suf+'.jpg')
                if not p.exists()or not (code=='定装'or p.with_suffix('.json').exists()):continue
                if code!='定装':
                    sig=read(p.with_suffix('.json'))
                    assert sig['image']==digest(p)and sig['project']==read(base/code/(name+'_scout.json'))['project']
                if suf=='plan':
                    masks={k:v['ellipse'] for k,v in mask[pts][tag].items() if 'ellipse'in v}
                else:
                    masks={k:v['rect']for k,v in roi[tag][pts]['local'].items()if k in ['旧冢','石面']}
                r=measure(p,masks,suf=='plan')
                row[tag][code]=r
            print(name,tag,[(v,q['明暗差'],q['取样']['旧冢']['绿减红'])for v,q in row[tag].items()],flush=True)
    return out
if __name__=='__main__':
    ver=sys.argv[1];data=verify(ver)
    if '--archive'in sys.argv:
        assert all(ver in v for q in data.values()for k,v in q.items()if k!='框来自')
        doc=dict(说明='原框中 RGB 显示值加权的第 10、50、90 百分位。明暗差取旧墓相对碑石或俯视左邻新土的中位值之差。投影和光照各异，仅比较方向。',实测=data)
        p=base/'reconciliation'/(ver+'_readings.json')
        if p.exists():assert read(p)==doc
        else:p.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

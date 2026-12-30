"""按首轮审查标出的像素窗口复测主干横带。输入读取原图；不改动图像。"""
import sys,hashlib,json
from pathlib import Path
from PIL import Image
import numpy as np
base=Path(__file__).resolve().parent
def rd(p):return json.loads(p.read_bytes())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def take(ver,k,cam,curves):
    p=base/ver/('renders_'+k+'_1152')/(cam+'_wide.jpg')
    if not p.is_file() or not p.with_suffix('.json').is_file():return
    provenance=rd(p.with_suffix('.json'))
    assert provenance['project']==rd(base/ver/(k+'_scout.json'))['project'] and provenance['image']==digest(p)
    a=np.asarray(Image.open(p))@np.asarray([.2126,.7152,.0722])
    assert a.shape==(648,1152)
    out=dict(原件=provenance['image'],工程=provenance['project'])
    for key in ('leftBark','centerBark'):
        t=curves[key]
        r=t['radius'];y0={};coords={}
        for x,y,expected in t['rows']:
            val=float(np.median(a[y,x-r:x+r+1]))
            if ver=='marsh11':assert abs(val-expected)<.0052
            y0[y]=round(val,2);coords[y]=x
        jumps={y:round(y0[y+2]-y0[y-2],2)for y in y0 if y+2 in y0 and y-2 in y0}
        marks=[]
        for val,x,y in t['strongest']:
            if val>10 and y in jumps:
                marks.append([x,y,jumps[y],round(val,2)])
        out[key]=dict(旧标记处的横向亮度跃变=marks,强度峰值=max(jumps.values()),大于十三的行数=sum(v>13 for v in jumps.values()))
    return out

def examine(ver):
    obj={'读数':'按原审查标记各行中线与原半径，原尺寸 sRGB 亮度中位数。测 y+2 与 y-2 的差，按 x、y、本版差、原差排列。'}
    for k,cam,trial in [('tomb','tomb','tomb05'),('tomb_after','funeral_tomb','buried05')]:
        inp=base/'review'/trial/'image_readings.json';views=rd(inp)['views']['广角空间总览']
        a=take('marsh11',k,cam,views)
        b=take(ver,k,cam,views)
        if not b:continue
        obj[k]={'原读数':digest(inp),'原版':a,'本版':b}
        print(k,[(key,a[key]['大于十三的行数'],b[key]['大于十三的行数'],b[key]['旧标记处的横向亮度跃变'][-3:]) for key in ['leftBark','centerBark']],flush=True)
    return obj
if __name__=='__main__':
    ver=sys.argv[1]
    doc=examine(ver)
    if '--archive'in sys.argv:
        assert len(doc)==3
        p=base/'reconciliation'/(ver+'_bark.json')
        if p.exists():assert rd(p)==doc
        else:p.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf8')

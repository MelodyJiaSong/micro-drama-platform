from basis import *
sys.path.insert(0,str(e.parent))
from replay import run,walk,save
walk.w=e
before=sha(save)
for k,q in [('east17',['33333']*8+['0000','0000','3333']),('east20',['000']+['33333']*6+['000','000','3333']),('southfar',['0'*16,'3'*8,'0'*12,'0'*10,'0'*10,'0'*6,'0000','0000','0000','0000','0000','0000','0000','0000']),('southleft',['0'*16,'3'*8,'0'*12,'111111','0000','111111','0000','111111'])]:
    if not (e/'game'/k/'walk.json').exists():run(k,q)
assert before==sha(save)
s=rd(e/'yuhang.json')
print({k:v for k,v in s['meta'].items()if '院' in k or '巷'in k or '口'in k or '前'in k})
for n in ['逍 · 老青石1','逍 · 井石5','逍 · 井水','逍 · 湿布3C525B','逍 · 苔衣0','逍 · 柜Z','逍 · 客舍 · 西舍杉板2Z']:
    print(n,str(s['materials'].get(n))[:325])
print('sweep',str({k:v for k,v in rd(b/'yuhang_sweep729.json')['components'].items()if '西舍' in k})[:490])
print('photo729',str(rd(b/'photo729.json'))[:510])
for p in sorted((b/'inspection').glob('*_yuhang')):
    if p.name.startswith(('court_','streets_')):print(p.name,[k.name for k in p.glob('*.jpg')])
print('receipt',str(rd(b/'inspection/streets_yuhang/south.json'))[:350])
print('plan',str(rd(b/'inspection/plans_yuhang/inn_plan.receipt.json'))[:320])

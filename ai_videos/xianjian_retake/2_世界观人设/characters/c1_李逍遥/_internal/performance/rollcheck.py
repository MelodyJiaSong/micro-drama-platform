"""Only revisit packages whose photographed material changed after their export report."""
from recap import film_index,stage,progress,home,sha
from audit_shelf import latest
from gates import run
from pathlib import Path
from PIL import Image
import json,re,sys,datetime,hashlib
def visit(n,do=False):
    o=latest(n)
    approval=progress.verified(n,o)
    if not approval or approval[1]!='通过' or not approval[4]:
        print(n,'待整组签收')
        return
    t=stage(n);q=t/'_internal/检查'/o.name
    ledger=q/'导出检查.md'
    previous=ledger.read_text('utf8')
    photos=sorted(progress.present(n))
    count=re.search(r'检查当时 (\d+) 张带回执',previous)
    changed=not count or int(count[1])!=len(photos)
    if changed:
        print(n,'图组更新',count[1]if count else '初次','→',len(photos),flush=True)
        if not do:return
        film_index(n,o)
        assert progress.mark(n,o)==('通过',)*3
        run(n,True,o.name)
    assert progress.mark(n,o)==('通过',)*3
    assert f'检查当时 {len(photos)} 张带回执' in ledger.read_text('utf8')
    if not do:return
    group=t/'cinema/图组.md'
    text=group.read_text('utf-8-sig')
    assert '## 已核选图' in text
    picks=set(approval[4]);chosen=text.split('## 旧版及未入选记录')[0]
    assert picks.issubset(set(photos))
    for x in photos:
        with Image.open(x) as im:im.load();assert im.format=='PNG'
        d=sha(x)
        assert d in text and (d in chosen)==(x in picks),x
    print(n,'实存解码和入选摘要通过',len(photos),len(picks),flush=True)
if __name__=='__main__':
    for n in (list(map(int,sys.argv[2:]))or [*range(1001,1018),*range(2001,2030)]):
        visit(n,sys.argv[1]=='verify')

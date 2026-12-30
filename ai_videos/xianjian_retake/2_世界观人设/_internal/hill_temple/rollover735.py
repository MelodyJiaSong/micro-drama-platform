"""收齐编号后按 m08 独立原报告逐项确认沿用范围，给三份同版复审单限定栏目。"""
from pathlib import Path
import sys, json
from acceptance import review_rows,SCOPES,TARGETS,WEIGHTS,CRITERIA,inherited
from assignment import authorize_scope, unique, once
from district import HERE,ROOT,REV,load,sha
OLD={'hill':'h08_v2_hill','temple':'h08_v2_court','shrine_hall':'h08_743_hall'}
NEW={'hill':'h11_743_hill','temple':'h11_743_court','shrine_hall':'h11_743_hall'}
def write_once(f,lines):
    text='\n'.join(lines)+'\n'
    if f.is_file():
        assert f.read_text('utf8')==text
    else:
        with f.open('x',encoding='utf8',newline='\n')as out:out.write(text)
def assign(keep,notes,actions):
    assert REV=='m11'and ROOT==HERE/'m11'
    rows=[r for r in review_rows()if r[1]=='m08']
    assert len(rows)==len(OLD)==3 and {r[2]for r in rows}==set(OLD.values())
    assert {q for c in TARGETS.values() for q in c}==set(SCOPES)
    record=ROOT/'两版依赖实测.json'
    digest=sha(record)
    assert digest=='3d408b7d52daa0c65052100155b523dee1e4b7263efe6fe491dbc5b0acc76406'
    delta=load(record)
    for k in TARGETS:
        assert delta[k]['body']['sameStations']
    assert delta['hill']['walk']['unchanged'] and delta['shrine_hall']['walk']['unchanged']
    assert not delta['temple']['walk']['unchanged'] and not delta['temple']['body']['accessChanged']
    assert delta['temple']['transition']['doorSame']and not delta['temple']['transition']['windowsSame']
    assert set(keep)==set(SCOPES)
    out=['# 原判据与依赖核对','',
     '上一版为 m08，交付候选为 m11。表内只列对照旧报告后有充分原始通过证据且检查依据未改变的栏目。未通过、缺证及受影响项全部重查。新判定由本人签收。','',
     '| 范围 | 分项 | 版本 | 原独立审查人 | 沿用理由 | 相对组内路径 | SHA-256 |','|---|---|---|---|---|---|---|']
    reopened=['','## 增量范围','','| 范围 | 已通过并保留 | 复查 | 重开及连带依据 |','|---|---|---|---|']
    tasks={}
    for time,ver,name,k,verdict,task,marks,group in rows:
        assert name==OLD[k] and task['phase']=='首审'
        assert verdict=='PASS'or name in actions
        p=unique(NEW[k]);origin=load(p/'start.json')
        assert origin['area']==k and origin['version']==REV
        assert (p/'sealed.json').is_file()
        check={}
        for q in TARGETS[k]:
            held=keep[q]
            for n,reason in sorted(held.items()):
                assert marks[q,n][0]=='通过'and len(reason)>12 and '|'not in reason
                assert n not in [7,8]
                out.append(f'| {q} | {n} | {ver} | {name} | {reason} | m11/两版依赖实测.json | {digest} |')
            active=sorted(set(range(1,9))-set(held))
            assert all(marks[q,n][0]=='通过'or n in active for n in range(1,9))
            check[q]=active
            labels=lambda ns:'、'.join(map(str,sorted(ns))) or '无'
            reopened.append(f'| {q} | {labels(held)} | {labels(active)} | {notes[q]} |')
        existing=p/'scope.json'
        if existing.exists():assert load(existing)['check']==check,(existing,check)
        tasks[k]=check
    assert all(len(a)>25 and '\n'not in a for a in actions.values())
    assert all((q,n)in {m for rec in rows for m in rec[6]} for q in keep for n in keep[q])
    assert sum(len(g)for g in keep.values())+sum(len(ns)for task in tasks.values()for ns in task.values())==40
    out+=reopened+['','量测见两版依赖实测及山径画面差值。外坪与正殿共享一份母工程，窗面与灯光、下载件、两侧相邻关系均在连带核验范围内。']
    write_once(ROOT/'复核沿用.md',out)
    once(ROOT/'落实记录.json',actions)
    for k,check in tasks.items():
        authorize_scope(NEW[k],k,'增量复审',check)
        for q in TARGETS[k]:
            for n in range(1,9):assert inherited(q,n,'m08',OLD[k])==(n in keep[q])
    print('本版沿用与复核',json.dumps(tasks,ensure_ascii=False),flush=True)
def inspect():
    for _t,v,name,k,status,task,marks,files in review_rows():
        print(name,v,k,status)
        for (q,n),entry in marks.items():
            print(q,n,entry[0],entry[2])
if __name__=='__main__':inspect()

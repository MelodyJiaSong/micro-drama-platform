"""Verify source and review bindings. Return 1 for open findings, 2 for incomplete evidence."""
from __future__ import annotations

from pathlib import Path
import json
import sys
if __package__:
    from .scan import sha
else:
    from scan import sha

ROOT=Path(__file__).resolve().parent.parents[5]


def require(value: object, reason: str) -> None:
    if not value:
        raise ValueError(reason)


def check_rows(rows: list[dict], source: list[dict], shots: set[str]) -> list[str]:
    seen=set()
    issues=[]
    parts=set()
    for row in rows:
        key=row['id']
        require(key and key not in seen,'重复编号')
        seen.add(key)
        require(row['state'] in ('偏差','待核','保留','改编'),f'{key} 未裁决')
        require(all(row[k].strip() for k in ('source','screen','decision','owner','title')),f'{key} 缺少证据或取舍')
        require(row['shots'] and set(row['shots'])<=shots and row['show'] in row['shots'],f'{key} 镜头失效')
        require(0<=row['from']<=row['at']<row['to']<=source[-1]['end'],f'{key} 片段越界')
        require(any(i in row['parts'] and s['t']<=row['at']<s['end'] for i,s in enumerate(source,1)),f'{key} 实机定位失效')
        parts.update(row['parts'])
        if row['state'] in ('偏差','待核'):
            issues.append(f"{row['state']} · {row['title']}")
    require(parts==set(range(1,len(source)+1)), '有未对照的实机片段或片段编号不合法')
    return issues


def verify(path: Path) -> list[str]:
    path=path.resolve()
    data=json.loads(path.read_bytes())
    nav_path=Path(__file__).resolve().parents[4]/'2_世界观人设/_internal/review_navigation.json'
    nav=json.loads(nav_path.read_bytes())
    bindings=[r for r in nav.get('fidelity',[]) if (ROOT/r['path']).resolve()==path]
    require(len(bindings)==1 and sha(path)==bindings[0]['digest'],'报告未登记或与已登记版本不符')
    for directory,folder in [('sourceReels','game'),('scenePreviews','preview')]:
        require(any(x['path']==data[folder] for x in nav[directory]),'审看导航缺少当前版本')
    require(len(data['reviews'])==2,'必须保留分阶段的独立观察')
    require(data['frames']==sum(c['frames'] for c in data['parts']),'原帧数量不符')
    require(data['evidence'] and data['reviews'] and data['frames']>0,'未做扫描或独立审查')
    for name,digest in data['evidence'].items():
        p=(ROOT/name).resolve()
        require(p.is_relative_to(ROOT) and sha(p)==digest,f'证据已改变，重新核对 {name}')
    for name in (data['game'], data['preview']):
        require(name+'/preview.json' in data['evidence'],'缺少原始清单')
    for q in data['reviews']:
        require(q['path'] in data['evidence'] and q['text']==(ROOT/q['path']).read_text('utf-8').strip(),'审查记录有变')
    require([r['stage'] for r in data['reviews']]==['source','compare'],'缺少两阶段独立记录')
    require(data['rows']==json.loads((path.parent/'notes.json').read_bytes()),'清单已变')
    issues=check_rows(data['rows'],data['parts'],set(data['shots']))
    for finding in data['alerts']:
        require(any(r['id']==finding and r['state'] in ('偏差','待核') for r in data['rows']),f'{finding} 自动检出与裁决矛盾')
    return issues


if __name__=='__main__':
    try:
        issues=verify(Path(sys.argv[1]))
    except (ValueError, KeyError, IndexError, OSError, TypeError) as error:
        print('未完成',error)
        sys.exit(2)
    print(f'证据核对完成，{len(issues)} 项未解决',*issues,sep='\n')
    sys.exit(int(bool(issues)))

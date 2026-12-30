"""Project independent inspections onto matching revisions only. No automatic grading."""
import json
from pathlib import Path
import re

REPORTS=Path(__file__).resolve().parent/'review'
CRITERIA=[
    ('依据',20),('空间',20),('陈设',10),('材质光影',15),
    ('美术',15),('拍摄',10),('资料',5),('工程页面',5)
]
STATES={'通过','待审','证据不足','未通过'}


def scopes(item,page):
    graph=item['spaces']
    site=graph['site']
    instance=graph['instance']
    nodes=graph['nodes']
    rows={}
    for key,n in nodes.items():
        target=page if key==site else page+'&instance='+instance
        if key not in (site,instance):target+='&space='+key
        label=n['title'] if key!=instance else '整场实例'
        rows[key]=(n['collections'][0].split(' · ')[0]+' · '+label,target)
        for ident,state in n['states'].items():
            if ident!='normal' and state['from']==key:
                rows[key+'@'+ident]=(label+' · '+state['title'],target+'&state='+ident)
    return rows


def assess(item,folder=REPORTS):
    """An incremental review may supersede a named subset. A new dependency set gets no old sign-off."""
    spec=item['layout']['structure']
    rooms=list(scopes(item,''))
    rows={k:['待审']*len(CRITERIA) for k in rooms}
    complete=False
    current=[]
    for path in sorted((folder/spec['instance']).glob('*.json')):
        report=json.loads(path.read_text('utf-8'))
        if report.get('evidence')!=item['evidence']:
            continue
        if (report.get('instance')!=spec['instance'] or report.get('version')!=item['version']
            or report.get('independent') is not True or not report.get('reviewer') or not report.get('date')):
            raise ValueError(f'Unbound independent report {path}')
        stage=report.get('stage')
        if stage=='final':
            if not current or not report.get('basis') or report.get('decision') not in STATES:
                raise ValueError(f'Invalid final review {path}')
            complete=report['decision']=='通过'
            if complete and any(v!='通过' for row in rows.values() for v in row):
                raise ValueError(f'Open items prevent final sign-off {path}')
        elif stage in ('initial','recheck'):
            full=stage=='initial'
            areas=report['areas']
            if (full and (current or set(areas)!=set(rooms))) or (not full and not current):
                raise ValueError(f'Invalid review order/coverage {path}')
            complete=False
            for area,record in areas.items():
                if area not in rows or not record.get('basis') or not record.get('checks'):
                    raise ValueError(f'No inspection basis for {area} in {path}')
                if full and set(record['checks'])!=set('12345678'):
                    raise ValueError(f'Missing checks for {area} in {path}')
                for number,check in record['checks'].items():
                    if not re.fullmatch('[1-8]',number) or check.get('state') not in STATES or not check.get('note'):
                        raise ValueError(f'Invalid decision for {area}/{number} in {path}')
                    if check['state'] in ('证据不足','未通过') and not check.get('retest'):
                        raise ValueError(f'Missing retest method for {area}/{number} in {path}')
                    rows[area][int(number)-1]=check['state']
        else:
            raise ValueError(f'Unknown stage {path}')
        current.append(path.stem)
    if not current:return None
    count=sum(all(v=='通过' for v in row) for row in rows.values())
    score=sum(w for row in rows.values() for v,(_,w) in zip(row,CRITERIA) if v=='通过')/len(rooms)
    n=len(rows)
    progress='独立整体终审通过' if complete else ('待独立整体终审' if count==n else '独立复核中')
    label=f'{progress} · {count}/{n} 个范围八项均通过 · 分项进度 {round(score,1):g}%。具体剧集另行验收。'
    return dict(label=label,checks=rows,rounds=current,complete=complete,weighted=round(score,2))


def table(item,page):
    status=item.get('assessment')
    rows=scopes(item,page)
    checks=(status or {}).get('checks',{})
    lines=['','| 审查范围 | '+' | '.join(k for k,_ in CRITERIA)+' |','|---|'+'---|'*len(CRITERIA)]
    for key,(name,url) in rows.items():
        states=checks.get(key,['待审']*len(CRITERIA))
        lines.append(f'| [{name}]({url}) | '+' | '.join(states)+' |')
    if not status:
        lines.extend(['','本版尚无匹配的独立审查记录。表内链接通往对应空间，判据和权重见制作与验收指南。'])
    return lines

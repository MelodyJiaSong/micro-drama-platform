"""Record an actual returned review against the immutable pack it opened. Never sign on behalf of the reviewer."""
import datetime as dt,re
from dossier import *
audit=repo/'.audit/adhoc_agents/2026-12-29/c1-motion-review-20261229-103621'
events=audit/'events.jsonl'
def fhash(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def log(worker,n,rev,round_,outcome,note,issue='',severity='major'):
    r=home/'reviews'/worker
    report=r/'output.md';copy=audit/'spawns'/worker/'output.md'
    assert report.read_bytes()==copy.read_bytes()
    txt=report.read_text('utf-8-sig')
    unit=f'c1_k{n}_{rev}_r{round_}'
    assert unit in txt and worker in txt and re.search(r'(?m)^status:\s*complete\b',txt),(worker,unit)
    p=bundle(n,rev)
    digest=fhash(p/'SHA256SUMS')
    assert digest in txt or any(digest in x.read_text('utf-8-sig') for x in r.rglob('*.md')),digest
    obs=next(x for base in (r/f'k{n}_{rev}',r/f'k{n}',r) if (x:=base/'冻结.md').exists())
    frozen=fhash(obs)
    rows=[json.loads(t) for t in events.read_text('utf-8-sig').splitlines() if t.strip()]
    assert any(t['work_unit_id']==unit and t['type']=='validation.started' for t in rows)
    assert outcome in ('pass','issue')
    entry=dict(ts=dt.datetime.now(dt.timezone.utc).isoformat(),task_id=audit.name,work_unit_id=unit,worker_id=worker,level='character-performance',type='validation.pass' if outcome=='pass' else 'validation.issue.raised',description=note,evidence_sha256=fhash(report),scope='Unity 替身预演，正式电影、Web 与用户批准另计',frozen_sha256=frozen,manifest_sha256=digest)
    if outcome=='issue':entry.update(issue_id=issue,severity=severity)
    if not any(t['type']==entry['type'] and t['work_unit_id']==unit and t.get('issue_id','')==issue for t in rows):
        with events.open('a',encoding='utf8') as f:f.write(json.dumps(entry,ensure_ascii=False)+'\n')
    d=stage(n)
    page=d/'独立复审.md'
    s=page.read_text('utf-8-sig').rstrip() if page.exists() else '# '+facts[n-1001][2]+' · 独立复审\n\n每一轮由独立上下文先自行操作原版，再冻结事件和盲区，最后打开指定的 Unity 包。正式电影美术、Web 归档和用户确认各自审核。替身通过轮次只用于动作与效果测试。'
    if unit not in s:
        tag='本轮替身通过' if outcome=='pass' else '退回'
        lines=[f'## {rev} · {tag}',f'{worker} · {unit}',note,
               '　'.join((link(d,obs,'原作观察冻结'),link(d,report,'审查全文'),link(d,p/'说明.md','被审包'),link(d,p/'SHA256SUMS','被审版本'))),
               f'冻结 SHA-256 {frozen}。报告 SHA-256 {fhash(report)}。资产清单 SHA-256 {digest}。']
        doc(page,s+'\n\n'+'\n\n'.join(lines))
    for page_ in (pathmd(n),d/'版本记录.md'):
        txt=page_.read_text('utf-8-sig').rstrip()
        if '(独立复审.md)' not in txt:doc(page_,txt+'\n\n[逐轮独立结论、冻结原件与指纹](独立复审.md)')
    print(worker,unit,outcome,fhash(report)[:14],digest[:14])
def first():
    log('two_blades_r1',1001,'v06',1,'pass','单靶动作、两次六柄和目标回震通过本轮，重开、分层、机位、改参复位与视频均已实际检查。两张图各差一个像素。本轮为 v06 首次独立通过，未达到连续三轮。')
    log('two_blades_r1',1002,'w02',1,'issue','升剑、落阵、两靶间距和工程复用通过，U144 只有轻微让肩，缺少原作同一拍的两敌闪白。w02 的原作还原与完整效果退回，连续通过清零。','B1')
    p=pathmd(1001)
    doc(p,p.read_text('utf8').replace('现版待独立重审','v06 单靶替身首轮独立复审通过').rstrip())
if __name__=='__main__':first()

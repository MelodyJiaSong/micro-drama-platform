"""Index actual returned decisions. No inferred signature, no pass event for an unfinished assignment."""
from recap import doc,stage,sha,home,link
import re,json,sys,datetime as dt
from pathlib import Path
audit=next(b for b in home.parents if (b/'AGENTS.md').is_file() and (b/'Pal98').is_dir())/'.audit/adhoc_agents/2026-12-29/c1-motion-review-20261229-103621'
def text(p):return p.read_text('utf-8-sig')
def secure_evidence(out):
    """Keep embedded views and original measurement tables with their signed copies."""
    from urllib.parse import unquote
    folder=out.parent
    original=folder.parents[2]
    assert original.parent==home/'reviews' and folder.name==sha(out)
    for ref in re.findall(r'\]\(([^)]+)\)',text(out)):
        if ref.startswith(('#','http:','https:','/')):continue
        local=Path(unquote(ref.split('#')[0].split('?')[0].strip('<>')))
        if local.name!='冻结.md' and local.suffix.lower() not in {'.png','.jpg','.jpeg','.webp','.tsv','.txt','.dat','.log','.diff','.json','.csv','.mp4','.wav'}:continue
        current=(original/local).resolve()
        dest=(folder/local).resolve()
        if dest.is_relative_to(folder) and current.is_relative_to(original) and current.is_file():
            dest.parent.mkdir(parents=True,exist_ok=True)
            if not dest.exists():
                with dest.open('xb') as file:file.write(current.read_bytes())
            assert sha(dest)==sha(current)
def bind(who, reportname='output.md'):
    h=home/'reviews'/who;rep=h/reportname;rep2=audit/'spawns'/who/reportname
    assert rep.read_bytes()==rep2.read_bytes() and rep.stat().st_size>512
    report=text(rep);finger=sha(rep)
    flag=re.search('(?m)^status: *([^\\s]+)',report)[1]
    assert flag in ('complete','partial') and who in report
    rows=re.findall(r'(?m)^结论 k(\d+) ([a-zA-Z0-9_-]+) 动作=(通过|退回|未审) 美术=(通过|退回|未审)\s*$',report)
    assert rows,who
    store=h/'_internal/记录'/finger
    store.mkdir(parents=True,exist_ok=True)
    if not (store/'output.md').exists():(store/'output.md').write_bytes(rep.read_bytes())
    secure_evidence(store/'output.md')
    for num,rev,move,art in rows:
        n=int(num);unit=stage(n);base=unit/'Unity'/rev
        manifest=sha(base/'SHA256SUMS');obs=h/f'k{n}_{rev}/冻结.md'
        freeze=sha(obs)
        root=f'c1_k{n}_{rev}_r'
        assert root in report and manifest in report and freeze in report and sha(base/f'k{n}_{rev}_Unity.zip')in report,(num,rev)
        history=unit/'独立复审.md'
        evidence=h/f'k{n}_{rev}/_internal/cinema-checked.tsv'
        if art=='通过':
            if evidence.exists()and sha(evidence)in report:
                picked=[]
                for line in text(evidence).splitlines()[1:]:
                    tag,path,hs=line.split('\t')
                    if tag!='入选通过':continue
                    pic=unit/'cinema'/path
                    assert sha(pic)==hs
                    picked.append(path)
                if len(picked)<8 or not all(any(p.split('/')[1].startswith(tag) for p in picked) for tag in ('Wide_','FieldFront','FieldBack','FieldTop','FieldThree','FieldSide')):art='未审'
            else:art='未审'
        last=text(history).rstrip() if history.exists() else '# '+unit.name.split('_',1)[1]+' · 独立复审'
        log=f'复核凭据 {who} {rev} {manifest} {finger} {freeze}'
        row=f'## {rev} · 动作 {move} · 电影整组 {art}'
        if log not in last:
            # Keep signed bytes and all old findings even after a reviewer issues a supplement.
            body=[row,'',link(unit,store/'output.md','本轮独立原件')+'　'+link(unit,obs,'原录像盲审记录')+'　'+link(unit,base/'SHA256SUMS','封包清单'),'']
            if flag=='partial':body+=['批次尚有未审或退回项。这里只记录审查者对本条明示的分项意见，不能据此计整项正式通过。','']
            if evidence.is_file()and sha(evidence)in report:
                sealed=store/f'k{n}_cinema.tsv'
                if not sealed.exists():sealed.write_bytes(evidence.read_bytes())
                body+=[link(unit,sealed,'逐图核对和取舍')+'　'+sha(sealed),'']
            body+=[log,'']
            title,_,prior=last.partition('\n')
            doc(history,'\n'.join([title,'',*body,'',prior.strip()]))
        events=audit/'events.jsonl'
        ev=[json.loads(a)for a in text(events).splitlines() if a.strip()]
        unitid=re.search(root+r'\d+',report)[0]
        assert any(r.get('work_unit_id')==unitid and r.get('worker_id')==who and r['type']=='validation.started'for r in ev)
        if move=='退回' or (flag=='complete' and move=='通过'):
            key='validation.issue.raised'if move=='退回'else'validation.pass'
            record=dict(ts=dt.datetime.now(dt.timezone.utc).isoformat(),task_id=audit.name,type=key,work_unit_id=unitid,worker_id=who,level='character-performance',scope='原作和 Unity 替身动作。电影美术、Web、用户批准另计',description=row[3:],evidence_sha256=finger,manifest_sha256=manifest,frozen_sha256=freeze)
            if move=='退回':record.update(issue_id=unitid+'_motion',severity='major')
            if not any(e.get('work_unit_id')==unitid and e['type']==key and e.get('evidence_sha256')==finger for e in ev):
                with events.open('a',encoding='utf8')as stream:stream.write(json.dumps(record,ensure_ascii=False)+'\n')
        print(n,rev,flag,move,art,flush=True)
if __name__=='__main__':
    for t in sys.argv[1:]:bind(*t.split(':'))

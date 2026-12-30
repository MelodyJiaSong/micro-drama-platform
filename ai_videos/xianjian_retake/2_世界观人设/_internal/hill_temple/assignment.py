"""真实委派的分项边界与证据账。回执由独立上下文本人填写。"""
from blindwalk import new,thread,now,once,proof,read,unique,RUN,ROOT,W
from acceptance import TARGETS,NODES,REV,WEIGHTS,entries
from datetime import datetime,timezone
import os,json,yaml
INDEX=RUN.parent/'index.jsonl'
LOG=RUN/'events.jsonl'
def utc():return datetime.now(timezone.utc).isoformat(timespec='milliseconds').replace('+00:00','Z')
def append(f,row):
    f.parent.mkdir(parents=True,exist_ok=True)
    blob=(json.dumps(dict(ts=utc(),task_id=RUN.name,**row),ensure_ascii=False)+'\n').encode('utf8')
    with f.open('ab',buffering=0)as out:assert out.write(blob)==len(blob)
def pre():
    return [proof(q)for q in [ROOT/'AGENTS.md',ROOT/'CONVENTIONS.md',W.parent.parent/'环境资产并行制作_场景清单与会话模板.md',
     W.parent.parent/'人物资产并行制作_人物清单与会话模板.md',ROOT/'tools/environment_review.py',
     ROOT/'tools/schemas/environment-review.schema.json',W/'独立核验.md']]
def reserve(name,k,task,phase='增量复审'):
    if not LOG.exists():
        append(INDEX,dict(task_type='environment_review',task_name='hill_temple',status='started',run_dir=RUN.relative_to(ROOT).as_posix()))
    who=new(name,k,task,REV)
    append(LOG,dict(type='validation.started',work_unit_id=NODES[k],levels=['environment'],stage=2,
                    phase=phase,worker_id=name,pre_reading_consulted=pre()))
    print(name,k,who['game'][:10],flush=True)
def authorize_scope(name,k,phase,columns=None):
    folder=unique(name)
    origin=read(folder/'start.json')
    assert origin['version']==REV and origin['area']==k and not (folder/'offered.json').exists()
    check=columns or {q:list(range(1,9))for q in TARGETS[k]}
    assert set(check)<=set(TARGETS[k]) and all(v and len(v)==len(set(v)) and set(v)<=set(range(1,9)) for v in check.values())
    once(unique(name)/'scope.json',dict(worker=name,phase=phase,check=check,rubric=proof(W.parent.parent/'环境资产并行制作_场景清单与会话模板.md'),
         guide=proof(W/'独立核验.md'),weights=WEIGHTS,version=REV))
def first(name,k,task,phase='首审',columns=None):
    reserve(name,k,task,phase)
    authorize_scope(name,k,phase,columns)
def attached(name,uid):
    thread(name,uid)
    append(LOG,dict(type='exec.unit.started',work_unit_id=read(unique(name)/'start.json')['space'],work_unit_kind='environment',worker_id=name,thread=uid,execution_mode='fresh-context'))
def further(name,task):
    audit=RUN/'spawns'/name
    j=len(list(audit.glob('continuation*.md')))+1
    with (audit/('continuation%02d.md'%j)).open('x',encoding='utf8',newline='\n')as f:f.write(task)
def received(name):
    from scrutiny import collect,Blind
    b=Blind(name);w=b.w
    assert (w/'frozen.txt').is_file()
    raw=(w/'report.md').read_text('utf-8-sig')
    scope=read(w/'scope.json')['check']
    marks=entries(raw)
    assert sorted(marks)==sorted((q,int(i))for q,items in scope.items() for i in items)
    head=yaml.safe_load(raw.split('---',2)[1])
    assert (head['verdict']=='PASS')==all(d[0]=='通过'for d in marks.values())
    ref=collect(b)
    q=NODES[b.k]
    append(LOG,dict(type='exec.unit.completed',work_unit_id=q,work_unit_kind='environment',worker_id=name,
        verdict=head['verdict'],report=ref['report']))
    if head['verdict']=='PASS':append(LOG,dict(type='validation.pass',work_unit_id=q,worker_id=name))
    else:
        for (obj,i),entry in marks.items():
            if entry[0]!='通过':append(LOG,dict(type='validation.issue.raised',work_unit_id=q,worker_id=name,issue_id=f'{name}.{obj}.{i}',level='environment',severity='blocker',description=entry[2],evidence=entry[1]))
def finish(status,reason):
    assert status in ('completed','halted')
    append(INDEX,dict(status=status,terminal_reason=reason))
if __name__=='__main__':
    import sys
    for name in sys.argv[1:]:received(name)

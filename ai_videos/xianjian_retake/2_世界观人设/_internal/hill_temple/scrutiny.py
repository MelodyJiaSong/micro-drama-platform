"""审查员自选机位与探针。只记实收的文件，审查员提交冻结证据后再读结论。"""
from dossier import *
from blindwalk import thread
from test_builds import run
import re, argparse, yaml
import sys
def probes(ticket,points,rays,views,size,samples):
    assert points and len(points)>=3
    blind=ticket.verify()
    root=ticket.w;offer=load(root/'offered.json')
    assert offer['baseline']==sha(ticket.lock)
    facts=load(root/'registry.json')
    assert facts['project']==proof(master(ticket.k))and facts['layout']==proof(layout(ticket.k))
    assert size in range(640,1601)and samples in range(8,65)
    n=1+len(list(root.glob('probe[0-9][0-9]')))
    where=root/('probe%02d'%n);where.mkdir()
    probes=dict(time=now(),worker=ticket.name,project=facts['project'],layout=facts['layout'],blind=blind['blind'],
                area=ticket.k,points=points,rays=rays,views=views,size=size,samples=samples)
    once(where/'request.json',probes)
    run('onsite.py',[str(where)],ticket.name+f'_opening_{n:02}',3)
    read=load(where/'measured.json')
    assert read['project']==facts['project']['sha256']and read['unchanged']and read['request']==sha(where/'request.json')
    shots=[where/(a+'.png')for a,_ in read['snapshots']]
    print('现场实测保存在',where/'measured.json','\n',read['project'],read['geometryTypes'],read['totalTriangles'])
    print('重开凭证',read['version'],'PID',read['pid'],'贴图',len(read['texture']),'外链',read['dependencies'])
    for q in read['probe']:print(q['cell'],q['surface'],q['ground'],q['surroundings'][-1:] )
    for q in read['walls']:print(q)
    for p in shots:print('自选取景',p)
    once(where/'return.json',dict(time=now(),measure=proof(where/'measured.json'),images=[proof(p)for p in shots]))
def receipt(ticket):
    ticket.verify()
    w=ticket.w
    choice=load(w/'offered.json')
    bundle=load(w/'bundle.json')
    assert sha(w/'bundle.json')==choice['bundle']
    assert all(proof(REPO/x['path'])==x for x in choice['files'])
    assert [a[1]for a in bundle]==[x['path']for x in choice['files']]
    assert all(proof(REPO/x['path'])==x for L in choice['sheets'].values()for x in L)
    tasks=sorted(w.glob('probe[0-9][0-9]/return.json'))
    assert tasks
    extras=[];n=0
    reg=load(w/'registry.json')
    for f in tasks:
        extras.append(proof(f))
        r=load(f)
        measure=f.parent/'measured.json'
        assert proof(measure)==r['measure']
        m=load(measure)
        assert m['unchanged']and m['project']==reg['project']['sha256']==sha(master(ticket.k))
        extras.extend([r['measure'],proof(f.parent/'request.json')])
        assert all(proof(REPO/x['path'])==x for x in r['images'])
        extras.extend(r['images']);n+=len(r['images'])
    assert n>=1,'缺少审查人自己从工程取的空景'
    report=w/'seen.md'
    assert report.exists()and len(report.read_text('utf-8-sig').strip())>=60,'请写 seen.md，按实际阅读描述材料与局限。'
    assert (w/'page'/'checks.json').exists(),'请实际访问页面'
    extra=[proof(path)for path in sorted((w/'page').glob('*'))if path.is_file()]
    received=dict(time=now(),operator=ticket.name,reviewed=proof(report),offered=proof(w/'offered.json'),
                    original=choice['files'],sheets=choice['sheets'],field=extras,page=extra)
    once(w/'seen.json',received)
    text=['审查现场回执',ticket.name,NODES[ticket.k],f"实机基线 {sha(w/'blind.md')}",f"工程 {reg['project']['sha256']}",f"布局 {reg['layout']['sha256']}",
        f"空间 {reg['spatial']}",f"资产 {reg['fingerprint']}",'自选复测']
    for f in tasks:
        meas=load(f.parent/'measured.json')
        text.append(json.dumps(dict(pid=meas['pid'],version=meas['version'],opened=meas['started'],project=meas['project'],
            clock=meas['closed'],hash=sha(f.parent/'measured.json'),points=meas['probe'],rays=meas['walls'],images=meas['snapshots']),ensure_ascii=False))
    text.append(report.read_text('utf8'))
    with (w/'evidence.txt').open('x',encoding='utf8',newline='\n')as f:f.write('\n'.join(text)+'\n')
    print('实测与阅图记录已存。请按独立判断撰写报告。')
def sign(ticket):
    ticket.verify()
    w=ticket.w;report=w/'report.md'
    seen=load(w/'seen.json')
    assert seen['reviewed']==proof(w/'seen.md')and seen['offered']==proof(w/'offered.json')
    body=report.read_text('utf-8-sig').strip()
    match=re.fullmatch(r"---\s*\n(.+?)\n---\s*\n(.+)",body,re.S)
    assert match,'报告缺少 frontmatter 或正文'
    head=yaml.safe_load(match[1])
    assert head['worker_id']==ticket.name and head['stage']==2 and head['role']=='validator'and head['level']=='environment'and head['work_unit_id']==NODES[ticket.k]
    assert head['status']=='complete'and head['verdict']in ('PASS','FAIL','INCOMPLETE')and isinstance(head['blockers'],list)
    assert (head['verdict']=='PASS')==(not head['blockers'])and head['confidence']in ('high','medium','low')
    assert len(match[2].strip())>=120
    from acceptance import entries
    table=entries(body)
    scope=load(w/'scope.json')['check']
    expected={(k,int(n))for k,cols in scope.items() for n in cols}
    assert set(table)==expected,('请核对工单与表格范围',expected-set(table),set(table)-expected)
    if head['verdict']=='PASS':assert all(data[0]=='通过'for data in table.values()),'PASS 需要本轮受审栏全部通过'
    audit=RUN/'spawns'/ticket.name
    assert not (audit/'output.md').exists()
    with (audit/'output.md').open('xb')as f:f.write(report.read_bytes())
    with (w/'frozen.txt').open('x',encoding='utf8')as f:
        f.write(ticket.name+'\n'+now()+'\n审查者主动冻结本轮实机、开档、观察和报告。\n')
    print('已冻结',ticket.name,head['verdict'])
def collect(ticket):
    """只在收到审查人显式冻结或审查人回合完全结束之后由主会话执行。"""
    w=ticket.w
    assert (w/'frozen.txt').exists()
    audit=RUN/'spawns'/ticket.name
    uid=load(audit/'thread.json')['thread']
    assert (audit/'output.md').read_bytes()==(w/'report.md').read_bytes()
    lock=ticket.verify();seen=load(w/'seen.json')
    assert seen['reviewed']==proof(w/'seen.md')and seen['offered']==proof(w/'offered.json')
    report=proof(w/'report.md')
    opened=[load(q)for q in sorted(w.glob('probe[0-9][0-9]/return.json'))]
    assert opened
    turns=list(lock['turns'])
    turns.append(dict(turn='4',request=sha(ticket.lock),result=sha(w/'offered.json')))
    for j,p in enumerate(sorted(w.glob('probe[0-9][0-9]/return.json'))):
        turns.append(dict(turn=f'5.{j}',request=sha(p.parent/'request.json'),result=sha(p)))
    turns.append(dict(turn='6',request=sha(w/'seen.md'),result=sha(w/'seen.json')))
    turns.append(dict(turn='7',request=sha(w/'evidence.txt'),result=report['sha256']))
    routes=[proof(folder/'walk.json')for folder in ticket.index]
    source=seen['original']+seen['field']+seen['page']+list(chain.from_iterable(seen['sheets'].values()))
    assert all(proof(REPO/x['path'])==x for x in source)
    trace=dict(thread=uid,independent=True,game=ticket.start['game'],report=report['sha256'],baseline=sha(w/'blind.md'),turns=turns,routes=lock['routes'])
    an=dict(thread=uid,identity=NODES[ticket.k],report=report['sha256'],game=ticket.start['game'],checkpoint=ticket.start['checkpoint']['sha256'],
            walks=[p['sha256']for p in routes],bundle=sha(w/'bundle.json'),evidence=sha(w/'evidence.txt'),inputs=source,
            received=proof(w/'seen.json'),frozen=proof(w/'frozen.txt'),snapshot=proof(w/'registry.json'),prompt=proof(audit/'prompt.md'))
    once(w/'audit.json',an);once(w/'interaction.json',trace)
    print(uid,ticket.name,report['sha256'])
    return dict(audit=proof(w/'audit.json'),interaction=proof(w/'interaction.json'),report=report,routes=routes)
def execute():
    name,verb,*rest=sys.argv[1:];ticket=Blind(name)
    if verb=='show':visible(ticket)
    elif verb=='probe':
        parse=argparse.ArgumentParser()
        for param in ['points','rays','views']:parse.add_argument('--'+param,default='[]')
        parse.add_argument('--size',type=int,default=896);parse.add_argument('--samples',type=int,default=12)
        r=parse.parse_args(rest)
        points=[list(map(int,p.split(','))) for p in r.points.split('/')if p!='[]']
        rays=[list(map(float,p.split(','))) for p in r.rays.split('/')if p!='[]']
        views=[list(map(float,p.split(','))) if ','in p else p for p in r.views.split('/')if p!='[]']
        assert all(len(q)==2 for q in points)and all(len(q)==6 for q in rays)
        assert all((len(q)==8 and 8<=q[6]<=144 and -4<=q[7]<=4)if isinstance(q,list)else re.fullmatch('[a-z0-9_]+',q)for q in views)
        probes(ticket,points,rays,views,r.size,r.samples)
    elif verb=='received':receipt(ticket)
    elif verb=='freeze':sign(ticket)
    elif verb=='collect':collect(ticket)
    else:raise KeyError(verb)
if __name__=='__main__':execute()

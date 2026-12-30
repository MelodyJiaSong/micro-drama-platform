"""按变更清单重开受影响的分项。原始包、收据、报告均保留。"""
from ledger import *
import argparse,uuid

def atomic(path,value,was):
    text=json.dumps(value,ensure_ascii=False,indent=1)+'\n'
    if path.read_text('utf8')==text:return
    if digest(path)!=was:raise RuntimeError('并行变化 '+str(path))
    folder=root/'reconciliation'/'ledgers';folder.mkdir(exist_ok=True,parents=True)
    snapshot=folder/(path.stem+'_'+was+'.json')
    if not snapshot.exists():snapshot.write_bytes(path.read_bytes())
    assert digest(snapshot)==was
    tmp=path.with_name('.'+uuid.uuid4().hex+'.tmp')
    tmp.write_text(text,'utf8')
    if digest(path)!=was:raise RuntimeError('写入前变化 '+str(path))
    os.replace(tmp,path)
    assert loadfile(path)==value

def merge_picks(name,apply=False):
    path=root/'picks.json';was=digest(path);q=loadfile(path)
    subset=loadfile(root/'reconciliation/editions'/(name+'.json'))
    cur={a['id']:a for a in reg['assets']}
    for key,ed in subset.items():
        assert len(ed)==5
        inst,card=keys[key]
        record=reg['environments'][card]
        entry=record if inst==record['instance']else record['variants'][inst]
        for i,direction in enumerate(directions):
            p=file(key,direction,ed[i])
            ref=entry['views'][labels[direction]]
            assert p.is_file()and Path(cur[ref['id']]['path']).resolve()==p.resolve()and ref['sha256']==digest(p),(key,ed[i],direction)
        if q[key]!=ed:print(key,q[key],'->',ed)
        q[key]=ed
    if apply:atomic(path,q,was)

def update_rows(changes,apply=False):
    path=root/'review/history_v2.json'
    was=digest(path);q=loadfile(path)
    active={a['id']:a for a in reg['assets']}
    lookup={i+'/'+s:(i,reg['environments'][c[0]]['area'],c) for i,s,t,c in sites()}
    used={o['name']for v in q.values()for o in v if 'name'in o}
    for key,spec in changes.items():
        inst,area,cards=lookup[key]
        expected=versions()[inst]
        record=q[key]
        init=root/'kits/v2'/(inst+'_'+area+'.json')
        src=edition_kit(record,init);old=loadfile(src)
        nextpath=root/'kits/v2'/(inst+'_'+area+'_'+expected+'.json')
        new=loadfile(nextpath)
        assert new and new!=old and key==new['instance']+'/'+new['space']
        task=spec['task'];reason=spec['reason'];impact=spec['impact']
        assert re.fullmatch('[a-z][a-z0-9_]+',task) and task not in used
        used.add(task)
        assert not (root/'review'/task).exists()
        assert reason.strip() and set(impact)<=set(range(1,9)) and sorted(set(impact))==impact
        for name in ['technical','layout','project','levels']:assert check(new[name]),name
        for node in cards:
            assert valid_state(inst,node,new,active,new['project']['sha256']),(inst,node)
            for group in ['views','comparisons']:
                assert all(check(r) for r in new['cameras'][node][group].values())
        locked=[r for r in record if r.get('receipt')]
        for event in record:
            if 'name' in event and 'receipt'not in event:
                p=root/'review'/event['name']
                assert not (p/'receipt.json').exists(),('先验收现有签名',p)
                event.setdefault('kit',rel(src))
                event.setdefault('kitSha',digest(src))
                event['interrupted']='原会话的未签收材料保留，不计入独立结论。'
        if not locked:assert impact==list(range(1,9))
        if old['project']!=new['project']:assert {7,8}<=set(impact)
        event={'op':'change','fromKit':rel(src),'kit':rel(nextpath),'fromKitSha':digest(src),'toKitSha':digest(nextpath),'from':old['project']['sha256'],'to':new['project']['sha256'],'impact':impact,'reason':reason}
        record.append(event)
        record.append(dict(op='retest'if locked else 'first',items=impact,name=task,kit=rel(nextpath),kitSha=digest(nextpath)))
        assert edition_kit(record,init)==nextpath
        print(key,expected,task,impact,'<',src.name,'>',nextpath.name)
    if apply:atomic(path,q,was)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('kind',choices=('picks','reviews'));a.add_argument('label');a.add_argument('--apply',action='store_true')
    b=a.parse_args();assert re.fullmatch('[a-z0-9_]+',b.label)
    if b.kind=='picks':merge_picks(b.label,b.apply)
    else:update_rows(loadfile(root/'reconciliation/editions'/(b.label+'.json')),b.apply)

"""c6 从双侧登记过渡到单一入口。先查常驻点击和刷新回执，再通过应用撤销相同地址的临时登记。"""
from formal129 import *
from checks import refhash
from collections import Counter

def received(f):
    return store/'visits'/(marker(dict(href=encoded(f)))+'.json')

def saved_rows():
    before=load(NAV/'before.json')
    assert before['source']==digest(PREVIOUS_NAV/'targets.json')
    rows=load(NAV/'targets.json')['entries']
    assert {r['href']:r['title']for r in rows}==before['entries']
    return rows

def plan(entry,files,rows):
    base=PREVIOUS_NAV/'official-role'
    previous=load(base/'pending.json')
    assert previous['cards']==entry['cards']
    assert entry['folders']==role_publication(previous,rows)['folders']
    active={relative(f)for f in files}
    retired={r['file']for r in rows if r['group']==9}
    historical={relative(BASE/x['file']) for name in ('initial-versions','edition8-versions') for x in load(base/(name+'.json'))['entries']}
    core={relative(BASE/z)for z in load(base/'links.json')['files']}
    assert retired==historical-core and historical<=active
    original=core|{r['file']for r in rows}
    supplemental={relative(p)for p in retained_sources()}
    assert original.isdisjoint(supplemental) and active==original|supplemental
    assert len(original)==1712 and len(retired)==197 and len(active)==len(files)==1875
    assert all(z.startswith('/asset-library?') or z in active for z in load(NAV/'targets.json')['downloads'])
    for q in rows:
        assert q['href'].startswith('/file/ai_videos/xianjian_retake/2_') and q['title'].startswith('酒剑仙 › ')
        assert unquote(q['href'][6:])==q['file']
    return active

def verified(row,binding):
    f=ROOT/row['file']
    pf=received(f)
    if not pf.exists():return False
    x=load(pf)
    if not x['ok'] or x.get('role')!=binding or not x.get('restored') or not x.get('opened') or x.get('selection')!='permanent':return False
    assert x['entry'] and x['trail'][0].startswith('醉道士 · c6') and x['file']['path']==row['file']
    return x['file']['sha']==digest(f)

def read_live_folders(active,binding):
    tree=NAV/'receipts/live-tree.json'
    captured=load(tree)
    nodes=captured['nodes']
    assert captured['role']==binding and set(nodes)==active|{pref,pref+'/c6_base-01'}
    assert all(x['lifetime']=='permanent' and x['visible'] and x['label'] for x in nodes.values())
    assert all(nodes[f]['path']==branch(ROOT/f) for f in active)
    return digest(tree),load(PREVIOUS_NAV/'receipts/published.json')['transient']

def note(log,row,phase,evidence):
    with log.open('a',encoding='utf-8')as s:
        e=dict(id=marker(row),**evidence,at=now(),action=phase)
        s.write(json.dumps(e,ensure_ascii=False)+'\n')

def transfer(write,include_summary,from_tree=False):
    entry,files=known()
    rows=saved_rows()
    active=plan(entry,files,rows)
    binding=role_binding(entry)
    log=NAV/'transfer.jsonl'
    registered=registry()
    other={addr:label for addr,label in registered.items()if not label.startswith('酒剑仙 › ')}
    current=[r for r in rows if r['href']in registered]
    changed=[r for r in current if registered[r['href']]!=r['title']]
    assert not changed,changed[:1]
    pending=[x for x in current if include_summary or x['file']!=relative(C/'交付核对.md')]
    # 内容未改时可用实测展开的正式目录和原地址的播放、打开与刷新记录。
    # 终验仍逐项核对本次常驻点击和刷新。正文有更改的一律等候新回执。
    if from_tree:treehash,original=read_live_folders(active,binding)
    def evidence(row):
        f=ROOT/row['file']
        if verified(row,binding):
            return dict(proof=digest(received(f)),kind='permanent-click')
        if not from_tree or f==C/'交付核对.md':return None
        old=PREVIOUS_NAV/'grouped'/(marker(row)+'.json')
        if not old.exists() or digest(old)!=original[row['file']]:return None
        x=load(old)
        assert all(x.get(k) for k in ('ok','opened','refreshed','current','auto'))
        assert all(x[name]==row[name] for name in ('title','file','href'))
        if x['digest']!=digest(f):return None
        return dict(proof=treehash,kind='permanent-tree',original=original[row['file']],content=x['digest'])
    ready=[r for r in pending if evidence(r)]
    print(now(),'常驻文件',len(active),'重复',len(current),'本轮可转',len(ready),'待验',len(pending)-len(ready),flush=True)
    if include_summary:assert ready==pending,'尚缺正式入口实测'
    if not write:return
    conn=http.client.HTTPConnection(apiurl.hostname,apiurl.port,timeout=120)
    stamp=rolefile.stat().st_mtime_ns
    assert known()[0]==entry
    try:
        for i,row in enumerate(ready,1):
            addr=row['href']
            assert row['file'] in active
            if rolefile.stat().st_mtime_ns!=stamp:
                stamp=rolefile.stat().st_mtime_ns
                assert known()[0]==entry,'本人物导航已更改'
            if i%25==1:registered=registry()
            assert registered.get(addr)==row['title'],addr
            check=evidence(row)
            assert check,'撤下重复项之前，当前文件有变化'
            note(log,row,'request',check)
            payload=json.dumps(dict(action='remove',title=row['title'],href=addr),ensure_ascii=False).encode()
            for attempt in range(5):
                try:
                    conn.request('POST',END,payload,headers={'Origin':HOST,'Content-Type':'application/json'})
                    response=conn.getresponse()
                    content=response.read()
                    if response.status!=200:raise RuntimeError((response.status,content[:90]))
                    registered={x['href']:x['title'] for x in json.loads(content)}
                    assert addr not in registered
                    break
                except (http.client.HTTPException,RuntimeError,OSError)as exc:
                    conn.close()
                    registered=registry()
                    if addr not in registered:break
                    if registered[addr]!=row['title'] or attempt==4:raise
                    print('重试临时登记接口',i,attempt+1,str(exc)[:80],flush=True)
                    time.sleep(attempt+1)
            note(log,row,'transferred',check)
            if i<=2 or i%100==0:print(now(),i,'/',len(ready),flush=True)
    finally:conn.close()
    actual=registry()
    assert known()[0]==entry
    assert all(r['href'] not in actual for r in ready)
    if include_summary:
        assert not any(s.startswith('酒剑仙 › ') for s in actual.values())
        assert all(r['href'] not in actual for r in rows)
    extra_changes=sum(1 for addr,title in other.items() if actual.get(addr)!=title)
    print(now(),'本轮已转',len(ready),'现有临时',sum(s.startswith('酒剑仙 › ')for s in actual.values()),'其他目录并发变更',extra_changes,flush=True)

if __name__=='__main__':
    transfer('--transfer' in sys.argv,'--with-summary' in sys.argv,'--from-tree' in sys.argv)

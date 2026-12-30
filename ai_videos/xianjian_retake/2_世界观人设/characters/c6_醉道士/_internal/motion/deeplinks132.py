"""常驻登记后复开历史书签，同时核对共享临时区不再指向 c6。"""
from settle132 import *

def refuse_duplicates(files,entries):
    keys={relative(p)for p in files}
    for href,label in entries.items():
        spec=urlsplit(href)
        path=unquote(spec.path)
        query=parse_qs(spec.query)
        if path.startswith('/file/'):path=path[6:]
        elif path.startswith('/api/media'):path=query.get('path',[''])[0]
        elif path=='/asset-library' and query.get('drama')==['xianjian_retake']:
            assert query.get('subject')!=['c6'] and query.get('pack')!=['c6_base-01']
        assert path not in keys and not path.startswith(relative(C)+'/')
        assert not label.startswith('酒剑仙 › ') and '/c6_醉道士/' not in unquote(href)
    return len(entries)

def check():
    entry,files=known()
    old=saved_rows()
    locations=plan(entry,files,old)
    assert len(locations)==len({p.lower()for p in locations})==1875
    lookup={q['file']:q for q in old}
    assert len(lookup)==len(old)==1548
    for q in old:
        assert unquote(urlsplit(q['href']).path)==unquote(encoded(ROOT/q['file']))
    assert all('_transient' not in p.parts and '_transient' not in p.resolve(strict=True).parts for p in files)
    assert {p.name for p in files if not p.is_relative_to(C)}=={'expressions.png','card.jpg'}
    for p in files:
        if not p.is_relative_to(C):assert p.is_relative_to(C.parents[1]/'_internal/asset_library/c6')
    registered=registry()
    count=refuse_duplicates(files,registered)
    binding=role_binding(entry)
    assert binding==load(NAV/'before-sources.json')['nextRole']
    snapshot=load(NAV/'receipts/live-tree.json')
    assert snapshot['role']==binding
    marked=[C/'交付核对.md',head('a611'),head('k6001'),head('k6001').parent/'Unity/v007/k6001_Wide_Composite.mp4',
            head('k6005').parent/'cinema/v1/Wide_136.png',C/'motion/v009/C6Motion_J43_v009.zip',
            HOME_R/'baseline/teach/play.mp4',M/'reviews/r04/fix/report.md']
    marked.extend(p for p in files if not p.is_relative_to(C))
    assert all(relative(p)in lookup for p in marked)
    record=dict(start=now(),aliases=len(old),role=binding,otherBefore=count,retiredInPermanent=sum(q['group']==9 for q in old),
        inRole=sum(p.is_relative_to(C)for p in files),inRegistry=len(files)-sum(p.is_relative_to(C) for p in files),
        inTransient=0,tests=[])
    with sync_playwright()as api:
        client=browser(api)
        try:
            pg=client.new_page(viewport={'width':1540,'height':1010})
            pg.set_default_timeout(130000)
            pg.set_default_navigation_timeout(130000)
            for i,p in enumerate(marked):
                row=lookup[relative(p)]
                assert row['href']!=encoded(p)
                original_hash=digest(p)
                opened=pg.goto(local+row['href'],wait_until='domcontentloaded')
                assert opened and opened.ok
                for turn in range(2):
                    if turn:
                        result=pg.reload(wait_until='domcontentloaded')
                        assert result.ok
                    nav=shell(pg)
                    pg.wait_for_function("""path=>{
                        const nodes=document.querySelectorAll('nav.sidebar [role="treeitem"][aria-selected="true"]');
                        return nodes.length===1&&nodes[0].dataset.path===path&&nodes[0].dataset.pageLifetime==="permanent"&&document.querySelector('main')?.dataset.pageLifetime==="permanent"
                    }""",arg=relative(p))
                    assert pg.url==local+row['href'],pg.url
                    assert all(treeitem(pg,key).get_attribute('aria-expanded')=='true'for key in branch(p))
                    leaf=treeitem(pg,relative(p))
                    assert leaf.count()==1 and leaf.get_attribute('aria-selected')=='true'
                content=inspect(pg,row)
                labels=[treeitem(pg,key).locator('.tree-label').first.inner_text().strip()for key in [*branch(p),relative(p)]]
                assert labels[0].startswith('醉道士 · c6')
                node=snapshot['nodes'][relative(p)]
                assert original_hash==digest(p) and node['lifetime']=='permanent'
                assert labels==node['trail']+[node['label']]
                if i==0:
                    body=pg.locator('main .markdown-view').last.inner_text()
                    assert all(key in body for key in ('1,877','1,875','人物资产','醉道士 · c6','当前版本'))
                    pg.locator('main .markdown-view h1').first.scroll_into_view_if_needed()
                if i in (0,1,3,4,8):
                    leaf.scroll_into_view_if_needed()
                    pg.screenshot(path=str(store/('bookmark-%02d.png'%i)))
                if i==0:
                    temp=nav.locator('.temporary-nav')
                    toggle=temp.locator('[data-nav-root="_transient"]')
                    if toggle.get_attribute('aria-expanded')!='true':toggle.click()
                    pg.wait_for_function("""()=>{const a=document.querySelector('nav.sidebar .temporary-nav')
                    return !!a&&!!(a.querySelector('.temporary-folder,.temporary-entry')||a.innerText.includes('暂无临时页面'))&&!a.innerText.includes('读取失败')}""")
                    assert temp.locator('[data-transient-group="酒剑仙"],a[aria-current="page"]').count()==0
                    assert not any(k in temp.inner_text()for k in ('醉道士','酒剑仙'))
                    groupnames=temp.locator('[data-transient-group]').evaluate_all('es=>es.map(e=>e.dataset.transientGroup)')
                    assert not any(x.startswith('酒剑仙')for x in groupnames)
                    links=temp.locator('a').evaluate_all('es=>es.map(e=>[e.getAttribute("href"),e.getAttribute("aria-label")])')
                    record['otherVisibleAtTop']=refuse_duplicates(files,dict(links))
                    record['otherFoldersAtTop']=len(groupnames)
                    record['noTemporarySelection']=True
                    temp.scroll_into_view_if_needed()
                    pg.screenshot(path=str(store/'bookmark-temporary.png'))
                    toggle.click()
                record['tests'].append(dict(href=row['href'],path=relative(p),labels=labels,digest=original_hash,
                                     content=content,opened=True,restored=True,lifetime='permanent'))
                print(now(),i+1,labels[-2:],flush=True)
        finally:client.close()
    assert known()[0]==entry
    record['otherAfter']=refuse_duplicates(files,registry())
    record.update(end=now(),checked=len(record['tests']))
    target=NAV/'receipts/deeplinks.json'
    if target.exists():textfile(NAV/'prior'/('bookmarks-'+digest(target)[:16]+'.json'),read(target))
    textfile(target,json.dumps(record,ensure_ascii=False,indent=2))
    print('复开书签',len(record['tests']),'原地址一一对应',len(old),'临时区本人物',record['inTransient'],digest(target),flush=True)

if __name__=='__main__':check()

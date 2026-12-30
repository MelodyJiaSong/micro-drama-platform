"""完整展开 c6 下的实际树。用树的可达路径和已读文件摘要核对历次只增不减的登记。"""
from formal129 import *
from collections import defaultdict,Counter

def table(published=False):
    entry,files=known()
    routes={pref:[ ],pref+'/c6_base-01':[pref]}
    targets={relative(p):branch(p) for p in files}
    assert len(targets)==len(files)==1875
    targets.update(routes)
    folders=defaultdict(set)
    for paths in targets.values():
        for i,key in enumerate(paths):folders[i].add(key)
    with sync_playwright() as api:
        client=browser(api)
        try:
            pg=client.new_page(viewport={'width':1550,'height':960})
            pg.set_default_timeout(210000)
            pg.set_default_navigation_timeout(210000)
            r=pg.goto(local+encoded(C/'交付核对.md'),wait_until='domcontentloaded')
            scripts=pg.locator('script[src]').evaluate_all('els=>els.map(el=>el.src)')
            assert r and r.ok
            nav=shell(pg)
            selected=treeitem(pg,relative(C/'交付核对.md'))
            selected.wait_for()
            pg.wait_for_function("""p=>document.querySelector('nav.sidebar [aria-selected="true"]')?.dataset.path===p""",arg=relative(C/'交付核对.md'))
            assert selected.get_attribute('data-page-lifetime')=='permanent'
            pg.locator('main .markdown-view h1').first.wait_for()
            assert '1,877' in pg.locator('main').first.inner_text()
            for i,level in sorted(folders.items()):
                keys=sorted(level)
                pg.wait_for_function("""keys=>{
                    const all=new Set([...document.querySelectorAll('nav.sidebar .tree-item')].map(e=>e.dataset.path))
                    return keys.every(x=>all.has(x))
                }""",arg=keys)
                count=nav.evaluate("""(nav,keys)=>{
                    const nodes=new Map([...nav.querySelectorAll('[role=treeitem]')].map(el=>[el.dataset.path,el]))
                    let count=0
                    for(const key of keys){
                        const row=nodes.get(key)
                        if(row.getAttribute('aria-expanded')==='true')continue
                        const button=row.querySelector('button.tree-disclosure')
                        if(!button||button.disabled)throw Error(key)
                        button.click()
                        count++
                    }
                    return count
                }""",keys)
                pg.wait_for_function("""keys=>{
                    const opened=new Set([...document.querySelectorAll('nav.sidebar [role=treeitem][aria-expanded=true]')].map(el=>el.dataset.path))
                    return keys.every(x=>opened.has(x))
                }""",arg=keys)
                print(now(),'展开层级',i,'目录',len(keys),'本次展开',count,flush=True)
            all_nodes=nav.evaluate("""(nav,subject)=>{
                const result=[]
                const stack=[]
                for (const node of nav.querySelectorAll('[role=treeitem]')){
                    const key=node.dataset.path
                    const level=Number(node.getAttribute('aria-level'))
                    const label=node.querySelector('.tree-label')?.innerText.trim()
                    stack.length=level-1
                    stack.push([key,label])
                    const start=stack.findIndex(t=>t?.[0]===subject)
                    if(start<0||!node.dataset.pageLifetime)continue
                    result.push({key, label, path:stack.slice(start,-1).map(t=>t[0]), trail:stack.slice(start,-1).map(t=>t[1]),
                      lifetime:node.dataset.pageLifetime,visible:!!node.getClientRects().length&&getComputedStyle(node).visibility==='visible'})
                }
                return result
            }""",pref)
            checked={x['key']:x for x in all_nodes}
            extra=set(checked)-set(targets)
            missed=set(targets)-set(checked)
            assert not extra and not missed and len(all_nodes)==len(checked),(len(checked),len(extra),len(missed),sorted(extra)[:3],sorted(missed)[:3])
            for key,ancestors in targets.items():
                x=checked[key]
                assert x['path']==ancestors and x['visible'] and x['lifetime']=='permanent' and x['label'],(x,ancestors)
                assert len(x['trail'])==len(ancestors)
            assert known()[0]==entry
            pg.locator('main .markdown-view h1').first.scroll_into_view_if_needed()
            selected.scroll_into_view_if_needed()
            pg.screenshot(path=str(store/('published-tree.png' if published else 'permanent-tree.png')))
        except Exception:
            try:pg.screenshot(path=str(store/'tree-error.png'),timeout=30000)
            except Exception:pass
            raise
        finally:client.close()
    initial=NAV/'receipts/live-tree.json'
    out=initial if not initial.exists() and not published else NAV/'receipts/published-tree.json'
    if out!=initial:
        base=load(initial)
        assert base['role']==role_binding(entry) and checked==base['nodes']
        from deeplinks132 import refuse_duplicates
        refuse_duplicates(files,registry())
    if out.exists():textfile(NAV/'prior'/('published-tree-'+digest(out)[:16]+'.json'),read(out))
    data=dict(role=role_binding(entry),time=now(),folders=sum(map(len,folders.values())),nodes=checked,scripts=scripts)
    textfile(out,json.dumps(data,ensure_ascii=False))
    print(now(),'常驻文件和登记',len(checked),'树展开',data['folders'],'重复 0 遗漏 0',digest(out),flush=True)
if __name__=='__main__':table('--published' in sys.argv)

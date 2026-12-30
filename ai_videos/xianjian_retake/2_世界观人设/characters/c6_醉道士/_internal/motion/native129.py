"""实际点开两个常驻人物登记入口，核实刷新、选中、在用包、四张大图和音频元数据。"""
from formal129 import *
from urllib.parse import urlencode
def native():
    className='.character-summary'
    with sync_playwright()as api:
        app=browser(api)
        try:
            pg=app.new_page(viewport={'width':1550,'height':965})
            pg.set_default_timeout(240000)
            pg.set_default_navigation_timeout(240000)
            pg.goto(local+encoded(C/'c6_醉道士.md'),wait_until='domcontentloaded')
            shell(pg)
            data=[]
            actors=[(pref,lib),(pref+'/c6_base-01',lib+'&pack=c6_base-01')]
            for i,(node,url) in enumerate(actors):
                if i and treeitem(pg,pref).get_attribute('aria-expanded')!='true':
                    treeitem(pg,pref).locator('button.tree-disclosure').click()
                item=treeitem(pg,node)
                item.first.wait_for()
                assert item.count()==1 and item.get_attribute('data-page-lifetime')=='permanent'
                print('打开',node,item.inner_text(),flush=True)
                item.click()
                pg.wait_for_url(lambda u:urlsplit(u).path==urlsplit(url).path and parse_qs(urlsplit(u).query)==parse_qs(urlsplit(url).query),wait_until='domcontentloaded')
                pg.locator('.asset-main figure').first.wait_for()
                opened=pg.url
                res=pg.reload(wait_until='domcontentloaded')
                assert res.ok and opened==pg.url
                shell(pg)
                pg.locator(className).first.wait_for()
                pg.locator('.asset-main figure').first.wait_for()
                pg.locator('nav.sidebar [role=treeitem][data-path="'+node+'"][aria-selected=true]').wait_for()
                label=treeitem(pg,node).inner_text().strip()
                summary=pg.locator(className).first.inner_text()
                assert '0/7' in summary and '替身动作通过 7 项'in summary and '电影图组通过 7 项'in summary,summary
                links=[unquote(urlsplit(h).path[6:]) for h in pg.locator(className+' a').evaluate_all('es=>es.map(e=>e.href)')]
                assert {ROOT/f for f in links}=={C/'c6_醉道士.md',C/'skills/README.md',C/'actions/README.md',C/'skills/制作进度.md'},links
                pg.screenshot(path=str(store/(('pack-J43'if i else 'subject-C6')+'.png')))
                data.append(dict(node=node,address=url[len(local):],actual=opened,label=label,summary=summary,links=links,restored=True))
                print('已刷新',label,summary[:80],flush=True)
            results=[]
            for n in range(5):
                fig=pg.locator('.asset-main figure').nth(n)
                name=fig.locator('figcaption').inner_text().splitlines()[0]
                fig.locator('button').first.click()
                modal=pg.locator('dialog[open]')
                modal.wait_for()
                if modal.locator('audio').count():
                    t=modal.locator('audio').first
                    t.evaluate('a=>{a.muted=true;a.preload="metadata";a.load()}')
                    pg.wait_for_function('()=>document.querySelector("dialog[open] audio")?.duration>0')
                    check=t.evaluate('e=>({seconds:e.duration})')
                else:
                    pic=modal.locator('img').first
                    pic.evaluate('e=>e.decode()')
                    check=pic.evaluate('e=>({width:e.naturalWidth,height:e.naturalHeight})')
                    assert min(check.values())>0
                results.append(dict(title=name,**check))
                print(name,check,flush=True)
                modal.get_by_role('button',name=re.compile('关闭')).first.click()
                modal.wait_for(state='hidden')
            assert sum('seconds' in q for q in results)==1
            textfile(store/'registry-links.json',json.dumps(dict(ok=True,routes=data,originals=results,when=now()),ensure_ascii=False,indent=2))
        except Exception:
            pg.screenshot(path=str(store/'retry-actor.png'),timeout=42000)
            print(pg.url,pg.locator('.character-summary').all_inner_texts(),flush=True)
            raise
        finally:app.close()
if __name__=='__main__':native()

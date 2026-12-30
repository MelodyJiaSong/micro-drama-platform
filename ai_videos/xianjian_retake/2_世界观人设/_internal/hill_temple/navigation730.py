"""在真实管理应用中从根节点进入，核对左栏路径、选中项、内容和刷新。"""
from pathlib import Path
from datetime import datetime
from urllib.parse import urlsplit,parse_qsl,unquote,quote
import time,json,re,sys,subprocess
from playwright.sync_api import sync_playwright
HERE=Path(__file__).resolve().parent
REPO=HERE.parents[4]
ROOT=HERE/'evidence/resume730/navigation'
ORIGIN='http://127.0.0.1:8766'
BASE=ORIGIN+'/drama?drama=ai_videos%2Fxianjian_retake&deck='
SITE=BASE+'library&kind=background'
TITLES=dict(hill='十里坡山径',temple='山神庙外坪',shrine_hall='山神庙正殿')
NAV='ai_videos/xianjian_retake/stages/continuity'
TREE=NAV+'/library/background/world/slope/'
NODES=dict(hill='hill',temple='temple.court',shrine_hall='temple.hall')
PAGES={}
for loc in ('hill','temple'):
    stem=TREE+loc
    PAGES[loc+'_site']=(stem,SITE+'&space='+loc,'十里坡山径' if loc=='hill' else '十里坡山神庙')
    PAGES[loc+'_instance']=(stem+'/instance/'+loc,SITE+'&space='+loc+'&instance='+loc,'基准')
for k,title in TITLES.items():
    site='hill' if k=='hill' else 'temple'
    prefix=PAGES[site+'_instance'][0]
    if k!='hill':
        prefix+='/'+NODES[k]
        PAGES[k+'_room']=(prefix,SITE+'&space='+NODES[k]+'&instance=temple',title)
    PAGES[k]=(prefix+'/camera/'+k,BASE+'hillroad&id='+k+'&instance='+site,title)
PAGES['slope']=(TREE[:-1],SITE+'&space=slope','十里坡')
def canonical(x):
    ref=urlsplit(x);return [ref.scheme,ref.netloc,unquote(ref.path),sorted(parse_qsl(ref.query)),ref.fragment]
def stamp():return datetime.now().astimezone().isoformat()
def view(page):
    nav=page.locator('nav.sidebar')
    nav.wait_for()
    assert nav.count()==1
    roots=nav.locator('[data-nav-root]').evaluate_all('els=>els.map(x=>x.dataset.navRoot)')
    assert roots==['Eval Suite','审查单','工作流','AI Videos','_transient'],roots
    assert not page.locator('main :is(.gc-sidebar,.shop-sellers,.map-regions-tree,.gm-list,.asset-lib aside,[data-nav-root],nav.sidebar)').count()
    return nav
def inspect(b,k,folder):
    route,url,name=PAGES[k]
    d=folder/k;d.mkdir(parents=True,exist_ok=False)
    rec=dict(key=k,start=stamp(),route=route,url=url,steps=[],events=[],states=[],passed=False)
    ctx=b.new_context(viewport={'width':1512,'height':1024})
    page=ctx.new_page();page.set_default_timeout(420000);page.set_default_navigation_timeout(180000)
    rec['catalog']=[]
    for evt in ('request','requestfinished','requestfailed'):
        page.on(evt,lambda req,evt=evt:rec['catalog'].append([evt,stamp(),req.url])if '/api/environment-tree?'in req.url else None)
    def response_issue(res):
        if res.status<400:return
        rec['events'].append([res.status,res.url])
        if 'environment-tree' in res.url:
            try:rec.setdefault('readErrors',[]).append(res.text()[:500])
            except Exception:pass
    page.on('response',response_issue)
    page.on('pageerror',lambda error:rec['events'].append(str(error)[:220]))
    try:
        start=time.monotonic()
        first=page.goto(ORIGIN,wait_until='domcontentloaded');assert first.ok
        nav=view(page)
        root=nav.locator('[data-nav-root="AI Videos"]')
        if root.get_attribute('aria-expanded')=='false':root.click()
        tree=['ai_videos/xianjian_retake',NAV+'/library',NAV+'/library/background',NAV+'/library/background/world',TREE[:-1]]
        stem=TREE[:-1]
        if route!=stem:
            rest=route[len(stem)+1:].split('/')
            while rest:
                q=rest.pop(0);stem+='/'+q
                if q in ('instance','camera'):stem+='/'+rest.pop(0)
                tree.append(stem)
        assert tree[-1]==route
        def bypath(r):return nav.locator('[role="treeitem"][data-path="'+r+'"]')
        for r in tree:
            obj=bypath(r)
            if r.endswith('/library') and not obj.count():
                nav.get_by_text('1_资产库',exact=True).wait_for()
                if not obj.count():continue
            obj.wait_for()
            assert obj.count()==1
            label=' '.join(obj.inner_text().split()).lstrip('▸▾ ').strip()
            step=dict(path=r,label=label,delay=round(time.monotonic()-start,3),exp=obj.get_attribute('aria-expanded'),selected=obj.get_attribute('aria-selected'))
            rec['steps'].append(step);print(k,step,flush=True)
            if r==route:
                obj.click()
            elif step['exp']!='true':
                arrow=obj.locator(':scope > button.tree-disclosure')
                if arrow.count():arrow.click()
                else:obj.click()
        page.wait_for_url(lambda s:canonical(s)==canonical(url))
        for tag in ('opened','reloaded'):
            if tag=='reloaded':
                response=page.reload(wait_until='domcontentloaded');assert response.ok
            nav=view(page);obj=bypath(route)
            obj.wait_for()
            candidate=page.locator('main').get_by_text(name,exact=False).first
            bad=page.locator('main').get_by_text('重新读取资产导航',exact=False).first
            candidate.or_(bad).first.wait_for()
            assert not bad.is_visible(),('资产登记读取失败',rec.get('readErrors'))
            candidate.wait_for()
            if k in TITLES:
                cards=page.locator('section[aria-label="环境实例"] .er-tile')
                cards.first.wait_for()
                cards.locator('img').nth(4).wait_for()
                page.wait_for_function("""() => { const items=Array.from(document.querySelectorAll('section[aria-label="环境实例"] .er-tile img')); return items.length===5&&items.every(a=>a.complete&&a.naturalWidth>0) }""")
                assert cards.count()==5 and cards.locator('img').count()==5,(cards.count(),cards.locator('img').count())
                rec.setdefault('labelsAfterOpen',[]).append(obj.inner_text())
                assert '5/5' in page.locator('section[aria-label="环境实例"]').inner_text(),'缺少五向完成状态'
            if k.endswith('_instance'):page.locator('main .place-instance a[download$=".blend"]').first.wait_for()
            assert canonical(page.url)==canonical(url)
            assert not any(v for v in rec['events'] if isinstance(v,list) and 'environment-tree' in v[1])
            state=dict(tag=tag,url=page.url,selection=obj.get_attribute('aria-selected'),current=obj.get_attribute('aria-current'),cls=obj.get_attribute('class'),lifetime=page.locator('main').first.get_attribute('data-page-lifetime'))
            rec['states'].append(state)
            obj.scroll_into_view_if_needed()
            (d/(tag+'.txt')).write_text(page.locator('main').inner_text(),'utf8')
            page.screenshot(path=d/(tag+'.jpg'),quality=86)
            assert state['selection']=='true' or state['current']=='page' or 'selected' in str(state['cls']).split(),state
        rec['passed']=True
    except Exception as err:
        import traceback
        rec['error']=traceback.format_exc()[-1250:];rec['lastURL']=page.url
        try:
            (d/'snapshot.txt').write_text(page.locator('nav.sidebar').inner_text(timeout=4000),'utf8')
            (d/'body.txt').write_text(page.locator('main').inner_text(timeout=4000),'utf8')
            (d/'tree.json').write_text(json.dumps(page.locator('[role=treeitem][data-path*="xianjian_retake"]').evaluate_all('els=>els.map(x=>[x.dataset.path,x.innerText,x.getAttribute("aria-expanded")])'),ensure_ascii=False,indent=1),'utf8')
            page.screenshot(path=d/'fail.jpg',quality=82,timeout=6500)
        except Exception:pass
        print('错误',k,rec['error'][:320],flush=True)
    finally:
        rec['end']=stamp()
        (d/'result.json').write_text(json.dumps(rec,ensure_ascii=False,indent=1),'utf8')
        ctx.close()
    assert rec['passed']
    return rec
if __name__=='__main__':
    folder=ROOT/sys.argv[1]
    with sync_playwright()as p:
        b=p.chromium.launch(channel='chrome',headless=True,timeout=125000)
        try:
            for k in sys.argv[2:]:inspect(b,k,folder)
        finally:b.close()

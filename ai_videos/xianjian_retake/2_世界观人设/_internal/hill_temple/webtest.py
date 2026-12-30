"""本机独立无头 Chrome。测试进程不提交、不审批、不操作其他窗口。"""
from play import *
from playwright.sync_api import sync_playwright
prefix='http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck='
index=prefix+'library&kind=background'
folder=ROOT/'.audit/hill_temple/web'/sys.argv[1]
folder.mkdir(parents=True,exist_ok=True)
reg=read(D/'_internal/asset_registry.json')
assets={x['id']:x for x in reg['assets']}
ctx={'errors':[],'failed':[],'cards':{}}
def shot(page,name):
    page.screenshot(path=folder/(name+'.jpg'),quality=90,type='jpeg')
    (folder/(name+'.txt')).write_text(page.locator('body').inner_text(),'utf8')
def info(page,pattern):
    return page.locator(pattern).evaluate_all("""es=>es.map(e=>[e.tagName,e.innerText?.slice(0,100),e.getAttribute('aria-label'),e.getAttribute('href'),e.title])""")
def save():
    write(folder/'checks.json',ctx)
def test(page):
    page.on('request',lambda req:print('start',req.url[:145],flush=True) if req.resource_type in ('xhr','fetch') else None)
    page.on('response',lambda res:print(res.status,res.url[:145],flush=True) if res.request.resource_type in ('xhr','fetch') else None)
    page.on('pageerror',lambda x:ctx['errors'].append(str(x)[:280]))
    page.on('response',lambda r:ctx['failed'].append([r.url[:150],r.status]) if r.status>=400 else None)
    if 'snapshot' in sys.argv:
        ctx['watch']='仅本浏览器断开文件变更通知，正式目录数据实时读取'
        page.route('**/api/events',lambda r:r.abort())
    page.set_default_timeout(180000)
    page.goto(index,wait_until='domcontentloaded')
    page.wait_for_function("() => document.body.innerText.includes('十里坡') || document.querySelector('main img') || document.body.innerText.includes('加载失败')")
    page.set_default_timeout(100000)
    shot(page,'index')
    nav=info(page,'a,button,summary,[role="treeitem"]')
    write(folder/'nav.json',nav)
    print('Index',[(s[0],s[1],s[3])for s in nav if re.search('十里坡|山神庙|庙坪|正殿',str(s))][:12],flush=True)
    for inst in ['hill','temple']:
        for card in reg['buildings'][inst]['cameras']:
            env=reg['environments'][card]
            url=prefix+env['deck']+'&id='+card+'&instance='+inst
            page.goto(url,wait_until='domcontentloaded')
            section=page.locator('section[aria-label="环境实例"]')
            section.wait_for()
            shot(page,card)
            write(folder/(card+'_nav.json'),info(page,'main a,main button,main summary,main video'))
            row=ctx['cards'][card]=dict(url=page.url,download=page.locator('main a[download][href*=".blend"]').count(),angles=[],instance=section.locator('.er-instance').first.get_attribute('href'),label=section.inner_text()[:290])
            for tile in section.locator('.er-tile').all():
                tile.click()
                dialog=section.locator('dialog[open]')
                dialog.wait_for()
                img=dialog.locator('img').first
                row['angles'].append(img.evaluate('async e=>{await e.decode();return [e.alt,e.naturalWidth,e.naturalHeight,e.src]}'))
                if len(row['angles'])==1: shot(page,card+'_zoom')
                page.keyboard.press('Escape');dialog.wait_for(state='hidden')
            print(card,row['url'],len(row['angles']),row['instance'],flush=True)
            if card==inst:
                section.locator('.er-instance').first.click()
                page.locator('main a[download][href*=".blend"]').first.wait_for()
                shot(page,inst+'_instance')
                write(folder/(inst+'_download.json'),info(page,'main a,main button,main pre,main code'))
            save()
with sync_playwright() as api:
    browser=api.chromium.launch(channel='chrome',headless=True)
    page=browser.new_page(viewport=dict(width=1500,height=960),accept_downloads=True)
    try:test(page)
    except Exception as ex:
        ctx['error']=str(ex)[:1200]
        shot(page,'failed')
        raise
    finally:
        save()
        browser.close()


from common import *
from playwright.sync_api import sync_playwright
from urllib.parse import unquote
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',headless=True)
    page=b.new_page(viewport=dict(width=1510,height=970))
    page.set_default_timeout(6000)
    page.on('pageerror',lambda e:print('PAGE ERROR',str(e)[:200]))
    page.on('response',lambda r:print(r.status,r.url[:160]) if r.status>=400 else None)
    base='http://127.0.0.1:8766'
    page.goto(base+'/evals/dataset',wait_until='domcontentloaded')
    for name in ['image-proportion','no-material-labels','st17','st2','st13','jug-count']:
        page.locator('.test-case-nav a[href$="/'+name+'"]').click()
        page.wait_for_function("""()=>{let a=[...document.querySelectorAll('.test-case-comparison img')];return a.length>0&&a.every(i=>i.naturalWidth>0&&decodeURIComponent(i.src).includes('ai_videos/_internal/eval_cases/'))}""")
        print(name,page.locator('.test-case-page h1').inner_text(),flush=True)
        if name=='jug-count':
            with page.expect_download(timeout=10000) as dl:
                page.get_by_text('下载独立材料和测试脚本',exact=True).click()
            assert sha(dl.value.path())==sha(root/'ai_videos/_internal/eval_cases/jug-count/fixture.zip')
    page.goto(base+'/drama?drama=ai_videos/xianjian_retake&deck=board',wait_until='domcontentloaded')
    page.wait_for_function('()=>document.body.innerText.includes("影视改编")')
    page.locator('.dr-board-content').wait_for()
    print('sidebar',page.locator('body').inner_text()[:535],flush=True)
    dest=page.locator('a[href*="ep01_blocking_v2"]')
    if not dest.count() and not page.get_by_text('第 1 集 · 三更之约',exact=True).count():
        for item in page.get_by_text('影视改编',exact=False).all():
            if len(item.inner_text())<20 and item.is_visible():item.click();break
    if not dest.count():
        item=page.get_by_text('第 1 集 · 三更之约',exact=True)
        if item.count():item.first.click()
    print('links',dest.count(),[x.inner_text() for x in dest.all()][:8],flush=True)
    if dest.count():
        dest.first.click()
        page.wait_for_function("()=>document.querySelector('.sr-stage audio')?.duration>330")
        print('opened',page.url,flush=True)
    b.close()

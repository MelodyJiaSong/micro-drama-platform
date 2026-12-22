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
    page.goto(base+'/drama?drama=ai_videos/xianjian_retake&deck=board',wait_until='domcontentloaded')
    page.wait_for_function('()=>document.body.innerText.includes("影视改编")')
    page.locator('.dr-board-content').wait_for()
    dest=page.locator('a[href*="ep01_blocking_v2"]')
    if not dest.count() and not page.get_by_text('第 1 集 · 三更之约',exact=True).count():
        for item in page.get_by_text('影视改编',exact=False).all():
            if len(item.inner_text())<20 and item.is_visible():item.click();break
    if not dest.count():
        item=page.get_by_text('第 1 集 · 三更之约',exact=True)
        if item.count():item.first.click()
    if not dest.count():
        page.get_by_text('整集预览 · S1–S6',exact=True).first.click()
        page.wait_for_function("()=>document.querySelector('.sr-stage audio')?.duration>330&&document.querySelector('.sr-stage audio')?.duration<336")
        print('opened',page.url,flush=True)
    if dest.count():
        dest.first.click()
        page.wait_for_function("()=>document.querySelector('.sr-stage audio')?.duration>330")
        print('opened',page.url,flush=True)
    page.goto(base+'/evals/runner/'+read(work/'replay.json')['jug-count']['run'],wait_until='domcontentloaded')
    page.wait_for_function("()=>document.querySelector('.eval-verdict')||document.querySelector('article [role=alert]')")
    print(page.locator('article').last.inner_text()[:270])
    print("hidden",page.get_by_text('_internal',exact=True).count())
    b.close()

from common import *
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 page=b.new_page()
 page.on('pageerror',lambda e:print(str(e)[:200]))
 page.on('response',lambda r:print(r.status,r.url[:145]) if r.status>=400 else None)
 page.goto('http://127.0.0.1:8766/evals/dataset',wait_until='domcontentloaded')
 nav=page.locator('.test-case-nav')
 nav.wait_for(timeout=8000)
 print('cases',nav.locator('a[href*="/dataset/"]').count(),flush=True)
 for k,slug,name,_,_ in read(work/'independent.json'):
    nav.get_by_text(name,exact=True).click(timeout=5000)
    page.locator('.test-case-page h1').get_by_text(name,exact=True).wait_for(timeout=4000)
    page.wait_for_function("()=>document.querySelectorAll('.test-case-comparison img').length==2&&[...document.querySelectorAll('.test-case-comparison img')].every(x=>x.complete&&x.naturalWidth>0)",timeout=5000)
    assert all('/'+slug+'/' in __import__('urllib.parse').parse.unquote(img.get_attribute('src')) for img in page.locator('.test-case-comparison img').all())
    print(slug,flush=True)
 b.close()

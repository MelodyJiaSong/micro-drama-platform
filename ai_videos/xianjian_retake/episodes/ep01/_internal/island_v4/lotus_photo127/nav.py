from base import *
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':1500,'height':980})
 p.on('pageerror',lambda err:print('error',str(err)[:120],flush=True))
 p.on("response",lambda r:print(r.status,r.url[:148],flush=True) if 'navigation' in r.url or 'continuity' in r.url or 'tree' in r.url or (r.status>=400 and r.status!=416) else None)
 p.goto(read(F/'browser.json')['url']+'&view=seedance')
 p.wait_for_timeout(5500)
 print(p.locator('.tree').last.inner_text()[:480],p.locator('[aria-selected=true][data-path]').all_text_contents())
 print('href',p.locator('[data-path*="xianjian_retake"]').count(),p.locator('.sidebar').inner_text()[-390:])
 b.close()


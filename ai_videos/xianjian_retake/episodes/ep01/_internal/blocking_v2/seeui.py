from playwright.sync_api import sync_playwright
with sync_playwright() as pl:
 b=pl.chromium.launch(channel='chrome',headless=True)
 page=b.new_page()
 page.on('pageerror',lambda e:print(str(e)[:290]))
 page.on('response',lambda r: print(r.status,r.url[:145]) if r.status>399 else None)
 page.goto('http://127.0.0.1:8766/evals/dataset/pal-ep01',wait_until='domcontentloaded')
 try:page.locator('.pal-eval').wait_for(timeout=4500)
 except Exception:pass
 print(page.url,page.locator('body').inner_text()[:690],page.locator('[data-testid=pal-rule]').count())
 b.close()

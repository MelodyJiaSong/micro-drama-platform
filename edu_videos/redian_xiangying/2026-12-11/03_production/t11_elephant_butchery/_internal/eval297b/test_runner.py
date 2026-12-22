from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys
W=Path(sys.argv[1])
run=json.loads((W/'run.json').read_text(encoding='utf8'))['id']
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome',headless=True)
    page=browser.new_page()
    page.route('**/api/events*',lambda route:route.abort())
    page.on("pageerror",lambda e:print('error',str(e)[:200]))
    page.goto('http://127.0.0.1:8766/evals/runner/'+run,wait_until='domcontentloaded')
    page.get_by_text('石片与骨痕｜第1集修订版 · 正文素材性质提示',exact=False).first.wait_for(timeout=20000)
    page.wait_for_timeout(500)
    body=page.locator('body').inner_text()
    print(body[:820])
    page.screenshot(path=str(W/'runner.png'))
    browser.close()

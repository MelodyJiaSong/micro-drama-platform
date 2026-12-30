from playwright.sync_api import sync_playwright
from pathlib import Path
import json,hashlib
w=Path(__file__).resolve().parent
url='http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=fairy&id=willow&instance=island'
with sync_playwright() as pw:
 br=pw.chromium.launch(channel='chrome',headless=True);p=br.new_page(viewport={'width':1480,'height':1000})
 p.set_default_timeout(25000)
 p.on('pageerror',lambda e: print('error',str(e)[:150]))
 p.goto(url)
 box=p.locator('.engine-review');box.wait_for();imgs=box.locator('.er-tile img');imgs.last.scroll_into_view_if_needed()
 print(box.inner_text()[:480],flush=True)
 print('views',imgs.count())
 for img in imgs.all():
  img.scroll_into_view_if_needed();img.evaluate("i=>i.decode()")
  print(img.get_attribute('alt'),img.evaluate("i=>i.naturalWidth"))
 href=box.locator('a[download]').get_attribute('href')
 print(href,flush=True)
 box.screenshot(path=str(w/'browser.png'))
 assert imgs.count()==6
 assert sum('pond112' in img.get_attribute('src') for img in imgs.all())==5
 for tile in box.locator('.er-tile').all()[1:]:
  tile.click();dlg=box.locator('dialog[open]');dlg.locator('img').evaluate('i=>i.decode()');assert dlg.locator('img').evaluate('i=>i.naturalWidth')==1920
  dlg.locator('button').first.click()
 assert 'pond112' in href
 r=p.request.get('http://127.0.0.1:8766'+href,timeout=45000)
 assert r.ok and hashlib.sha256(r.body()).hexdigest() in href
 print('passed download',len(r.body()))
 br.close()

from base import *
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 br=pw.chromium.launch(channel='chrome')
 p=br.new_page(viewport={'width':1500,'height':960})
 p.on('pageerror',lambda x:print('ERR',x,flush=True))
 u='http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background'
 p.goto(u+'&space=yuhang&instance=yuhang_after',wait_until='domcontentloaded')
 p.locator('.place-instance').wait_for(timeout=90000)
 print(p.locator('.place-instance').inner_text()[:78],flush=True)
 p.locator('.place-grid').last.get_by_text('主楼',exact=True).click()
 p.locator('.place-grid').last.get_by_text('二楼',exact=True).click()
 p.locator('.place-grid').last.get_by_text('楼上回廊',exact=True).click()
 p.locator('.place-grid a').first.click()
 p.locator('.engine-review').wait_for(timeout=60000)
 assert 'instance=yuhang_after' in p.url
 print('ok',p.url,flush=True)
 p.goto('http://127.0.0.1:8766/seedance-inputs?scene=xianjian_retake%2Fep01%2Fep01_s1',wait_until='domcontentloaded')
 l=p.get_by_role('link',name='所属空间 ↗')
 l.first.wait_for(timeout=65000)
 print('space links',l.count(),l.first.get_attribute('href'),flush=True)
 print('bed',p.locator('a[href*="space=yuhang.bed"]').count(),flush=True)
 br.close()

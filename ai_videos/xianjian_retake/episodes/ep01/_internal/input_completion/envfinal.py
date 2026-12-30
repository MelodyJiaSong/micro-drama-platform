from base import *
from playwright.sync_api import sync_playwright
with sync_playwright() as rt:
 br=rt.chromium.launch(channel='chrome',headless=True)
 page=br.new_page();errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto('http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=moon&id=palace',wait_until='domcontentloaded')
 page.locator('img[src*="environment_v4"]').first.wait_for(timeout=16000)
 page.locator('[aria-label="环境包必验"]').wait_for(timeout=16000)
 print(page.locator('[aria-label="环境包必验"]').inner_text())
 back=page.locator('.pc-shots a[href*="seedance-inputs"]')
 print('backlinks',back.count(),back.first.get_attribute('href'),flush=True)
 assert back.count()==40
 back.first.click()
 links=page.get_by_role('link',name='环境资产主页')
 links.first.wait_for(timeout=20000)
 print(page.url,links.count(),page.locator('section[id^=seed-]').count(),errors)
 assert links.count()==8
 br.close()

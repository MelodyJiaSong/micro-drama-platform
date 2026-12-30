from base import *
from playwright.sync_api import sync_playwright
with sync_playwright() as rt:
 b=rt.chromium.launch(channel='chrome');p=b.new_page()
 for deck,key,num in [('moon','palace',4),('sets','hall',3)]:
  p.goto(f'http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck={deck}&id={key}',wait_until='domcontentloaded')
  s=p.locator('section[aria-label="建筑共享工程"]')
  s.locator('.er-tile').first.wait_for(timeout=25000)
  assert s.locator('header div button').count()==num
  for a in s.locator('header div button').all():
   a.click()
   for option in ['master','unity','before']:
    s.locator('select').select_option(option)
    for img in s.locator('.er-tile img').all():
     assert img.evaluate('async (e)=>{await e.decode();return e.naturalWidth>600}')
  s.locator('.er-tile').last.click()
  assert s.locator('dialog').is_visible()
  s.locator('dialog footer button').last.click()
  p.keyboard.press('Escape')
  for a in s.locator('.er-projects a').all():
   with p.expect_download() as dl:a.click()
   assert sha(dl.value.path()) in a.get_attribute('href')
   print(key,dl.value.suggested_filename)
 b.close()

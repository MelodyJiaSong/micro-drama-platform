from base import *
from playwright.sync_api import sync_playwright
with sync_playwright() as rt:
 b=rt.chromium.launch(channel='chrome');p=b.new_page()
 for key,instance in [('palace','shuiyue_after'),('hall','yuhang_after'),('mazeleaf','maze'),('annex','yuhang')]:
  e=reg['environments'][key]
  p.goto(f'http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck={e["deck"]}&id={key}&instance={instance}',wait_until='domcontentloaded')
  s=p.locator('section[aria-label="环境实例"]')
  s.wait_for(timeout=25000)
  assert 'Unity' not in s.inner_text()
  assert s.locator('.er-proof').count()==4
  for im in s.locator('.er-proof img').all():assert im.evaluate('async e=>{await e.decode();return e.naturalWidth>100}')
  s.locator('.er-proof').first.click();assert s.locator('dialog').is_visible();p.keyboard.press('Escape')
  assert s.locator('.er-tile').count()==6
  for img in s.locator('.er-tile img').all():assert img.evaluate('async e=>{await e.decode();return e.naturalWidth>100}')
  s.locator('.er-tile').last.click();assert s.locator('dialog').is_visible();p.keyboard.press('Escape')
  with p.expect_download() as dl:s.locator('a[download]').click()
  assert sha(dl.value.path())==reg['buildings'][instance]['blender']['sha256']
  print(key,dl.value.suggested_filename)
 p.goto('http://127.0.0.1:8766/asset-library?drama=xianjian_retake&category=%E8%83%8C%E6%99%AF',wait_until='domcontentloaded')
 p.locator('.er-catalog a').first.wait_for(timeout=25000)
 print('total',p.locator('.er-catalog a').count(),p.locator('.asset-lib header').first.inner_text()[-60:])
 p.goto('http://127.0.0.1:8766/seedance-inputs?scene=xianjian_retake%2Fep01%2Fep06_s5',wait_until='domcontentloaded')
 p.locator('#seed-0').wait_for(timeout=40000);print(p.locator('#seed-0').inner_text()[:380])
 b.close()

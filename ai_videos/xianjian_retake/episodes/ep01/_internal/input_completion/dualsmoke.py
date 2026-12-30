from base import *
from playwright.sync_api import sync_playwright
with sync_playwright() as rt:
 b=rt.chromium.launch(channel='chrome',headless=True)
 page=b.new_page(viewport={'width':1520,'height':960})
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)[:130]))
 base='http://127.0.0.1:8766'
 for cid in ['palace','willow','map208','env-b3c7b81189c9']:
  env=reg['environments'][cid]
  page.goto(base+'/drama?drama=ai_videos%2Fxianjian_retake&deck='+env['deck']+'&id='+cid,wait_until='domcontentloaded')
  pair=page.locator('.engine-review')
  try:
   pair.wait_for(timeout=22000)
   print(cid,pair.locator('.er-pair img').evaluate_all("async xs=>Promise.all(xs.map(async i=>{await i.decode();return i.naturalWidth}))"),flush=True)
   pair.locator('.er-tile').first.click()
   pair.locator('dialog[open]').wait_for(timeout=4000)
   page.keyboard.press('Escape')
   pair.get_by_text('滑动对照',exact=True).click()
   pair.locator('input').fill('23')
   print(pair.locator('.er-slide img').last.get_attribute('style'))
   pair.get_by_text('空间检查',exact=True).click()
   print(pair.locator('.er-pair img').evaluate_all("async xs=>Promise.all(xs.map(async i=>{await i.decode();return i.naturalWidth}))"),flush=True)
  except Exception as exc:print(str(exc)[:110],page.locator('body').inner_text()[-180:],errors,flush=True)
 for cat in ['背景','角色']:
  page.goto(base+'/asset-library?drama=xianjian_retake&category='+cat,wait_until='domcontentloaded')
  page.locator('.asset-layout').wait_for(timeout=65000)
  print(cat,page.locator('.asset-lib details a').count(),page.locator('.asset-lib header').inner_text()[-115:],errors,flush=True)
 b.close()

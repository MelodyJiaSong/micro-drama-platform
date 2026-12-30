from base import *
from playwright.sync_api import sync_playwright
with sync_playwright() as rt:
 b=rt.chromium.launch(channel='chrome');p=b.new_page()
 p.on('pageerror',lambda e:print(str(e)[:120]))
 for sub in ['category=角色&subject=c1','category=道具&subject=p10&asset=asset_b9e2515e6208f913','category=道具&subject=p10']:
  p.goto('http://127.0.0.1:8766/asset-library?drama=xianjian_retake&'+sub,wait_until='domcontentloaded')
  print(sub,p.locator('.asset-check').first.inner_text(timeout=30000)[:140])
  if 'asset=' in sub:
   p.locator('.asset-single figure button').click();assert p.locator('.asset-lib dialog').is_visible();p.keyboard.press("Escape")
 b.close()


from base import *
from playwright.sync_api import sync_playwright
with sync_playwright() as rt:
 br=rt.chromium.launch(channel='chrome',headless=True)
 page=br.new_page(viewport={'width':1440,'height':880});errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)[:110]))
 for key in ['ep04_s1','ep06_s7','ep02_s1','extra_s17']:
  page.goto('http://127.0.0.1:8766/seedance-inputs?scene=xianjian_retake%2Fep01%2F'+key,wait_until='domcontentloaded')
  link=page.get_by_role('link',name='环境资产主页')
  try:
   link.first.wait_for(timeout=18000)
   print(key,link.count(),link.first.get_attribute('href'),flush=True)
   assert link.count()==len(scenes[key]['shots'])
   link.first.click()
   page.wait_for_timeout(2300)
   print(page.url,page.locator('body').inner_text()[-150:],errors,flush=True)
   if key=='ep04_s1':print('v4',page.locator('img[src*="environment_v4"]').count())
  except Exception as e:print(str(e)[:180],page.locator('body').inner_text()[-140:],errors)
 br.close()

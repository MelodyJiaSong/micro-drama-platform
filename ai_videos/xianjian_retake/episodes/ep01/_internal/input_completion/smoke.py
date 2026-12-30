from base import *
from playwright.sync_api import sync_playwright
with sync_playwright() as rt:
 br=rt.chromium.launch(channel='chrome',headless=True)
 page=br.new_page(viewport={'width':1440,'height':880});errors=[];downloads=[]
 page.on('download',lambda x:downloads.append(x.suggested_filename))
 page.on('pageerror',lambda x:errors.append(str(x)[:140]))
 for k in sys.argv[1:]:
  page.goto('http://127.0.0.1:8766/seedance-inputs?scene=xianjian_retake%2Fep01%2F'+k,wait_until='domcontentloaded')
  try:
   page.locator('section[id^=seed-] mark').first.wait_for(timeout=45000)
   count=page.locator('section[id^=seed-]').count()
   assert count==len(scenes[k]['shots'])
   page.locator('.seed-open img').first.click()
   page.wait_for_function('document.querySelector("dialog[open] img")?.naturalWidth>0')
   page.keyboard.press('Escape')
   print(k,count,page.locator('mark').count(),page.locator('select[aria-label="剧集与场次"] option').count(),errors,downloads,flush=True)
  except Exception as e:print(str(e)[:120],page.locator('body').inner_text()[-230:],errors,flush=True)
 br.close()

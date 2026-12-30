from base import *
from playwright.sync_api import sync_playwright
with sync_playwright() as rt:
 br=rt.chromium.launch(channel='chrome',headless=True)
 page=br.new_page(viewport={'width':1440,'height':880});errors=[];downloads=[]
 page.on('pageerror',lambda x:errors.append(str(x)[:140]))
 page.on('download',lambda x:downloads.append(1))
 for k,url in [('ep03_s1','episode-preview?path=ai_videos%2Fxianjian_retake%2Fepisodes%2Fep01&view=shots&scene=s31&part=ep03'),('ep04_s1','seedance-inputs?scene=xianjian_retake%2Fep01%2Fs44'),('ep02_s1','seedance-inputs?scene=xianjian_retake%2Fep01%2Fep02_s1'),('ep01_s1','episode-preview?path=ai_videos%2Fxianjian_retake%2Fepisodes%2Fep01&view=shots&scene=s1&shot=st23'),('extra_s17','seedance-inputs?scene=xianjian_retake/ep01/extra_s17')]:
  try:
   page.goto('http://127.0.0.1:8766/'+url,wait_until='domcontentloaded')
   page.locator('.ss-state').first.wait_for(timeout=30000)
   count=page.locator('[data-shot]').count()
   print(k,page.url,count,page.locator('section[id^=seed-]').count(),page.locator('mark').count(),page.locator('.ss-info').inner_text()[:130],errors,downloads,flush=True)
   assert count==len(scenes[k]['shots'])
   if k=='ep02_s1':
    page.locator('.ss-state button').first.click()
    page.reload(wait_until='domcontentloaded')
    page.locator('.ss-state').first.wait_for(timeout=30000)
    print('reload',page.locator('.ss-state strong').all_text_contents(),flush=True)
    page.locator('.seed-open img').first.click(timeout=4000)
    page.wait_for_function('document.querySelector("dialog[open] img")?.naturalWidth>0',timeout=5000)
    page.keyboard.press('Escape');print('modal ok',flush=True)
  except Exception as e:print(str(e)[:120],page.locator('body').inner_text()[-285:],errors,flush=True)
 br.close()

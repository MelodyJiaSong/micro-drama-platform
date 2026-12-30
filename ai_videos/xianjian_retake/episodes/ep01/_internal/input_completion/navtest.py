from base import *
from playwright.sync_api import sync_playwright
with sync_playwright() as rt:
 br=rt.chromium.launch(channel='chrome',headless=True)
 page=br.new_page(viewport={'width':1440,'height':880});err=[]
 page.on('pageerror',lambda x:err.append(str(x)))
 page.goto('http://127.0.0.1:8766/episode-preview?path=ai_videos%2Fxianjian_retake%2Fepisodes%2Fep01&view=shots&scene=s31&part=ep03',wait_until='domcontentloaded')
 page.locator('.ss-state').first.wait_for(timeout=40000)
 print(page.url,page.locator('.ss-state').count(),page.locator('.ss-info').inner_text()[:80],flush=True)
 page.get_by_label('定位镜头').select_option('st3')
 page.wait_for_timeout(500)
 print(page.url,page.locator('[data-shot="st3"]').bounding_box()['y'],flush=True)
 page.get_by_role('button',name='场景信息',exact=True).click()
 page.wait_for_timeout(800)
 print('info y',page.locator('.ss-info').bounding_box()['y'],flush=True)
 for k in ['ep04_s1','ep02_s1','ep01_s1','ep10_s10']:
  page.get_by_label('剧集与场次').select_option('xianjian_retake/ep01/'+k)
  page.wait_for_function('n=>document.querySelectorAll(".ss-state").length===n',arg=len(scenes[k]['shots']),timeout=40000)
  print(page.url,page.locator('.ss-state').count(),page.locator('.ss-info').inner_text()[:65],err,flush=True)
 br.close()

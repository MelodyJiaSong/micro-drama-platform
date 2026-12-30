from base import *
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 br=pw.chromium.launch(channel='chrome')
 p=br.new_page(viewport={'width':1510,'height':925})
 p.on("pageerror",lambda e:print("page",str(e)[:130],flush=True))
 p.on("response",lambda r:print(r.status,r.url[:155],flush=True) if r.status>=400 else None)
 u='http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background'
 p.goto(u,wait_until='domcontentloaded')
 p.wait_for_timeout(4400)
 print(p.locator('body').inner_text()[:670],flush=True)
 p.screenshot(path=str(w/'ui686.jpg'))
 a=p.locator('.place-library')
 a.wait_for(timeout=13000)
 assert a.locator('.place-grid>section').count()==41
 a.get_by_role('searchbox').fill('水月宫')
 a.get_by_text('水月宫',exact=True).first.click()
 assert a.locator('.place-instance').count()==2
 for i,key in enumerate(['shuiyue','shuiyue_after']):
  sec=a.locator('.place-instance').nth(i)
  with p.expect_download() as down:sec.locator("a[download]").first.click()
  assert sha(down.value.path())==reg['buildings'][key]['blender']['sha256']
  print('DOWN',key,flush=True)
 a.locator('.place-instance').nth(1).locator('h2 a').click()
 a.locator('h3 a').first.click()
 a.locator('.place-grid a').first.click()
 p.locator('.engine-review').wait_for(timeout=20000)
 print('HOME',p.url,p.locator('.engine-review').inner_text()[:140],flush=True)
 p.screenshot(path=str(w/'leaf686.jpg'))
 assert 'instance=shuiyue_after' in p.url
 p.goto(u+'&site=yuhang&instance=yuhang_after',wait_until='domcontentloaded');a.wait_for(timeout=15000)
 print('INN',a.inner_text()[:200],flush=True)
 p.screenshot(path=str(w/'inn686.jpg'))
 br.close()

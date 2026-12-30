from core import *
from playwright.sync_api import sync_playwright,expect
prefix='http://127.0.0.1:8766'
url=prefix+'/drama?drama=ai_videos%2Fxianjian_retake&deck=fidelity&audit=lotus125'
refs=read(D/'0_research/game_capture/_internal/fidelity/lotus125/report.json')
with sync_playwright() as p:
 browser=p.chromium.launch(channel='chrome',headless=True)
 pg=browser.new_page(viewport={'width':1432,'height':955})
 pg.set_default_timeout(14500)
 errors=[]
 pg.on('pageerror',lambda e:errors.append(str(e)[:100]))
 pg.goto(url,wait_until='domcontentloaded')
 pg.wait_for_timeout(2100)
 print(pg.locator('h1').all_text_contents(),pg.locator('.fd-table button').count(),pg.locator('[aria-selected=true][data-path]').all_text_contents(),flush=True)
 print(pg.locator('main').inner_text()[:135],flush=True)
 pg.screenshot(path=str(H/'fdpage.jpg'),quality=83)
 pg.wait_for_function('()=>document.querySelectorAll(".fd video").length===2 && [...document.querySelectorAll(".fd video")].every(v=>v.readyState>=2)')
 assert len(refs['rows'])==pg.locator('.fd-table button').count()
 for i,row in enumerate(refs['rows']):
  pg.locator(f"[data-choice='{row['id']}']").click()
  expect(pg.locator('.fd-focus h2')).to_have_text(row['title'])
  pg.wait_for_function('()=>[...document.querySelectorAll(".fd video")].every(v=>!v.seeking&&v.readyState>1&&!v.error)')
  if not i:
   for f in pg.locator('.fd-film').all():f.locator('footer button').first.click()
   pg.wait_for_timeout(780)
   print('players',pg.locator('.fd video').evaluate_all('vs=>vs.map(v=>[v.videoWidth,v.videoHeight,v.paused,v.currentTime])'),flush=True)
 print('all 12',errors,flush=True)
 for suffix in ['/evals/isolated','/evals/dataset/TC-0053','/episode-preview?path='+refs['game']]:
  pg.goto(prefix+suffix,wait_until='domcontentloaded');pg.wait_for_timeout(1700)
  print(suffix[:34],pg.locator('main').inner_text()[:129],pg.locator('h1').all_text_contents()[:1],flush=True)
 assert not errors
 browser.close()

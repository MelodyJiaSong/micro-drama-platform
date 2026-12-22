from playwright.sync_api import sync_playwright
from pathlib import Path
import json
w=Path(__file__).resolve().parent
base='http://127.0.0.1:8766'
pre='ai_videos/xianjian_retake/episodes/ep01/previews/'
url=base+'/episode-preview?path='+pre+'ep02_market_s7_s16&audio=1'
report={};errors=[]
with sync_playwright()as pw:
 br=pw.chromium.launch(channel='chrome');pg=br.new_page(viewport={'width':1450,'height':964})
 pg.set_default_timeout(16000)
 pg.on('pageerror',lambda e:errors.append(str(e)[:154]))
 pg.on('response',lambda r:errors.append(str(r.status)+' '+r.url[:140]) if r.status>=400 and 'favicon'not in r.url else None)
 try:
  pg.goto(url,wait_until='domcontentloaded')
  pg.wait_for_function('()=>document.querySelector(".sr-picture img")?.naturalWidth>0')
  pg.wait_for_timeout(670)
  def expand(q):
   q=q.first;q.wait_for()
   for trial in range(3):
    if q.get_attribute('aria-expanded')=='false':q.locator('button.tree-disclosure').first.click()
    pg.wait_for_timeout(250)
    if q.get_attribute('aria-expanded')=='true':return
   raise ValueError(q.inner_text()[:80])
  expand(pg.locator('[role=treeitem][data-path="ai_videos/xianjian_retake"]'))
  expand(pg.locator('[role=treeitem][data-path$="/filming"][data-path^="ai_videos/xianjian_retake/"]'))
  expand(pg.locator('[role=treeitem][data-path$="/parts/ep02"][data-path^="ai_videos/xianjian_retake/"]'))
  for sid in ['s'+str(n)for n in range(7,17)]+['s7-s16']:
   v=pg.locator('[role=treeitem][data-path$="/preview/board/'+sid+'"][data-path^="ai_videos/xianjian_retake/"]').first
   v.wait_for()
   report[sid]=v.inner_text()
   v.click()
   key='ep02_market_'+sid.replace('-','_')
   pg.wait_for_function('key=>decodeURIComponent(location.href).includes(key+"&audio=1")&&decodeURIComponent(document.querySelector("audio")?.src??"").includes(key+"/")',arg=key)
   print(sid,report[sid][:40],flush=True)
  assert not errors
  (w/'nav_summary.json').write_text(json.dumps(report,ensure_ascii=False),'utf8')
 finally:
  print('errors',pg.url,errors[:3]);pg.screenshot(path=str(w/'nav5.jpg'),type='jpeg');br.close()
